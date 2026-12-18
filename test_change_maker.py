import itertools
import unittest

from change_maker import make_change, Till


def brute_change(amount, stock):
    denoms = sorted(stock, reverse=True)
    ranges = [range(stock[d] + 1) for d in denoms]
    best = None
    for combo in itertools.product(*ranges):
        if sum(d * k for d, k in zip(denoms, combo)) != amount:
            continue
        key = (-sum(combo), combo)
        if best is None or key > best:
            best = key
    if best is None:
        return None
    return {d: k for d, k in zip(denoms, best[1]) if k > 0}


class MakeChangeTests(unittest.TestCase):
    def test_tie_prefers_larger_denominations(self):
        'Stock {6: 2, 5: 2, 4: 2} and amount 10 give {6: 1, 4: 1}: among equal minimal coin counts the larger denominations win.'
        self.assertEqual(make_change(10, {6: 2, 5: 2, 4: 2}), {6: 1, 4: 1})

    def test_fewest_coins_not_greedy(self):
        'Stock {4: 5, 3: 5, 1: 5} and amount 6 give {3: 2}, the fewest coins, not the greedy 4+1+1.'
        self.assertEqual(make_change(6, {4: 5, 3: 5, 1: 5}), {3: 2})

    def test_respects_stock_counts(self):
        'Stock {5: 1, 1: 10} and amount 7 give {5: 1, 1: 2}: a count never exceeds the stock count.'
        self.assertEqual(make_change(7, {5: 1, 1: 10}), {5: 1, 1: 2})

    def test_result_sums_to_amount_within_stock(self):
        'For several stocks and amounts the result is not None, sums exactly to amount and each count is at most the stock count.'
        cases = [({7: 2, 3: 3, 2: 2, 1: 3}, 17), ({5: 1, 1: 10}, 9), ({50: 3, 20: 4, 10: 2, 5: 1, 1: 5}, 133)]
        for stock, amount in cases:
            result = make_change(amount, stock)
            self.assertIsNotNone(result)
            self.assertEqual(sum(d * k for d, k in result.items()), amount)
            for d, k in result.items():
                self.assertLessEqual(k, stock[d])

    def test_only_positive_counts_returned(self):
        'make_change(5, {5: 1, 1: 10}) returns {5: 1}; the denomination 1 with count 0 is not a key.'
        result = make_change(5, {5: 1, 1: 10})
        self.assertEqual(result, {5: 1})
        self.assertNotIn(1, result)

    def test_zero_amount_gives_empty_dict(self):
        'make_change(0, {5: 1}) returns the empty dict {}.'
        self.assertEqual(make_change(0, {5: 1}), {})

    def test_zero_amount_with_empty_stock_gives_empty_dict(self):
        'make_change(0, {}) returns the empty dict {}.'
        self.assertEqual(make_change(0, {}), {})

    def test_impossible_amount_gives_none(self):
        'make_change(3, {5: 1}) returns None because no combination sums to 3.'
        self.assertIsNone(make_change(3, {5: 1}))

    def test_total_below_amount_gives_none(self):
        'make_change(11, {5: 2}) returns None because the total stock 10 is below 11.'
        self.assertIsNone(make_change(11, {5: 2}))

    def test_exact_total_of_stock_allowed(self):
        'make_change(11, {5: 2, 1: 1}) returns {5: 2, 1: 1}: using exactly the whole stock is allowed.'
        self.assertEqual(make_change(11, {5: 2, 1: 1}), {5: 2, 1: 1})

    def test_zero_count_accepted(self):
        'make_change(3, {5: 0, 1: 3}) returns {1: 3}: a count of 0 is a valid stock entry.'
        self.assertEqual(make_change(3, {5: 0, 1: 3}), {1: 3})

    def test_matches_brute_force_minimal_and_tie(self):
        'For several small stocks and every amount up to the total plus one, make_change equals the brute-force minimal-coin, larger-denomination-preferring answer.'
        stocks = [{7: 2, 3: 3, 2: 2, 1: 3}, {6: 2, 5: 2, 4: 2}, {5: 1, 1: 10}, {4: 3, 3: 2, 1: 4}]
        for stock in stocks:
            total = sum(d * k for d, k in stock.items())
            for amount in range(0, total + 2):
                self.assertEqual(make_change(amount, stock), brute_change(amount, stock), (stock, amount))

    def test_negative_amount_raises(self):
        'make_change(-1, {5: 1}) raises ValueError.'
        with self.assertRaises(ValueError):
            make_change(-1, {5: 1})

    def test_zero_denomination_raises(self):
        'make_change(3, {0: 1}) raises ValueError because a denomination must be a positive integer.'
        with self.assertRaises(ValueError):
            make_change(3, {0: 1})

    def test_negative_denomination_raises(self):
        'make_change(3, {-5: 1}) raises ValueError because a denomination must be a positive integer.'
        with self.assertRaises(ValueError):
            make_change(3, {-5: 1})

    def test_negative_count_raises(self):
        'make_change(3, {5: -1}) raises ValueError because a count must be non-negative.'
        with self.assertRaises(ValueError):
            make_change(3, {5: -1})

    def test_thousands_amount_is_handled(self):
        'make_change(3000, stock) with stock counts in the tens and hundreds returns a result that sums to 3000 within the stock counts.'
        stock = {500: 10, 200: 10, 100: 10, 50: 10, 20: 10, 10: 10, 5: 10, 1: 100}
        result = make_change(3000, stock)
        self.assertIsNotNone(result)
        self.assertEqual(sum(d * k for d, k in result.items()), 3000)
        for d, k in result.items():
            self.assertLessEqual(k, stock[d])


class TillTests(unittest.TestCase):
    def test_till_init_zero_denomination_raises(self):
        'Till({0: 1}) raises ValueError because a denomination must be a positive integer.'
        with self.assertRaises(ValueError):
            Till({0: 1})

    def test_till_init_negative_count_raises(self):
        'Till({5: -1}) raises ValueError because a count must be non-negative.'
        with self.assertRaises(ValueError):
            Till({5: -1})

    def test_till_init_copies_input(self):
        'After Till(d) and d[5] = 0, till.stock() still returns {5: 2}: the till keeps its own copy.'
        d = {5: 2}
        till = Till(d)
        d[5] = 0
        self.assertEqual(till.stock(), {5: 2})

    def test_pay_returns_change_and_deducts_it(self):
        'Till({5: 2, 1: 5}).pay(7, {10: 1}) returns {1: 3} and afterwards stock() is {5: 2, 1: 2, 10: 1}.'
        till = Till({5: 2, 1: 5})
        self.assertEqual(till.pay(7, {10: 1}), {1: 3})
        self.assertEqual(till.stock(), {5: 2, 1: 2, 10: 1})

    def test_pay_adds_given_coins_before_change(self):
        'Till({}).pay(5, {5: 2}) returns {5: 1}: the given 5s are added first, so change 5 is made; afterwards stock() is {5: 1}.'
        till = Till({})
        self.assertEqual(till.pay(5, {5: 2}), {5: 1})
        self.assertEqual(till.stock(), {5: 1})

    def test_pay_exact_amount_returns_empty_dict(self):
        'Till({1: 1}).pay(5, {5: 1}) returns {} and afterwards stock() is {1: 1, 5: 1}.'
        till = Till({1: 1})
        self.assertEqual(till.pay(5, {5: 1}), {})
        self.assertEqual(till.stock(), {1: 1, 5: 1})

    def test_pay_change_tie_prefers_larger_denominations(self):
        'Till({6: 2, 5: 2, 4: 2}).pay(1, {11: 1}) returns change 10 as {6: 1, 4: 1}.'
        till = Till({6: 2, 5: 2, 4: 2})
        self.assertEqual(till.pay(1, {11: 1}), {6: 1, 4: 1})

    def test_pay_less_than_price_raises_and_leaves_till_unchanged(self):
        'Till({5: 1}).pay(10, {5: 1}) raises ValueError and stock() stays {5: 1}, the given coin is not added.'
        till = Till({5: 1})
        with self.assertRaises(ValueError):
            till.pay(10, {5: 1})
        self.assertEqual(till.stock(), {5: 1})

    def test_pay_change_impossible_raises_and_leaves_till_unchanged(self):
        'Till({5: 1}).pay(3, {5: 1}) raises ValueError because change 2 is impossible, and stock() stays {5: 1}.'
        till = Till({5: 1})
        with self.assertRaises(ValueError):
            till.pay(3, {5: 1})
        self.assertEqual(till.stock(), {5: 1})

    def test_stock_omits_zero_counts(self):
        'Till({5: 0, 1: 2}).stock() returns {1: 2}: denominations with count 0 are omitted.'
        self.assertEqual(Till({5: 0, 1: 2}).stock(), {1: 2})

    def test_stock_returns_copy(self):
        'Changing the dict returned by stock() does not change the till: a later stock() still returns {1: 2}.'
        till = Till({1: 2})
        s = till.stock()
        s[1] = 99
        self.assertEqual(till.stock(), {1: 2})


if __name__ == '__main__':
    unittest.main()
