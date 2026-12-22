# Fuel tracker

A small command-line program that stores your refuels (litres, amount paid, odometer reading) and shows your average consumption in litres per 100 km.

The refuels are kept in a SQLite database file, so they are still there the next time you start the program.

## Starting the program

Use the default database file `fuel_log.db` in the current folder:

    python fuel_tracker.py

Or give the database file explicitly:

    python fuel_tracker.py my_car.db

## Commands

- `add <liters> <amount> <odometer>` stores one refuel and prints `added`. Example: `add 30 450 1000`. If you type only `add`, the program asks for liters, amount and odometer one by one.
- `average` prints `average: <value> l/100km`, computed from the litres after the first refuel divided by the distance from the first to the last odometer reading, times 100. It prints `two refuels are needed` when fewer than two refuels are stored.

A decimal comma is accepted, for example `add 30,5 450 1000`. Press Ctrl+D (or Ctrl+Z then Enter on Windows) to end the program.