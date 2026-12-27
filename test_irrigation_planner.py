import unittest
from irrigation_planner import Field, plan_irrigation


def make(name, area, moisture, need, rain):
    return Field(name=name, area_dekar=area, soil_moisture=moisture, crop_water_need=need, rain_forecast=rain)


class NetNeedTests(unittest.TestCase):
    def test_net_need_formula_gives_cubic_metres(self):
        '''Miktar m3 cinsindendir: max(0, ihtiyac - yagis - nem) mm x dekar, ornek 15 mm x 2 dekar = 30 m3.'''
        r = plan_irrigation([make('A', 2, 10, 30, 5)], 1000)
        self.assertAlmostEqual(r['plan']['A'], 30.0)

    def test_rain_surplus_gives_zero(self):
        '''Yagis ve nem ihtiyactan buyukse sulama miktari 0 olur (negatif olmaz).'''
        r = plan_irrigation([make('A', 2, 10, 5, 20)], 1000)
        self.assertAlmostEqual(r['plan']['A'], 0.0)

    def test_exact_balance_gives_zero(self):
        '''Ihtiyac tam olarak yagis + nem kadarsa sulama miktari 0 olur.'''
        r = plan_irrigation([make('A', 2, 10, 15, 5)], 1000)
        self.assertAlmostEqual(r['plan']['A'], 0.0)

    def test_area_scales_volume(self):
        '''Sulama hacmi tarla alani (dekar) ile orantilidir: 4 mm x 10 dekar = 40 m3.'''
        r = plan_irrigation([make('A', 10, 0, 4, 0)], 1000)
        self.assertAlmostEqual(r['plan']['A'], 40.0)

    def test_rain_reduces_need(self):
        '''Yagis tahmini sulama ihtiyacini mm olarak azaltir: 20 - 6 - 4 = 10 mm, 1 dekar icin 10 m3.'''
        r = plan_irrigation([make('A', 1, 4, 20, 6)], 1000)
        self.assertAlmostEqual(r['plan']['A'], 10.0)


class QuotaTests(unittest.TestCase):
    def test_total_never_exceeds_quota(self):
        '''Toplam planlanan sulama gunluk kotayi asmaz; talep 80 m3, kota 50 m3 iken toplam 50 m3 olur.'''
        fields = [make('A', 3, 0, 20, 0), make('B', 2, 0, 10, 0)]
        r = plan_irrigation(fields, 50)
        total = sum(r['plan'].values())
        self.assertLessEqual(total, 50 + 1e-9)
        self.assertAlmostEqual(total, 50.0)

    def test_quota_equal_to_demand_waters_all(self):
        '''Kota talebe esitse her tarla tam sulanir (plan['A']=20, plan['B']=10) ve report['unused'] 0 olur.'''
        fields = [make('A', 1, 0, 20, 0), make('B', 1, 0, 10, 0)]
        r = plan_irrigation(fields, 30)
        self.assertAlmostEqual(r['plan']['A'], 20.0)
        self.assertAlmostEqual(r['plan']['B'], 10.0)
        self.assertAlmostEqual(r['report']['unused'], 0.0)

    def test_zero_quota_allowed(self):
        '''Gunluk kota 0 kabul edilir; tum tarlalara 0 m3 planlanir.'''
        r = plan_irrigation([make('A', 1, 0, 20, 0), make('B', 1, 0, 10, 0)], 0)
        self.assertAlmostEqual(r['plan']['A'], 0.0)
        self.assertAlmostEqual(r['plan']['B'], 0.0)

    def test_negative_quota_raises_value_error(self):
        '''Negatif gunluk kota ValueError verir.'''
        with self.assertRaises(ValueError):
            plan_irrigation([make('A', 1, 0, 20, 0)], -1)

    def test_slightly_negative_quota_raises_value_error(self):
        '''Gunluk kota -0.001 gibi sifirin hemen altindaysa da ValueError verir.'''
        with self.assertRaises(ValueError):
            plan_irrigation([make('A', 1, 0, 20, 0)], -0.001)


class PriorityTests(unittest.TestCase):
    def test_largest_gap_gets_priority(self):
        '''En cok susuz kalan tarla (buyuk ihtiyac-nem-yagis farki) once sulanir: kota 60, A 50 m3, B kalan 10 m3.'''
        fields = [make('A', 1, 0, 50, 0), make('B', 1, 0, 30, 0)]
        r = plan_irrigation(fields, 60)
        self.assertAlmostEqual(r['plan']['A'], 50.0)
        self.assertAlmostEqual(r['plan']['B'], 10.0)

    def test_partial_allocation_to_next_field(self):
        '''Kalan kota bir sonraki tarlaya tam ihtiyaci karsilamasa bile verilir.'''
        fields = [make('A', 1, 0, 40, 0), make('B', 1, 0, 30, 0), make('C', 1, 0, 20, 0)]
        r = plan_irrigation(fields, 75)
        self.assertAlmostEqual(r['plan']['A'], 40.0)
        self.assertAlmostEqual(r['plan']['B'], 30.0)
        self.assertAlmostEqual(r['plan']['C'], 5.0)

    def test_rain_counts_in_priority_gap(self):
        '''Oncelik farki yagisi da icerir: A gap 20 mm, B gap 25 mm oldugundan B once sulanir; kota 30 ise B 25, A 5 m3 alir.'''
        fields = [make('A', 1, 0, 50, 30), make('B', 1, 0, 25, 0)]
        r = plan_irrigation(fields, 30)
        self.assertAlmostEqual(r['plan']['B'], 25.0)
        self.assertAlmostEqual(r['plan']['A'], 5.0)

    def test_priority_uses_mm_gap_not_volume(self):
        '''Oncelik mm cinsinden farka gore belirlenir, m3 hacmine gore degil: A (20 mm, 1 dekar) once gelir, kota 10 ise A 10 m3, B 0 m3.'''
        fields = [make('A', 1, 0, 20, 0), make('B', 10, 0, 5, 0)]
        r = plan_irrigation(fields, 10)
        self.assertAlmostEqual(r['plan']['A'], 10.0)
        self.assertAlmostEqual(r['plan']['B'], 0.0)

    def test_remaining_fields_served_in_deprivation_order(self):
        '''Kalan tarlalar en cok susuzluktan en aza sirayla sulanir: plan anahtarlari tarla adlari; High 40, Mid 5, Low 0 (kota 45).'''
        fields = [make('Low', 1, 0, 10, 0), make('High', 1, 0, 40, 0), make('Mid', 1, 0, 25, 0)]
        r = plan_irrigation(fields, 45)
        self.assertAlmostEqual(r['plan']['High'], 40.0)
        self.assertAlmostEqual(r['plan']['Mid'], 5.0)
        self.assertAlmostEqual(r['plan']['Low'], 0.0)


class ReportTests(unittest.TestCase):
    def test_report_shows_used_quota_and_unused(self):
        '''Rapor: total_used planlanan toplam m3, quota gunluk kota, unused kalan kota; kota 100, talep 30 iken 30 / 100 / 70.'''
        fields = [make('A', 1, 0, 20, 0), make('B', 1, 0, 10, 0)]
        r = plan_irrigation(fields, 100)
        self.assertAlmostEqual(r['report']['total_used'], 30.0)
        self.assertAlmostEqual(r['report']['quota'], 100.0)
        self.assertAlmostEqual(r['report']['unused'], 70.0)

    def test_report_matches_plan_when_short(self):
        '''Kota yetersizken raporun total_used degeri plan degerlerinin toplamina esittir ve unused 0 olur.'''
        fields = [make('A', 1, 0, 40, 0), make('B', 1, 0, 30, 0)]
        r = plan_irrigation(fields, 50)
        self.assertAlmostEqual(r['report']['total_used'], sum(r['plan'].values()))
        self.assertAlmostEqual(r['report']['unused'], 0.0)


class ResultShapeTests(unittest.TestCase):
    def test_plan_has_every_field_including_zero_need(self):
        '''Plan sozlugu her tarla adini icerir; sulama ihtiyaci olmayan tarla 0.0 alir.'''
        fields = [make('A', 1, 0, 20, 0), make('C', 1, 0, 5, 9)]
        r = plan_irrigation(fields, 100)
        self.assertEqual(set(r['plan'].keys()), {'A', 'C'})
        self.assertAlmostEqual(r['plan']['C'], 0.0)

    def test_empty_field_list(self):
        "plan_irrigation([], quota) returns {'plan': {}, 'report': {...}} where report has keys 'total_used' (0 for no fields) and 'unused' (equal to the full quota), with no error raised."
        r = plan_irrigation([], 50)
        self.assertEqual(r['plan'], {})
        self.assertAlmostEqual(r['report']['total_used'], 0.0)
        self.assertAlmostEqual(r['report']['unused'], 50.0)

    def test_second_run_gets_full_quota(self):
        '''Ayni gun ikinci calistirma tam gunluk kota ile yeni plan uretir; report['quota'] 50 ve report['total_used'] 50 olur, plan iki calistirmada ayni kalir.'''
        fields = [make('A', 1, 0, 40, 0), make('B', 1, 0, 30, 0)]
        first = plan_irrigation(fields, 50)
        second = plan_irrigation(fields, 50)
        self.assertAlmostEqual(second['report']['quota'], 50.0)
        self.assertAlmostEqual(second['plan']['A'], first['plan']['A'])
        self.assertAlmostEqual(second['plan']['B'], first['plan']['B'])
        self.assertAlmostEqual(second['report']['total_used'], 50.0)


if __name__ == '__main__':
    unittest.main()
