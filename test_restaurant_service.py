import unittest
from decimal import Decimal
from restaurant_service import Menu, Kitchen, split_bill


def make_menu():
    m = Menu()
    m.add_dish('Pasta', 10, {'flour': 200})
    m.add_dish('Salad', 5, {'lettuce': 100})
    m.add_dish('Pizza', 20, {'flour': 300, 'cheese': 50})
    return m


class MenuTests(unittest.TestCase):
    def test_add_dish_records_name_prep_and_ingredients_in_menu_order(self):
        """Menu.names() lists the dishes added with add_dish in insertion order."""
        m = make_menu()
        self.assertEqual(m.names(), ['Pasta', 'Salad', 'Pizza'])

    def test_zero_stock_removes_dish_and_returns_its_name(self):
        """remove_out_of_stock with an ingredient at 0 removes the dishes needing it and returns their names in menu order."""
        m = make_menu()
        removed = m.remove_out_of_stock({'flour': 0, 'lettuce': 100, 'cheese': 50})
        self.assertEqual(removed, ['Pasta', 'Pizza'])
        self.assertEqual(m.names(), ['Salad'])

    def test_missing_ingredient_removes_dish(self):
        """An ingredient absent from the stock mapping counts as out of stock and removes its dish."""
        m = make_menu()
        removed = m.remove_out_of_stock({'flour': 500, 'cheese': 50})
        self.assertEqual(removed, ['Salad'])
        self.assertEqual(m.names(), ['Pasta', 'Pizza'])

    def test_stock_of_one_keeps_dish(self):
        """An ingredient with remaining stock 1 is not out of stock, so its dish stays on the menu."""
        m = make_menu()
        removed = m.remove_out_of_stock({'flour': 1, 'lettuce': 1, 'cheese': 1})
        self.assertEqual(removed, [])
        self.assertEqual(m.names(), ['Pasta', 'Salad', 'Pizza'])

    def test_dish_removed_when_any_ingredient_out(self):
        """A dish with several ingredients is removed when any one of them is at zero, even if the others are stocked."""
        m = make_menu()
        removed = m.remove_out_of_stock({'flour': 500, 'cheese': 0, 'lettuce': 100})
        self.assertEqual(removed, ['Pizza'])
        self.assertEqual(m.names(), ['Pasta', 'Salad'])

    def test_no_removal_returns_empty_list(self):
        """When every listed ingredient has stock, remove_out_of_stock returns an empty list and leaves the menu unchanged."""
        m = make_menu()
        removed = m.remove_out_of_stock({'flour': 500, 'lettuce': 100, 'cheese': 50})
        self.assertEqual(removed, [])
        self.assertEqual(m.names(), ['Pasta', 'Salad', 'Pizza'])

    def test_depleted_shared_ingredient_removes_both_dishes(self):
        """After orders drain the shared flour to zero, both flour dishes are removed from the menu."""
        m = Menu()
        m.add_dish('Pasta', 10, {'flour': 200})
        m.add_dish('Pizza', 20, {'flour': 300})
        k = Kitchen(m, {'flour': 400})
        k.submit(1, 'Pasta')
        k.submit(2, 'Pasta')
        removed = m.remove_out_of_stock(k.stock)
        self.assertEqual(removed, ['Pasta', 'Pizza'])
        self.assertEqual(m.names(), [])


class KitchenTests(unittest.TestCase):
    def test_queue_records_table_dish_and_menu_prep_time(self):
        """forward_queue gives a (table, dish, prep_minutes) tuple with prep_minutes taken from the menu."""
        m = make_menu()
        k = Kitchen(m, {'flour': 500, 'lettuce': 100, 'cheese': 50})
        k.submit(7, 'Pizza')
        self.assertEqual(k.forward_queue(), [(7, 'Pizza', 20)])

    def test_empty_queue_gives_empty_list(self):
        """forward_queue returns an empty list when no order was submitted."""
        k = Kitchen(make_menu(), {'flour': 500})
        self.assertEqual(k.forward_queue(), [])

    def test_queue_sorted_shortest_prep_first(self):
        """forward_queue sorts the orders by preparation time, shortest first."""
        k = Kitchen(make_menu(), {'flour': 5000, 'lettuce': 1000, 'cheese': 500})
        k.submit(1, 'Pizza')
        k.submit(2, 'Pasta')
        k.submit(3, 'Salad')
        self.assertEqual(
            k.forward_queue(),
            [(3, 'Salad', 5), (2, 'Pasta', 10), (1, 'Pizza', 20)])

    def test_equal_prep_keeps_submission_order(self):
        """Orders with the same preparation time appear in the order they were submitted."""
        k = Kitchen(make_menu(), {'flour': 5000, 'lettuce': 1000, 'cheese': 500})
        k.submit(4, 'Salad')
        k.submit(9, 'Salad')
        k.submit(2, 'Pasta')
        k.submit(5, 'Salad')
        self.assertEqual(
            k.forward_queue(),
            [(4, 'Salad', 5), (9, 'Salad', 5), (5, 'Salad', 5), (2, 'Pasta', 10)])

    def test_submit_subtracts_each_ingredient_amount(self):
        """Submitting a Pizza reduces flour by 300 and cheese by 50 in the kitchen stock."""
        k = Kitchen(make_menu(), {'flour': 500, 'lettuce': 100, 'cheese': 50})
        k.submit(1, 'Pizza')
        self.assertEqual(k.stock['flour'], 200)
        self.assertEqual(k.stock['cheese'], 0)
        self.assertEqual(k.stock['lettuce'], 100)

    def test_submit_subtracts_from_shared_ingredient(self):
        """Two Pasta orders from flour 500 (200 each) leave flour at 100."""
        k = Kitchen(make_menu(), {'flour': 500})
        k.submit(1, 'Pasta')
        k.submit(2, 'Pasta')
        self.assertEqual(k.stock['flour'], 100)

    def test_repeated_dish_both_in_queue(self):
        """Each submitted order is a separate queue entry, even for the same dish."""
        k = Kitchen(make_menu(), {'flour': 500})
        k.submit(1, 'Pasta')
        k.submit(1, 'Pasta')
        self.assertEqual(k.forward_queue(), [(1, 'Pasta', 10), (1, 'Pasta', 10)])


class SplitBillTests(unittest.TestCase):
    def test_split_equal_shares_for_three_people(self):
        """split_bill(10.00, 3) gives 3.34 to the first person and 3.33 to each of the others."""
        self.assertEqual(
            split_bill(Decimal('10.00'), 3),
            [Decimal('3.34'), Decimal('3.33'), Decimal('3.33')])

    def test_split_even_division(self):
        """split_bill(100.00, 4) gives four equal shares of 25.00."""
        self.assertEqual(split_bill(Decimal('100.00'), 4), [Decimal('25.00')] * 4)

    def test_split_one_person_gets_whole_bill(self):
        """split_bill with one person returns the whole total as the only share."""
        self.assertEqual(split_bill(Decimal('10.00'), 1), [Decimal('10.00')])

    def test_split_cent_remainder_to_first_people(self):
        """split_bill(0.01, 2) gives the single cent to the first person."""
        self.assertEqual(split_bill(Decimal('0.01'), 2), [Decimal('0.01'), Decimal('0.00')])

    def test_split_seven_people_with_remainder_cents(self):
        """split_bill(100.00, 7) gives four shares of 14.29 followed by three of 14.28."""
        expected = [Decimal('14.29')] * 4 + [Decimal('14.28')] * 3
        self.assertEqual(split_bill(Decimal('100.00'), 7), expected)

    def test_split_shares_sum_exactly_to_total(self):
        """The shares from split_bill add up exactly to the table total for 7 people."""
        shares = split_bill(Decimal('100.00'), 7)
        self.assertEqual(sum(shares, Decimal('0')), Decimal('100.00'))

    def test_split_amounts_have_two_decimal_places(self):
        """Each share from split_bill is rounded to exactly two decimal places."""
        for share in split_bill(Decimal('100.00'), 7):
            self.assertEqual(share, share.quantize(Decimal('0.01')))

    def test_split_cent_remainder_first_people_get_extra_cent(self):
        """split_bill(0.05, 3) gives 0.02, 0.02, 0.01: the first persons get the extra cents, and the sum is 0.05."""
        shares = split_bill(Decimal('0.05'), 3)
        self.assertEqual(shares, [Decimal('0.02'), Decimal('0.02'), Decimal('0.01')])
