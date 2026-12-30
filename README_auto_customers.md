# Auto Repair Shop

A command line program for an auto repair shop. It keeps customers, vehicles, mechanics, work orders, parts stock, invoices and monthly reports in a SQLite database file, so records remain after the program is closed.

## Running

Run the program from the folder that contains shop.py. The database file is given with --db; if it is omitted, shop.db in the current folder is used.

```
python shop.py --db shop.db add-customer 'Ali Yılmaz' 05551234567
python shop.py --db shop.db add-vehicle 1 34ABC123 Renault
python shop.py --db shop.db open-order 1 'brakes squeal'
python shop.py --db shop.db list-stock
```

## Commands

- add-customer NAME PHONE
- add-vehicle CUSTOMER_ID PLATE MODEL
- add-mechanic NAME
- open-order VEHICLE_ID COMPLAINT
- show-order ORDER_ID
- assign ORDER_ID MECHANIC_ID
- finish ORDER_ID
- add-part CODE NAME PRICE QUANTITY
- use-part ORDER_ID CODE QUANTITY
- list-stock
- invoice ORDER_ID LABOUR_HOURS HOURLY_RATE
- show-invoice NUMBER
- report YEAR MONTH

Errors are shown as a short message, and the program exits with code 2.
