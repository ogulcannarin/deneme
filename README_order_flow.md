# order_flow

Standard-library module implementing the order lifecycle of the shop.

## Usage

    from order_flow import Order, OrderError

    order = Order('o-1', {'A': (2, 500), 'B': (1, 1000)})
    order.pay(order.total())
    order.ship('A', 2)
    order.ship('B', 1)
    print(order.status)  # shipped

## Behaviour

- Statuses: created, paid, partially_shipped, shipped, cancelled, returned.
- Invalid state for an operation raises OrderError; bad SKU raises KeyError; bad amounts or quantities raise ValueError.
- A call that raises leaves the order unchanged.
- Returned units still count as shipped for ship() limits.
- A partial return does not change status or history; the order becomes returned once every ordered unit is returned.
- history() lists each status change in order, starting with created.
