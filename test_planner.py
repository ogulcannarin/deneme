import unittest
from datetime import date, timedelta

from planner import Machine, Order, plan, replan_after_breakdown

T = date(2030, 1, 1)


def d(n):
    return T + timedelta(days=n)


class MachineAndOrderTests(unittest.TestCase):
    def test_machine_capacity_zero_accepted(self):
        '''A machine with capacity 0 is accepted, holds its id and capacity, and starts operational.'''
        m = Machine('M1', 0)
        self.assertEqual(m.id, 'M1')
        self.assertEqual(m.capacity, 0)
        self.assertTrue(m.operational)

    def test_machine_negative_capacity_rejected(self):
        '''A machine with negative capacity raises ValueError.'''
        with self.assertRaises(ValueError):
            Machine('M1', -1)

    def test_order_work_zero_rejected(self):
        '''An order with work 0 raises ValueError.'''
        with self.assertRaises(ValueError):
            Order('A', T, 0, 'steel', 1)

    def test_order_negative_work_rejected(self):
        '''An order with negative work raises ValueError.'''
        with self.assertRaises(ValueError):
            Order('A', T, -1, 'steel', 1)

    def test_order_material_qty_zero_accepted_and_fields_kept(self):
        '''Order(id, due_date, work, material, material_qty) accepts material_qty 0 and exposes attributes id, due_date, work, material (string, e.g. 'steel') and material_qty, all stored as given.'''
        o = Order('A', d(3), 5, 'steel', 0)
        self.assertEqual(o.id, 'A')
        self.assertEqual(o.due_date, d(3))
        self.assertEqual(o.work, 5)
        self.assertEqual(o.material, 'steel')
        self.assertEqual(o.material_qty, 0)

    def test_order_negative_material_qty_rejected(self):
        '''An order with negative material_qty raises ValueError.'''
        with self.assertRaises(ValueError):
            Order('A', T, 2, 'steel', -1)


class PlanTests(unittest.TestCase):
    def test_each_order_assigned_to_one_machine(self):
        '''Plan.assignments has a key for each of the two orders A and B, and each value is the id of one of the machines M1 or M2.'''
        machines = [Machine('M1', 1), Machine('M2', 1)]
        orders = [Order('A', d(10), 2, 'x', 0), Order('B', d(11), 2, 'x', 0)]
        p = plan(orders, machines, {}, T)
        self.assertEqual(set(p.assignments.keys()), {'A', 'B'})
        for oid in ('A', 'B'):
            self.assertIn(p.assignments[oid], ('M1', 'M2'))

    def test_completion_is_today_plus_days(self):
        '''An order with work 5 on a machine of capacity 2 per day completes on today plus ceil(5/2)=3 days: Plan.completion maps its id to the datetime.date T+3.'''
        p = plan([Order('A', d(10), 5, 'x', 0)], [Machine('M1', 2)], {}, T)
        self.assertEqual(p.completion['A'], d(3))

    def test_one_order_at_a_time_on_machine(self):
        '''On one machine of capacity 1 the second order starts when the first ends: A completes on day 2, B on day 5.'''
        machines = [Machine('M1', 1)]
        orders = [Order('A', d(10), 2, 'x', 0), Order('B', d(11), 3, 'x', 0)]
        p = plan(orders, machines, {}, T)
        self.assertEqual(p.assignments, {'A': 'M1', 'B': 'M1'})
        self.assertEqual(p.completion['A'], d(2))
        self.assertEqual(p.completion['B'], d(5))

    def test_earliest_due_first_on_machine(self):
        '''Orders A (due day 11, work 3) listed first and B (due day 10, work 2) listed second on one machine of capacity 1: B is planned first and completes on day 2, A on day 5.'''
        machines = [Machine('M1', 1)]
        orders = [Order('A', d(11), 3, 'x', 0), Order('B', d(10), 2, 'x', 0)]
        p = plan(orders, machines, {}, T)
        self.assertEqual(p.completion['B'], d(2))
        self.assertEqual(p.completion['A'], d(5))

    def test_earliest_due_first_not_by_id(self):
        '''Orders Z (due day 10, work 2) and A (due day 11, work 3) on one machine of capacity 1: Z, the earlier due, is planned first and completes on day 2; A completes on day 5.'''
        machines = [Machine('M1', 1)]
        orders = [Order('Z', d(10), 2, 'x', 0), Order('A', d(11), 3, 'x', 0)]
        p = plan(orders, machines, {}, T)
        self.assertEqual(p.completion['Z'], d(2))
        self.assertEqual(p.completion['A'], d(5))

    def test_earliest_completion_machine_chosen(self):
        '''An order goes to the machine that completes it earliest: on capacity 4 it completes on day 1 (M2), before capacity 1 would finish it.'''
        machines = [Machine('M1', 1), Machine('M2', 4)]
        p = plan([Order('A', d(10), 4, 'x', 0)], machines, {}, T)
        self.assertEqual(p.assignments['A'], 'M2')
        self.assertEqual(p.completion['A'], d(1))

    def test_two_machines_share_orders(self):
        '''With two machines the second order uses the other machine when that finishes it earlier: both orders complete on day 2 on different machines.'''
        machines = [Machine('M1', 1), Machine('M2', 1)]
        orders = [Order('A', d(5), 2, 'x', 0), Order('B', d(6), 2, 'x', 0)]
        p = plan(orders, machines, {}, T)
        self.assertEqual(set(p.assignments.values()), {'M1', 'M2'})
        self.assertEqual(p.completion['A'], d(2))
        self.assertEqual(p.completion['B'], d(2))

    def test_zero_capacity_machine_gets_no_order(self):
        '''A machine with capacity 0 receives no order, so Plan.assignments is an empty dict.'''
        p = plan([Order('A', d(10), 2, 'x', 0)], [Machine('M1', 0)], {}, T)
        self.assertEqual(p.assignments, {})

    def test_late_reported_when_completion_after_due(self):
        '''An order completing one day after its due date is listed in Plan.late (a list of order ids), even though it is producible.'''
        p = plan([Order('A', d(1), 2, 'x', 0)], [Machine('M1', 1)], {}, T)
        self.assertEqual(p.late, ['A'])

    def test_on_time_order_not_reported(self):
        '''An order completing exactly on its due date is not listed in Plan.late.'''
        p = plan([Order('A', d(2), 2, 'x', 0)], [Machine('M1', 1)], {}, T)
        self.assertEqual(p.late, [])
        self.assertEqual(p.completion['A'], d(2))

    def test_late_list_contains_only_late_orders(self):
        '''Plan.late is a list of order ids: only B (completes day 5, due day 4) is in it; A (completes on its due day 2) is not.'''
        machines = [Machine('M1', 1)]
        orders = [Order('A', d(2), 2, 'x', 0), Order('B', d(4), 3, 'x', 0)]
        p = plan(orders, machines, {}, T)
        self.assertEqual(p.late, ['B'])

    def test_order_not_planned_without_stock(self):
        '''An order needing 6 units of steel with only 5 in stock is not a key of Plan.assignments.'''
        p = plan([Order('A', d(10), 2, 'steel', 6)], [Machine('M1', 1)], {'steel': 5}, T)
        self.assertNotIn('A', p.assignments)

    def test_stock_exact_amount_planned(self):
        '''An order needing exactly the stock amount (5 of 5) is planned on M1.'''
        p = plan([Order('A', d(10), 2, 'steel', 5)], [Machine('M1', 1)], {'steel': 5}, T)
        self.assertEqual(p.assignments, {'A': 'M1'})

    def test_material_not_in_stock_not_planned(self):
        '''An order needing copper of quantity 1 when copper is absent from stock is not planned.'''
        p = plan([Order('A', d(10), 2, 'copper', 1)], [Machine('M1', 1)], {'steel': 5}, T)
        self.assertNotIn('A', p.assignments)

    def test_stock_earliest_due_first_not_by_id(self):
        '''Orders Z (due day 10) and A (due day 20) each need 6 steel from stock of 10: Z, the earlier due, is planned and A is not.'''
        machines = [Machine('M1', 1)]
        orders = [Order('Z', d(10), 2, 'steel', 6), Order('A', d(20), 2, 'steel', 6)]
        p = plan(orders, machines, {'steel': 10}, T)
        self.assertIn('Z', p.assignments)
        self.assertNotIn('A', p.assignments)

    def test_stock_competition_earliest_due_first(self):
        '''Two orders need 6 steel from stock of 10: the earlier-due order A is planned, the later one B is not.'''
        machines = [Machine('M1', 1)]
        orders = [Order('B', d(20), 2, 'steel', 6), Order('A', d(10), 2, 'steel', 6)]
        p = plan(orders, machines, {'steel': 10}, T)
        self.assertIn('A', p.assignments)
        self.assertNotIn('B', p.assignments)


class BreakdownTests(unittest.TestCase):
    def setUp(self):
        # M1 capacity 2, M2 capacity 1; order A work 8 due d(5) is planned on M1 and completes d(4).
        self.machines = [Machine('M1', 2), Machine('M2', 1)]
        self.orders = [Order('A', d(5), 8, 'x', 0)]
        self.p = plan(self.orders, self.machines, {}, T)

    def test_breakdown_keeps_done_work(self):
        '''After M1 breaks down on day 2, only the remaining 4 work units go to M2 and A completes on day 6, not day 10.'''
        self.assertEqual(self.p.assignments['A'], 'M1')
        new = replan_after_breakdown(self.p, 'M1', d(2))
        self.assertEqual(new.assignments['A'], 'M2')
        self.assertEqual(new.completion['A'], d(6))

    def test_breakdown_marks_machine_not_operational(self):
        '''After a breakdown the new Plan.machines (a dict from machine id to Machine) marks M1 with operational False.'''
        new = replan_after_breakdown(self.p, 'M1', d(2))
        self.assertFalse(new.machines['M1'].operational)

    def test_breakdown_late_reported_after_replan(self):
        '''Before the breakdown Plan.late is an empty list; after the breakdown on day 2 the new Plan.late is the list of ids ['A'], because A then completes on day 6, after its due day 5.'''
        self.assertEqual(self.p.late, [])
        new = replan_after_breakdown(self.p, 'M1', d(2))
        self.assertEqual(new.late, ['A'])

    def test_breakdown_unknown_machine_keyerror(self):
        '''A machine_id that is not a machine of the plan raises KeyError.'''
        with self.assertRaises(KeyError):
            replan_after_breakdown(self.p, 'X', d(2))

    def test_breakdown_finished_order_not_replanned(self):
        '''An order completed on the breakdown day (completion day 2, breakdown on day 2) is not a key of the new Plan.assignments.'''
        machines = [Machine('M1', 2), Machine('M2', 1)]
        p = plan([Order('A', d(10), 4, 'x', 0)], machines, {}, T)
        self.assertEqual(p.completion['A'], d(2))
        new = replan_after_breakdown(p, 'M1', d(2))
        self.assertNotIn('A', new.assignments)


if __name__ == '__main__':
    unittest.main()
