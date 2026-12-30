'''Command-line entry point for the beekeeping record keeper.'''

import argparse
from datetime import date

from apiary_store import Store


def _parse_date(text: str) -> date:
    '''Convert YYYY-MM-DD text to a date; raise ArgumentTypeError if it is invalid.'''
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f'invalid date {text}, use YYYY-MM-DD')


def build_parser() -> argparse.ArgumentParser:
    '''Build the argument parser with the file argument and all subcommands.'''
    parser = argparse.ArgumentParser(prog='apiary.py', description='Beekeeping record keeper')
    parser.add_argument('file', help='JSON data file, for example apiary.json')
    commands = parser.add_subparsers(dest='command', required=True)

    add_hive = commands.add_parser('add-hive', help='register a hive')
    add_hive.add_argument('name', nargs='+')

    commands.add_parser('hives', help='list hives and their last maintenance')

    maintain = commands.add_parser('maintain', help='log maintenance for a hive')
    maintain.add_argument('hive_id', type=int)
    maintain.add_argument('day', type=_parse_date)
    maintain.add_argument('note', nargs='+')

    idle = commands.add_parser('idle', help='hives not checked for DAYS days')
    idle.add_argument('days', type=int)

    harvest = commands.add_parser('harvest', help='record honey harvested from a hive')
    harvest.add_argument('hive_id', type=int)
    harvest.add_argument('kg', type=float)
    harvest.add_argument('day', type=_parse_date)

    commands.add_parser('honey', help='show honey on hand')

    sell = commands.add_parser('sell', help='record a honey sale')
    sell.add_argument('buyer', nargs='+')
    sell.add_argument('kg', type=float)
    sell.add_argument('price', type=float, help='price per kg')
    sell.add_argument('day', type=_parse_date)
    sell.add_argument('status', choices=['paid', 'unpaid'])

    pay = commands.add_parser('pay', help='record a payment from a buyer')
    pay.add_argument('buyer', nargs='+')
    pay.add_argument('amount', type=float)
    pay.add_argument('day', type=_parse_date)

    commands.add_parser('debts', help='show open buyer debts')
    return parser


def run_command(store: Store, args: argparse.Namespace) -> list[str]:
    '''Run the chosen subcommand on the store and return the output lines.'''
    command = args.command
    if command == 'add-hive':
        hive_id = store.add_hive(' '.join(args.name))
        return [f'hive added with id {hive_id}']
    if command == 'hives':
        rows = store.hives_info()
        if not rows:
            return ['no hives registered']
        lines: list[str] = []
        for row in rows:
            hive_id = row['id']
            name = row['name']
            last_date = row['last_date']
            if last_date is None:
                lines.append(f'{hive_id}. {name}: never maintained')
            else:
                note = row['last_note']
                lines.append(f'{hive_id}. {name}: last maintenance {last_date.isoformat()}, note: {note}')
        return lines
    if command == 'maintain':
        store.add_maintenance(args.hive_id, args.day, ' '.join(args.note))
        return ['maintenance recorded']
    if command == 'idle':
        names = store.hives_not_checked_since(args.days, date.today())
        if not names:
            return ['no hives need a check']
        return [f'not checked for {args.days} days: {name}' for name in names]
    if command == 'harvest':
        store.add_harvest(args.hive_id, args.kg, args.day)
        return ['harvest recorded']
    if command == 'honey':
        info = store.honey_on_hand()
        lines = [f'{name}: {kg:.2f}' for name, kg in info['per_hive'].items()]
        total = info['total']
        lines.append(f'total: {total:.2f}')
        return lines
    if command == 'sell':
        buyer = ' '.join(args.buyer)
        store.add_sale(buyer, args.kg, args.price, args.day, args.status == 'paid')
        return ['sale recorded']
    if command == 'pay':
        buyer = ' '.join(args.buyer)
        store.record_payment(buyer, args.amount, args.day)
        return ['payment recorded']
    if command == 'debts':
        owed = store.debts()
        if not owed:
            return ['no open debts']
        return [f'{buyer}: {amount:.2f}' for buyer, amount in owed.items()]
    return []


def _error_text(exc: Exception) -> str:
    '''Return the message of an error without KeyError quoting noise.'''
    if isinstance(exc, KeyError) and exc.args:
        return str(exc.args[0])
    return str(exc)


def main() -> None:
    '''Parse arguments, run the command, print its lines, or exit with code 2 on expected errors.'''
    parser = build_parser()
    args = parser.parse_args()
    lines: list[str] = []
    try:
        store = Store(args.file)
        lines = run_command(store, args)
    except (ValueError, KeyError, OSError) as exc:
        parser.error(_error_text(exc))
    for line in lines:
        print(line)


if __name__ == '__main__':
    main()
