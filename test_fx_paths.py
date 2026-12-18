import unittest
from fx_paths import best_rate, find_arbitrage


def _max_map(rates):
    m = {}
    for a, b, r in rates:
        if (a, b) not in m or r > m[(a, b)]:
            m[(a, b)] = r
    return m


def _product(route, rates):
    m = _max_map(rates)
    p = 1.0
    for x, y in zip(route, route[1:]):
        p *= m[(x, y)]
    return p


class BestRateTests(unittest.TestCase):
    def test_example_two_hop_beats_direct(self):
        'Two-hop USD-GBP-EUR route with product 0.96 beats direct USD-EUR 0.9 and is returned with its route.'
        rates = [('USD', 'EUR', 0.9), ('USD', 'GBP', 0.8), ('GBP', 'EUR', 1.2)]
        total, route = best_rate(rates, 'USD', 'EUR')
        self.assertAlmostEqual(total, 0.96)
        self.assertEqual(route, ['USD', 'GBP', 'EUR'])

    def test_direct_rate_is_only_route(self):
        'With a single direct rate USD->EUR 0.9, best_rate returns (0.9, [USD, EUR]).'
        total, route = best_rate([('USD', 'EUR', 0.9)], 'USD', 'EUR')
        self.assertAlmostEqual(total, 0.9)
        self.assertEqual(route, ['USD', 'EUR'])

    def test_rate_is_one_directional(self):
        'A rate USD->EUR gives no route EUR->USD: best_rate(EUR, USD) raises ValueError.'
        with self.assertRaises(ValueError):
            best_rate([('USD', 'EUR', 0.9)], 'EUR', 'USD')

    def test_duplicate_pair_uses_highest_rate(self):
        'When USD->EUR appears with 0.5 and 0.9, the highest (0.9) is used as the total rate.'
        total, route = best_rate([('USD', 'EUR', 0.5), ('USD', 'EUR', 0.9)], 'USD', 'EUR')
        self.assertAlmostEqual(total, 0.9)
        self.assertEqual(route, ['USD', 'EUR'])

    def test_duplicate_highest_on_middle_hop(self):
        'A duplicate USD->GBP pair (0.8 then 1.0) uses the highest 1.0, so USD-GBP-EUR gives total 1.2.'
        rates = [('USD', 'GBP', 0.8), ('USD', 'GBP', 1.0), ('GBP', 'EUR', 1.2)]
        total, route = best_rate(rates, 'USD', 'EUR')
        self.assertAlmostEqual(total, 1.2)
        self.assertEqual(route, ['USD', 'GBP', 'EUR'])

    def test_route_does_not_revisit_currency(self):
        'A route A-B-A-C (product 50) is not allowed; best_rate(A, C) returns total 1.0 via [A, B, C].'
        rates = [('A', 'B', 1.0), ('B', 'A', 100.0), ('B', 'C', 1.0), ('A', 'C', 0.5)]
        total, route = best_rate(rates, 'A', 'C')
        self.assertAlmostEqual(total, 1.0)
        self.assertEqual(route, ['A', 'B', 'C'])

    def test_best_of_multiple_routes(self):
        'Among A-C 0.5 and A-B-C (2 times 0.3 = 0.6), best_rate(A, C) returns total 0.6 via B.'
        rates = [('A', 'C', 0.5), ('A', 'B', 2.0), ('B', 'C', 0.3)]
        total, route = best_rate(rates, 'A', 'C')
        self.assertAlmostEqual(total, 0.6)
        self.assertEqual(route, ['A', 'B', 'C'])

    def test_route_starts_ends_and_product_matches(self):
        'The returned route starts with source, ends with target, repeats no currency, and its rate product equals the total.'
        rates = [('USD', 'EUR', 0.9), ('USD', 'GBP', 0.8), ('GBP', 'EUR', 1.2), ('EUR', 'JPY', 160.0), ('GBP', 'JPY', 190.0)]
        total, route = best_rate(rates, 'USD', 'JPY')
        self.assertEqual(route[0], 'USD')
        self.assertEqual(route[-1], 'JPY')
        self.assertEqual(len(set(route)), len(route))
        self.assertAlmostEqual(_product(route, rates), total)

    def test_source_equals_target_returns_one(self):
        'best_rate(USD, USD) returns (1.0, [USD]) when USD appears in rates.'
        total, route = best_rate([('USD', 'EUR', 0.9)], 'USD', 'USD')
        self.assertEqual(total, 1.0)
        self.assertEqual(route, ['USD'])

    def test_source_equals_target_unknown_currency(self):
        'best_rate(GBP, GBP) returns (1.0, [GBP]) even when GBP appears in no rate, including with empty rates.'
        self.assertEqual(best_rate([], 'GBP', 'GBP'), (1.0, ['GBP']))
        self.assertEqual(best_rate([('USD', 'EUR', 0.9)], 'GBP', 'GBP'), (1.0, ['GBP']))

    def test_unknown_source_raises_keyerror(self):
        'best_rate raises KeyError when the source currency appears in no rate.'
        with self.assertRaises(KeyError):
            best_rate([('USD', 'EUR', 0.9)], 'GBP', 'EUR')

    def test_unknown_target_raises_keyerror(self):
        'best_rate raises KeyError when the target currency appears in no rate.'
        with self.assertRaises(KeyError):
            best_rate([('USD', 'EUR', 0.9)], 'USD', 'JPY')

    def test_empty_rates_raises_keyerror(self):
        'best_rate with empty rates raises KeyError for source USD and target EUR.'
        with self.assertRaises(KeyError):
            best_rate([], 'USD', 'EUR')

    def test_no_route_raises_valueerror(self):
        'best_rate raises ValueError when both currencies are known but no route connects them.'
        rates = [('USD', 'EUR', 0.9), ('GBP', 'JPY', 150.0)]
        with self.assertRaises(ValueError):
            best_rate(rates, 'USD', 'JPY')

    def test_nonpositive_rate_raises_valueerror(self):
        'A rate r equal to 0 or below 0 makes best_rate raise ValueError.'
        for r in (0, 0.0, -0.5):
            with self.subTest(r=r):
                with self.assertRaises(ValueError):
                    best_rate([('USD', 'EUR', r)], 'USD', 'EUR')

    def test_tiny_positive_rate_accepted(self):
        'A rate of 1e-12 (greater than 0) is accepted: A-B-C with rates 1e-12 and 1.0 gives total 1e-12.'
        total, route = best_rate([('A', 'B', 1e-12), ('B', 'C', 1.0)], 'A', 'C')
        self.assertAlmostEqual(total, 1e-12, delta=1e-20)
        self.assertEqual(route, ['A', 'B', 'C'])


class ArbitrageTests(unittest.TestCase):
    def _assert_arbitrage_cycle(self, cycle, rates):
        self.assertIsInstance(cycle, list)
        self.assertGreaterEqual(len(cycle), 2)
        self.assertEqual(cycle[0], cycle[-1])
        middle = cycle[:-1]
        self.assertEqual(len(set(middle)), len(middle))
        m = _max_map(rates)
        p = 1.0
        for x, y in zip(cycle, cycle[1:]):
            self.assertIn((x, y), m)
            p *= m[(x, y)]
        self.assertGreater(p, 1 + 1e-9)

    def test_arbitrage_found_three_currencies(self):
        'USD-EUR 0.9, EUR-GBP 0.9, GBP-USD 1.5 has product 1.215; find_arbitrage returns a valid cycle through them.'
        rates = [('USD', 'EUR', 0.9), ('EUR', 'GBP', 0.9), ('GBP', 'USD', 1.5)]
        cycle = find_arbitrage(rates)
        self._assert_arbitrage_cycle(cycle, rates)
        self.assertEqual(set(cycle), {'USD', 'EUR', 'GBP'})

    def test_no_arbitrage_consistent_rates(self):
        'Consistent rates USD-EUR 0.5 with EUR-USD 2.0 (product exactly 1) give None.'
        rates = [('USD', 'EUR', 0.5), ('EUR', 'USD', 2.0), ('USD', 'GBP', 0.8), ('GBP', 'USD', 1.25)]
        self.assertIsNone(find_arbitrage(rates))

    def test_empty_rates_returns_none(self):
        'find_arbitrage([]) returns None.'
        self.assertIsNone(find_arbitrage([]))

    def test_two_currency_cycle_found(self):
        'A-B 0.5 and B-A 3.0 give a two-currency cycle with product 1.5, returned as a valid cycle.'
        rates = [('A', 'B', 0.5), ('B', 'A', 3.0)]
        self._assert_arbitrage_cycle(find_arbitrage(rates), rates)

    def test_self_rate_above_one_is_cycle(self):
        'A self-rate (USD, USD, 2.0) is the arbitrage cycle [USD, USD].'
        self.assertEqual(find_arbitrage([('USD', 'USD', 2.0)]), ['USD', 'USD'])

    def test_self_rate_exactly_one_is_not_arbitrage(self):
        'A self-rate (USD, USD, 1.0) with product exactly 1 gives None.'
        self.assertIsNone(find_arbitrage([('USD', 'USD', 1.0)]))

    def test_tolerance_just_below_is_not_arbitrage(self):
        'A self-rate of 1 + 5e-10 is not greater than 1 + 1e-9, so find_arbitrage returns None.'
        self.assertIsNone(find_arbitrage([('USD', 'USD', 1 + 5e-10)]))

    def test_tolerance_just_above_is_arbitrage(self):
        'A self-rate of 1 + 2e-9 is greater than 1 + 1e-9, so find_arbitrage returns [USD, USD].'
        self.assertEqual(find_arbitrage([('USD', 'USD', 1 + 2e-9)]), ['USD', 'USD'])

    def test_duplicate_highest_rate_used_for_arbitrage(self):
        'With A-B 0.5 and A-B 3.0 plus B-A 1.0, the highest A-B rate counts and a valid arbitrage cycle is returned.'
        rates = [('A', 'B', 0.5), ('A', 'B', 3.0), ('B', 'A', 1.0)]
        self._assert_arbitrage_cycle(find_arbitrage(rates), rates)

    def test_lower_duplicate_gives_no_arbitrage(self):
        'With only A-B 0.5 and B-A 1.0 (product 0.5) find_arbitrage returns None.'
        self.assertIsNone(find_arbitrage([('A', 'B', 0.5), ('B', 'A', 1.0)]))

    def test_single_rate_below_one_returns_none(self):
        'A single rate USD-EUR 0.9 has no cycle, so find_arbitrage returns None.'
        self.assertIsNone(find_arbitrage([('USD', 'EUR', 0.9)]))

    def test_nonpositive_rate_raises_valueerror_arbitrage(self):
        'A rate r equal to 0 or below 0 makes find_arbitrage raise ValueError.'
        for r in (0, -1.0):
            with self.subTest(r=r):
                with self.assertRaises(ValueError):
                    find_arbitrage([('USD', 'EUR', 0.9), ('EUR', 'USD', r)])


if __name__ == '__main__':
    unittest.main()
