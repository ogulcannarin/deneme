'''Cash-flow forecasting for a business over a fixed 90-day daily window.

Public API
----------
forecast_cash_flow(opening_balance, start_date, incomes, expenses, debts, collections)
    Returns exactly 90 daily records, one per day starting at start_date, each a dict
    with keys 'date', 'inflow', 'outflow' and 'balance'.
find_shortfalls(forecast)
    Returns the dates, in date order, of records whose balance is strictly below zero.

Input model
-----------
incomes, expenses, debts and collections are sequences of dated amounts. Each item may be:
  * a (date, amount) pair,
  * a mapping with 'date' and 'amount' keys, or
  * an object with 'date' and 'amount' attributes.
Dates may be date or datetime objects, or ISO 'YYYY-MM-DD' strings. Amounts must be
non-negative finite numbers (int, float, Decimal or numeric string). None is accepted
as an empty list. Malformed items raise ValueError; wrong Python types raise TypeError.

Forecast rules
--------------
* Scheduled items dated start_date .. start_date+89 are placed on their own day.
  Items dated start_date+90 or later are ignored.
* Incomes and collections are inflows; expenses and debts are outflows.
* Trend: collections and expenses dated in the 30 days before start_date
  (start_date-30 .. start_date-1) are summed and divided by 30. That average daily
  inflow and outflow is added to every day of the window. Older items are ignored
  by the trend. Debts are not trended.
* balance = previous balance + inflow - outflow, starting from opening_balance.
* Arithmetic uses Decimal; reported values are rounded to 2 decimal places (half up).
'''

import math
from collections.abc import Iterable, Mapping
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any, Optional, Sequence

WINDOW_DAYS = 90
TREND_DAYS = 30
_CENT = Decimal('0.01')

DatedAmount = tuple[date, Decimal]


def _to_date(value: Any, field: str) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValueError(f'{field} is not an ISO date: {value!r}') from exc
    raise TypeError(f'{field} must be a date, got {type(value).__name__}')


def _to_amount(value: Any, field: str) -> Decimal:
    if isinstance(value, bool):
        raise TypeError(f'{field} must be a number, got bool')
    if isinstance(value, int):
        amount = Decimal(value)
    elif isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f'{field} must be finite')
        amount = Decimal(repr(value))
    elif isinstance(value, Decimal):
        amount = value
    elif isinstance(value, str):
        try:
            amount = Decimal(value.strip())
        except InvalidOperation as exc:
            raise ValueError(f'{field} is not a number: {value!r}') from exc
    else:
        raise TypeError(f'{field} must be a number, got {type(value).__name__}')
    if not amount.is_finite():
        raise ValueError(f'{field} must be finite')
    return amount


def _parse_item(raw: Any, field: str, index: int) -> DatedAmount:
    where = f'{field}[{index}]'
    if isinstance(raw, Mapping):
        if 'date' not in raw or 'amount' not in raw:
            raise ValueError(f'{where} must have date and amount keys')
        raw_date, raw_amount = raw['date'], raw['amount']
    elif isinstance(raw, (tuple, list)):
        if len(raw) != 2:
            raise ValueError(f'{where} must be a (date, amount) pair')
        raw_date, raw_amount = raw[0], raw[1]
    else:
        try:
            raw_date = raw.date
            raw_amount = raw.amount
        except AttributeError as exc:
            raise ValueError(f'{where} is not a dated amount') from exc
    item_date = _to_date(raw_date, f'{where}.date')
    amount = _to_amount(raw_amount, f'{where}.amount')
    if amount < 0:
        raise ValueError(f'{where}.amount must not be negative')
    return item_date, amount


def _parse_items(items: Optional[Iterable[Any]], field: str) -> list[DatedAmount]:
    if items is None:
        return []
    if isinstance(items, (str, bytes)) or not isinstance(items, Iterable):
        raise TypeError(f'{field} must be a list of dated amounts')
    return [_parse_item(raw, field, index) for index, raw in enumerate(items)]


def _round_money(value: Decimal) -> float:
    return float(value.quantize(_CENT, rounding=ROUND_HALF_UP))


def forecast_cash_flow(
    opening_balance: Any,
    start_date: Any,
    incomes: Optional[Iterable[Any]],
    expenses: Optional[Iterable[Any]],
    debts: Optional[Iterable[Any]],
    collections: Optional[Iterable[Any]],
) -> list[dict[str, Any]]:
    opening = _to_amount(opening_balance, 'opening_balance')
    start = _to_date(start_date, 'start_date')
    window_end = start + timedelta(days=WINDOW_DAYS)
    trend_start = start - timedelta(days=TREND_DAYS)

    income_items = _parse_items(incomes, 'incomes')
    expense_items = _parse_items(expenses, 'expenses')
    debt_items = _parse_items(debts, 'debts')
    collection_items = _parse_items(collections, 'collections')

    scheduled_in = [Decimal(0)] * WINDOW_DAYS
    scheduled_out = [Decimal(0)] * WINDOW_DAYS
    for item_date, amount in income_items + collection_items:
        if start <= item_date < window_end:
            scheduled_in[(item_date - start).days] += amount
    for item_date, amount in expense_items + debt_items:
        if start <= item_date < window_end:
            scheduled_out[(item_date - start).days] += amount

    past_in = sum(
        (amount for item_date, amount in collection_items if trend_start <= item_date < start),
        Decimal(0),
    )
    past_out = sum(
        (amount for item_date, amount in expense_items if trend_start <= item_date < start),
        Decimal(0),
    )
    trend_in = past_in / Decimal(TREND_DAYS)
    trend_out = past_out / Decimal(TREND_DAYS)

    records: list[dict[str, Any]] = []
    balance = opening
    for offset in range(WINDOW_DAYS):
        inflow = scheduled_in[offset] + trend_in
        outflow = scheduled_out[offset] + trend_out
        balance += inflow - outflow
        records.append({
            'date': start + timedelta(days=offset),
            'inflow': _round_money(inflow),
            'outflow': _round_money(outflow),
            'balance': _round_money(balance),
        })
    return records


def find_shortfalls(forecast: Sequence[Mapping[str, Any]]) -> list[date]:
    if isinstance(forecast, (str, bytes)) or not isinstance(forecast, Iterable):
        raise TypeError('forecast must be a sequence of forecast records')
    shortfalls: list[date] = []
    for index, record in enumerate(forecast):
        where = f'forecast[{index}]'
        if not isinstance(record, Mapping) or 'date' not in record or 'balance' not in record:
            raise ValueError(f'{where} must be a dict with date and balance keys')
        balance = _to_amount(record['balance'], f'{where}.balance')
        if balance < 0:
            shortfalls.append(_to_date(record['date'], f'{where}.date'))
    return sorted(shortfalls)
