import unittest
from courier_routing import Delivery, plan_routes, find_late, replan

DEPOT = (0.0, 0.0)


def stop(sid, lat, lon, prio, deadline, courier):
    return Delivery(id=sid, latitude=lat, longitude=lon, priority=prio, deadline=deadline, courier=courier)


class PlanRoutesTest(unittest.TestCase):
    def test_plan_routes_assigns_each_stop_to_its_courier(self):
        '''Her durak yalnizca kendi kuryesinin rotasinda yer alir; rota durak id listesidir (c1: A,C; c2: B).'''
        stops = [stop('A', 0.01, 0, 1, 100, 'c1'), stop('B', 0.02, 0, 1, 100, 'c2'), stop('C', 0.03, 0, 1, 100, 'c1')]
        routes = plan_routes(['c1', 'c2'], stops, DEPOT)
        self.assertEqual(sorted(routes['c1']), ['A', 'C'])
        self.assertEqual(routes['c2'], ['B'])

    def test_unknown_courier_raises_value_error(self):
        '''Kuryesi couriers listesinde olmayan bir durak ValueError verir.'''
        with self.assertRaises(ValueError):
            plan_routes(['c1'], [stop('A', 0.01, 0, 1, 100, 'c9')], DEPOT)

    def test_courier_without_stops_gets_empty_route(self):
        '''Sonuc anahtarlari c1 ve c2'dir; durak A yalniz c1'e verilirse routes['c2'] == [] (bos liste) ve routes['c1'] == ['A'].'''
        routes = plan_routes(['c1', 'c2'], [stop('A', 0.01, 0, 1, 100, 'c1')], DEPOT)
        self.assertEqual(routes['c2'], [])
        self.assertEqual(routes['c1'], ['A'])

    def test_higher_priority_visited_first_even_if_farther(self):
        '''Tek kurye c1 icin: daha yuksek oncelikli durak H (daha uzak) daha dusuk oncelikli L'den (daha yakin) once gelir; routes['c1'] == ['H','L'].'''
        stops = [stop('H', 0.05, 0, 2, 100, 'c1'), stop('L', 0.01, 0, 1, 100, 'c1')]
        routes = plan_routes(['c1'], stops, DEPOT)
        self.assertEqual(routes['c1'], ['H', 'L'])

    def test_same_priority_stops_ordered_by_shortest_travel_time(self):
        '''Kurye c1, ayni oncelikli duraklar P1,P2,P3 (kuzeye dogru, depo 0,0; traffic=None, minutes_per_km=1.0): toplam seyahat suresi en kisa sira routes['c1'] == ['P2','P3','P1'].'''
        stops = [stop('P1', 0.03, 0, 1, 100, 'c1'), stop('P2', 0.01, 0, 1, 100, 'c1'), stop('P3', 0.02, 0, 1, 100, 'c1')]
        routes = plan_routes(['c1'], stops, DEPOT, traffic=None, minutes_per_km=1.0)
        self.assertEqual(routes['c1'], ['P2', 'P3', 'P1'])

    def test_traffic_density_changes_route_choice(self):
        '''Kurye c1, duraklar A ve B (depo 0,0); traffic[(A,B)]=10 ve traffic[(B,A)]=1.0 iken (yogunluk, bacagin baslangic durakindan bitis durakina uygulanir) routes['c1'] == ['B','A'].'''
        stops = [stop('A', 0.0, 0.01, 1, 100, 'c1'), stop('B', 0.0, -0.01, 1, 100, 'c1')]
        routes = plan_routes(['c1'], stops, DEPOT, traffic={('A', 'B'): 10.0, ('B', 'A'): 1.0}, minutes_per_km=1.0)
        self.assertEqual(routes['c1'], ['B', 'A'])


class FindLateTest(unittest.TestCase):
    def test_stop_is_late_when_arrival_after_deadline(self):
        '''Planlanan varis deadline'dan sonra ise durak gecikmistir: 1.11 dk varis, deadline 1.0 -> ['A'].'''
        stops = [stop('A', 0.01, 0, 1, 1.0, 'c1')]
        self.assertEqual(find_late({'c1': ['A']}, stops, DEPOT), ['A'])

    def test_arrival_equal_to_deadline_is_not_late(self):
        '''Varis tam deadline ile esit ise gecikme sayilmaz: depoda duran durak, start 5.0, deadline 5.0 -> [].'''
        stops = [stop('D', 0.0, 0.0, 1, 5.0, 'c1')]
        self.assertEqual(find_late({'c1': ['D']}, stops, DEPOT, start_time=5.0), [])

    def test_arrival_just_after_deadline_is_late(self):
        '''Deadline 4.99 iken varis 5.0 ise durak gecikmistir: ['D'].'''
        stops = [stop('D', 0.0, 0.0, 1, 4.99, 'c1')]
        self.assertEqual(find_late({'c1': ['D']}, stops, DEPOT, start_time=5.0), ['D'])

    def test_start_time_shifts_arrivals(self):
        '''start_time varislere eklenir (varsayilan 0.0): A 1.11 dk; start 0 -> []; start 1.0 -> ['A'] (deadline 1.5).'''
        stops = [stop('A', 0.01, 0, 1, 1.5, 'c1')]
        self.assertEqual(find_late({'c1': ['A']}, stops, DEPOT), [])
        self.assertEqual(find_late({'c1': ['A']}, stops, DEPOT, start_time=1.0), ['A'])

    def test_density_multiplies_travel_time(self):
        '''Seyahat suresi = km * yogunluk * dk/km: A->B yogunlugu 2.0 iken B (deadline 13) gecikir: ['B'].'''
        stops = [stop('A', 0.01, 0, 1, 100, 'c1'), stop('B', 0.11, 0, 1, 13, 'c1')]
        self.assertEqual(find_late({'c1': ['A', 'B']}, stops, DEPOT, traffic={('A', 'B'): 2.0}), ['B'])

    def test_default_traffic_and_speed_give_no_lateness(self):
        '''traffic=None ve minutes_per_km varsayilan 1.0 iken ayni rotada B (varis ~12.2, deadline 13) gecikmez: [].'''
        stops = [stop('A', 0.01, 0, 1, 100, 'c1'), stop('B', 0.11, 0, 1, 13, 'c1')]
        self.assertEqual(find_late({'c1': ['A', 'B']}, stops, DEPOT), [])

    def test_minutes_per_km_scales_arrival(self):
        '''minutes_per_km=2.0 iken B varisi ~24.5 olur ve deadline 13'u asar: ['B'].'''
        stops = [stop('A', 0.01, 0, 1, 100, 'c1'), stop('B', 0.11, 0, 1, 13, 'c1')]
        self.assertEqual(find_late({'c1': ['A', 'B']}, stops, DEPOT, minutes_per_km=2.0), ['B'])


class ReplanTest(unittest.TestCase):
    def test_replan_moves_late_stop_earlier_in_same_route(self):
        '''Geciken A, ayni rotada one alinarak zamaninda olur: yeni c1 rotasi ['A','B'] ve find_late bos.'''
        stops = [stop('A', 0.01, 0, 1, 2.0, 'c1'), stop('B', 0.05, 0, 1, 100, 'c1')]
        routes = {'c1': ['B', 'A']}
        late = find_late(routes, stops, DEPOT)
        self.assertEqual(late, ['A'])
        new = replan(routes, late, stops, DEPOT)
        self.assertEqual(new['c1'], ['A', 'B'])
        self.assertEqual(find_late(new, stops, DEPOT), [])

    def test_replan_moves_late_stop_to_other_courier_that_reaches_it(self):
        '''Kurye c1'in gecikmeli duragi A, zamaninda ulasabilen c2'ye verilir; c1'in durdugu X yerinde kalir.'''
        stops = [stop('X', 0.5, 0, 2, 1000, 'c1'), stop('A', 0.01, 0, 1, 3.0, 'c1'), stop('Y', 0.05, 0, 1, 100, 'c2')]
        routes = {'c1': ['X', 'A'], 'c2': ['Y']}
        late = find_late(routes, stops, DEPOT)
        self.assertEqual(late, ['A'])
        new = replan(routes, late, stops, DEPOT)
        self.assertEqual(new['c1'], ['X'])
        self.assertIn('A', new['c2'])
        self.assertEqual(find_late(new, stops, DEPOT), [])

    def test_replan_keeps_stop_late_when_no_courier_can_reach_it(self):
        '''Hicbir yolla deadline'a yetisilemeyen A rotada kalir ve find_late onu gecikmis olarak listeler: ['A'].'''
        stops = [stop('A', 0.01, 0, 1, 0.5, 'c1')]
        routes = {'c1': ['A']}
        late = find_late(routes, stops, DEPOT)
        new = replan(routes, late, stops, DEPOT)
        self.assertIn('A', [i for ids in new.values() for i in ids])
        self.assertEqual(find_late(new, stops, DEPOT), ['A'])

    def test_replan_keeps_each_stop_exactly_once(self):
        '''Yeniden planlamadan sonra her durak tam bir kez bulunur: ['A','X','Y'].'''
        stops = [stop('X', 0.5, 0, 2, 1000, 'c1'), stop('A', 0.01, 0, 1, 3.0, 'c1'), stop('Y', 0.05, 0, 1, 100, 'c2')]
        routes = {'c1': ['X', 'A'], 'c2': ['Y']}
        new = replan(routes, find_late(routes, stops, DEPOT), stops, DEPOT)
        self.assertEqual(sorted([i for ids in new.values() for i in ids]), ['A', 'X', 'Y'])
