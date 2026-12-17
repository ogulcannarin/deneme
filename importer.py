import re
from typing import Any, Dict, List

from pricing import Customer
from stock import InsufficientStock

_HEADER = ['request_id', 'customer_id', 'sku', 'qty']
_MAX_ROWS = 5000
_MAX_QTY = 999
_MAX_LINES = 25
_QTY_RE = re.compile('[0-9]+')


def _reject(errors: List[Dict[str, Any]], group: Dict[str, Any], line: int, reason: str) -> None:
    errors.append({'line': line, 'reason': reason})
    group['bad'] = True


def import_orders(csv_text: str, book: Any, now: int) -> Dict[str, Any]:
    if not isinstance(csv_text, str):
        raise ValueError('csv_text must be a string')
    lines = csv_text.splitlines()
    if not lines:
        raise ValueError('missing header line')
    header = [part.strip() for part in lines[0].split(';')]
    if header != _HEADER:
        raise ValueError('header must be request_id;customer_id;sku;qty')

    data = [
        (number, text)
        for number, text in enumerate(lines[1:], start=2)
        if text.strip()
    ]
    if len(data) > _MAX_ROWS:
        raise ValueError('more than 5000 data rows')

    errors: List[Dict[str, Any]] = []
    groups: Dict[str, Dict[str, Any]] = {}

    for number, text in data:
        parts = text.split(';')
        request_id = parts[0].strip()
        if not request_id:
            errors.append({'line': number, 'reason': 'missing request_id'})
            continue
        group = groups.get(request_id)
        if group is None:
            group = {'first_line': number, 'customer_id': None, 'items': {}, 'bad': False}
            groups[request_id] = group
        if len(parts) != 4:
            _reject(errors, group, number, 'wrong column count')
            continue
        customer_id = parts[1].strip()
        sku = parts[2].strip()
        qty_text = parts[3].strip()
        if not customer_id:
            _reject(errors, group, number, 'missing customer_id')
            continue
        if group['customer_id'] is None:
            group['customer_id'] = customer_id
        elif group['customer_id'] != customer_id:
            _reject(errors, group, number, 'customer_id differs within the order')
            continue
        if _QTY_RE.fullmatch(qty_text) is None:
            _reject(errors, group, number, 'quantity is not an integer')
            continue
        qty = int(qty_text)
        if qty < 1 or qty > _MAX_QTY:
            _reject(errors, group, number, 'quantity out of range')
            continue
        try:
            product = book.catalog.get(sku)
        except KeyError:
            _reject(errors, group, number, 'unknown sku')
            continue
        if product.retired:
            _reject(errors, group, number, 'retired sku')
            continue
        items = group['items']
        if sku not in items and len(items) >= _MAX_LINES:
            _reject(errors, group, number, 'too many distinct products')
            continue
        current = items.get(sku, 0)
        if current + qty > _MAX_QTY:
            _reject(errors, group, number, 'accumulated quantity exceeds 999')
            continue
        items[sku] = current + qty

    created: List[str] = []
    for request_id, group in groups.items():
        if group['bad']:
            continue
        if book.find_by_request(request_id) is not None:
            errors.append({'line': group['first_line'], 'reason': 'request_id already used'})
            continue
        shortage = False
        for sku, qty in group['items'].items():
            if book.stock.available(sku, now) < qty:
                shortage = True
                break
        if shortage:
            errors.append({'line': group['first_line'], 'reason': 'insufficient stock'})
            continue
        order = book.create(Customer(group['customer_id']))
        try:
            for sku, qty in group['items'].items():
                book.add_item(order.id, sku, qty)
            book.place(order.id, request_id, now, 'import')
        except InsufficientStock:
            errors.append({'line': group['first_line'], 'reason': 'insufficient stock'})
            continue
        created.append(order.id)

    errors.sort(key=lambda error: error['line'])
    return {'created': created, 'errors': errors}
