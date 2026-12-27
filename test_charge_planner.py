import unittest
from datetime import datetime
from charge_planner import ChargeRequest, ScheduleEntry, plan_charging, charging_cost


def dt(day, hour, minute=0):
    return datetime(2024, 1, day, hour, minute)


def energy_of(entry):
    return sum(p * entry.slot_minutes / 60.0 for _, p in entry.slots)


def slot_totals(plan):
    totals = {}
    for e in plan.entries:
        for s, p in e.slots:
            totals[s] = totals.get(s, 0.0) + p
    return totals


def entry_for(plan, vid):
    for e in plan.entries:
        if e.vehicle_id == vid:
            return e
    return None


class PlanInputTests(unittest.TestCase):
    def test_request_keeps_inputs(self):
        "ChargeRequest(vehicle_id, energy_kwh, departure_time, power_kw) takes these positional args; attributes with the same names keep the given values, e.g. vehicle_id 'car1'."
        r = ChargeRequest('car1', 12.5, dt(1, 12), 7.0)
        self.assertEqual(r.vehicle_id, 'car1')
        self.assertEqual(r.energy_kwh, 12.5)
        self.assertEqual(r.departure_time, dt(1, 12))
        self.assertEqual(r.power_kw, 7.0)

    def test_plan_takes_requests_as_input(self):
        """plan_charging returns a schedule entry for every request that fits, keyed by vehicle_id."""
        a = ChargeRequest('a', 5, dt(1, 12), 10)
        b = ChargeRequest('b', 5, dt(1, 12), 10)
        plan = plan_charging([a, b], 100, dt(1, 8), 60, (1, 2))
        self.assertEqual(sorted(e.vehicle_id for e in plan.entries), ['a', 'b'])
        self.assertEqual(plan.unscheduled, [])

    def test_delivered_energy_equals_request(self):
        """A 15 kWh request at 10 kW with 60-minute slots delivers exactly 15 kWh in the entry's slots."""
        r = ChargeRequest('v', 15, dt(1, 12), 10)
        plan = plan_charging([r], 100, dt(1, 8), 60, (1, 2))
        e = entry_for(plan, 'v')
        self.assertIsNotNone(e)
        self.assertEqual(e.slot_minutes, 60)
        self.assertAlmostEqual(energy_of(e), 15.0)

    def test_vehicle_power_sets_slot_power(self):
        """A 10 kWh request at 5 kW with 60-minute slots gets exactly two slots, each at 5 kW."""
        r = ChargeRequest('v', 10, dt(1, 12), 5)
        plan = plan_charging([r], 100, dt(1, 8), 60, (1, 2))
        e = entry_for(plan, 'v')
        self.assertEqual(len(e.slots), 2)
        for _, p in e.slots:
            self.assertAlmostEqual(p, 5.0)

    def test_slot_length_from_caller_15min(self):
        """With 15-minute slots a 2.5 kWh request at 10 kW takes one slot at 10 kW and the entry has slot_minutes 15."""
        r = ChargeRequest('v', 2.5, dt(1, 9), 10)
        plan = plan_charging([r], 100, dt(1, 8), 15, (1, 2))
        e = entry_for(plan, 'v')
        self.assertEqual(e.slot_minutes, 15)
        self.assertEqual(len(e.slots), 1)
        self.assertAlmostEqual(e.slots[0][1], 10.0)
        self.assertAlmostEqual(energy_of(e), 2.5)


class PowerLimitTests(unittest.TestCase):
    def test_power_limit_never_exceeded(self):
        """In every time slot the total power of all entries is at most power_limit_kw (limit 15 kW, three 10 kW vehicles)."""
        reqs = [ChargeRequest('a', 10, dt(1, 9), 10),
                ChargeRequest('b', 10, dt(1, 10), 10),
                ChargeRequest('c', 10, dt(1, 12), 10)]
        plan = plan_charging(reqs, 15, dt(1, 8), 60, (1, 2))
        for total in slot_totals(plan).values():
            self.assertLessEqual(total, 15 + 1e-9)
        for e in plan.entries:
            self.assertAlmostEqual(energy_of(e), 10.0)

    def test_power_limit_exact_edge(self):
        """A single vehicle drawing exactly the power limit (10 kW against a 10 kW limit) is scheduled at 10 kW."""
        r = ChargeRequest('v', 10, dt(1, 9), 10)
        plan = plan_charging([r], 10, dt(1, 8), 60, (1, 2))
        self.assertEqual(plan.unscheduled, [])
        self.assertAlmostEqual(slot_totals(plan)[dt(1, 8)], 10.0)


class SchedulingPriorityTests(unittest.TestCase):
    def test_nearer_departure_first(self):
        """With a 10 kW limit, the vehicle departing at 09:00 is scheduled before the one departing at 10:00, even when listed later."""
        b = ChargeRequest('b', 10, dt(1, 10), 10)
        a = ChargeRequest('a', 10, dt(1, 9), 10)
        plan = plan_charging([b, a], 10, dt(1, 8), 60, (1, 2))
        self.assertEqual(sorted(e.vehicle_id for e in plan.entries), ['a', 'b'])
        self.assertEqual(plan.unscheduled, [])

    def test_unfit_request_unscheduled(self):
        """A request that cannot fit under the limit before departure is left out of the entries and its id is listed in plan.unscheduled."""
        a = ChargeRequest('A', 10, dt(1, 9), 10)
        b = ChargeRequest('B', 20, dt(1, 10), 10)
        plan = plan_charging([a, b], 10, dt(1, 8), 60, (1, 2))
        self.assertEqual(plan.unscheduled, ['B'])
        self.assertEqual([e.vehicle_id for e in plan.entries], ['A'])

    def test_slot_must_end_by_departure(self):
        """A 60-minute slot may end exactly at departure (09:00 departure uses the 08:00 slot), but a slot starting at departure is not used."""
        ok = ChargeRequest('ok', 10, dt(1, 9), 10)
        plan = plan_charging([ok], 100, dt(1, 8), 60, (1, 2))
        self.assertEqual(plan.unscheduled, [])
        too_much = ChargeRequest('x', 20, dt(1, 9), 10)
        plan2 = plan_charging([too_much], 100, dt(1, 8), 60, (1, 2))
        self.assertEqual(plan2.unscheduled, ['x'])


class NightShiftTests(unittest.TestCase):
    def test_night_shift_into_night_hours(self):
        """Charging is shifted into the night window: with night hours 22 to 6 and a 20:00 start, a 10 kWh request starts at 22:00."""
        r = ChargeRequest('v', 10, dt(2, 8), 10)
        plan = plan_charging([r], 100, dt(1, 20), 60, (22, 6))
        e = entry_for(plan, 'v')
        self.assertEqual(e.slots[0][0].hour, 22)
        self.assertAlmostEqual(energy_of(e), 10.0)

    def test_no_night_slot_before_departure(self):
        """A vehicle departing at 21:00 cannot use night slots; with a 20:00 start its only slot starts at 20:00."""
        r = ChargeRequest('v', 10, dt(1, 21), 10)
        plan = plan_charging([r], 100, dt(1, 20), 60, (22, 6))
        e = entry_for(plan, 'v')
        self.assertEqual(e.slots[0][0], dt(1, 20))


class CostTests(unittest.TestCase):
    def test_night_cost_rates(self):
        """With night hours 22 to 6, 10 kWh at 23:00 costs 1.0 at night price 0.1 and 10 kWh at 12:00 costs 3.0 at day price 0.3."""
        entries = [ScheduleEntry('night_car', 60, [(dt(1, 23), 10)]),
                   ScheduleEntry('day_car', 60, [(dt(1, 12), 10)])]
        costs = charging_cost(entries, (22, 6), 0.1, 0.3)
        self.assertAlmostEqual(costs['night_car'], 1.0)
        self.assertAlmostEqual(costs['day_car'], 3.0)

    def test_night_hour_edges(self):
        "charging_cost with night_hours (22, 6) classifies each slot by its start hour: 22 is night, 6 is day, 5 is night; keys are vehicle_ids 'h21', 'h22', 'h5', 'h6' in the returned dict."
        entries = [ScheduleEntry('h21', 60, [(dt(1, 21), 10)]),
                   ScheduleEntry('h22', 60, [(dt(1, 22), 10)]),
                   ScheduleEntry('h5', 60, [(dt(1, 5), 10)]),
                   ScheduleEntry('h6', 60, [(dt(1, 6), 10)])]
        costs = charging_cost(entries, (22, 6), 0.1, 0.3)
        self.assertAlmostEqual(costs['h21'], 3.0)
        self.assertAlmostEqual(costs['h22'], 1.0)
        self.assertAlmostEqual(costs['h5'], 1.0)
        self.assertAlmostEqual(costs['h6'], 3.0)

    def test_night_window_without_midnight(self):
        "charging_cost with night_hours (1, 5) classifies each slot by its start hour: 1 and 4 are night, 0 and 5 are day; keys are vehicle_ids 'h0', 'h1', 'h4', 'h5' in the returned dict."
        entries = [ScheduleEntry('h0', 60, [(dt(1, 0), 10)]),
                   ScheduleEntry('h1', 60, [(dt(1, 1), 10)]),
                   ScheduleEntry('h4', 60, [(dt(1, 4), 10)]),
                   ScheduleEntry('h5', 60, [(dt(1, 5), 10)])]
        costs = charging_cost(entries, (1, 5), 0.1, 0.3)
        self.assertAlmostEqual(costs['h0'], 3.0)
        self.assertAlmostEqual(costs['h1'], 1.0)
        self.assertAlmostEqual(costs['h4'], 1.0)
        self.assertAlmostEqual(costs['h5'], 3.0)

    def test_cost_mixed_slots_per_vehicle(self):
        "charging_cost with a 30-minute ScheduleEntry 'mix' (vehicle_id) returns a dict keyed by 'mix'; each slot's energy is power_kw times slot_minutes/60, priced at the night or day rate by slot start hour."
        entries = [ScheduleEntry('mix', 30, [(dt(1, 22), 10), (dt(1, 12), 10)])]
        costs = charging_cost(entries, (22, 6), 0.1, 0.3)
        self.assertAlmostEqual(costs['mix'], 2.0)

    def test_plan_to_cost_end_to_end(self):
        """A 10 kWh request planned from 20:00 to 08:00 next day is shifted to 22:00 and costs 1.0 at night price 0.1."""
        r = ChargeRequest('v', 10, dt(2, 8), 10)
        plan = plan_charging([r], 100, dt(1, 20), 60, (22, 6))
        costs = charging_cost(plan.entries, (22, 6), 0.1, 0.3)
        self.assertAlmostEqual(costs['v'], 1.0)


if __name__ == '__main__':
    unittest.main()
