"""Command-line fuel tracker."""

from __future__ import annotations

import argparse
import sqlite3

from fuel_log import FuelLog


def _read_add_values(parts: list[str]) -> list[str] | None:
    if len(parts) == 4:
        return parts[1:]
    if len(parts) == 1:
        values = []
        for label in ("liters", "amount", "odometer"):
            values.append(input(label + ": "))
        return values
    return None


def _handle_add(log: FuelLog, parts: list[str]) -> None:
    values = _read_add_values(parts)
    if values is None:
        print("usage: add <liters> <amount> <odometer>")
        return
    try:
        log.add_refuel(
            values[0].replace(",", "."),
            values[1].replace(",", "."),
            values[2].replace(",", "."),
        )
    except ValueError as exc:
        print("error: " + str(exc))
        return
    print("added")


def _handle_average(log: FuelLog) -> None:
    value = log.average_consumption()
    if value is None:
        if len(log.refuels()) < 2:
            print("two refuels are needed")
        else:
            print("error: odometer distance must be greater than zero")
        return
    print("average: " + str(round(value, 2)) + " l/100km")


def run(log: FuelLog) -> None:
    while True:
        try:
            line = input()
        except EOFError:
            return
        parts = line.split()
        if not parts:
            continue
        command = parts[0].lower()
        if command == "add":
            _handle_add(log, parts)
        elif command == "average":
            _handle_average(log)
        else:
            print("unknown command: " + line.strip())
            print("commands: add, average")


def main() -> None:
    parser = argparse.ArgumentParser(description="Track fuel refuels and average consumption.")
    parser.add_argument(
        "database",
        nargs="?",
        default="fuel_log.db",
        help="SQLite file that stores the refuels (default: fuel_log.db)",
    )
    args = parser.parse_args()
    try:
        log = FuelLog(args.database)
    except sqlite3.Error as exc:
        parser.error("cannot open database " + args.database + ": " + str(exc))
    try:
        run(log)
    finally:
        log.close()


if __name__ == "__main__":
    main()
