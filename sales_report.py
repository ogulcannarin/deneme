'''Sales CSV summary report built with the standard library only.

Rows are validated one by one. Invalid rows are recorded in Report.errors with
their physical line number (the header is line 1) and never reach the totals.
Amounts are summed exactly with Decimal; only the final totals are rounded to
two decimal places using ROUND_HALF_UP.
'''

from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass, field
from datetime import datetime
from decimal import ROUND_HALF_UP, Context, Decimal, InvalidOperation
from typing import Dict, List, Tuple, Union

__all__ = ['Report', 'build_report', 'report_to_csv']

REQUIRED_COLUMNS: Tuple[str, ...] = ('date', 'region', 'product', 'quantity', 'unit_price')
TOP_PRODUCT_COUNT = 3
CENT = Decimal('0.01')
ZERO = Decimal('0')
_BOM = chr(0xFEFF)
_WORK_CONTEXT = Context(prec=400)
_DATE_PATTERN = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')


@dataclass
class Report:
    '''Aggregated result of a sales CSV import.

    region_totals: region name -> total amount (2 decimals).
    month_totals: 'YYYY-MM' -> total amount (2 decimals).
    top_products: at most three (product, total) tuples, sorted by total
        descending, ties broken alphabetically by product name.
    errors: (line number, non-empty reason) tuples in file order.
    '''

    region_totals: Dict[str, Decimal] = field(default_factory=dict)
    month_totals: Dict[str, Decimal] = field(default_factory=dict)
    top_products: List[Tuple[str, Decimal]] = field(default_factory=list)
    errors: List[Tuple[int, str]] = field(default_factory=list)


def _round_total(value: Decimal) -> Decimal:
    '''Round a final total to 2 decimal places using ROUND_HALF_UP.'''
    return value.quantize(CENT, rounding=ROUND_HALF_UP, context=_WORK_CONTEXT)


def _parse_number(raw: str, label: str) -> Union[Decimal, str]:
    '''Parse a finite, non-negative Decimal or return a reason string.'''
    if '_' in raw:
        return label + ' sayı değil: ' + raw
    try:
        value = Decimal(raw)
    except (InvalidOperation, ValueError):
        return label + ' sayı değil: ' + raw
    if not value.is_finite():
        return label + ' sayı değil: ' + raw
    if value < 0:
        return label + ' negatif: ' + raw
    return value


def _validate_row(
    values: List[str], columns: Dict[str, int], width: int
) -> Union[Tuple[str, str, str, Decimal], str]:
    '''Validate one data row.

    Returns (month, region, product, amount) for a valid row, otherwise a
    non-empty reason string.
    '''
    if len(values) < width:
        return 'eksik alan'
    if len(values) > width:
        return 'fazla alan'

    fields = {name: values[index].strip() for name, index in columns.items()}
    for name in REQUIRED_COLUMNS:
        if not fields[name]:
            return 'eksik alan: ' + name

    raw_date = fields['date']
    if _DATE_PATTERN.fullmatch(raw_date) is None:
        return 'geçersiz tarih: ' + raw_date
    try:
        parsed_date = datetime.strptime(raw_date, '%Y-%m-%d')
    except ValueError:
        return 'geçersiz tarih: ' + raw_date

    quantity = _parse_number(fields['quantity'], 'miktar')
    if isinstance(quantity, str):
        return quantity
    unit_price = _parse_number(fields['unit_price'], 'birim fiyat')
    if isinstance(unit_price, str):
        return unit_price

    month = f'{parsed_date.year:04d}-{parsed_date.month:02d}'
    amount = _WORK_CONTEXT.multiply(quantity, unit_price)
    return (month, fields['region'], fields['product'], amount)


def _is_blank(values: List[str]) -> bool:
    '''Return True for physically empty lines.'''
    return not values or (len(values) == 1 and not values[0].strip())


def build_report(csv_text: str) -> Report:
    '''Build a Report from sales CSV text with header date,region,product,quantity,unit_price.

    Raises:
        TypeError: if csv_text is not a str.
        ValueError: if the header lacks a required column.
    '''
    if not isinstance(csv_text, str):
        raise TypeError('csv_text must be a str')

    text = csv_text[1:] if csv_text.startswith(_BOM) else csv_text
    report = Report()
    reader = csv.reader(io.StringIO(text, newline=''))

    columns: Dict[str, int] = {}
    width = 0
    header_seen = False
    region_sums: Dict[str, Decimal] = {}
    month_sums: Dict[str, Decimal] = {}
    product_sums: Dict[str, Decimal] = {}

    while True:
        previous_line = reader.line_num
        try:
            values = next(reader)
        except StopIteration:
            break
        except csv.Error as exc:
            report.errors.append((reader.line_num, 'CSV hatası: ' + str(exc)))
            if reader.line_num == previous_line:
                break
            continue

        line_no = reader.line_num
        if _is_blank(values):
            continue

        if not header_seen:
            header = [name.strip() for name in values]
            missing = [name for name in REQUIRED_COLUMNS if name not in header]
            if missing:
                raise ValueError('CSV başlığında eksik sütun(lar): ' + ', '.join(missing))
            columns = {name: header.index(name) for name in REQUIRED_COLUMNS}
            width = len(header)
            header_seen = True
            continue

        result = _validate_row(values, columns, width)
        if isinstance(result, str):
            report.errors.append((line_no, result))
            continue

        month, region, product, amount = result
        region_sums[region] = _WORK_CONTEXT.add(region_sums.get(region, ZERO), amount)
        month_sums[month] = _WORK_CONTEXT.add(month_sums.get(month, ZERO), amount)
        product_sums[product] = _WORK_CONTEXT.add(product_sums.get(product, ZERO), amount)

    report.region_totals = {
        region: _round_total(region_sums[region]) for region in sorted(region_sums)
    }
    report.month_totals = {
        month: _round_total(month_sums[month]) for month in sorted(month_sums)
    }
    product_totals = {
        product: _round_total(total) for product, total in product_sums.items()
    }
    ranked = sorted(product_totals.items(), key=lambda item: (-item[1], item[0]))
    report.top_products = ranked[:TOP_PRODUCT_COUNT]
    return report


def report_to_csv(report: Report) -> str:
    '''Export region totals as CSV text: header region,total, regions sorted alphabetically.

    Amounts are always written with exactly 2 decimal places.
    '''
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator='\n')
    writer.writerow(['region', 'total'])
    for region in sorted(report.region_totals):
        amount = _round_total(Decimal(str(report.region_totals[region])))
        writer.writerow([region, str(amount)])
    return buffer.getvalue()
