import unittest
from datetime import date
from fleet import Fleet


def d(day):
    return date(2026, 6, day)


class FleetTestCase(unittest.TestCase):
    def make(self, vehicles):
        fleet = Fleet()
        for vehicle_id, vehicle_class, limit in vehicles:
            fleet.add_vehicle(vehicle_id, vehicle_class, limit)
        fleet.set_rates('economy', 200, 20, 0.5)
        fleet.set_rates('luxury', 800, 50, 1.0)
        return fleet


class RentingTests(FleetTestCase):
    def test_rent_gives_vehicle_of_requested_class(self):
        '''Renting a class gives a vehicle of exactly that class, never a vehicle of the other class.'''
        fleet = self.make([('E1', 'economy', 10000), ('L1', 'luxury', 10000)])
        rid = fleet.rent('economy', d(1), d(5), 300)
        self.assertEqual(fleet.vehicle_of(rid), 'E1')
        rid2 = fleet.rent('luxury', d(1), d(5), 300)
        self.assertEqual(fleet.vehicle_of(rid2), 'L1')

    def test_rent_returns_distinct_rental_ids(self):
        '''Each rent call returns a rental id, and two rentals get different ids.'''
        fleet = self.make([('E1', 'economy', 10000), ('E2', 'economy', 10000)])
        rid1 = fleet.rent('economy', d(1), d(5), 300)
        rid2 = fleet.rent('economy', d(6), d(7), 300)
        self.assertNotEqual(rid1, rid2)

    def test_rent_fails_without_free_vehicle_of_class(self):
        '''When the only vehicle of the class is booked for the dates, rent raises ValueError.'''
        fleet = self.make([('E1', 'economy', 10000)])
        fleet.rent('economy', d(1), d(5), 300)
        with self.assertRaises(ValueError):
            fleet.rent('economy', d(1), d(5), 300)

    def test_rent_never_gives_higher_class(self):
        '''When no economy vehicle is free, a free luxury vehicle is not given: rent raises ValueError.'''
        fleet = self.make([('E1', 'economy', 10000), ('L1', 'luxury', 10000)])
        fleet.rent('economy', d(1), d(5), 300)
        with self.assertRaises(ValueError):
            fleet.rent('economy', d(1), d(5), 300)

    def test_status_rented_after_rent(self):
        '''After a rent the vehicle status is the string 'rented'.'''
        fleet = self.make([('E1', 'economy', 10000)])
        fleet.rent('economy', d(1), d(5), 300)
        self.assertEqual(fleet.vehicle_status('E1'), 'rented')


class OverlapTests(FleetTestCase):
    def test_overlapping_dates_not_given_same_vehicle(self):
        '''A vehicle booked 1-5 June is not given again for 3-7 June: rent raises ValueError.'''
        fleet = self.make([('E1', 'economy', 10000)])
        fleet.rent('economy', d(1), d(5), 300)
        with self.assertRaises(ValueError):
            fleet.rent('economy', d(3), d(7), 300)

    def test_same_day_handover_is_conflict(self):
        '''A rental ending on 5 June conflicts with a new rental starting on 5 June: rent raises ValueError.'''
        fleet = self.make([('E1', 'economy', 10000)])
        fleet.rent('economy', d(1), d(5), 300)
        with self.assertRaises(ValueError):
            fleet.rent('economy', d(5), d(7), 300)

    def test_day_after_end_is_free(self):
        "Rental ends on day 5 and a new rental starts day 6: vehicle_of(new_rental_id) returns the same vehicle id 'E1'. rent() takes date objects and an included_km int."
        fleet = self.make([('E1', 'economy', 10000)])
        fleet.rent('economy', d(1), d(5), 300)
        rid = fleet.rent('economy', d(6), d(7), 300)
        self.assertEqual(fleet.vehicle_of(rid), 'E1')

    def test_day_before_start_conflict(self):
        '''A new rental ending on 5 June conflicts with a booking starting on 5 June: rent raises ValueError.'''
        fleet = self.make([('E1', 'economy', 10000)])
        fleet.rent('economy', d(5), d(7), 300)
        with self.assertRaises(ValueError):
            fleet.rent('economy', d(1), d(5), 300)

    def test_dates_before_booking_are_free(self):
        "Vehicle 'E1' booked 10-12 is still free for 1-5 and vehicle_of(new_rental_id) returns 'E1'. rent(vehicle_class, start, end, included_km) returns a rental id."
        fleet = self.make([('E1', 'economy', 10000)])
        fleet.rent('economy', d(10), d(12), 300)
        rid = fleet.rent('economy', d(1), d(5), 300)
        self.assertEqual(fleet.vehicle_of(rid), 'E1')

    def test_overlap_uses_second_vehicle(self):
        "With economy vehicles 'E1' and 'E2', an overlapping second economy rental gets 'E2': vehicle_of(r1) == 'E1' and vehicle_of(r2) == 'E2'."
        fleet = self.make([('E1', 'economy', 10000), ('E2', 'economy', 10000)])
        r1 = fleet.rent('economy', d(1), d(5), 300)
        r2 = fleet.rent('economy', d(3), d(7), 300)
        self.assertEqual(fleet.vehicle_of(r1), 'E1')
        self.assertEqual(fleet.vehicle_of(r2), 'E2')

    def test_status_available_after_return(self):
        '''After an on-time return that does not reach the mileage limit, the vehicle status is 'available'.'''
        fleet = self.make([('E1', 'economy', 10000)])
        rid = fleet.rent('economy', d(1), d(5), 300)
        fleet.return_vehicle(rid, d(5), 0)
        self.assertEqual(fleet.vehicle_status('E1'), 'available')


class LateReturnTests(FleetTestCase):
    def test_late_return_moves_next_booking_to_free_vehicle(self):
        "Late return result dict has keys 'late_days' (int), 'moved' (list of rental ids moved to another vehicle, e.g. [b]), 'flagged' (list, empty here); the next booking moves from 'E1' to 'E2'."
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        fleet.add_vehicle('E2', 'economy', 10000)
        b = fleet.rent('economy', d(6), d(8), 300)
        self.assertEqual(fleet.vehicle_of(b), 'E1')
        ret = fleet.return_vehicle(a, d(7), 0)
        self.assertEqual(ret['late_days'], 2)
        self.assertEqual(ret['moved'], [b])
        self.assertEqual(ret['flagged'], [])
        self.assertEqual(fleet.vehicle_of(b), 'E2')

    def test_late_return_flags_next_booking_when_no_vehicle_free(self):
        "return_vehicle result dict key 'flagged' lists the blocked next booking id, key 'moved' is an empty list, and that booking stays on vehicle 'E1' (vehicle_of returns 'E1')."
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        b = fleet.rent('economy', d(6), d(8), 300)
        ret = fleet.return_vehicle(a, d(7), 0)
        self.assertEqual(ret['flagged'], [b])
        self.assertEqual(ret['moved'], [])
        self.assertEqual(fleet.vehicle_of(b), 'E1')

    def test_return_on_start_day_of_next_booking_conflicts(self):
        "return_vehicle result dict has key 'late_days' equal to 1 for a return on the next booking's start day, and key 'flagged' lists that next booking id."
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        b = fleet.rent('economy', d(6), d(8), 300)
        ret = fleet.return_vehicle(a, d(6), 0)
        self.assertEqual(ret['late_days'], 1)
        self.assertEqual(ret['flagged'], [b])

    def test_on_time_return_leaves_next_booking_alone(self):
        "return_vehicle on the end day returns dict with 'moved' == [] and 'flagged' == [], and the next booking stays on vehicle 'E1' (vehicle_of returns 'E1')."
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        b = fleet.rent('economy', d(6), d(8), 300)
        ret = fleet.return_vehicle(a, d(5), 0)
        self.assertEqual(ret['moved'], [])
        self.assertEqual(ret['flagged'], [])
        self.assertEqual(fleet.vehicle_of(b), 'E1')


class ChargeTests(FleetTestCase):
    def test_late_fee_per_day(self):
        "return_vehicle(rental_id, returned_date, km_driven) returns dict with key 'late_days' (int) and 'extra_charge' (number); late fee is 20 per late day, km fee 0.5 per km beyond included km."
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        ret = fleet.return_vehicle(a, d(8), 100)
        self.assertEqual(ret['late_days'], 3)
        self.assertAlmostEqual(ret['extra_charge'], 60)

    def test_km_fee_only_beyond_included(self):
        "return_vehicle result dict has key 'late_days' (0 when on time) and 'extra_charge' (number); km fee is 0.5 per km only for km beyond the rental's included km."
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        ret = fleet.return_vehicle(a, d(5), 450)
        self.assertEqual(ret['late_days'], 0)
        self.assertAlmostEqual(ret['extra_charge'], 75)

    def test_mileage_equal_to_included_is_free(self):
        '''Exactly 300 km with 300 included, on time: extra_charge is 0.'''
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        ret = fleet.return_vehicle(a, d(5), 300)
        self.assertAlmostEqual(ret['extra_charge'], 0)

    def test_return_on_end_day_is_not_late(self):
        '''A return on the rental's end day has late_days 0 and extra_charge 0 with no km driven.'''
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        ret = fleet.return_vehicle(a, d(5), 0)
        self.assertEqual(ret['late_days'], 0)
        self.assertAlmostEqual(ret['extra_charge'], 0)

    def test_late_and_km_fee_added(self):
        "return_vehicle result dict has key 'late_days' (int) and 'extra_charge' (number) equal to late fee 20 per day plus km fee 0.5 per km beyond included km."
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        ret = fleet.return_vehicle(a, d(7), 450)
        self.assertEqual(ret['late_days'], 2)
        self.assertAlmostEqual(ret['extra_charge'], 115)

    def test_included_km_belongs_to_each_rental(self):
        "return_vehicle result dict has key 'extra_charge' (number); each rental's included_km (argument to rent) is used only for that rental's km fee, with 0.5 per km beyond it."
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(2), 100)
        ret_a = fleet.return_vehicle(a, d(2), 150)
        self.assertAlmostEqual(ret_a['extra_charge'], 25)
        b = fleet.rent('economy', d(3), d(4), 200)
        ret_b = fleet.return_vehicle(b, d(4), 150)
        self.assertAlmostEqual(ret_b['extra_charge'], 0)


class DepositTests(FleetTestCase):
    def test_deposit_is_fixed_per_class(self):
        '''The deposit of a rental is the fixed amount set for its class: 200 for economy, 800 for luxury.'''
        fleet = self.make([('E1', 'economy', 10000), ('L1', 'luxury', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        b = fleet.rent('luxury', d(1), d(5), 300)
        self.assertEqual(fleet.deposit(a), 200)
        self.assertEqual(fleet.deposit(b), 800)

    def test_deposit_same_for_any_rental_length(self):
        '''A 2-day and a 20-day economy rental both have the fixed deposit 200.'''
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(2), 300)
        b = fleet.rent('economy', d(10), d(29), 300)
        self.assertEqual(fleet.deposit(a), 200)
        self.assertEqual(fleet.deposit(b), 200)


class MaintenanceTests(FleetTestCase):
    def test_reaching_limit_sends_to_maintenance(self):
        '''A total of exactly the mileage_limit (10000 km) sends the vehicle to maintenance: return reports maintenance True and status is 'maintenance'.'''
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        ret = fleet.return_vehicle(a, d(5), 10000)
        self.assertTrue(ret['maintenance'])
        self.assertEqual(fleet.vehicle_status('E1'), 'maintenance')

    def test_just_below_limit_no_maintenance(self):
        '''A total of 9999 km with limit 10000 does not send the vehicle to maintenance: maintenance is False and status is 'available'.'''
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        ret = fleet.return_vehicle(a, d(5), 9999)
        self.assertFalse(ret['maintenance'])
        self.assertEqual(fleet.vehicle_status('E1'), 'available')

    def test_passing_limit_sends_to_maintenance(self):
        '''A total of 10001 km with limit 10000 sends the vehicle to maintenance.'''
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        ret = fleet.return_vehicle(a, d(5), 10001)
        self.assertTrue(ret['maintenance'])

    def test_total_km_accumulates_over_rentals(self):
        '''Km of several rentals add up: 6000 km then 4000 km with limit 10000 gives maintenance False, then True.'''
        fleet = self.make([('E1', 'economy', 10000)])
        a = fleet.rent('economy', d(1), d(5), 300)
        ret_a = fleet.return_vehicle(a, d(5), 6000)
        self.assertFalse(ret_a['maintenance'])
        b = fleet.rent('economy', d(6), d(8), 300)
        ret_b = fleet.return_vehicle(b, d(8), 4000)
        self.assertTrue(ret_b['maintenance'])

    def test_maintenance_vehicle_not_rented(self):
        '''A vehicle in maintenance is not given for a rental: rent raises ValueError while it is in maintenance.'''
        fleet = self.make([('E1', 'economy', 100)])
        a = fleet.rent('economy', d(1), d(2), 0)
        fleet.return_vehicle(a, d(2), 100)
        with self.assertRaises(ValueError):
            fleet.rent('economy', d(10), d(11), 0)

    def test_release_makes_vehicle_rentable(self):
        '''release_from_maintenance sets the status to 'available' and the vehicle can be rented again.'''
        fleet = self.make([('E1', 'economy', 100)])
        a = fleet.rent('economy', d(1), d(2), 0)
        fleet.return_vehicle(a, d(2), 100)
        fleet.release_from_maintenance('E1')
        self.assertEqual(fleet.vehicle_status('E1'), 'available')
        rid = fleet.rent('economy', d(10), d(11), 0)
        self.assertEqual(fleet.vehicle_of(rid), 'E1')

    def test_total_resets_after_release(self):
        '''After release the total km restarts at zero: with limit 1000, 999 km then 1 km gives maintenance False, then True.'''
        fleet = self.make([('E1', 'economy', 1000)])
        a = fleet.rent('economy', d(1), d(2), 0)
        ret_a = fleet.return_vehicle(a, d(2), 1000)
        self.assertTrue(ret_a['maintenance'])
        fleet.release_from_maintenance('E1')
        b = fleet.rent('economy', d(3), d(4), 0)
        ret_b = fleet.return_vehicle(b, d(4), 999)
        self.assertFalse(ret_b['maintenance'])
        c = fleet.rent('economy', d(5), d(6), 0)
        ret_c = fleet.return_vehicle(c, d(6), 1)
        self.assertTrue(ret_c['maintenance'])
