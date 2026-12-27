import unittest
from operating_planner import Surgery, DayPlan, Planner, plan_day


def surg(sid, surgeon, minutes, devices=(), emergency=False):
    return Surgery(id=sid, surgeon=surgeon, devices=devices, duration_minutes=minutes, emergency=emergency)


def rows(plan):
    return {r[0]: r for r in plan.assignments}


class OperatingPlannerTests(unittest.TestCase):

    def test_cleaning_gap_in_one_room(self):
        'Tek salonda iki ameliyat arasinda cleaning_minutes=45 temizlik olmali: s1 480-570, s2 615-675.'
        plan = plan_day(['R1'], {}, [surg('s1', 'Ali', 90), surg('s2', 'Veli', 60)], 45, 480, 1020)
        r = rows(plan)
        self.assertEqual(r['s1'], ('s1', 'R1', 480, 570))
        self.assertEqual(r['s2'], ('s2', 'R1', 615, 675))
        self.assertEqual(plan.postponed, [])

    def test_zero_cleaning_allows_back_to_back(self):
        'cleaning_minutes=0 iken ayni salonda ikinci ameliyat birinci bitince baslamali: s2 570-630.'
        plan = plan_day(['R1'], {}, [surg('s1', 'Ali', 90), surg('s2', 'Veli', 60)], 0, 480, 1020)
        self.assertEqual(rows(plan)['s2'], ('s2', 'R1', 570, 630))

    def test_room_never_holds_two_surgeries_at_once(self):
        'Uc ameliyat iki salonda: s1 R1 480-570, s2 R2 480-570, s3 R1 600-690 (30 dk temizlik sonrasi).'
        plan = plan_day(['R1', 'R2'], {}, [surg('s1', 'Ali', 90), surg('s2', 'Veli', 90), surg('s3', 'Ayse', 90)], 30, 480, 1020)
        r = rows(plan)
        self.assertEqual(r['s1'], ('s1', 'R1', 480, 570))
        self.assertEqual(r['s2'], ('s2', 'R2', 480, 570))
        self.assertEqual(r['s3'], ('s3', 'R1', 600, 690))

    def test_surgeon_never_in_two_surgeries_at_once(self):
        "plan_day(oda_listesi, cihaz_sozlugu, ameliyatlar, temizlik_dk, gun_bas, gun_bit): ayni cerrah 'Ali' s1 ve s2'yi ust uste koymaz; satirlar id->(id, oda, bas_dk, bit_dk) ile anahtarlar 's1','s2'."
        plan = plan_day(['R1', 'R2'], {}, [surg('s1', 'Ali', 90), surg('s2', 'Ali', 60)], 30, 480, 1020)
        r = rows(plan)
        self.assertEqual(r['s1'], ('s1', 'R1', 480, 570))
        self.assertEqual(r['s2'], ('s2', 'R2', 570, 630))

    def test_single_device_blocks_overlap(self):
        "Cihaz {'laser': 1} iken 'laser' kullanan s1 ve s2 ayni anda calismaz; satirlar id->(id, oda, bas_dk, bit_dk) sozlugunde anahtarlar 's1' ve 's2'."
        plan = plan_day(['R1', 'R2'], {'laser': 1}, [surg('s1', 'Ali', 60, ('laser',)), surg('s2', 'Veli', 60, ('laser',))], 30, 480, 1020)
        r = rows(plan)
        self.assertEqual(r['s1'], ('s1', 'R1', 480, 540))
        self.assertEqual(r['s2'], ('s2', 'R2', 540, 600))

    def test_device_count_allows_exact_number_in_use(self):
        "Cihaz {'laser': 2} iken laser kullanan s1 ve s2 ayni anda planlanir; satir anahtarlari 's1' ve 's2' (id->(id, oda, bas_dk, bit_dk)), plan.postponed bos liste."
        plan = plan_day(['R1', 'R2'], {'laser': 2}, [surg('s1', 'Ali', 60, ('laser',)), surg('s2', 'Veli', 60, ('laser',))], 30, 480, 1020)
        r = rows(plan)
        self.assertEqual(r['s1'][2], 480)
        self.assertEqual(r['s2'][2], 480)
        self.assertEqual(plan.postponed, [])

    def test_surgery_ending_on_day_end_is_placed(self):
        'Bitis tam day_end_minute=1020 olan 540 dakikalik ameliyat yerlestirilmeli: 480-1020.'
        plan = plan_day(['R1'], {}, [surg('big', 'Ali', 540)], 30, 480, 1020)
        self.assertEqual(plan.assignments, [('big', 'R1', 480, 1020)])
        self.assertEqual(plan.postponed, [])

    def test_surgery_past_day_end_is_postponed(self):
        'Bitisi day_end_minute=1020 i 1 dakika asan 541 dakikalik ameliyat postponed listesine id ile girmeli.'
        plan = plan_day(['R1'], {}, [surg('long', 'Ali', 541)], 30, 480, 1020)
        self.assertEqual(plan.assignments, [])
        self.assertEqual(plan.postponed, ['long'])

    def test_emergency_in_free_slot_keeps_other_surgeries(self):
        'Acil ameliyat bos slota sigiyorsa diger planli ameliyatlar degismez: e1 R1 690-750, s1 ve s2 ayni kalir.'
        planner = Planner(['R1'], {}, [surg('s1', 'Ali', 90), surg('s2', 'Veli', 60)], 30, 480, 1020)
        plan = planner.add_emergency(surg('e1', 'Zeynep', 60, emergency=True), 500)
        r = rows(plan)
        self.assertEqual(r['s1'], ('s1', 'R1', 480, 570))
        self.assertEqual(r['s2'], ('s2', 'R1', 600, 660))
        self.assertEqual(r['e1'], ('e1', 'R1', 690, 750))
        self.assertEqual(plan.postponed, [])

    def test_emergency_displaces_planned_surgery(self):
        "Planner(...).add_emergency(acil_ameliyat, simdi_dk) plan dondurur; satirlar id->(id, oda, bas_dk, bit_dk) ile anahtarlar 's1','e1'; ertelenen s2 plan.postponed listesinde ['s2']."
        planner = Planner(['R1'], {}, [surg('s1', 'Ali', 90), surg('s2', 'Veli', 60)], 30, 480, 700)
        plan = planner.add_emergency(surg('e1', 'Zeynep', 60, emergency=True), 500)
        r = rows(plan)
        self.assertEqual(r['s1'], ('s1', 'R1', 480, 570))
        self.assertEqual(r['e1'], ('e1', 'R1', 600, 660))
        self.assertNotIn('s2', r)
        self.assertEqual(plan.postponed, ['s2'])

    def test_second_emergency_waits_and_is_not_displaced(self):
        'Ikinci acil bekler: ilk acil a 540-600 de kalir, b postponed olur; baslamis p 480-540 ayni kalir.'
        planner = Planner(['R1'], {}, [surg('p', 'X', 60)], 0, 480, 620)
        planner.add_emergency(surg('a', 'Y', 60, emergency=True), 480)
        plan = planner.add_emergency(surg('b', 'Z', 60, emergency=True), 510)
        r = rows(plan)
        self.assertEqual(r['p'], ('p', 'R1', 480, 540))
        self.assertEqual(r['a'], ('a', 'R1', 540, 600))
        self.assertNotIn('b', r)
        self.assertEqual(plan.postponed, ['b'])

    def test_overrun_conflict_moves_unstarted_and_keeps_started(self):
        'Asim s1 630 e uzar: s1 480-630 kalir, s2 660-720, s3 750-810 olur.'
        planner = Planner(['R1'], {}, [surg('s1', 'Ali', 90), surg('s2', 'Veli', 60), surg('s3', 'Ayse', 60)], 30, 480, 1020)
        plan = planner.report_overrun('s1', 630, 570)
        r = rows(plan)
        self.assertEqual(r['s1'], ('s1', 'R1', 480, 630))
        self.assertEqual(r['s2'], ('s2', 'R1', 660, 720))
        self.assertEqual(r['s3'], ('s3', 'R1', 750, 810))
        self.assertEqual(plan.postponed, [])

    def test_overrun_past_day_end_is_postponed(self):
        'day_end_minute=780 iken asim sonrasi s3 (750-810) sigmaz, postponed olur; s2 660-720 olur.'
        planner = Planner(['R1'], {}, [surg('s1', 'Ali', 90), surg('s2', 'Veli', 60), surg('s3', 'Ayse', 60)], 30, 480, 780)
        plan = planner.report_overrun('s1', 630, 570)
        r = rows(plan)
        self.assertEqual(r['s2'], ('s2', 'R1', 660, 720))
        self.assertNotIn('s3', r)
        self.assertEqual(plan.postponed, ['s3'])

    def test_overrun_without_conflict_keeps_plan(self):
        'Asim cakismiyorsa plan degismez: s2 R2 480-540 kalir, s1 bitisi 580 olur.'
        planner = Planner(['R1', 'R2'], {}, [surg('s1', 'Ali', 90), surg('s2', 'Veli', 60)], 30, 480, 1020)
        plan = planner.report_overrun('s1', 580, 500)
        r = rows(plan)
        self.assertEqual(r['s2'], ('s2', 'R2', 480, 540))
        self.assertEqual(r['s1'], ('s1', 'R1', 480, 580))

    def test_postponed_retried_when_overrun_shortened(self):
        'x 780 de sigmaz postponed olur; a 700 e kisalinca x 700-1000 olarak yeniden yerlesir.'
        planner = Planner(['R1'], {}, [surg('a', 'Ali', 300), surg('x', 'Ceren', 300)], 0, 480, 1020)
        self.assertEqual(planner.plan.postponed, ['x'])
        plan = planner.report_overrun('a', 700, 500)
        r = rows(plan)
        self.assertEqual(r['a'], ('a', 'R1', 480, 700))
        self.assertEqual(r['x'], ('x', 'R1', 700, 1000))
        self.assertEqual(plan.postponed, [])

    def test_surgeon_is_any_free_string(self):
        "Cerrah alani serbest metin: 'Dr. Ayse Kaya' adli cerrahin s1 ameliyati plan_day ile planlanir; satir id->(id, oda, bas_dk, bit_dk) sozlugunde anahtar 's1'."
        plan = plan_day(['R1'], {}, [surg('s1', 'Dr. Ayse Kaya', 60)], 30, 480, 1020)
        self.assertEqual(rows(plan)['s1'], ('s1', 'R1', 480, 540))

    def test_planner_constructor_plans_the_day(self):
        "Planner(oda_listesi, cihazlar, ameliyatlar, temizlik_dk, gun_bas, gun_bit) kurulunca planner.plan ozelligi gunu planlar; satir anahtari 's1' ve degeri ('s1', oda, bas_dk, bit_dk) tuple'i."
        planner = Planner(['R1'], {}, [surg('s1', 'Ali', 60)], 30, 480, 1020)
        self.assertEqual(rows(planner.plan)['s1'], ('s1', 'R1', 480, 540))
