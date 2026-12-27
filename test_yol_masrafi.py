import unittest
from yol_masrafi import calculate_shares


class TestCalculateShares(unittest.TestCase):
    def test_single_passenger_full_route(self):
        '''Tek yolcu tum rotayi binip inerse toplam masrafi tamamen oder: total 100, rota (A,C) icin 100.0 doner.'''
        result = calculate_shares(100, ['A', 'B', 'C'], [10, 30], {'p1': ('A', 'C')})
        self.assertEqual(result['p1'], 100.0)

    def test_cost_proportional_to_segment_km(self):
        '''Bir yol parcasinin masrafi km oranina gore hesaplanir: total 100, mesafeler [10,30], sadece ilk parcayi giden yolcu 25.0 oder.'''
        result = calculate_shares(100, ['A', 'B', 'C'], [10, 30], {'p1': ('A', 'B')})
        self.assertEqual(result['p1'], 25.0)

    def test_segment_shared_only_by_people_aboard(self):
        '''Bir parcanin masrafi yalniz o parcada arabada olanlara bolunur: total 80, mesafeler [10,10,20], p1 (A,C) 30.0, p2 (B,D) 50.0 oder.'''
        passengers = {'p1': ('A', 'C'), 'p2': ('B', 'D')}
        result = calculate_shares(80, ['A', 'B', 'C', 'D'], [10, 10, 20], passengers)
        self.assertEqual(result['p1'], 30.0)
        self.assertEqual(result['p2'], 50.0)

    def test_passenger_sums_shares_of_all_segments(self):
        '''Yolcunun tutari bindigi tum parcalardaki paylarinin toplamidir: total 80, mesafeler [10,10,20], p1 (A,D) 70.0 oder.'''
        passengers = {'p1': ('A', 'D'), 'p2': ('B', 'C')}
        result = calculate_shares(80, ['A', 'B', 'C', 'D'], [10, 10, 20], passengers)
        self.assertEqual(result['p1'], 70.0)

    def test_equal_share_per_segment_not_by_km(self):
        '''Ayni parcada binen yolcular esit pay alir, km toplamlarina gore degil: total 80, p2 yalniz orta parcada (10.0) oder.'''
        passengers = {'p1': ('A', 'D'), 'p2': ('B', 'C')}
        result = calculate_shares(80, ['A', 'B', 'C', 'D'], [10, 10, 20], passengers)
        self.assertEqual(result['p2'], 10.0)

    def test_empty_segment_cost_is_not_paid(self):
        '''Kimsenin olmadigi yol parcasinin masrafi kimse tarafindan odenmez: total 90, p1 (A,B) 30.0 ve p2 (C,D) 30.0 oder, toplam 60.'''
        passengers = {'p1': ('A', 'B'), 'p2': ('C', 'D')}
        result = calculate_shares(90, ['A', 'B', 'C', 'D'], [10, 10, 10], passengers)
        self.assertEqual(result['p1'], 30.0)
        self.assertEqual(result['p2'], 30.0)
        self.assertAlmostEqual(sum(result.values()), 60.0, places=2)

    def test_amounts_rounded_to_two_decimals_per_person(self):
        '''Her kisinin toplam payi ayri ayri 2 ondaliga yuvarlanir: total 100, 3 kisi (A,C) her biri 33.33 oder, toplam 99.99 olabilir.'''
        passengers = {'p1': ('A', 'C'), 'p2': ('A', 'C'), 'p3': ('A', 'C')}
        result = calculate_shares(100, ['A', 'B', 'C'], [1, 1], passengers)
        self.assertEqual(result['p1'], 33.33)
        self.assertEqual(result['p2'], 33.33)
        self.assertEqual(result['p3'], 33.33)

    def test_returns_dict_keyed_by_passenger_name(self):
        '''Donus degeri her yolcu adini tutari ile eslestiren bir dict'tir: p1 ve p2 anahtarlari bulunur.'''
        passengers = {'p1': ('A', 'B'), 'p2': ('B', 'C')}
        result = calculate_shares(100, ['A', 'B', 'C'], [10, 10], passengers)
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result), {'p1', 'p2'})

    def test_adjacent_stops_ride_is_accepted(self):
        '''Bir durak arasi binis-inis kabul edilir: total 100, mesafeler [25,75], (B,C) yolcusu 75.0 oder.'''
        result = calculate_shares(100, ['A', 'B', 'C'], [25, 75], {'p1': ('B', 'C')})
        self.assertEqual(result['p1'], 75.0)

    def test_boarding_stop_not_on_route_raises(self):
        '''Rotada olmayan bir binis duragi ValueError firlatir.'''
        with self.assertRaises(ValueError):
            calculate_shares(100, ['A', 'B', 'C'], [10, 30], {'p1': ('X', 'C')})

    def test_alighting_stop_not_on_route_raises(self):
        '''Rotada olmayan bir inis duragi ValueError firlatir.'''
        with self.assertRaises(ValueError):
            calculate_shares(100, ['A', 'B', 'C'], [10, 30], {'p1': ('A', 'X')})

    def test_alighting_before_boarding_raises(self):
        '''Inis duragi binis durağindan once ise ValueError firlatir: (C,A) icin.'''
        with self.assertRaises(ValueError):
            calculate_shares(100, ['A', 'B', 'C'], [10, 30], {'p1': ('C', 'A')})

    def test_alighting_equal_to_boarding_raises(self):
        '''Inis duragi binis durağina esit ise ValueError firlatir: (B,B) icin, inis binisten sonra olmalidir.'''
        with self.assertRaises(ValueError):
            calculate_shares(100, ['A', 'B', 'C'], [10, 30], {'p1': ('B', 'B')})
