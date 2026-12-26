# Cash Flow Forecast

A standard-library Python module that forecasts a business's cash flow for the 90 days starting on a given run date, and reports days on which the projected balance falls below zero.

## Public API

### forecast_cash_flow(opening_balance, start_date, incomes, expenses, debts, collections)

Returns a list of exactly 90 daily records. The first record is dated start_date and each later record is the following day. Each record is a dict with the keys `date`, `inflow`, `outflow` and `balance`.

- `opening_balance`: the business balance at the start of the window.
- `start_date`: a `date`, `datetime` or ISO `YYYY-MM-DD` string.
- `incomes`, `expenses`, `debts`, `collections`: lists of dated amounts. Each item may be a `(date, amount)` pair, a mapping with `date` and `amount` keys, or an object with `date` and `amount` attributes.

Incomes and collections count as inflows. Expenses and debt payments count as outflows. Items dated start_date+90 or later are ignored.

The forecast also projects a trend. Collections and expenses dated in the 30 days before start_date are summed and divided by 30. The resulting average daily inflow and outflow is added to every day of the window.

### find_shortfalls(forecast)

Returns the dates, in date order, of records whose balance is strictly below zero. A balance of exactly zero is not reported.

## Input validation

- Malformed items, such as a pair with the wrong length or an unparseable date, raise `ValueError`.
- Values of the wrong Python type, such as a boolean amount, raise `TypeError`.
- Amounts in the dated lists must not be negative.
- Passing `None` for a list is treated as an empty list.

## Numeric behaviour

Calculations use `Decimal`, so balances that should be exactly zero do not become slightly negative. Reported values are rounded half-up to two decimal places.

## Example

```python
from datetime import date
from cash_flow_forecast import find_shortfalls, forecast_cash_flow

start = date(2024, 1, 1)
records = forecast_cash_flow(
    0,
    start,
    incomes=[(date(2024, 1, 3), 20)],
    expenses=[(date(2024, 1, 2), 10)],
    debts=[],
    collections=[],
)
print(find_shortfalls(records))
```
