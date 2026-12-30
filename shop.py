'''Command line entry point for the auto repair shop.'''

import argparse
import sqlite3
from typing import Any

from auto_customers import add_customer, get_customer
from auto_database import connect
from auto_invoices import get_invoice, issue_invoice
from auto_mechanics import add_mechanic, get_mechanic
from auto_reports import monthly_report
from auto_stock import add_part, list_stock, use_part
from auto_vehicles import add_vehicle
from auto_workorders import (
    assign_mechanic,
    finish_work_order,
    get_work_order,
    open_work_order,
)

DEFAULT_DB = 'shop.db'


def build_parser() -> argparse.ArgumentParser:
    '''Build the argparse parser with all shop subcommands and the --db option.'''
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--db', default=argparse.SUPPRESS, help='SQLite database file')
    parser = argparse.ArgumentParser(prog='shop.py', description='Auto repair shop manager.')
    parser.add_argument('--db', default=DEFAULT_DB, help='SQLite database file (default: shop.db)')
    sub = parser.add_subparsers(dest='command', required=True, metavar='command')

    def add(name: str, *aliases: str) -> argparse.ArgumentParser:
        '''Add one subcommand with optional aliases; the canonical name is attached as a default.'''
        sub_parser = sub.add_parser(name, aliases=list(aliases), parents=[common])
        sub_parser.set_defaults(canonical=name)
        return sub_parser

    p = add('add-customer')
    p.add_argument('name')
    p.add_argument('phone')
    p = add('add-vehicle')
    p.add_argument('customer_id', type=int)
    p.add_argument('plate')
    p.add_argument('model')
    p = add('add-mechanic')
    p.add_argument('name')
    p = add('open-order')
    p.add_argument('vehicle_id', type=int)
    p.add_argument('complaint')
    p = add('show-order')
    p.add_argument('order_id', type=int)
    p = add('assign')
    p.add_argument('order_id', type=int)
    p.add_argument('mechanic_id', type=int)
    p = add('finish')
    p.add_argument('order_id', type=int)
    p = add('add-part')
    p.add_argument('code')
    p.add_argument('name')
    p.add_argument('price', type=float)
    p.add_argument('quantity', type=int)
    p = add('use-part')
    p.add_argument('order_id', type=int)
    p.add_argument('code')
    p.add_argument('quantity', type=int)
    add('list-stock')
    p = add('invoice')
    p.add_argument('order_id', type=int)
    p.add_argument('labour_hours', type=float)
    p.add_argument('hourly_rate', type=float)
    p = add('show-invoice')
    p.add_argument('number', type=int)
    p = add('monthly-report', 'report')
    p.add_argument('year', type=int)
    p.add_argument('month', type=int)
    return parser


def _invoice_lines(invoice: dict[str, Any]) -> list[str]:
    '''Format an invoice dict as the printed lines of the invoice commands.'''
    number = invoice['number']
    lines = [f'invoice number: {number}']
    for code, quantity, unit_price in invoice['parts']:
        lines.append(f'part {code} x{quantity} @ {unit_price:.2f}')
    labour = invoice['labour']
    total = invoice['total']
    lines.append(f'labour: {labour:.2f}')
    lines.append(f'total: {total:.2f}')
    return lines


def _run(conn: sqlite3.Connection, args: argparse.Namespace) -> list[str]:
    '''Run the chosen subcommand against the connection and return output lines.'''
    command = args.canonical
    if command == 'add-customer':
        customer_id = add_customer(conn, args.name, args.phone)
        return [f'customer id: {customer_id}']
    if command == 'add-vehicle':
        vehicle_id = add_vehicle(conn, args.customer_id, args.plate, args.model)
        owner = get_customer(conn, args.customer_id)['name']
        return [f'vehicle id: {vehicle_id}', f'owner: {owner}']
    if command == 'add-mechanic':
        mechanic_id = add_mechanic(conn, args.name)
        return [f'mechanic id: {mechanic_id}']
    if command == 'open-order':
        order_id = open_work_order(conn, args.vehicle_id, args.complaint)
        return [f'work order id: {order_id}', 'status: open']
    if command == 'show-order':
        order = get_work_order(conn, args.order_id)
        oid = order['id']
        vehicle = order['vehicle_id']
        status = order['status']
        complaint = order['complaint']
        mechanic = 'none'
        if order['mechanic_id'] is not None:
            mechanic = get_mechanic(conn, order['mechanic_id'])['name']
        return [
            f'order id: {oid}',
            f'vehicle id: {vehicle}',
            f'complaint: {complaint}',
            f'status: {status}',
            f'mechanic: {mechanic}',
        ]
    if command == 'assign':
        assign_mechanic(conn, args.order_id, args.mechanic_id)
        mechanic_name = get_mechanic(conn, args.mechanic_id)['name']
        return [f'order {args.order_id} mechanic: {mechanic_name}']
    if command == 'finish':
        finish_work_order(conn, args.order_id)
        return [f'order {args.order_id}', 'status: finished']
    if command == 'add-part':
        add_part(conn, args.code, args.name, args.price, args.quantity)
        return [f'part added: {args.code}']
    if command == 'use-part':
        left = use_part(conn, args.order_id, args.code, args.quantity)
        return [f'part used: {args.code} x{args.quantity}', f'stock left: {left}']
    if command == 'list-stock':
        rows = list_stock(conn)
        if not rows:
            return ['stock is empty']
        return [f'{code} {name} {price:.2f} {quantity}' for code, name, price, quantity in rows]
    if command == 'invoice':
        invoice = issue_invoice(conn, args.order_id, args.labour_hours, args.hourly_rate)
        return _invoice_lines(invoice)
    if command == 'show-invoice':
        return _invoice_lines(get_invoice(conn, args.number))
    if command == 'monthly-report':
        report = monthly_report(conn, args.year, args.month)
        year = report['year']
        month = report['month']
        count = report['invoice_count']
        total = report['total']
        lines = [
            f'report: {year}-{month:02d}',
            f'invoices: {count}',
            f'total: {total:.2f}',
        ]
        for code, quantity in report['parts_used'].items():
            lines.append(f'part {code} x{quantity}')
        return lines
    raise ValueError(f'unknown command: {command}')


def main() -> None:
    '''Parse arguments, open the database, run the command and print its output.'''
    parser = build_parser()
    args = parser.parse_args()
    output: list[str] = []
    conn = None
    try:
        conn = connect(args.db)
        output = _run(conn, args)
    except ValueError as exc:
        parser.error(str(exc))
    except sqlite3.Error as exc:
        parser.error(f'database error: {exc}')
    finally:
        if conn is not None:
            conn.close()
    for line in output:
        print(line)


if __name__ == '__main__':
    main()
