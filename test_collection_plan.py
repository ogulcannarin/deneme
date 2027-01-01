import unittest
from datetime import date, timedelta
from collection_plan import predict_full_date, plan_daily_routes, reassign_on_breakdown

DAY = date(2026, 6, 1)
M1 = date(2026, 5, 1)
M2 = date(2026, 5, 2)
M3 = date(2026, 5, 3)
M4 = date(2026, 5, 4)


def capacity_ok(test, plan, containers, trucks):
    vol = {cid: v for cid, _, v in containers}
    cap = dict(trucks)
    for tid, _ in trucks:
        total = sum(vol[c] for c in plan.get(tid, []))
        test.assertLessEqual(total, cap[tid])


class PredictFullDateTests(unittest.TestCase):
    def test_linear_increase_gives_crossing_date(self):
        """history [(tarih, doluluk)] 1 gün arayla 0.25 ve 0.5 ise 1.0 seviyesine ulaşılan gün 2026-05-04'tür."""
        h = [(M1, 0.25), (M2, 0.5)]
        self.assertEqual(predict_full_date(h), date(2026, 5, 4))

    def test_flat_records_give_none(self):
        """Doluluk hiç artmayan kayıtlarda (0.5, 0.5, 0.5) sonuç None'dır."""
        h = [(M1, 0.5), (M2, 0.5), (M3, 0.5)]
        self.assertIsNone(predict_full_date(h))

    def test_single_record_gives_none(self):
        """Tek bir kayıttan artış görülemeyeceği için sonuç None'dır."""
        self.assertIsNone(predict_full_date([(M1, 0.3)]))

    def test_decreasing_records_give_none(self):
        """Doluluğun düştüğü (boşaltma) kayıtlarda son boşaltmadan sonra tek kayıt kaldığı için sonuç None'dır."""
        h = [(M1, 0.5), (M2, 0.25)]
        self.assertIsNone(predict_full_date(h))

    def test_trend_uses_all_records_not_only_recent(self):
        """Kayıtlar (1 gün aralıklı) 0.3, 0.3, 0.6 ise tüm kayıtların doğrusal trendiyle tahmin 2026-05-06'dır (son iki kayıt 2026-05-04 verirdi)."""
        h = [(M1, 0.3), (M2, 0.3), (M3, 0.6)]
        self.assertEqual(predict_full_date(h), date(2026, 5, 6))

    def test_readings_before_last_emptying_are_ignored(self):
        """Son boşaltmadan (0.75 -> 0.125 düşüşü) önceki kayıtlar yok sayılır; kalan kayıtlarla tahmin 2026-05-10'dur."""
        h = [(M1, 0.5), (M2, 0.75), (M3, 0.125), (M4, 0.25)]
        self.assertEqual(predict_full_date(h), date(2026, 5, 10))

    def test_single_reading_after_emptying_gives_none(self):
        """Son boşaltmadan sonra yalnızca bir kayıt varsa trend hesaplanamaz ve sonuç None'dır."""
        h = [(M1, 0.25), (M2, 0.5), (M3, 0.25)]
        self.assertIsNone(predict_full_date(h))


class PlanDailyRoutesTests(unittest.TestCase):
    def test_container_assigned_to_truck_with_capacity(self):
        "containers=[(id, dolma_tarihi, hacim)], trucks=[(id, kapasite)]: kapasitesi yeten C1 plan['T1']==['C1'] olur, plan['unassigned']==[] olur."
        plan = plan_daily_routes([('C1', DAY + timedelta(days=5), 2.0)], [('T1', 10.0)], DAY)
        self.assertEqual(plan['T1'], ['C1'])
        self.assertEqual(plan['unassigned'], [])

    def test_every_container_listed_once(self):
        "containers=[(id, dolma_tarihi, hacim)] ile verilen her konteyner (id) rotalardan birinde veya 'unassigned' listesinde tam bir kez yer alır."
        containers = [('C1', DAY + timedelta(days=5), 1.0), ('C2', DAY + timedelta(days=5), 2.0),
                      ('C3', DAY + timedelta(days=5), 3.0), ('C4', DAY + timedelta(days=5), 4.0)]
        plan = plan_daily_routes(containers, [('T1', 5.0), ('T2', 5.0)], DAY)
        listed = []
        for key in plan:
            listed.extend(plan[key])
        self.assertEqual(sorted(listed), ['C1', 'C2', 'C3', 'C4'])

    def test_truck_load_never_exceeds_capacity(self):
        "containers=[(id, dolma_tarihi, hacim)], trucks=[(id, kapasite)]: hiçbir kamyonun atanan hacim toplamı kapasitesini aşmaz ve T1+T2'ye atanan toplam hacim en az 5.0 olur."
        containers = [('C1', DAY + timedelta(days=5), 1.0), ('C2', DAY + timedelta(days=5), 2.0),
                      ('C3', DAY + timedelta(days=5), 3.0), ('C4', DAY + timedelta(days=5), 4.0)]
        trucks = [('T1', 5.0), ('T2', 5.0)]
        plan = plan_daily_routes(containers, trucks, DAY)
        capacity_ok(self, plan, containers, trucks)
        vol = {cid: v for cid, _, v in containers}
        assigned_total = sum(vol[c] for c in plan['T1'] + plan['T2'])
        self.assertGreaterEqual(assigned_total, 5.0)

    def test_exact_capacity_is_accepted(self):
        "containers=[(id, dolma_tarihi, hacim)], trucks=[(id, kapasite)]: hacmi kapasiteye tam eşit (4.0, kapasite 4.0) olan C1 plan['T1']==['C1'] olur, plan['unassigned']==[] olur."
        plan = plan_daily_routes([('C1', DAY + timedelta(days=5), 4.0)], [('T1', 4.0)], DAY)
        self.assertEqual(plan['T1'], ['C1'])
        self.assertEqual(plan['unassigned'], [])

    def test_container_over_capacity_is_unassigned(self):
        "containers=[(id, dolma_tarihi, hacim)], trucks=[(id, kapasite)]: hacmi kapasiteyi aşan (4.5 > 4.0) C1 plan['unassigned']==['C1'] olur, plan['T1']==[] kalır."
        plan = plan_daily_routes([('C1', DAY + timedelta(days=5), 4.5)], [('T1', 4.0)], DAY)
        self.assertEqual(plan['unassigned'], ['C1'])
        self.assertEqual(plan['T1'], [])

    def test_containers_spread_across_trucks(self):
        "containers=[(id, dolma_tarihi, hacim)], trucks=[(id, kapasite)]: iki konteyner (3.0 ve 3.0, kapasite 5.0 her kamyon) birer birer T1 ve T2'ye atanır, unassigned==[] olur."
        containers = [('C1', DAY + timedelta(days=5), 3.0), ('C2', DAY + timedelta(days=5), 3.0)]
        plan = plan_daily_routes(containers, [('T1', 5.0), ('T2', 5.0)], DAY)
        self.assertEqual(len(plan['T1']), 1)
        self.assertEqual(len(plan['T2']), 1)
        self.assertEqual(plan['unassigned'], [])

    def test_container_full_on_day_is_unassigned(self):
        "containers=[(id, dolma_tarihi, hacim)]: dolma tarihi rota gününe eşit olan C1 plan['unassigned']==['C1'] olur, plan['T1']==[] olur."
        plan = plan_daily_routes([('C1', DAY, 1.0)], [('T1', 10.0)], DAY)
        self.assertEqual(plan['unassigned'], ['C1'])
        self.assertEqual(plan['T1'], [])

    def test_container_full_day_after_is_assigned(self):
        "containers=[(id, dolma_tarihi, hacim)]: dolma tarihi rota gününden bir gün sonra olan C1 plan['T1']==['C1'] olur, plan['unassigned']==[] olur."
        plan = plan_daily_routes([('C1', DAY + timedelta(days=1), 1.0)], [('T1', 10.0)], DAY)
        self.assertEqual(plan['T1'], ['C1'])
        self.assertEqual(plan['unassigned'], [])

    def test_overflowed_container_is_unassigned(self):
        "containers=[(id, dolma_tarihi, hacim)]: dolma tarihi rota gününden önce olan C1 (taşmış) plan['unassigned']==['C1'] olur."
        plan = plan_daily_routes([('C1', DAY - timedelta(days=1), 1.0)], [('T1', 10.0)], DAY)
        self.assertEqual(plan['unassigned'], ['C1'])

    def test_truck_keys_always_present(self):
        "containers=[] ve trucks=[(id, kapasite)] ile plan_daily_routes([], [('T1',5.0),('T2',5.0)], day) sonucunda 'T1', 'T2' ve 'unassigned' anahtarları her zaman bulunur, hepsinin değeri [] olur."
        plan = plan_daily_routes([], [('T1', 5.0), ('T2', 5.0)], DAY)
        self.assertEqual(plan['T1'], [])
        self.assertEqual(plan['T2'], [])
        self.assertEqual(plan['unassigned'], [])


class ReassignOnBreakdownTests(unittest.TestCase):
    def test_breakdown_moves_work_to_other_truck(self):
        """Bozulan T1'in konteyneri C1, kapasitesi yeten T2'ye taşınır; T1 artık C1'i taşımaz ve 'unassigned' boştur."""
        containers = [('C1', DAY + timedelta(days=5), 2.0), ('C2', DAY + timedelta(days=5), 1.0)]
        plan = {'T1': ['C1'], 'T2': [], 'unassigned': []}
        new = reassign_on_breakdown(plan, containers, [('T1', 3.0), ('T2', 10.0)], DAY, 'T1')
        self.assertIn('C1', new['T2'])
        self.assertNotIn('C1', new.get('T1', []))
        self.assertEqual(new['unassigned'], [])

    def test_breakdown_no_room_goes_to_unassigned(self):
        """Bozulan T1'in konteyneri C1 (1.0) diğer kamyonlarda yer bulamazsa 'unassigned' altına girer; T2'deki C2 yerinde kalır."""
        containers = [('C1', DAY + timedelta(days=5), 1.0), ('C2', DAY + timedelta(days=5), 2.0)]
        plan = {'T1': ['C1'], 'T2': ['C2'], 'unassigned': []}
        new = reassign_on_breakdown(plan, containers, [('T1', 3.0), ('T2', 2.0)], DAY, 'T1')
        self.assertIn('C1', new['unassigned'])
        self.assertEqual(new['T2'], ['C2'])

    def test_breakdown_load_within_capacity(self):
        """Bozulan T1'in C1 (2.0) konteyneri T2'ye (yük 1.0, kapasite 3.0) sığar; sonuçta T2 [C1, C2] taşır ve yük 3.0 kapasiteyi aşmaz."""
        containers = [('C1', DAY + timedelta(days=5), 2.0), ('C2', DAY + timedelta(days=5), 1.0)]
        trucks = [('T1', 3.0), ('T2', 3.0)]
        plan = {'T1': ['C1'], 'T2': ['C2'], 'unassigned': []}
        new = reassign_on_breakdown(plan, containers, trucks, DAY, 'T1')
        capacity_ok(self, new, containers, trucks)
        self.assertEqual(sorted(new['T2']), ['C1', 'C2'])
        self.assertEqual(new['unassigned'], [])

    def test_breakdown_container_past_full_date_is_unassigned(self):
        "containers=[(id, dolma_tarihi, hacim)]: bozulan T1'in C1 konteyneri (dolma tarihi rota günü, hacim 1.0) kapasite uygun olsa da new['unassigned']==['C1'] olur ve T2'ye atanmaz."
        containers = [('C1', DAY, 1.0)]
        plan = {'T1': ['C1'], 'T2': [], 'unassigned': []}
        new = reassign_on_breakdown(plan, containers, [('T1', 3.0), ('T2', 10.0)], DAY, 'T1')
        self.assertEqual(new['unassigned'], ['C1'])
        self.assertNotIn('C1', new['T2'])

    def test_breakdown_keeps_existing_unassigned(self):
        """Plandaki mevcut 'unassigned' konteyneri C9, yeniden atamadan sonra da 'unassigned' altında kalır."""
        containers = [('C1', DAY + timedelta(days=5), 1.0), ('C9', DAY + timedelta(days=5), 9.0)]
        plan = {'T1': ['C1'], 'T2': [], 'unassigned': ['C9']}
        new = reassign_on_breakdown(plan, containers, [('T1', 3.0), ('T2', 10.0)], DAY, 'T1')
        self.assertIn('C9', new['unassigned'])
