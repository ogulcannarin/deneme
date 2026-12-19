import unittest
from job_planner import plan, makespan, critical_length


class PlanScheduleTests(unittest.TestCase):
    def test_example_schedule_matches_request(self):
        'Örnek girdi ve 1 işçi ile plan a (0,3), b (3,5), d (5,9), c (9,10) sonucunu vermeli.'
        jobs = {'a': (3, []), 'b': (2, []), 'c': (1, ['a']), 'd': (4, ['b'])}
        self.assertEqual(plan(jobs, 1), {'a': (0, 3), 'b': (3, 5), 'd': (5, 9), 'c': (9, 10)})

    def test_end_equals_start_plus_duration(self):
        'Her işin bitişi başlangıç artı süreye eşit olmalı ve başlangıç ile bitiş tam sayı olmalı.'
        jobs = {'a': (3, []), 'b': (2, []), 'c': (1, ['a'])}
        s = plan(jobs, 2)
        self.assertEqual(set(s.keys()), {'a', 'b', 'c'})
        for name in jobs:
            dur = jobs[name][0]
            start, end = s[name]
            self.assertIsInstance(start, int)
            self.assertIsInstance(end, int)
            self.assertEqual(end, start + dur)

    def test_first_job_starts_at_zero(self):
        'Zaman 0 dan başlamalı; tek bağımlılıksız iş (0, süre) aralığında başlamalı.'
        self.assertEqual(plan({'x': (2, [])}, 1), {'x': (0, 2)})

    def test_job_starts_exactly_when_last_dependency_ends(self):
        'Bağımlılığın bittiği anda, aynı anda başka işçi boşken, bağımlı iş tam o anda başlamalı: b (3,5).'
        jobs = {'a': (3, []), 'c': (10, []), 'b': (2, ['a'])}
        self.assertEqual(plan(jobs, 2)['b'], (3, 5))

    def test_idle_worker_starts_ready_job_at_once(self):
        'Boşta işçi varken hazır iş hemen başlamalı: a(3), b(1), c(2, b bağımlı), 2 işçi ile c (1,3).'
        jobs = {'a': (3, []), 'b': (1, []), 'c': (2, ['b'])}
        self.assertEqual(plan(jobs, 2)['c'], (1, 3))

    def test_longer_ready_job_first(self):
        'Aynı anda hazır iş fazlaysa uzun süreli iş önce başlamalı: 1 işçi ile q (0,5), p (5,6).'
        jobs = {'p': (1, []), 'q': (5, [])}
        self.assertEqual(plan(jobs, 1), {'p': (5, 6), 'q': (0, 5)})

    def test_equal_duration_alphabetical_first(self):
        'Süreler eşitse alfabetik olarak küçük ad önce başlamalı: 1 işçi ile a (0,2), b (2,4), c (4,6).'
        jobs = {'b': (2, []), 'c': (2, []), 'a': (2, [])}
        self.assertEqual(plan(jobs, 1), {'a': (0, 2), 'b': (2, 4), 'c': (4, 6)})

    def test_two_workers_run_two_jobs_at_once(self):
        'İki işçi ve iki hazır iş varken iki iş de (0,4) aralığında aynı anda başlamalı.'
        jobs = {'a': (4, []), 'b': (4, [])}
        self.assertEqual(plan(jobs, 2), {'a': (0, 4), 'b': (0, 4)})

    def test_third_job_waits_for_free_worker(self):
        'İki işçi üç işi taşıyorsa üçüncü iş ilk boşalan işçide (4,8) aralığında başlamalı.'
        jobs = {'a': (4, []), 'b': (4, []), 'c': (4, [])}
        self.assertEqual(plan(jobs, 2)['c'], (4, 8))

    def test_started_job_not_preempted(self):
        'Başlamış iş kesilmemeli: 1 işçi ile a (0,5), sonra b (5,6), c (6,16).'
        jobs = {'a': (5, []), 'b': (1, []), 'c': (10, ['b'])}
        self.assertEqual(plan(jobs, 1), {'a': (0, 5), 'b': (5, 6), 'c': (6, 16)})

    def test_single_worker_accepted(self):
        'workers = 1 kabul edilmeli ve tek iş (0,1) aralığında planlanmalı.'
        self.assertEqual(plan({'a': (1, [])}, 1), {'a': (0, 1)})

    def test_empty_jobs_gives_empty_schedule(self):
        'Boş iş sözlüğü için plan boş sözlük döndürmeli.'
        self.assertEqual(plan({}, 1), {})

    def test_duration_one_accepted(self):
        'Süre tam sayı 1 kabul edilmeli ve (0,1) aralığı üretmeli.'
        self.assertEqual(plan({'a': (1, [])}, 3), {'a': (0, 1)})


class PlanErrorTests(unittest.TestCase):
    def test_workers_zero_rejected(self):
        'workers = 0 için plan ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            plan({'a': (1, [])}, 0)

    def test_workers_negative_rejected(self):
        'workers = -1 için plan ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            plan({'a': (1, [])}, -1)

    def test_duration_zero_rejected(self):
        'Süre 0 için plan ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            plan({'a': (0, [])}, 1)

    def test_duration_negative_rejected(self):
        'Süre -1 için plan ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            plan({'a': (-1, [])}, 1)

    def test_duration_fraction_rejected(self):
        'Süre 2.5 (tam sayı değil) için plan ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            plan({'a': (2.5, [])}, 1)

    def test_duration_string_rejected(self):
        'Süre metin olan "3" için plan ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            plan({'a': ('3', [])}, 1)

    def test_unknown_dependency_rejected(self):
        'Bilinmeyen bir işi gösteren bağımlılık için plan ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            plan({'a': (1, ['zzz'])}, 1)

    def test_self_dependency_rejected(self):
        'Bir işin kendine bağımlılığı için plan ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            plan({'a': (1, ['a'])}, 1)

    def test_two_job_cycle_rejected(self):
        'a ile b birbirine bağımlıysa plan ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            plan({'a': (1, ['b']), 'b': (1, ['a'])}, 2)

    def test_three_job_cycle_rejected(self):
        'a->b->c->a döngüsü için plan ValueError fırlatmalı.'
        jobs = {'a': (1, ['c']), 'b': (1, ['a']), 'c': (1, ['b'])}
        with self.assertRaises(ValueError):
            plan(jobs, 2)


class MakespanTests(unittest.TestCase):
    def test_makespan_of_plan_result(self):
        'Örnek planın makespan değeri 10 olmalı.'
        jobs = {'a': (3, []), 'b': (2, []), 'c': (1, ['a']), 'd': (4, ['b'])}
        self.assertEqual(makespan(plan(jobs, 1)), 10)

    def test_makespan_empty_zero(self):
        'Boş plan için makespan 0 olmalı.'
        self.assertEqual(makespan({}), 0)

    def test_makespan_largest_end(self):
        'Makespan, plandaki en büyük bitiş zamanı olmalı.'
        self.assertEqual(makespan({'a': (0, 3), 'b': (3, 5), 'c': (1, 4)}), 5)


class CriticalLengthTests(unittest.TestCase):
    def test_critical_chain_sum(self):
        'Zincir a(3) -> b(2) -> c(4) için kritik uzunluk 9, bağımsız d(1) bunu değiştirmemeli.'
        jobs = {'a': (3, []), 'b': (2, ['a']), 'c': (4, ['b']), 'd': (1, [])}
        self.assertEqual(critical_length(jobs), 9)

    def test_critical_diamond_longest_branch(self):
        'Elmas yapıda a(1), b(5), c(2), d(1) için en uzun dal 1+5+1 = 7 olmalı.'
        jobs = {'a': (1, []), 'b': (5, ['a']), 'c': (2, ['a']), 'd': (1, ['b', 'c'])}
        self.assertEqual(critical_length(jobs), 7)

    def test_critical_independent_jobs_max(self):
        'Bağımlılığı olmayan işlerde kritik uzunluk en uzun işin süresi olmalı (3 ve 7 için 7).'
        self.assertEqual(critical_length({'a': (3, []), 'b': (7, [])}), 7)

    def test_critical_empty_zero(self):
        'Boş girdi için kritik uzunluk 0 olmalı.'
        self.assertEqual(critical_length({}), 0)

    def test_critical_rejects_bad_duration(self):
        'Geçersiz süre (0, 2.5, "3") için critical_length ValueError fırlatmalı.'
        for bad in (0, 2.5, '3'):
            with self.subTest(duration=bad):
                with self.assertRaises(ValueError):
                    critical_length({'a': (bad, [])})

    def test_critical_rejects_unknown_dependency(self):
        'Bilinmeyen bağımlılık için critical_length ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            critical_length({'a': (1, ['zzz'])})

    def test_critical_rejects_self_dependency(self):
        'Kendine bağımlılık için critical_length ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            critical_length({'a': (1, ['a'])})

    def test_critical_rejects_cycle(self):
        'Döngü için critical_length ValueError fırlatmalı.'
        with self.assertRaises(ValueError):
            critical_length({'a': (1, ['b']), 'b': (1, ['a'])})
