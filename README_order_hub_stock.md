# Order Hub

Order Hub is a small Python package with three in-process service modules for orders, stock and payments.

## Modules

- order_hub_stock.py: StockService. Provides add_stock(sku, quantity), available(sku), reserve(order_id, items) and release(order_id). Reservations are all-or-nothing. A reservation that asks for more than is available raises ValueError and reserves nothing.
- order_hub_payment.py: PaymentService(limit=None). Provides charge(order_id, amount), which returns True when the charge is accepted and False when it is declined because it is above the limit, plus is_paid(order_id), refund(order_id) and is_refunded(order_id). Refunding an order that has no charge raises KeyError.
- order_hub_orders.py: OrderService(stock, payments, prices). Provides create_order(items), get_order(order_id) and cancel_order(order_id). Items map a sku to a quantity. Order ids start at 1.

## Order rules

- create_order reserves stock, charges the payment and sets the status to 'paid' or 'cancelled'.
- If stock is insufficient, create_order raises ValueError. No order is recorded and the next order id stays the same.
- If the payment is declined, the reserved stock is released and the order status becomes 'cancelled'.
- cancel_order on a paid order refunds the payment, returns the stock and sets the status to 'cancelled'. Cancelling an order that is already cancelled raises ValueError.

## Example

    stock = StockService()
    stock.add_stock('apple', 5)
    payments = PaymentService(limit=100)
    orders = OrderService(stock, payments, {'apple': 1})
    order = orders.create_order({'apple': 3})
    orders.cancel_order(order.id)
