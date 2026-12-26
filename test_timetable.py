import unittest

from timetable import build_schedule, count_idle_hours


def s(hour, day='Mon'):
    return (day, hour)


class BuildScheduleTests(unittest.TestCase):
    def test_returns_room_and_start_for_each_course(self):
        """courses={ders:(sure,ogretmen)}, rooms={oda:kapasite}; tek ders sonucu {ders: (oda, (gun, saat))} olmali."""
        result = build_schedule({'c1': (1, 't1')}, {'s1': ['c1']}, {'t1': {s(8)}}, {'r1': 30}, [s(8)])
        self.assertEqual(result, {'c1': ('r1', s(8))})

    def test_result_has_every_course(self):
        """courses={ders:(sure,ogretmen)} ile iki ders verilince sonuc tam iki anahtar (ders kimligi) icermeli."""
        result = build_schedule({'c1': (1, 't1'), 'c2': (1, 't2')}, {'s1': ['c1'], 's2': ['c2']}, {'t1': {s(8)}, 't2': {s(9)}}, {'r1': 30}, [s(8), s(9)])
        self.assertEqual(set(result.keys()), {'c1', 'c2'})

    def test_teacher_availability_respected(self):
        """Ders (sure,ogretmen)=(1,'t1') yalniz ogretmenin musait oldugu yuvaya konmali: t1 yalniz saat 10 musait."""
        result = build_schedule({'c1': (1, 't1')}, {'s1': ['c1']}, {'t1': {s(10)}}, {'r1': 30}, [s(8), s(9), s(10)])
        self.assertEqual(result['c1'][1], s(10))

    def test_room_capacity_picks_big_enough_room(self):
        """rooms={oda:kapasite}; 3 ogrenci varken kapasitesi 2 olan 'small' degil, kapasitesi 3 olan 'big' secilmeli."""
        enr = {'s1': ['c1'], 's2': ['c1'], 's3': ['c1']}
        result = build_schedule({'c1': (1, 't1')}, enr, {'t1': {s(8)}}, {'small': 2, 'big': 3}, [s(8)])
        self.assertEqual(result['c1'][0], 'big')

    def test_capacity_equal_to_students_allowed(self):
        """courses={ders:(sure,ogretmen)}, rooms={oda:kapasite}; kapasite tam ogrenci sayisina (2) esitse oda kullanilmali: ('r1', (Mon,8))."""
        enr = {'s1': ['c1'], 's2': ['c1']}
        result = build_schedule({'c1': (1, 't1')}, enr, {'t1': {s(8)}}, {'r1': 2}, [s(8)])
        self.assertEqual(result['c1'], ('r1', s(8)))

    def test_capacity_too_small_raises(self):
        """courses={ders:(sure,ogretmen)}; 3 ogrenciye hicbir odada yer yoksa (kapasite 2) ValueError, mesaj 'no conflict-free timetable exists'."""
        enr = {'s1': ['c1'], 's2': ['c1'], 's3': ['c1']}
        with self.assertRaises(ValueError) as cm:
            build_schedule({'c1': (1, 't1')}, enr, {'t1': {s(8)}}, {'r1': 2}, [s(8)])
        self.assertIn('no conflict-free timetable exists', str(cm.exception))

    def test_teacher_clash_raises(self):
        """courses={ders:(sure,ogretmen)}; ayni ogretmenin iki dersi tek musait yuvaya sigmiyorsa ValueError, mesaj 'no conflict-free timetable exists'."""
        courses = {'c1': (1, 't1'), 'c2': (1, 't1')}
        enr = {'s1': ['c1'], 's2': ['c2']}
        with self.assertRaises(ValueError) as cm:
            build_schedule(courses, enr, {'t1': {s(8)}}, {'r1': 5, 'r2': 5}, [s(8)])
        self.assertIn('no conflict-free timetable exists', str(cm.exception))

    def test_student_clash_raises(self):
        """courses={ders:(sure,ogretmen)}; bir ogrencinin iki dersi tek ortak yuvaya sigmiyorsa ValueError, mesaj 'no conflict-free timetable exists'."""
        courses = {'c1': (1, 't1'), 'c2': (1, 't2')}
        enr = {'s1': ['c1', 'c2']}
        with self.assertRaises(ValueError) as cm:
            build_schedule(courses, enr, {'t1': {s(8)}, 't2': {s(8)}}, {'r1': 5, 'r2': 5}, [s(8)])
        self.assertIn('no conflict-free timetable exists', str(cm.exception))

    def test_single_room_clash_raises(self):
        """courses={ders:(sure,ogretmen)}, tek oda ve tek yuvada iki ders ayni odayi kullanamaz: ValueError, mesaj 'no conflict-free timetable exists'."""
        courses = {'c1': (1, 't1'), 'c2': (1, 't2')}
        enr = {'s1': ['c1'], 's2': ['c2']}
        with self.assertRaises(ValueError) as cm:
            build_schedule(courses, enr, {'t1': {s(8)}, 't2': {s(8)}}, {'r1': 5}, [s(8)])
        self.assertIn('no conflict-free timetable exists', str(cm.exception))

    def test_two_rooms_no_room_clash(self):
        """courses={ders:(sure,ogretmen)}; iki ders ayni yuvada ise farkli iki oda almali; ikisi de (Mon,8)'de."""
        courses = {'c1': (1, 't1'), 'c2': (1, 't2')}
        enr = {'s1': ['c1'], 's2': ['c2']}
        result = build_schedule(courses, enr, {'t1': {s(8)}, 't2': {s(8)}}, {'r1': 5, 'r2': 5}, [s(8)])
        self.assertNotEqual(result['c1'][0], result['c2'][0])
        self.assertEqual(result['c1'][1], s(8))
        self.assertEqual(result['c2'][1], s(8))

    def test_student_courses_not_overlapping(self):
        """courses={ders:(sure,ogretmen)}; ortak ogrencili iki ders ayni anda olamaz: farkli baslangic yuvalarina konmali."""
        courses = {'c1': (1, 't1'), 'c2': (1, 't2')}
        enr = {'s1': ['c1', 'c2']}
        result = build_schedule(courses, enr, {'t1': {s(8), s(9)}, 't2': {s(8), s(9)}}, {'r1': 5}, [s(8), s(9)])
        self.assertNotEqual(result['c1'][1], result['c2'][1])

    def test_minimum_idle_chosen(self):
        """courses={ders:(sure,ogretmen)}; 0 bos saat mumkunken count_idle_hours(sonuc, enr, courses) 0 donmeli (t1: 8,10; t2: 8,9,10)."""
        courses = {'c1': (1, 't1'), 'c2': (1, 't2')}
        enr = {'s1': ['c1', 'c2']}
        avail = {'t1': {s(8), s(10)}, 't2': {s(8), s(9), s(10)}}
        result = build_schedule(courses, enr, avail, {'r1': 5}, [s(8), s(9), s(10)])
        self.assertEqual(count_idle_hours(result, enr, courses), 0)

    def test_duration_two_start_consecutive_fits(self):
        """courses={'c1': (2,'t1')}; 2 saatlik ders ardisik musait 8-9 veya 9-10'a konmali: baslangic (Mon,8) veya (Mon,9)."""
        courses = {'c1': (2, 't1')}
        result = build_schedule(courses, {'s1': ['c1']}, {'t1': {s(8), s(9), s(10)}}, {'r1': 5}, [s(8), s(9), s(10)])
        self.assertIn(result['c1'][1], (s(8), s(9)))

    def test_duration_two_start_only_fits(self):
        """courses={'c1': (2,'t1')}; yalniz 8-9 ardisik musaitligi varsa baslangic tam olarak (Mon,8) olmali."""
        courses = {'c1': (2, 't1')}
        result = build_schedule(courses, {'s1': ['c1']}, {'t1': {s(8), s(9)}}, {'r1': 5}, [s(8), s(9), s(10)])
        self.assertEqual(result['c1'][1], s(8))

    def test_duration_crossing_day_raises(self):
        """courses={'c1': (2,'t1')}; 2 saatlik ders gun sinirini asamaz: Pzt 9 ve Sal 8 musaitse ValueError, mesaj 'no conflict-free timetable exists'."""
        courses = {'c1': (2, 't1')}
        slots = [s(8), s(9), s(8, 'Tue')]
        with self.assertRaises(ValueError) as cm:
            build_schedule(courses, {'s1': ['c1']}, {'t1': {s(9), s(8, 'Tue')}}, {'r1': 5}, slots)
        self.assertIn('no conflict-free timetable exists', str(cm.exception))

    def test_zero_duration_raises(self):
        """courses={'c1': (0,'t1')}: sure 0 icin ValueError verilmeli."""
        with self.assertRaises(ValueError):
            build_schedule({'c1': (0, 't1')}, {'s1': ['c1']}, {'t1': {s(8)}}, {'r1': 5}, [s(8)])

    def test_negative_duration_raises(self):
        """courses={'c1': (-1,'t1')}: sure -1 icin ValueError verilmeli."""
        with self.assertRaises(ValueError):
            build_schedule({'c1': (-1, 't1')}, {'s1': ['c1']}, {'t1': {s(8)}}, {'r1': 5}, [s(8)])

    def test_unknown_teacher_raises(self):
        """courses={'c1': (1,'tX')}: ogretmen teacher_availability icinde yoksa ValueError verilmeli."""
        with self.assertRaises(ValueError):
            build_schedule({'c1': (1, 'tX')}, {'s1': ['c1']}, {'t1': {s(8)}}, {'r1': 5}, [s(8)])

    def test_unknown_course_in_enrollments_raises(self):
        """enrollments={'s1': ['cX']}: secilen ders courses icinde yoksa ValueError verilmeli."""
        with self.assertRaises(ValueError):
            build_schedule({'c1': (1, 't1')}, {'s1': ['cX']}, {'t1': {s(8)}}, {'r1': 5}, [s(8)])


class CountIdleHoursTests(unittest.TestCase):
    def test_idle_one_gap(self):
        """Ayni gunde 8 ve 10'daki dersler arasinda 1 bos saat (9) var: count_idle_hours 1 donmeli (courses={ders:(sure,ogretmen)})."""
        schedule = {'c1': ('r1', s(8)), 'c2': ('r1', s(10))}
        courses = {'c1': (1, 't1'), 'c2': (1, 't2')}
        self.assertEqual(count_idle_hours(schedule, {'s1': ['c1', 'c2']}, courses), 1)

    def test_idle_zero_adjacent(self):
        """Ardisik saatlerdeki (8 ve 9) dersler arasinda bos saat yoktur: count_idle_hours 0 donmeli."""
        schedule = {'c1': ('r1', s(8)), 'c2': ('r2', s(9))}
        courses = {'c1': (1, 't1'), 'c2': (1, 't2')}
        self.assertEqual(count_idle_hours(schedule, {'s1': ['c1', 'c2']}, courses), 0)

    def test_idle_zero_different_days(self):
        """Farkli gunlerdeki dersler arasinda bos saat sayilmaz: Pzt 8 ve Sal 10 icin count_idle_hours 0 donmeli."""
        schedule = {'c1': ('r1', s(8)), 'c2': ('r1', s(10, 'Tue'))}
        courses = {'c1': (1, 't1'), 'c2': (1, 't2')}
        self.assertEqual(count_idle_hours(schedule, {'s1': ['c1', 'c2']}, courses), 0)

    def test_idle_multi_hour(self):
        """courses={'c1': (2,'t1')} 8-9'u kaplar; 11'deki ders ile arasinda 10 numarali 1 bos saat: count_idle_hours 1 donmeli."""
        schedule = {'c1': ('r1', s(8)), 'c2': ('r1', s(11))}
        courses = {'c1': (2, 't1'), 'c2': (1, 't2')}
        self.assertEqual(count_idle_hours(schedule, {'s1': ['c1', 'c2']}, courses), 1)

    def test_idle_summed_over_students(self):
        """Toplam bos saat tum ogrencilerin bos saatlerinin toplamidir: ogrenci 1 bos saat, ogrenci 2 bos saat; count_idle_hours 3 donmeli... (1 + 2)."""
        schedule = {'c1': ('r1', s(8)), 'c2': ('r2', s(10)), 'c3': ('r3', s(8)), 'c4': ('r4', s(11))}
        courses = {'c1': (1, 't1'), 'c2': (1, 't2'), 'c3': (1, 't3'), 'c4': (1, 't4')}
        enr = {'s1': ['c1', 'c2'], 's2': ['c3', 'c4']}
        self.assertEqual(count_idle_hours(schedule, enr, courses), 3)

    def test_room_hours_not_counted(self):
        """Yalniz ogrenci programindaki bosluklar sayilir: her ogrencinin tek dersi varsa, sinifta bos saat olsa bile count_idle_hours 0 donmeli."""
        schedule = {'c1': ('r1', s(8)), 'c2': ('r1', s(11))}
        courses = {'c1': (1, 't1'), 'c2': (1, 't2')}
        enr = {'s1': ['c1'], 's2': ['c2']}
        self.assertEqual(count_idle_hours(schedule, enr, courses), 0)

    def test_missing_course_raises_count(self):
        """Ogrencinin sectigi ders schedule icinde yoksa count_idle_hours ValueError vermeli."""
        courses = {'c1': (1, 't1'), 'c2': (1, 't2')}
        with self.assertRaises(ValueError):
            count_idle_hours({'c1': ('r1', s(8))}, {'s1': ['c1', 'c2']}, courses)


if __name__ == '__main__':
    unittest.main()
