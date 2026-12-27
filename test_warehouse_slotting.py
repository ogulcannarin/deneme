import unittest
from datetime import date
from warehouse_slotting import Product, Shelf, place, pick_order


def make_product(pid, weight, volume, expiry):
    return Product(pid, weight, volume, expiry)


class PlacementTests(unittest.TestCase):
    def test_place_returns_shelf_holding_product(self):
        """place, ürünü koyduğu Shelf nesnesini döndürür ve ürün o rafın products listesindedir."""
        shelf = Shelf("A", 10, 10)
        p = make_product("p1", 2, 2, date(2025, 1, 1))
        result = place(p, [shelf])
        self.assertIs(result, shelf)
        self.assertIn(p, shelf.products)

    def test_place_updates_totals(self):
        """Ağırlıkları 2 ve 3, hacimleri 1 ve 4 olan iki ürün aynı rafa konunca total_weight 5, total_volume 5 olur."""
        shelf = Shelf("A", 10, 10)
        place(make_product("p1", 2, 1, date(2025, 1, 1)), [shelf])
        place(make_product("p2", 3, 4, date(2025, 1, 2)), [shelf])
        self.assertEqual(shelf.total_weight, 5)
        self.assertEqual(shelf.total_volume, 5)

    def test_first_fitting_shelf_in_list_chosen(self):
        """Raflar [limit 3, limit 10, limit 10] sırasındayken ağırlığı 5 olan ürün listedeki ilk sığan raf olan ikinci rafa gider."""
        s1 = Shelf("S1", 3, 100)
        s2 = Shelf("S2", 10, 100)
        s3 = Shelf("S3", 10, 100)
        chosen = place(make_product("p1", 5, 1, date(2025, 1, 1)), [s1, s2, s3])
        self.assertIs(chosen, s2)
        self.assertEqual(s1.products, [])

    def test_placements_accumulate_on_shelf(self):
        """Aynı rafta ağırlık 5 ürünün ardından gelen ağırlık 6 ürün (limit 10) toplam 11 olacağından sonraki rafa gider."""
        s1 = Shelf("S1", 10, 100)
        s2 = Shelf("S2", 10, 100)
        place(make_product("p1", 5, 1, date(2025, 1, 1)), [s1, s2])
        chosen = place(make_product("p2", 6, 1, date(2025, 1, 1)), [s1, s2])
        self.assertIs(chosen, s2)
        self.assertEqual(s1.total_weight, 5)
        self.assertEqual(s2.total_weight, 6)

    def test_weight_exactly_at_limit_accepted(self):
        """Ağırlığı 4 ve 6 olan ürünler limit 10 olan rafa sığar; rafın total_weight değeri 10 olur."""
        shelf = Shelf("A", 10, 100)
        place(make_product("p1", 4, 1, date(2025, 1, 1)), [shelf])
        place(make_product("p2", 6, 1, date(2025, 1, 1)), [shelf])
        self.assertEqual(shelf.total_weight, 10)

    def test_weight_over_limit_rejected(self):
        """Ağırlığı 4 olan raf (limit 10) üzerine ağırlığı 7 ürün ValueError fırlatır ve raf ağırlığı 4 kalır."""
        shelf = Shelf("A", 10, 100)
        place(make_product("p1", 4, 1, date(2025, 1, 1)), [shelf])
        with self.assertRaises(ValueError):
            place(make_product("p2", 7, 1, date(2025, 1, 1)), [shelf])
        self.assertEqual(shelf.total_weight, 4)

    def test_volume_exactly_at_limit_accepted(self):
        """Hacimleri 2 ve 3 olan ürünler hacim limiti 5 olan rafa sığar; rafın total_volume değeri 5 olur."""
        shelf = Shelf("A", 100, 5)
        place(make_product("p1", 1, 2, date(2025, 1, 1)), [shelf])
        place(make_product("p2", 1, 3, date(2025, 1, 1)), [shelf])
        self.assertEqual(shelf.total_volume, 5)

    def test_volume_over_limit_moves_to_next_shelf(self):
        """Hacmi 2 olan raf (hacim limiti 5) üzerine hacmi 4 ürün, listedeki sonraki rafa gider."""
        s1 = Shelf("S1", 100, 5)
        s2 = Shelf("S2", 100, 5)
        place(make_product("p1", 1, 2, date(2025, 1, 1)), [s1, s2])
        chosen = place(make_product("p2", 1, 4, date(2025, 1, 1)), [s1, s2])
        self.assertIs(chosen, s2)
        self.assertEqual(s1.total_volume, 2)

    def test_volume_over_limit_on_single_shelf_rejected(self):
        """Hacmi 2 olan raf (hacim limiti 5) ve başka raf olmayan durumda hacmi 4 ürün ValueError fırlatır."""
        shelf = Shelf("A", 100, 5)
        place(make_product("p1", 1, 2, date(2025, 1, 1)), [shelf])
        with self.assertRaises(ValueError):
            place(make_product("p2", 1, 4, date(2025, 1, 1)), [shelf])

    def test_no_shelf_fits_raises_value_error(self):
        """Ağırlığı hiçbir rafın taşıma sınırına sığmayan ürün (ağırlık 5, limitler 3 ve 4) ValueError fırlatır."""
        shelves = [Shelf("A", 3, 100), Shelf("B", 4, 100)]
        with self.assertRaises(ValueError):
            place(make_product("p1", 5, 1, date(2025, 1, 1)), shelves)


class PickOrderTests(unittest.TestCase):
    def build(self):
        s_b = Shelf("B", 100, 100)
        s_a = Shelf("A", 100, 100)
        place(make_product("p1", 1, 1, date(2025, 3, 1)), [s_b])
        place(make_product("p2", 1, 1, date(2025, 1, 1)), [s_a])
        place(make_product("p3", 1, 1, date(2025, 2, 1)), [s_b])
        return [s_b, s_a]

    def test_pick_takes_earliest_expiry_first(self):
        """pick_order(raflar, 2) bir demet (ürünler, raflar) döndürür; ürünler son kullanma tarihi en erken olan iki ürün, p2 sonra p3 sırasıyla."""
        shelves = self.build()
        products, _ = pick_order(shelves, 2)
        self.assertEqual([p.product_id for p in products], ["p2", "p3"])

    def test_pick_returns_shelves_sorted_by_id(self):
        """pick_order döndürdüğü demetin ikinci elemanı, alınan ürünlerin rafları olup shelf_id artan sırada (A, sonra B) olur."""
        shelves = self.build()
        _, picked_shelves = pick_order(shelves, 2)
        self.assertEqual([s.shelf_id for s in picked_shelves], ["A", "B"])

    def test_pick_removes_taken_products_from_shelves(self):
        "pick_order(shelves, quantity) takes a list of shelves and an int, removes the picked products (earliest expiry first) from each shelf's products list, and updates its total_weight attribute."
        shelves = self.build()
        pick_order(shelves, 2)
        remaining = [p.product_id for s in shelves for p in s.products]
        self.assertEqual(remaining, ["p1"])
        self.assertEqual(shelves[0].total_weight, 1)

    def test_pick_returns_only_shelves_involved(self):
        """pick_order(raflar, 1) yalnızca A rafındaki p2'yi alır; döndürülen demetin ikinci elemanı yalnızca A rafını içerir."""
        shelves = self.build()
        _, picked_shelves = pick_order(shelves, 1)
        self.assertEqual([s.shelf_id for s in picked_shelves], ["A"])

    def test_pick_quantity_one_returns_earliest(self):
        """pick_order(raflar, 1) demetin ilk elemanında tam bir ürün, son kullanma tarihi en erken olan p2'yi içerir."""
        shelves = self.build()
        products, _ = pick_order(shelves, 1)
        self.assertEqual([p.product_id for p in products], ["p2"])

    def test_pick_quantity_exceeding_stock_raises(self):
        "pick_order(shelves, quantity) raises ValueError when quantity exceeds the total number of products across shelves' products lists, and leaves those lists unchanged."
        shelves = self.build()
        with self.assertRaises(ValueError):
            pick_order(shelves, 4)
        remaining = [p.product_id for s in shelves for p in s.products]
        self.assertEqual(len(remaining), 3)

    def test_pick_exact_stock_allowed(self):
        """Stok 3 iken pick_order(raflar, 3) demet (ürünler, raflar) döndürür; ürünler [p2, p3, p1] sırasında ve tüm raflar boş kalır."""
        shelves = self.build()
        products, _ = pick_order(shelves, 3)
        self.assertEqual([p.product_id for p in products], ["p2", "p3", "p1"])
        self.assertEqual([p for s in shelves for p in s.products], [])

    def test_pick_sorts_three_shelves_by_id(self):
        """Raflar C, A, B sırasında verilip her birinde bir ürün varken pick_order(raflar, 3) ikinci eleman olarak A, B, C (shelf_id artan) döndürür."""
        s_c = Shelf("C", 100, 100)
        s_a = Shelf("A", 100, 100)
        s_b = Shelf("B", 100, 100)
        place(make_product("p1", 1, 1, date(2025, 1, 3)), [s_c])
        place(make_product("p2", 1, 1, date(2025, 1, 1)), [s_a])
        place(make_product("p3", 1, 1, date(2025, 1, 2)), [s_b])
        _, picked_shelves = pick_order([s_c, s_a, s_b], 3)
        self.assertEqual([s.shelf_id for s in picked_shelves], ["A", "B", "C"])

    def test_pick_sorts_shelves_by_id_not_weight(self):
        """Raflar B, A sırasında verilir; A'da ağırlığı 1 ve 5 olan iki ürün, B'de ağırlığı 1 ve 1 olan iki ürün vardır; pick_order(raflar, 2) ikinci eleman olarak A, B (shelf_id artan) döndürür."""
        s_a = Shelf("A", 100, 100)
        s_b = Shelf("B", 100, 100)
        place(make_product("pa1", 1, 1, date(2025, 1, 1)), [s_a])
        place(make_product("pa2", 5, 1, date(2025, 1, 10)), [s_a])
        place(make_product("pb1", 1, 1, date(2025, 1, 2)), [s_b])
        place(make_product("pb2", 1, 1, date(2025, 1, 20)), [s_b])
        products, picked_shelves = pick_order([s_b, s_a], 2)
        self.assertEqual([p.product_id for p in products], ["pa1", "pb1"])
        self.assertEqual([s.shelf_id for s in picked_shelves], ["A", "B"])
