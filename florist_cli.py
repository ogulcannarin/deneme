'''Command-line entry point for the florist shop.'''
from __future__ import annotations

import argparse
import sqlite3
from datetime import date
from typing import Dict, List

from bouquet_recipes import Recipes
from flower_shop_ledger import Shop
from flower_stock import DayRow, Stock


def _date_arg(text: str) -> date:
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f'invalid date (use YYYY-MM-DD): {text}') from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='florist_cli.py', description='Florist shop manager.')
    parser.add_argument('--db', default='florist.db', help='SQLite database file (default: florist.db)')
    sub = parser.add_subparsers(dest='command', required=True)

    batch = sub.add_parser('add-batch', help='add an arriving flower batch')
    batch.add_argument('flower')
    batch.add_argument('quantity', type=int)
    batch.add_argument('unit_price', type=float)
    batch.add_argument('arrival', type=_date_arg)
    batch.add_argument('shelf_days', type=int)

    sub.add_parser('days-left', help='show remaining days of every batch')

    wilting = sub.add_parser('wilting', help='show batches about to wilt')
    wilting.add_argument('within_days', type=int)

    recipe = sub.add_parser('define-recipe', help='save a bouquet recipe')
    recipe.add_argument('name')
    recipe.add_argument('parts', nargs='+', help='flower=count pairs')

    sell = sub.add_parser('sell', help='sell a bouquet now')
    sell.add_argument('bouquet')
    sell.add_argument('price', type=float)
    sell.add_argument('day', type=_date_arg)

    order = sub.add_parser('add-order', help='take a future order')
    order.add_argument('customer')
    order.add_argument('bouquet')
    order.add_argument('delivery', type=_date_arg)
    order.add_argument('price', type=float)

    deliveries = sub.add_parser('deliveries', help='list orders due on a day')
    deliveries.add_argument('day', type=_date_arg)

    deliver = sub.add_parser('deliver', help='deliver an order')
    deliver.add_argument('order_id', type=int)
    deliver.add_argument('day', type=_date_arg)

    earnings = sub.add_parser('earnings', help='month-end earnings')
    earnings.add_argument('year', type=int)
    earnings.add_argument('month', type=int)
    return parser


def _stock_line(row: DayRow) -> str:
    flower, quantity, days, arrival = row
    return f'{flower} {quantity} pieces, {days} days left, arrived {arrival.isoformat()}'


def _parse_parts(items: List[str]) -> Dict[str, int]:
    parts: Dict[str, int] = {}
    for item in items:
        flower, sep, count = item.partition('=')
        if not sep or not flower.strip():
            raise ValueError(f'recipe part must look like flower=count: {item}')
        try:
            number = int(count)
        except ValueError as exc:
            raise ValueError(f'recipe part count must be a whole number: {item}') from exc
        parts[flower.strip()] = number
    return parts


def run(args: argparse.Namespace) -> List[str]:
    '''Execute one parsed command and return the lines to print.'''
    database = args.db
    command = args.command
    if command == 'add-batch':
        Stock(database).add_batch(args.flower, args.quantity, args.unit_price, args.arrival, args.shelf_days)
        return [f'added: {args.flower}']
    if command == 'days-left':
        rows = Stock(database).days_left(date.today())
        return [_stock_line(row) for row in rows] or ['no stock']
    if command == 'wilting':
        rows = Stock(database).about_to_wilt(date.today(), args.within_days)
        return [_stock_line(row) for row in rows] or ['nothing about to wilt']
    if command == 'define-recipe':
        Recipes(database).define(args.name, _parse_parts(args.parts))
        return [f'recipe saved: {args.name}']
    if command == 'sell':
        profit = Shop(database).sell_bouquet(args.bouquet, args.price, args.day)
        return [f'sold {args.bouquet}, profit {profit}']
    if command == 'add-order':
        order_id = Shop(database).add_order(args.customer, args.bouquet, args.delivery, args.price)
        return [f'added order {order_id}']
    if command == 'deliveries':
        rows = Shop(database).deliveries_on(args.day)
        return [f'{customer}, {bouquet}, {price}' for customer, bouquet, price in rows] or ['no deliveries']
    if command == 'deliver':
        profit = Shop(database).mark_delivered(args.order_id, args.day)
        return [f'delivered order {args.order_id}, profit {profit}']
    if command == 'earnings':
        value = Shop(database).month_earnings(args.year, args.month)
        return [f'earnings {args.year}-{args.month:02d}: {value}']
    raise ValueError(f'unknown command: {command}')


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        lines = run(args)
    except KeyError as exc:
        parser.error(f'not found: {exc.args[0]}')
    except (ValueError, sqlite3.Error) as exc:
        parser.error(str(exc))
    for line in lines:
        print(line)


if __name__ == '__main__':
    main()
