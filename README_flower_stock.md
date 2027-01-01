# Florist shop program

A command-line program for a flower shop. Stock batches, bouquet recipes, sales, future orders and month-end earnings are kept in one SQLite file, so the data stays after the program is closed.

The program is made of these files:

- flower_stock.py: flower batches, remaining shelf life, oldest-first use
- bouquet_recipes.py: bouquet recipes
- flower_shop_ledger.py: sales, orders, deliveries and month-end earnings
- florist_cli.py: command-line entry point

By default the data is kept in florist.db in the current folder. Use --db to choose another file.

## Examples

```
python florist_cli.py add-batch rose 10 2.5 2026-06-01 7
python florist_cli.py define-recipe red rose=3
python florist_cli.py sell red 45 2026-06-02
```

Other commands: days-left, wilting <days>, add-order <customer> <bouquet> <date> <price>, deliveries <date>, deliver <order number> <date>, earnings <year> <month>.
