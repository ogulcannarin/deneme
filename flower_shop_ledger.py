'''Bouquet sales, future orders with delivery-day stock use, and month-end earnings.'''
from __future__ import annotations

from datetime import date
from typing import Any, List, Tuple

from bouquet_recipes import Recipes
from flower_stock import (
    check_int,
    check_name,
    check_price,
    init_schema,
    open_connection,
    take_flowers,
    to_date,
    transaction,
)

OrderRow = Tuple[str, str, float]


class Shop:
    '''Sales, orders and earnings on top of the shared SQLite file.'''

    def __init__(self, path: Any) -> None:
        connection = open_connection(path)
        init_schema(connection)
        self._conn = connection
        self._recipes = Recipes(path, connection)

    def sell_bouquet(self, bouquet: str, price: float, day: Any) -> float:
        '''Sell one bouquet now; return price minus flower cost, or refuse with nothing changed.'''
        name = check_name(bouquet, 'bouquet')
        price_value = check_price(price)
        sale_day = to_date(day)
        parts = self._recipes.get(name)
        with transaction(self._conn):
            cost = 0.0
            for flower, count in parts.items():
                cost += take_flowers(self._conn, flower, count, sale_day)
            profit = round(price_value - cost, 2)
            self._conn.execute(
                'INSERT INTO sales (bouquet, price, day, profit) VALUES (?, ?, ?, ?)',
                (name, price_value, sale_day.isoformat(), profit),
            )
        return profit

    def add_order(self, customer: str, bouquet: str, delivery_day: Any, price: float) -> int:
        '''Store a future order without touching stock; return its id.'''
        customer_name = check_name(customer, 'customer')
        bouquet_name = check_name(bouquet, 'bouquet')
        self._recipes.get(bouquet_name)
        day = to_date(delivery_day)
        price_value = check_price(price)
        cursor = self._conn.execute(
            'INSERT INTO orders (customer, bouquet, delivery, price, delivered) VALUES (?, ?, ?, ?, 0)',
            (customer_name, bouquet_name, day.isoformat(), price_value),
        )
        return int(cursor.lastrowid)

    def deliveries_on(self, day: Any) -> List[OrderRow]:
        '''Return (customer, bouquet, price) for every order due on that day.'''
        target = to_date(day)
        rows = self._conn.execute(
            'SELECT customer, bouquet, price FROM orders WHERE delivery = ? ORDER BY id',
            (target.isoformat(),),
        ).fetchall()
        return [(str(customer), str(bouquet), float(price)) for customer, bouquet, price in rows]

    def mark_delivered(self, order_id: Any, day: Any) -> float:
        '''Deliver an order: take its flowers oldest-first and return the profit.'''
        oid = check_int(order_id, 'order number')
        delivery_day = to_date(day)
        with transaction(self._conn):
            row = self._conn.execute(
                'SELECT bouquet, price, delivered FROM orders WHERE id = ?', (oid,)
            ).fetchone()
            if row is None:
                raise KeyError(oid)
            bouquet, price, delivered = row
            if int(delivered):
                raise ValueError(f'order {oid} is already delivered')
            parts = self._recipes.get(str(bouquet))
            cost = 0.0
            for flower, count in parts.items():
                cost += take_flowers(self._conn, flower, count, delivery_day)
            profit = round(float(price) - cost, 2)
            self._conn.execute(
                'UPDATE orders SET delivered = 1, delivered_on = ?, profit = ? WHERE id = ?',
                (delivery_day.isoformat(), profit, oid),
            )
        return profit

    def month_earnings(self, year: Any, month: Any) -> float:
        '''Sales revenue minus flower cost for sales and deliveries within that calendar month.'''
        year_value = check_int(year, 'year')
        month_value = check_int(month, 'month', 1)
        start = date(year_value, month_value, 1)
        end = date(year_value + 1, 1, 1) if month_value == 12 else date(year_value, month_value + 1, 1)
        low = start.isoformat()
        high = end.isoformat()
        sales_total = self._conn.execute(
            'SELECT COALESCE(SUM(profit), 0) FROM sales WHERE day >= ? AND day < ?',
            (low, high),
        ).fetchone()[0]
        order_total = self._conn.execute(
            'SELECT COALESCE(SUM(profit), 0) FROM orders '
            'WHERE delivered = 1 AND delivered_on >= ? AND delivered_on < ?',
            (low, high),
        ).fetchone()[0]
        return round(float(sales_total) + float(order_total), 2)
