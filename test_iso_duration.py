import unittest
from iso_duration import parse_duration, format_duration, humanize


class ParseDurationTests(unittest.TestCase):
    def test_parse_week_form(self):
        'P2W parses to 2 weeks in seconds (1209600); a week alone is a valid duration.'
        self.assertEqual(parse_duration('P2W'), 1209600)

    def test_parse_day_and_time_forms(self):
        'P1D is 86400, P1DT2H is 93600, PT45S is 45 and P1D with time components parses as their sum.'
        self.assertEqual(parse_duration('P1D'), 86400)
        self.assertEqual(parse_duration('P1DT2H'), 93600)
        self.assertEqual(parse_duration('PT45S'), 45)
        self.assertEqual(parse_duration('P1DT1H1M1S'), 90061)

    def test_parse_time_components_in_order(self):
        'In the T section H, M, S may each appear alone or in order: PT1H30M is 5400, PT2M is 120, PT1H2S is 3602.'
        self.assertEqual(parse_duration('PT1H30M'), 5400)
        self.assertEqual(parse_duration('PT2M'), 120)
        self.assertEqual(parse_duration('PT1H2S'), 3602)

    def test_parse_zero_components_accepted(self):
        'Zero is a valid non-negative number: P0D is 0, PT0H0M0S is 0.'
        self.assertEqual(parse_duration('P0D'), 0)
        self.assertEqual(parse_duration('PT0H0M0S'), 0)

    def test_parse_negative_with_leading_minus(self):
        'A leading - makes the result negative: -PT1M30S is -90 and -P1D is -86400.'
        self.assertEqual(parse_duration('-PT1M30S'), -90)
        self.assertEqual(parse_duration('-P1D'), -86400)

    def test_parse_unit_values(self):
        'Units: W=604800 s, D=86400 s, H=3600 s, M in T section=60 s, S=1 s.'
        self.assertEqual(parse_duration('P1W'), 604800)
        self.assertEqual(parse_duration('P1D'), 86400)
        self.assertEqual(parse_duration('PT1H'), 3600)
        self.assertEqual(parse_duration('PT1M'), 60)
        self.assertEqual(parse_duration('PT1S'), 1)

    def test_parse_rejects_no_component(self):
        'P, PT and -P without any component raise ValueError.'
        for text in ['P', 'PT', '-P']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_duration(text)

    def test_parse_rejects_t_without_component(self):
        'A T with no component after it raises ValueError, as in P1DT.'
        with self.assertRaises(ValueError):
            parse_duration('P1DT')

    def test_parse_rejects_out_of_order(self):
        'Components out of order raise ValueError: PT1M1H, PT1S1M, P1DT... with D after T is not allowed.'
        for text in ['PT1M1H', 'PT1S1M', 'PT1S1H']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_duration(text)

    def test_parse_rejects_repeated_component(self):
        'A repeated component raises ValueError: P1D1D, PT1H1H.'
        with self.assertRaises(ValueError):
            parse_duration('P1D1D')
        with self.assertRaises(ValueError):
            parse_duration('PT1H1H')

    def test_parse_rejects_week_with_other(self):
        'A week combined with any other component raises ValueError: P1W1D, P1WT1H.'
        with self.assertRaises(ValueError):
            parse_duration('P1W1D')
        with self.assertRaises(ValueError):
            parse_duration('P1WT1H')

    def test_parse_rejects_lowercase(self):
        'Lower-case letters raise ValueError: p1d, P1d, pt1h.'
        for text in ['p1d', 'P1d', 'pt1h']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_duration(text)

    def test_parse_rejects_spaces(self):
        'Spaces raise ValueError: P 1D, P1D , and a space before P.'
        for text in ['P 1D', 'P1D ', ' P1D']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_duration(text)

    def test_parse_rejects_fraction(self):
        'Fractional numbers raise ValueError: PT1.5H and P0.5D.'
        with self.assertRaises(ValueError):
            parse_duration('PT1.5H')
        with self.assertRaises(ValueError):
            parse_duration('P0.5D')

    def test_parse_rejects_unknown_letter(self):
        'Unknown letters raise ValueError: P1Y, PT1X.'
        with self.assertRaises(ValueError):
            parse_duration('P1Y')
        with self.assertRaises(ValueError):
            parse_duration('PT1X')

    def test_parse_rejects_hour_minute_second_without_t(self):
        'H, M or S without a preceding T raise ValueError: P1H, P1M, P1S.'
        for text in ['P1H', 'P1M', 'P1S']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_duration(text)


class FormatDurationTests(unittest.TestCase):
    def test_format_zero(self):
        'format_duration(0) returns PT0S.'
        self.assertEqual(format_duration(0), 'PT0S')

    def test_format_examples(self):
        'format_duration gives P1DT1H1M1S for 90061, PT1H for 3600, P1D for 86400 and -PT1M30S for -90.'
        self.assertEqual(format_duration(90061), 'P1DT1H1M1S')
        self.assertEqual(format_duration(3600), 'PT1H')
        self.assertEqual(format_duration(86400), 'P1D')
        self.assertEqual(format_duration(-90), '-PT1M30S')

    def test_format_negative(self):
        'A negative value gets a leading -: -86400 gives -P1D and -1 gives -PT1S.'
        self.assertEqual(format_duration(-86400), '-P1D')
        self.assertEqual(format_duration(-1), '-PT1S')

    def test_format_canonical_components(self):
        'Single components: 60 gives PT1M, 1 gives PT1S, 7200 gives PT2H.'
        self.assertEqual(format_duration(60), 'PT1M')
        self.assertEqual(format_duration(1), 'PT1S')
        self.assertEqual(format_duration(7200), 'PT2H')

    def test_format_omits_zero_and_weeks(self):
        'Zero components are omitted and weeks are never used: 604800 gives P7D, 90000 gives P1DT1H.'
        self.assertEqual(format_duration(604800), 'P7D')
        self.assertEqual(format_duration(90000), 'P1DT1H')

    def test_format_t_only_when_time(self):
        'T is written only when an hour, minute or second is present: 172800 gives P2D and 172801 gives P2DT1S.'
        self.assertEqual(format_duration(172800), 'P2D')
        self.assertEqual(format_duration(172801), 'P2DT1S')

    def test_format_parse_roundtrip(self):
        'parse_duration(format_duration(x)) equals x for several values, including negative ones.'
        for value in [0, 1, 59, 3600, 86399, 90061, 604800, -90, -86400]:
            with self.subTest(value=value):
                self.assertEqual(parse_duration(format_duration(value)), value)


class HumanizeTests(unittest.TestCase):
    def test_humanize_zero(self):
        'humanize(0) returns 0 seconds.'
        self.assertEqual(humanize(0), '0 seconds')

    def test_humanize_examples(self):
        'humanize(93784) gives 1 day 2 hours, humanize(93784, 4) gives 1 day 2 hours 3 minutes 4 seconds, humanize(61) gives 1 minute 1 second.'
        self.assertEqual(humanize(93784), '1 day 2 hours')
        self.assertEqual(humanize(93784, 4), '1 day 2 hours 3 minutes 4 seconds')
        self.assertEqual(humanize(61), '1 minute 1 second')

    def test_humanize_singular_and_plural(self):
        'Count 1 uses singular and other counts add s: 1 second, 2 seconds, 1 day, 2 hours, 1 minute.'
        self.assertEqual(humanize(1), '1 second')
        self.assertEqual(humanize(2), '2 seconds')
        self.assertEqual(humanize(86400), '1 day')
        self.assertEqual(humanize(7200), '2 hours')
        self.assertEqual(humanize(60), '1 minute')

    def test_humanize_largest_units(self):
        "humanize(seconds, parts=2) returns English units joined by single spaces, largest first, skipping zero units: humanize(90000) == '1 day 1 hour' and humanize(3660) == '1 hour 1 minute'."
        self.assertEqual(humanize(90000), '1 day 1 hour')
        self.assertEqual(humanize(3660), '1 hour 1 minute')

    def test_humanize_parts_limit(self):
        'parts caps the number of units: humanize(93784, 1) gives 1 day and humanize(3661, 3) gives 1 hour 1 minute 1 second.'
        self.assertEqual(humanize(93784, 1), '1 day')
        self.assertEqual(humanize(3661, 3), '1 hour 1 minute 1 second')

    def test_humanize_default_parts_is_two(self):
        'The default parts is 2: humanize(93784) equals humanize(93784, 2).'
        self.assertEqual(humanize(93784), humanize(93784, 2))

    def test_humanize_no_rounding(self):
        'Smaller remaining units are dropped without rounding: 3599 gives 59 minutes 59 seconds and 86399 with parts 1 gives 23 hours.'
        self.assertEqual(humanize(3599), '59 minutes 59 seconds')
        self.assertEqual(humanize(86399, 1), '23 hours')

    def test_humanize_negative_rejected(self):
        'A negative seconds value raises ValueError: -1 and -90000.'
        with self.assertRaises(ValueError):
            humanize(-1)
        with self.assertRaises(ValueError):
            humanize(-90000)

    def test_humanize_parts_below_one_rejected(self):
        'parts < 1 raises ValueError: parts 0 and -1.'
        with self.assertRaises(ValueError):
            humanize(61, 0)
        with self.assertRaises(ValueError):
            humanize(61, -1)

    def test_humanize_parts_one_accepted(self):
        'parts = 1 is accepted and shows only the largest unit: humanize(61, 1) gives 1 minute.'
        self.assertEqual(humanize(61, 1), '1 minute')


if __name__ == '__main__':
    unittest.main()
