"""Command-line layer over BirthdayBook."""

from __future__ import annotations

import argparse
from datetime import date
from typing import Optional, Sequence

from birthday_book import BirthdayBook, format_birthday, next_occurrence

DEFAULT_DAYS = 30
USAGE = 'Commands: add NAME DD.MM.YYYY | list | upcoming [days] | help | quit'


def _cmd_add(book: BirthdayBook, args: list[str]) -> str:
    if len(args) < 2:
        return 'Usage: add NAME DD.MM.YYYY'
    name = ' '.join(args[:-1])
    book.add(name, args[-1])
    return 'Added ' + name + '.'


def _cmd_list(book: BirthdayBook) -> str:
    entries = book.all()
    if not entries:
        return 'No birthdays recorded.'
    return '\n'.join(name + ' - ' + format_birthday(value) for name, value in entries)


def _cmd_upcoming(book: BirthdayBook, args: list[str], today: date) -> str:
    if len(args) > 1:
        return 'Usage: upcoming [days]'
    days = DEFAULT_DAYS
    if args:
        try:
            days = int(args[0])
        except ValueError as exc:
            raise ValueError('days must be a whole number') from exc
    hits = book.upcoming(today, days)
    if not hits:
        return 'No birthdays in the next ' + str(days) + ' days.'
    lines: list[str] = []
    for name, value in hits:
        left = (next_occurrence(value, today) - today).days
        lines.append(name + ' - ' + format_birthday(value) + ' (in ' + str(left) + ' days)')
    return '\n'.join(lines)


def handle_command(book: BirthdayBook, line: str, today: date) -> str:
    '''Run one command line and return the text to show the user.'''
    tokens = line.split()
    if not tokens:
        return USAGE
    command = tokens[0].lower()
    args = tokens[1:]
    try:
        if command == 'add':
            return _cmd_add(book, args)
        if command == 'list':
            return _cmd_list(book)
        if command == 'upcoming':
            return _cmd_upcoming(book, args, today)
        if command == 'help':
            return USAGE
    except (ValueError, OSError) as exc:
        return 'Error: ' + str(exc)
    return 'Unknown command ' + repr(tokens[0]) + '. ' + USAGE


def main(argv: Optional[Sequence[str]] = None) -> int:
    '''Start the interactive loop with the JSON storage path given on the command line.'''
    parser = argparse.ArgumentParser(description='Record friends birthdays and list upcoming ones.')
    parser.add_argument('path', help='JSON file where birthdays are stored')
    args = parser.parse_args(argv)
    try:
        book = BirthdayBook(args.path)
    except (ValueError, OSError) as exc:
        print('Error: ' + str(exc))
        return 1
    print('Birthday book. ' + USAGE)
    while True:
        try:
            line = input('> ')
        except (EOFError, KeyboardInterrupt):
            print()
            break
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.lower() == 'quit':
            break
        print(handle_command(book, stripped, date.today()))
    return 0


if __name__ == '__main__':
    main()
