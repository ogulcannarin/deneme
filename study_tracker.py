"""Command-line study tracker: records sessions and prints weekly totals per course."""
import argparse
import sqlite3
from typing import Optional

from study_log import StudyLog

ADD_USAGE = 'usage: add <course> <hours> [YYYY-MM-DD]'


def _is_number(token: str) -> bool:
    try:
        float(token)
    except ValueError:
        return False
    return True


def _is_iso_date(token: str) -> bool:
    try:
        from datetime import date

        date.fromisoformat(token)
    except ValueError:
        return False
    return True


def parse_add(args: list[str]) -> tuple[str, float, Optional[str]]:
    """Split add arguments into course, hours and optional date."""
    if len(args) >= 3 and _is_number(args[-2]) and _is_iso_date(args[-1]):
        return ' '.join(args[:-2]), float(args[-2]), args[-1]
    if len(args) >= 2 and _is_number(args[-1]):
        return ' '.join(args[:-1]), float(args[-1]), None
    raise ValueError(ADD_USAGE)


def format_hours(value: float) -> str:
    rounded = round(value, 6)
    if rounded == int(rounded):
        return str(int(rounded))
    return str(rounded)


def print_report(log: StudyLog) -> None:
    report = log.weekly_report()
    if not report:
        print('No sessions recorded.')
        return
    for monday in sorted(report):
        print(f'Week of {monday.isoformat()}')
        totals = report[monday]
        for course in sorted(totals):
            print(f'{course}: {format_hours(totals[course])} hours')


def handle_line(log: StudyLog, line: str) -> None:
    tokens = line.split()
    if not tokens:
        return
    command = tokens[0].lower()
    if command == 'add':
        try:
            course, hours, day = parse_add(tokens[1:])
            log.add_session(course, hours, day)
        except (ValueError, sqlite3.Error) as exc:
            print(f'Error: {exc}')
        return
    if command == 'report':
        try:
            print_report(log)
        except (ValueError, sqlite3.Error) as exc:
            print(f'Error: {exc}')
        return
    print(f'Error: unknown command {tokens[0]!r}. Use add or report.')


def run_loop(log: StudyLog) -> None:
    while True:
        try:
            line = input()
        except EOFError:
            break
        handle_line(log, line)


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Record study sessions and show weekly hours per course.'
    )
    parser.add_argument('db', help='path to the SQLite database file')
    args = parser.parse_args()
    try:
        log = StudyLog(args.db)
    except (sqlite3.Error, OSError) as exc:
        parser.error(f'cannot open database {args.db}: {exc}')
    try:
        run_loop(log)
    finally:
        log.close()


if __name__ == '__main__':
    main()
