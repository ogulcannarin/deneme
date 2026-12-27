# Spreadsheet engine

A small in-memory spreadsheet engine implemented in `spreadsheet.py`.

## Usage

```python
from spreadsheet import Sheet

sheet = Sheet()
sheet.set('A1', 1)
sheet.set('B1', '=A1+1')
sheet.set('C1', '=B1*10')
sheet.set('A1', 5)
sheet.get('B1')  # 6
sheet.get('C1')  # 60
```

## Cells

- Names are letters followed by digits, such as `A1`. They are case-insensitive and stored in uppercase. Invalid names raise `ValueError`.
- A value can be a number, text, or a formula. A formula is text that starts with `=`.
- `set(cell, None)` clears a cell. Reading an empty cell returns `None`.

## Formulas

- Numbers, cell references, `+ - * /`, unary sign, and parentheses.
- `SUM`, `AVERAGE`, `MIN`, and `MAX` over a range such as `A1:B2`.
- Division always produces a float. Division by zero raises `ValueError`.
- Empty cells count as 0 in arithmetic and are skipped inside range aggregates.
- Text used in arithmetic or inside a range raises `ValueError`.
- Unparseable formulas raise `ValueError` when they are set.

## Recalculation and cycles

- Changing a cell recalculates all cells that depend on it, in topological order.
- A write that would create a circular reference raises `ValueError`. A write whose recalculation fails is also rejected. In both cases the sheet is left unchanged.
