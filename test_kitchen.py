import unittest

from kitchen import Dish, Kitchen
from bill import split_bill


def make_kitchen(stock=None):
    dishes = [
        Dish("pasta", 20, {"flour": 200}),
        Dish("soup", 5, {"flour": 50, "water": 10}),
        Dish("salad", 12, {"lettuce": 1}),
        Dish("bread", 30, {"flour": 60}),
    ]
    if stock is None:
        stock = {"flour": 1000, "water": 1000, "lettuce": 5}
    return Kitchen(dishes, stock)


class DishTest(unittest.TestCase):
    def test_dish_holds_fields(self):
        """A Dish object holds name, prep_minutes and ingredients exactly as given."""
        d = Dish("pasta", 20, {"flour": 200})
        self.assertEqual(d.name, "pasta")
        self.assertEqual(d.prep_minutes, 20)
        self.assertEqual(d.ingredients, {"flour": 200})


class QueueTest(unittest.TestCase):
    def test_queue_sorted_shortest_prep_first(self):
        """queue() lists orders sorted by prep_minutes, shortest first, as (table, dish_name, prep_minutes) tuples."""
        k = make_kitchen()
        k.place_order("T1", "pasta", 1)
        k.place_order("T2", "salad", 1)
        k.place_order("T3", "soup", 1)
        preps = [o[2] for o in k.queue()]
        self.assertEqual(preps, [5, 12, 20])

    def test_queue_entry_has_table_dish_and_prep(self):
        """A queued order is the tuple (table, dish_name, prep_minutes) given by the table and dish."""
        k = make_kitchen()
        k.place_order("T1", "soup", 1)
        self.assertEqual(k.queue(), [("T1", "soup", 5)])

    def test_each_place_order_adds_one_queue_entry(self):
        """Two place_order calls for the same dish give two queue entries."""
        k = make_kitchen()
        k.place_order("T1", "soup", 1)
        k.place_order("T2", "soup", 1)
        self.assertEqual(len(k.queue()), 2)


class StockTest(unittest.TestCase):
    def test_order_subtracts_quantity_times_amount(self):
        """Placing 2 portions of a dish needing 30 flour leaves 40 flour: a further 40 succeeds and a further 1 is refused."""
        dish = Dish("cake", 10, {"flour": 30})
        k = Kitchen([dish], {"flour": 100})
        k.place_order("T1", "cake", 2)
        k.place_order("T2", "cake", 1)
        with self.assertRaises(ValueError):
            k.place_order("T3", "cake", 1)

    def test_shared_ingredient_runs_down_across_dishes(self):
        """After pasta uses 60 of 100 flour, bread needing 50 flour is refused with ValueError."""
        dishes = [Dish("pasta", 20, {"flour": 60}), Dish("bread", 30, {"flour": 50})]
        k = Kitchen(dishes, {"flour": 100})
        k.place_order("T1", "pasta", 1)
        with self.assertRaises(ValueError):
            k.place_order("T2", "bread", 1)

    def test_order_needing_more_than_stock_is_refused(self):
        """An order needing 200 flour when only 100 is left raises ValueError."""
        dish = Dish("pasta", 20, {"flour": 200})
        k = Kitchen([dish], {"flour": 100})
        with self.assertRaises(ValueError):
            k.place_order("T1", "pasta", 1)

    def test_refused_order_changes_nothing(self):
        """After a refused order the queue is empty and the stock is unchanged: a dish needing exactly the 100 flour still succeeds."""
        dishes = [Dish("pasta", 20, {"flour": 200}), Dish("bread", 30, {"flour": 100})]
        k = Kitchen(dishes, {"flour": 100})
        with self.assertRaises(ValueError):
            k.place_order("T1", "pasta", 1)
        self.assertEqual(k.queue(), [])
        k.place_order("T2", "bread", 1)
        self.assertEqual(k.queue(), [("T2", "bread", 30)])

    def test_order_using_exactly_the_stock_is_allowed(self):
        """An order needing exactly the remaining stock (200 of 200 flour) is accepted."""
        dish = Dish("pasta", 20, {"flour": 200})
        k = Kitchen([dish], {"flour": 200})
        k.place_order("T1", "pasta", 1)
        self.assertEqual(len(k.queue()), 1)


class MenuTest(unittest.TestCase):
    def test_menu_lists_dishes_with_all_ingredients_in_stock(self):
        """menu() returns the names of dishes whose listed ingredients all have stock above zero."""
        k = make_kitchen()
        self.assertEqual(sorted(k.menu()), ["bread", "pasta", "salad", "soup"])

    def test_dish_with_no_stock_of_an_ingredient_is_not_on_menu(self):
        """A dish whose ingredient has zero stock from the start is missing from menu()."""
        dishes = [Dish("pasta", 20, {"flour": 200}), Dish("salad", 12, {"lettuce": 1})]
        k = Kitchen(dishes, {"flour": 500, "lettuce": 0})
        self.assertEqual(k.menu(), ["pasta"])

    def test_dish_removed_when_stock_reaches_zero(self):
        """After orders use all 200 flour of pasta, pasta is no longer in menu()."""
        dish = Dish("pasta", 20, {"flour": 200})
        k = Kitchen([dish], {"flour": 200})
        self.assertEqual(k.menu(), ["pasta"])
        k.place_order("T1", "pasta", 1)
        self.assertEqual(k.menu(), [])

    def test_dish_removed_when_any_listed_ingredient_is_out(self):
        """Pasta stays off menu() once its egg stock is 0, even though flour remains."""
        dishes = [Dish("pasta", 20, {"flour": 100, "egg": 1})]
        k = Kitchen(dishes, {"flour": 1000, "egg": 1})
        k.place_order("T1", "pasta", 1)
        self.assertEqual(k.menu(), [])

    def test_shared_ingredient_removes_all_dishes_using_it(self):
        """When flour runs out, every dish needing flour (pasta and bread) leaves menu(), and the flour-free salad stays."""
        dishes = [
            Dish("pasta", 20, {"flour": 100}),
            Dish("bread", 30, {"flour": 50}),
            Dish("salad", 12, {"lettuce": 1}),
        ]
        k = Kitchen(dishes, {"flour": 100, "lettuce": 5})
        k.place_order("T1", "pasta", 1)
        self.assertEqual(k.menu(), ["salad"])


class SplitBillTest(unittest.TestCase):
    def test_split_into_equal_shares(self):
        """split_bill(90, 3) returns [30, 30, 30]."""
        self.assertEqual(split_bill(90, 3), [30, 30, 30])

    def test_split_shares_sum_to_total(self):
        """split_bill(10, 4) returns 4 equal shares of 2.5 whose sum is 10."""
        shares = split_bill(10, 4)
        self.assertEqual(len(shares), 4)
        self.assertEqual(shares, [2.5, 2.5, 2.5, 2.5])
        self.assertAlmostEqual(sum(shares), 10)

    def test_single_person_pays_whole_bill(self):
        """split_bill(100, 1) returns [100], one share equal to the total."""
        self.assertEqual(split_bill(100, 1), [100])
