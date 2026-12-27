import unittest
from schedule_engine import Scheduler


def assert_valid(tc, tasks, leaves, schedule):
    work = {}
    for tid, spec in tasks.items():
        dur, deps, person = spec
        s, f = schedule[tid]
        blocked = leaves.get(person, set())
        w = [d for d in range(s, f) if d not in blocked]
        tc.assertEqual(len(w), dur)
        if dur > 0:
            tc.assertNotIn(s, blocked)
        for dep in deps:
            tc.assertGreaterEqual(s, schedule[dep][1])
        work[tid] = (person, set(w))
    ids = list(work)
    for i in ids:
        for j in ids:
            if i < j and work[i][0] == work[j][0]:
                tc.assertFalse(work[i][1] & work[j][1])


class ScheduleTests(unittest.TestCase):
    def test_dependency_order_example(self):
        '''Bagimli is, onceki isin bitisinden once baslamaz: design(3) sonra build(5) icin design (0,3), build (3,8).'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        self.assertEqual(Scheduler(tasks).compute(), {'design': (0, 3), 'build': (3, 8)})

    def test_dependency_order_property(self):
        '''Her isin baslangici, tum bagimliliklarinin bitis gunu veya sonrasinda olur (karmasik ornek).'''
        tasks = {
            'a': (2, (), 'ana'),
            'b': (3, ('a',), 'ali'),
            'c': (2, ('a',), 'ana'),
            'd': (4, ('b', 'c'), 'ali'),
            'e': (1, (), 'ali'),
        }
        sched = Scheduler(tasks).compute()
        assert_valid(self, tasks, {}, sched)
        self.assertGreaterEqual(sched['b'][0], sched['a'][1])
        self.assertGreaterEqual(sched['d'][0], sched['c'][1])

    def test_same_person_no_overlap(self):
        '''Ayni kisinin iki bagimsiz isi ayni gunde calismaz; esitlikte kucuk kimlikli is once planlanir: a(2) ve b(3) icin a (0,2), b (2,5).'''
        tasks = {'a': (2, (), 'ana'), 'b': (3, (), 'ana')}
        self.assertEqual(Scheduler(tasks).compute(), {'a': (0, 2), 'b': (2, 5)})

    def test_person_no_overlap_property(self):
        '''Izinlerle hesaplanan takvimde hicbir kisinin iki isi ayni gunu paylasmaz ve izin gunlerinde calisma yoktur.'''
        tasks = {
            'a': (2, (), 'ana'),
            'b': (3, ('a',), 'ali'),
            'c': (2, ('a',), 'ana'),
            'd': (4, ('b', 'c'), 'ali'),
            'e': (1, (), 'ali'),
        }
        leaves = {'ali': set(range(2, 5)), 'ana': set(range(5, 7))}
        s = Scheduler(tasks)
        s.person_leave('ali', 2, 4)
        sched = s.person_leave('ana', 5, 6)
        assert_valid(self, tasks, leaves, sched)
        self.assertEqual(s.compute(), sched)

    def test_critical_chain(self):
        '''Zincirdeki isler kritiktir: design ve build icin critical_tasks ['build', 'design'] dondurur.'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        self.assertEqual(Scheduler(tasks).critical_tasks(), ['build', 'design'])

    def test_critical_resource_aware(self):
        '''Bagimlilik olmasa da ayni kisiye atanmis isler kritiktir: a(2) ve b(3) ana icin critical_tasks ['a', 'b'] dondurur.'''
        tasks = {'a': (2, (), 'ana'), 'b': (3, (), 'ana')}
        self.assertEqual(Scheduler(tasks).critical_tasks(), ['a', 'b'])

    def test_non_critical_excluded(self):
        '''Bir gun uzamasi proje bitisini uzatmayan is kritik degildir: doc(2, eda) critical_tasks icinde yer almaz, sonuc ['build', 'design'].'''
        tasks = {
            'design': (3, (), 'ana'),
            'build': (5, ('design',), 'ali'),
            'doc': (2, (), 'eda'),
        }
        self.assertEqual(Scheduler(tasks).critical_tasks(), ['build', 'design'])

    def test_critical_tasks_sorted_list(self):
        '''critical_tasks bir liste dondurur ve elemanlari kucukten buyuge siralidir: design, build icin ['build', 'design'].'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        result = Scheduler(tasks).critical_tasks()
        self.assertIsInstance(result, list)
        self.assertEqual(result, ['build', 'design'])
        self.assertEqual(result, sorted(result))

    def test_delay_task_recalculates(self):
        '''Bir isin suresi 2 gun uzayinca takvim yeniden hesaplanir: design 3 -> 5 gun, design (0,5), build (5,10) olur.'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        s = Scheduler(tasks)
        self.assertEqual(s.delay_task('design', 2), {'design': (0, 5), 'build': (5, 10)})

    def test_delay_keeps_started_start_day(self):
        '''Baslamis is gecikmeden etkilenmez: build 2 gun uzayinca design (0,3) kalir, build (3,10) olur.'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        s = Scheduler(tasks)
        self.assertEqual(s.delay_task('build', 2), {'design': (0, 3), 'build': (3, 10)})

    def test_delay_persists(self):
        '''Gecikme Scheduler icinde kalir: delay_task'tan sonra compute() ayni takvimi dondurur.'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        s = Scheduler(tasks)
        sched = s.delay_task('design', 2)
        self.assertEqual(s.compute(), sched)

    def test_delay_zero_accepted(self):
        '''extra_days 0 kabul edilir ve takvimi degistirmez: design icin delay_task(0) (0,3) ve build (3,8) dondurur.'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        s = Scheduler(tasks)
        self.assertEqual(s.delay_task('design', 0), {'design': (0, 3), 'build': (3, 8)})

    def test_delay_unknown_task_keyerror(self):
        '''Bilinmeyen bir is kimligi icin delay_task KeyError verir.'''
        s = Scheduler({'design': (3, (), 'ana')})
        with self.assertRaises(KeyError):
            s.delay_task('nope', 1)

    def test_delay_negative_valueerror(self):
        '''Negatif extra_days (-1) icin delay_task ValueError verir.'''
        s = Scheduler({'design': (3, (), 'ana')})
        with self.assertRaises(ValueError):
            s.delay_task('design', -1)

    def test_person_leave_pauses_task(self):
        '''Calisirken izne cikan kisinin isi duraklar ve kalan gunlerle devam eder: ali 4..6 izinli, build (3,8) yerine (3,11) olur.'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        s = Scheduler(tasks)
        self.assertEqual(s.person_leave('ali', 4, 6), {'design': (0, 3), 'build': (3, 11)})

    def test_leave_moves_start_to_working_day(self):
        '''Izin gununa denk gelen baslangic bir sonraki calisilabilir gune kayar: ali 3. gunde izinliyse build (4,9) olur.'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        s = Scheduler(tasks)
        self.assertEqual(s.person_leave('ali', 3, 3)['build'], (4, 9))

    def test_leave_day_zero_accepted(self):
        '''Izin 0. gunden baslayabilir: ana 0. gunde izinliyse design (1,4) olur.'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        s = Scheduler(tasks)
        self.assertEqual(s.person_leave('ana', 0, 0)['design'], (1, 4))

    def test_leave_single_day_accepted(self):
        '''Tek gunluk izin (first_day == last_day) kabul edilir: ana 1. gunde izinliyse design (0,4) olur.'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        s = Scheduler(tasks)
        sched = s.person_leave('ana', 1, 1)
        self.assertEqual(sched['design'], (0, 4))

    def test_leave_persists(self):
        '''Izin takvimde kalir: person_leave'den sonra compute() ayni takvimi dondurur.'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        s = Scheduler(tasks)
        sched = s.person_leave('ali', 4, 6)
        self.assertEqual(s.compute(), sched)

    def test_leave_last_before_first_valueerror(self):
        '''last_day, first_day degerinden kucukse person_leave ValueError verir (4, 3).'''
        s = Scheduler({'design': (3, (), 'ana')})
        with self.assertRaises(ValueError):
            s.person_leave('ana', 4, 3)

    def test_leave_negative_day_valueerror(self):
        '''Negatif gun numarasi icin person_leave ValueError verir (-1, 2).'''
        s = Scheduler({'design': (3, (), 'ana')})
        with self.assertRaises(ValueError):
            s.person_leave('ana', -1, 2)

    def test_recalculated_schedule_valid_after_changes(self):
        '''Izin ve gecikmeden sonra takvim bagimlilik ve kisi kurallarini saglar; sonuc compute() ile ayni.'''
        tasks = {
            'a': (2, (), 'ana'),
            'b': (3, ('a',), 'ali'),
            'c': (2, ('a',), 'ana'),
            'd': (4, ('b', 'c'), 'ali'),
            'e': (1, (), 'ali'),
        }
        s = Scheduler(tasks)
        s.person_leave('ali', 2, 4)
        sched = s.delay_task('b', 2)
        tasks2 = dict(tasks)
        tasks2['b'] = (5, ('a',), 'ali')
        leaves = {'ali': set(range(2, 5))}
        assert_valid(self, tasks2, leaves, sched)
        self.assertEqual(s.compute(), sched)

    def test_unknown_dependency_keyerror(self):
        '''Bilinmeyen bir bagimlilik kimligi icin Scheduler olusturulurken KeyError verilir.'''
        with self.assertRaises(KeyError):
            Scheduler({'build': (5, ('design',), 'ali')})

    def test_cycle_valueerror(self):
        '''Dairesel bagimlilik (a -> b -> a) Scheduler olusturulurken ValueError verir.'''
        with self.assertRaises(ValueError):
            Scheduler({'a': (1, ('b',), 'ana'), 'b': (1, ('a',), 'ali')})

    def test_self_dependency_valueerror(self):
        '''Bir isin kendisine bagimliligi dongu sayilir ve ValueError verir.'''
        with self.assertRaises(ValueError):
            Scheduler({'a': (1, ('a',), 'ana')})

    def test_negative_duration_valueerror(self):
        '''Negatif sureli is Scheduler olusturulurken ValueError verir (sure -1).'''
        with self.assertRaises(ValueError):
            Scheduler({'a': (-1, (), 'ana')})

    def test_zero_duration_accepted(self):
        '''Sure 0 kabul edilir: tek bos isin takvimi (0, 0) olur.'''
        self.assertEqual(Scheduler({'a': (0, (), 'ana')}).compute(), {'a': (0, 0)})

    def test_returns_integer_days(self):
        '''Takvimdeki baslangic ve bitis gunleri tam sayidir: design icin (0, 3) degerleri int olarak doner.'''
        tasks = {'design': (3, (), 'ana'), 'build': (5, ('design',), 'ali')}
        s, f = Scheduler(tasks).compute()['design']
        self.assertIsInstance(s, int)
        self.assertIsInstance(f, int)
        self.assertEqual((s, f), (0, 3))
