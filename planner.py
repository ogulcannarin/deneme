# Production planning library: assigns orders to machines by due date, capacity and stock.
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from typing import Dict, Iterable, List, Mapping, Optional, Tuple, Union


@dataclass
class Machine:
    """A production machine with a daily capacity and an operational flag."""

    id: str
    capacity: int
    operational: bool = True

    def __post_init__(self) -> None:
        """Validate that the capacity is not negative."""
        if self.capacity < 0:
            raise ValueError(f'machine {self.id!r} capacity must be >= 0, got {self.capacity!r}')


@dataclass
class Order:
    """A production order with a due date, work units and a material requirement."""

    id: str
    due_date: date
    work: int
    material: str
    material_qty: int

    def __post_init__(self) -> None:
        """Validate that work is positive and the material quantity is not negative."""
        if self.work <= 0:
            raise ValueError(f'order {self.id!r} work must be positive, got {self.work!r}')
        if self.material_qty < 0:
            raise ValueError(f'order {self.id!r} material_qty must be >= 0, got {self.material_qty!r}')


Slot = Tuple[str, int, int]
MachineInput = Union[Iterable[Machine], Mapping[str, Machine]]


@dataclass
class Plan:
    """The result of planning: assignments, completion dates, machines and late order ids."""

    start: date
    assignments: Dict[str, str] = field(default_factory=dict)
    completion: Dict[str, date] = field(default_factory=dict)
    machines: Dict[str, Machine] = field(default_factory=dict)
    late: List[str] = field(default_factory=list)
    unplanned: List[str] = field(default_factory=list)
    orders: Dict[str, Order] = field(default_factory=dict)
    schedule: Dict[str, Slot] = field(default_factory=dict)
    stock: Dict[str, int] = field(default_factory=dict)
    placed_work: Dict[str, int] = field(default_factory=dict)


def _copy_machines(machines: MachineInput) -> Dict[str, Machine]:
    """Return a dict of copied machines keyed by id; reject duplicate ids."""
    items = machines.values() if isinstance(machines, Mapping) else machines
    result: Dict[str, Machine] = {}
    for machine in items:
        if machine.id in result:
            raise ValueError(f'duplicate machine id {machine.id!r}')
        result[machine.id] = replace(machine)
    return result


def _copy_stock(stock: Mapping[str, int]) -> Dict[str, int]:
    """Return a copy of the stock mapping; reject negative quantities."""
    result: Dict[str, int] = {}
    for material, qty in stock.items():
        if qty < 0:
            raise ValueError(f'stock for {material!r} must be >= 0, got {qty!r}')
        result[material] = qty
    return result


def _check_unique_orders(orders: List[Order]) -> None:
    """Raise ValueError if two orders share the same id."""
    seen: set = set()
    for order in orders:
        if order.id in seen:
            raise ValueError(f'duplicate order id {order.id!r}')
        seen.add(order.id)


def _best_slot(machines: Dict[str, Machine], avail: Dict[str, int], work: int) -> Optional[Slot]:
    """Pick the operational machine that completes the given work earliest.

    Returns (machine_id, start_day, end_day), or None when no machine can work.
    Ties keep the machine listed first.
    """
    best: Optional[Slot] = None
    for machine in machines.values():
        if not machine.operational or machine.capacity <= 0:
            continue
        start = avail[machine.id]
        end = start + math.ceil(work / machine.capacity)
        if best is None or end < best[2]:
            best = (machine.id, start, end)
    return best


def _place(order: Order, remaining: int, result: Plan, avail: Dict[str, int]) -> bool:
    """Place the remaining work of an order on its best slot and record it in the result.

    Returns False when no operational machine can take the work.
    """
    slot = _best_slot(result.machines, avail, remaining)
    if slot is None:
        return False
    machine_id, start, end = slot
    avail[machine_id] = end
    result.assignments[order.id] = machine_id
    result.schedule[order.id] = slot
    result.placed_work[order.id] = remaining
    result.completion[order.id] = result.start + timedelta(days=end)
    return True


def _mark_late(result: Plan) -> None:
    """Recompute the late list: orders whose completion is after their due date."""
    result.late = [
        order.id
        for order in result.orders.values()
        if order.id in result.completion and result.completion[order.id] > order.due_date
    ]


def plan(orders: Iterable[Order], machines: MachineInput, stock: Mapping[str, int], today: date) -> Plan:
    """Plan orders onto machines by earliest due date, machine capacity and material stock.

    Orders whose material is short or that cannot be placed are listed as unplanned.
    Orders completing after their due date are listed in late.
    """
    if not isinstance(today, date):
        raise TypeError('today must be a datetime.date')
    order_list = list(orders)
    _check_unique_orders(order_list)
    result = Plan(
        start=today,
        machines=_copy_machines(machines),
        orders={order.id: order for order in order_list},
        stock=_copy_stock(stock),
    )
    stock_left: Dict[str, int] = dict(result.stock)
    avail: Dict[str, int] = {machine_id: 0 for machine_id in result.machines}
    pending: List[Tuple[int, Order]] = list(enumerate(order_list))
    pending.sort(key=lambda item: (item[1].due_date, item[0]))
    for _, order in pending:
        if stock_left.get(order.material, 0) < order.material_qty:
            result.unplanned.append(order.id)
            continue
        if _place(order, order.work, result, avail):
            stock_left[order.material] = stock_left.get(order.material, 0) - order.material_qty
        else:
            result.unplanned.append(order.id)
    _mark_late(result)
    return result


def replan_after_breakdown(p: Plan, machine_id: str, today: date) -> Plan:
    """Re-plan after a machine breakdown on day `today`.

    The failed machine is marked non-operational. Work already done is kept: only the
    remaining work of interrupted orders is placed on the other machines. Orders completed
    by the breakdown day are kept with their completion date but no assignment.
    Works correctly across repeated breakdowns because the work placed in the current
    slot is tracked per order.
    """
    if machine_id not in p.machines:
        raise KeyError(machine_id)
    if not isinstance(today, date):
        raise TypeError('today must be a datetime.date')
    cutoff = (today - p.start).days
    if cutoff < 0:
        raise ValueError(f'breakdown day {today} is before planning start {p.start}')

    machines = {mid: replace(machine) for mid, machine in p.machines.items()}
    machines[machine_id].operational = False

    result = Plan(
        start=p.start,
        machines=machines,
        orders=dict(p.orders),
        stock=dict(p.stock),
        unplanned=list(p.unplanned),
    )
    avail: Dict[str, int] = {mid: cutoff for mid in machines}
    pending: List[Tuple[int, Order, int]] = []

    for index, (order_id, order) in enumerate(p.orders.items()):
        if order_id not in p.schedule:
            # Orders completed in an earlier plan keep their completion date.
            if order_id in p.completion:
                result.completion[order_id] = p.completion[order_id]
            continue
        slot_machine, start, end = p.schedule[order_id]
        slot_work = p.placed_work.get(order_id, order.work)
        if end <= cutoff:
            # Finished by the breakdown day: keep the completion, drop the assignment.
            result.completion[order_id] = p.completion[order_id]
            continue
        if slot_machine != machine_id and start <= cutoff:
            # Still running on a healthy machine: it continues unchanged.
            result.assignments[order_id] = slot_machine
            result.schedule[order_id] = p.schedule[order_id]
            result.placed_work[order_id] = slot_work
            result.completion[order_id] = p.completion[order_id]
            avail[slot_machine] = max(avail[slot_machine], end)
            continue
        done = 0
        if start < cutoff:
            done = min(slot_work, p.machines[slot_machine].capacity * (cutoff - start))
        pending.append((index, order, slot_work - done))

    pending.sort(key=lambda item: (item[1].due_date, item[0]))
    for _, order, remaining in pending:
        if not _place(order, remaining, result, avail):
            result.unplanned.append(order.id)

    _mark_late(result)
    return result
