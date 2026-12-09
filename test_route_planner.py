import unittest

from route_planner import RoutePlanner


class RoadNetworkTests(unittest.TestCase):
    def test_add_road_is_two_way(self):
        """Eklenen yol çift yönlüdür: A-B yolu her iki yönde de (['A','B'], 3) rotasını verir."""
        p = RoutePlanner()
        p.add_road('A', 'B', 3)
        self.assertEqual(p.shortest_route('A', 'B'), (['A', 'B'], 3))
        self.assertEqual(p.shortest_route('B', 'A'), (['B', 'A'], 3))

    def test_non_positive_distance_rejected(self):
        """Mesafe 0 ve negatif sayılarda ValueError fırlatır; 0.01 (sıfırın hemen üstü) kabul edilir ve rotada 0.01 olarak görünür."""
        p = RoutePlanner()
        with self.assertRaises(ValueError):
            p.add_road('A', 'B', 0)
        with self.assertRaises(ValueError):
            p.add_road('A', 'B', -2)
        p.add_road('A', 'B', 0.01)
        self.assertEqual(p.shortest_route('A', 'B'), (['A', 'B'], 0.01))


class ShortestRouteTests(unittest.TestCase):
    def test_shortest_route_picks_smaller_total(self):
        """A'dan C'ye iki yol varsa toplam mesafesi küçük olan (['A','B','C'], 2) döner, doğrudan A-C (5) yolu değil."""
        p = RoutePlanner()
        p.add_road('A', 'B', 1)
        p.add_road('B', 'C', 1)
        p.add_road('A', 'C', 5)
        self.assertEqual(p.shortest_route('A', 'C'), (['A', 'B', 'C'], 2))

    def test_no_route_returns_none(self):
        """Iki şehir arasında yol yoksa shortest_route None döner."""
        p = RoutePlanner()
        p.add_road('A', 'B', 1)
        p.add_road('C', 'D', 1)
        self.assertIsNone(p.shortest_route('A', 'C'))

    def test_unknown_city_raises_key_error(self):
        """Bilinmeyen başlangıç veya bitiş şehri için shortest_route KeyError fırlatır."""
        p = RoutePlanner()
        p.add_road('A', 'B', 1)
        with self.assertRaises(KeyError):
            p.shortest_route('A', 'X')
        with self.assertRaises(KeyError):
            p.shortest_route('X', 'A')


class CloseRoadTests(unittest.TestCase):
    def test_closed_road_not_used(self):
        """Kapatılan A-B yolu sonraki rota hesaplarında kullanılmaz; A'dan C'ye rota (['A','C'], 5) olur."""
        p = RoutePlanner()
        p.add_road('A', 'B', 1)
        p.add_road('B', 'C', 1)
        p.add_road('A', 'C', 5)
        p.close_road('A', 'B')
        self.assertEqual(p.shortest_route('A', 'C'), (['A', 'C'], 5))

    def test_closing_only_road_gives_none(self):
        """Tek yol kapatılınca iki şehir arasında rota kalmaz ve shortest_route None döner."""
        p = RoutePlanner()
        p.add_road('A', 'B', 1)
        p.close_road('A', 'B')
        self.assertIsNone(p.shortest_route('A', 'B'))


class ReachableWithinTests(unittest.TestCase):
    def test_reachable_within_inclusive_excludes_origin(self):
        """max_distance sınırında olan şehir dahildir (<=); başlangıç şehri listede yer almaz. A-B 2, A-C 3, C-D 1 ile reachable_within('A', 3) == ['B', 'C']."""
        p = RoutePlanner()
        p.add_road('A', 'B', 2)
        p.add_road('A', 'C', 3)
        p.add_road('C', 'D', 1)
        self.assertEqual(p.reachable_within('A', 3), ['B', 'C'])

    def test_reachable_sorted_by_name(self):
        """reachable_within sonucu şehir adına göre sıralıdır: A-Z 1, A-M 2, A-B 3 için ['B', 'M', 'Z']."""
        p = RoutePlanner()
        p.add_road('A', 'Z', 1)
        p.add_road('A', 'M', 2)
        p.add_road('A', 'B', 3)
        self.assertEqual(p.reachable_within('A', 3), ['B', 'M', 'Z'])

    def test_reachable_uses_shortest_route_distance(self):
        """Mesafe doğrudan yol değil en kısa rota toplamıyla ölçülür: A-B 1, B-C 1, A-C 10 için reachable_within('A', 2) C'yi içerir."""
        p = RoutePlanner()
        p.add_road('A', 'B', 1)
        p.add_road('B', 'C', 1)
        p.add_road('A', 'C', 10)
        self.assertEqual(p.reachable_within('A', 2), ['B', 'C'])

    def test_reachable_respects_closed_road(self):
        """Kapalı yol reachable_within hesabında kullanılmaz: B-C kapatılınca reachable_within('A', 5) == ['B']."""
        p = RoutePlanner()
        p.add_road('A', 'B', 1)
        p.add_road('B', 'C', 1)
        p.close_road('B', 'C')
        self.assertEqual(p.reachable_within('A', 5), ['B'])

    def test_reachable_unknown_city_raises_key_error(self):
        """Bilinmeyen şehir için reachable_within KeyError fırlatır."""
        p = RoutePlanner()
        p.add_road('A', 'B', 1)
        with self.assertRaises(KeyError):
            p.reachable_within('X', 5)


if __name__ == '__main__':
    unittest.main()
