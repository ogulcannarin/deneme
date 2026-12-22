import unittest

from parking_fees import fee


class FeeExamplesTest(unittest.TestCase):
    def test_car_10_to_1220_is_9000(self):
        'car 10:00 to 12:20 on the same day costs 9000 kurus.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 12:20', 'car'), 9000)

    def test_car_0800_to_2000_is_capped_15000(self):
        'car 08:00 to 20:00 on the same day costs 15000 (daily maximum).'
        self.assertEqual(fee('2026-03-02 08:00', '2026-03-02 20:00', 'car'), 15000)

    def test_two_day_stay_is_21500(self):
        'car 2026-03-01 10:00 to 2026-03-02 11:30 costs 21500: first 24 hours 15000 plus remaining 90 minutes 6500.'
        self.assertEqual(fee('2026-03-01 10:00', '2026-03-02 11:30', 'car'), 21500)

    def test_2330_to_next_0100_is_day_tariff_6500(self):
        'car 23:30 to the next day 01:00 is not the night tariff and costs 6500.'
        self.assertEqual(fee('2026-03-01 23:30', '2026-03-02 01:00', 'car'), 6500)


class FreePeriodTest(unittest.TestCase):
    def test_stay_of_15_minutes_is_free_for_car(self):
        'A stay of exactly 15 minutes costs 0 for car.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 10:15', 'car'), 0)

    def test_stay_of_15_minutes_is_free_for_motorcycle_and_van(self):
        'A stay of exactly 15 minutes costs 0 for motorcycle and for van.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 10:15', 'motorcycle'), 0)
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 10:15', 'van'), 0)

    def test_stay_of_16_minutes_is_charged_car_4000(self):
        'A stay of 16 minutes is charged the base fee 4000 for car (one started hour).'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 10:16', 'car'), 4000)

    def test_equal_entry_and_exit_is_free(self):
        'An exit equal to the entry is not an error and costs 0.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 10:00', 'car'), 0)

    def test_15_minutes_free_under_night_tariff(self):
        'A stay of 10 minutes ending at 07:00 costs 0, not the night fee 3000.'
        self.assertEqual(fee('2026-03-02 06:50', '2026-03-02 07:00', 'car'), 0)


class NightTariffTest(unittest.TestCase):
    def test_night_exit_0600_is_3000_for_car(self):
        'Same-day stay ending at 06:00 costs a fixed 3000 for car.'
        self.assertEqual(fee('2026-03-02 01:00', '2026-03-02 06:00', 'car'), 3000)

    def test_night_exit_at_0700_is_included(self):
        'Same-day stay ending exactly at 07:00 costs 3000 (07:00 included).'
        self.assertEqual(fee('2026-03-02 01:00', '2026-03-02 07:00', 'car'), 3000)

    def test_night_exit_0701_is_day_tariff(self):
        'Same-day stay ending at 07:01 is not night: 05:00 to 07:01 costs 9000 for car.'
        self.assertEqual(fee('2026-03-02 05:00', '2026-03-02 07:01', 'car'), 9000)

    def test_night_fixed_3000_for_motorcycle(self):
        'Night tariff gives a fixed 3000 for motorcycle.'
        self.assertEqual(fee('2026-03-02 01:00', '2026-03-02 06:00', 'motorcycle'), 3000)

    def test_night_fixed_3000_for_van(self):
        'Night tariff gives a fixed 3000 for van.'
        self.assertEqual(fee('2026-03-02 01:00', '2026-03-02 06:00', 'van'), 3000)

    def test_night_applies_to_stay_over_15_minutes(self):
        'A 19 minute same-day stay ending before 07:00 costs 3000.'
        self.assertEqual(fee('2026-03-02 00:01', '2026-03-02 00:20', 'car'), 3000)

    def test_night_not_applied_across_midnight(self):
        'Stay 23:00 to 06:00 next day is not night: 7 hours for car, capped at 15000.'
        self.assertEqual(fee('2026-03-01 23:00', '2026-03-02 06:00', 'car'), 15000)

    def test_multi_day_early_exit_is_day_tariff(self):
        'Stay 22:00 to 03:00 next day is not night: 5 hours for car costs 14000.'
        self.assertEqual(fee('2026-03-01 22:00', '2026-03-02 03:00', 'car'), 14000)


class HourlyRatesTest(unittest.TestCase):
    def test_car_partial_hour_counts_as_started(self):
        'A 61 minute car stay counts 2 started hours: 4000 + 2500 = 6500.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 11:01', 'car'), 6500)

    def test_car_one_hour_is_4000(self):
        'A 30 minute car stay costs the base fee 4000.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 10:30', 'car'), 4000)

    def test_car_three_hours_is_9000(self):
        'A 3 hour car stay costs 4000 + 2 * 2500 = 9000.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 13:00', 'car'), 9000)

    def test_car_five_hours_is_14000(self):
        'A 5 hour car stay costs 4000 + 4 * 2500 = 14000, below the daily maximum.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 15:00', 'car'), 14000)

    def test_car_six_hours_capped_15000(self):
        'A 6 hour car stay would be 16500 but is capped at the daily maximum 15000.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 16:00', 'car'), 15000)

    def test_motorcycle_three_hours_is_4000(self):
        'A 3 hour motorcycle stay costs 2000 + 2 * 1000 = 4000.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 13:00', 'motorcycle'), 4000)

    def test_motorcycle_five_hours_reaches_cap_6000(self):
        'A 5 hour motorcycle stay costs exactly 6000, the daily maximum.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 15:00', 'motorcycle'), 6000)

    def test_motorcycle_nine_hours_capped_6000(self):
        'A 9 hour motorcycle stay would be 10000 but is capped at 6000.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 19:00', 'motorcycle'), 6000)

    def test_van_one_hour_is_6000(self):
        'A 30 minute van stay costs the base fee 6000.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 10:30', 'van'), 6000)

    def test_van_three_hours_is_14000(self):
        'A 3 hour van stay costs 6000 + 2 * 4000 = 14000.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 13:00', 'van'), 14000)

    def test_van_five_hours_is_22000(self):
        'A 5 hour van stay costs 6000 + 4 * 4000 = 22000, below the daily maximum.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 15:00', 'van'), 22000)

    def test_van_six_hours_capped_25000(self):
        'A 6 hour van stay would be 26000 but is capped at the daily maximum 25000.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 16:00', 'van'), 25000)


class SliceTest(unittest.TestCase):
    def test_exactly_24_hours_is_one_slice_15000(self):
        'An exact 24 hour car stay is one slice, capped at 15000.'
        self.assertEqual(fee('2026-03-01 10:00', '2026-03-02 10:00', 'car'), 15000)

    def test_one_minute_over_24_hours_adds_second_slice_4000(self):
        'A 24 hour 1 minute car stay is 15000 for the first slice plus 4000 for the 1 minute slice.'
        self.assertEqual(fee('2026-03-01 10:00', '2026-03-02 10:01', 'car'), 19000)

    def test_final_short_slice_is_charged(self):
        'A 16 minute final slice is charged 4000 even though the whole stay is longer than 15 minutes: total 19000.'
        self.assertEqual(fee('2026-03-01 10:00', '2026-03-02 10:16', 'car'), 19000)

    def test_cap_applies_per_slice_48_hours_car_30000(self):
        'A 48 hour car stay is two slices of 15000 each: total 30000, not one cap of 15000.'
        self.assertEqual(fee('2026-03-01 10:00', '2026-03-03 10:00', 'car'), 30000)

    def test_motorcycle_24_hours_capped_6000(self):
        'A 24 hour motorcycle stay is one slice capped at 6000.'
        self.assertEqual(fee('2026-03-01 10:00', '2026-03-02 10:00', 'motorcycle'), 6000)

    def test_van_24_hours_capped_25000(self):
        'A 24 hour van stay is one slice capped at 25000.'
        self.assertEqual(fee('2026-03-01 10:00', '2026-03-02 10:00', 'van'), 25000)

    def test_van_48_hours_50000(self):
        'A 48 hour van stay is two capped slices: 25000 + 25000 = 50000.'
        self.assertEqual(fee('2026-03-01 10:00', '2026-03-03 10:00', 'van'), 50000)


class InputErrorTest(unittest.TestCase):
    def test_unknown_vehicle_raises_valueerror(self):
        'A vehicle other than car, motorcycle or van raises ValueError.'
        with self.assertRaises(ValueError):
            fee('2026-03-02 10:00', '2026-03-02 12:00', 'bus')

    def test_malformed_datetime_raises_valueerror(self):
        'Text not in the exact YYYY-MM-DD HH:MM form, for entry or exit, raises ValueError.'
        bad = ['2026/03/02 10:00', '2026-03-02T10:00', '2026-3-2 10:00', '02-03-2026 10:00', '2026-03-02 10', '2026-03-02 1:00', '']
        for text in bad:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    fee(text, '2026-03-03 10:00', 'car')
                with self.assertRaises(ValueError):
                    fee('2026-03-02 10:00', text, 'car')

    def test_invalid_calendar_value_raises_valueerror(self):
        'A date or time that does not exist (Feb 30, hour 24, month 13, minute 60) raises ValueError.'
        bad = ['2026-02-30 10:00', '2026-03-02 24:00', '2026-13-01 10:00', '2026-03-02 10:60']
        for text in bad:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    fee(text, '2026-03-05 10:00', 'car')

    def test_exit_before_entry_raises_valueerror(self):
        'An exit one minute before the entry raises ValueError.'
        with self.assertRaises(ValueError):
            fee('2026-03-02 10:00', '2026-03-02 09:59', 'car')

    def test_default_vehicle_is_car(self):
        'Omitting vehicle gives the same fee as vehicle car: 10:00 to 12:20 costs 9000.'
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 12:20'), 9000)
        self.assertEqual(fee('2026-03-02 10:00', '2026-03-02 12:20'), fee('2026-03-02 10:00', '2026-03-02 12:20', 'car'))

    def test_result_is_int(self):
        'fee returns an int amount in kurus.'
        self.assertIsInstance(fee('2026-03-02 10:00', '2026-03-02 12:20', 'car'), int)
