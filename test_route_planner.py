import unittest

from route_planner import plan_routes


def all_ids(result):
    ids = []
    for vid in result:
        for entry in result[vid]:
            ids.append(entry[1])
    return ids


class PickupTimeTests(unittest.TestCase):
    def test_pickup_is_school_start_minus_own_travel(self):
        "plan_routes(öğrenci (id, dk) listesi, araç (id, kapasite) listesi, 'HH:MM' okul başlangıcı, gelmeyen id kümesi) sonucu {'v1': [(durak_no, id, 'HH:MM')]}; ('s1',30), 08:00 → (1,'s1','07:30')."
        result = plan_routes([('s1', 30)], [('v1', 1)], '08:00', set())
        self.assertEqual(result['v1'][0], (1, 's1', '07:30'))

    def test_pickup_crosses_hour_boundary(self):
        "plan_routes sonucu anahtar 'v1' altında (durak_no, öğrenci_id, 'HH:MM') listesi döndürür; okul 08:00, süre 75 dk ise üçüncü öğenin saati '06:45'tir."
        result = plan_routes([('s1', 75)], [('v1', 1)], '08:00', set())
        self.assertEqual(result['v1'][0][2], '06:45')

    def test_zero_travel_pickup_equals_school_start(self):
        "plan_routes sonucunda 'v1' anahtarındaki (durak_no, öğrenci_id, 'HH:MM') kaydında, süre 0 dk ve okul başlangıcı '08:00' ise alınma saati '08:00' metni olmalıdır."
        result = plan_routes([('s1', 0)], [('v1', 1)], '08:00', set())
        self.assertEqual(result['v1'][0][2], '08:00')

    def test_pickup_time_format_is_hhmm_with_leading_zero(self):
        "plan_routes sonucu 'v1' altında (durak_no, öğrenci_id, 'HH:MM') kaydı döndürür; okul '09:35', süre 30 dk ise alınma saati '09:05' gibi iki haneli 'HH:MM' metni olmalıdır."
        result = plan_routes([('s1', 30)], [('v1', 1)], '09:35', set())
        self.assertEqual(result['v1'][0][2], '09:05')

    def test_pickup_uses_own_stop_not_route_offset(self):
        "Öğrenci (id, dk) listesi ve 'HH:MM' okul başlangıcıyla, 'v1' altındaki (durak_no, id, 'HH:MM') kayıtlarında 'far' 40 dk için '07:20', 'near' 10 dk için '07:50' olmalıdır."
        result = plan_routes([('far', 40), ('near', 10)], [('v1', 2)], '08:00', set())
        times = dict((sid, t) for _, sid, t in result['v1'])
        self.assertEqual(times['far'], '07:20')
        self.assertEqual(times['near'], '07:50')


class StopOrderTests(unittest.TestCase):
    def test_stops_ordered_farthest_first(self):
        "plan_routes sonucunda 'v1' listesindeki öğrenci id'leri sırasıyla, süresi en büyükten en küçüğe doğru dizilmelidir; süreler 40, 25, 10 ise id sırası ['b','c','a'] olur."
        students = [('a', 10), ('b', 40), ('c', 25)]
        result = plan_routes(students, [('v1', 3)], '08:00', set())
        order = [sid for _, sid, _ in result['v1']]
        self.assertEqual(order, ['b', 'c', 'a'])

    def test_stop_numbers_start_at_one_and_increase(self):
        "plan_routes sonucunda 'v1' listesindeki durak_no değerleri tam sayı olarak 1'den başlayıp her kayıtta 1 artarak gitmeli; üç öğrencide [1, 2, 3] olmalıdır."
        students = [('a', 10), ('b', 40), ('c', 25)]
        result = plan_routes(students, [('v1', 3)], '08:00', set())
        numbers = [n for n, _, _ in result['v1']]
        self.assertEqual(numbers, [1, 2, 3])

    def test_stop_entry_is_order_id_and_time(self):
        "plan_routes sonucunda 'v1' listesinin her elemanı (durak_no, öğrenci_id, 'HH:MM') üçlüsü olmalı; iki öğrencide ilk kayıt (1, 'b', '07:20') olmalıdır."
        result = plan_routes([('a', 10), ('b', 40)], [('v1', 2)], '08:00', set())
        self.assertEqual(result['v1'][0], (1, 'b', '07:20'))


class CapacityTests(unittest.TestCase):
    def test_each_present_student_assigned_exactly_once(self):
        """Gelecek her öğrenci tam bir araca bir kez atanır (5 öğrenci, 2 araç)."""
        students = [('s1', 10), ('s2', 20), ('s3', 30), ('s4', 40), ('s5', 50)]
        result = plan_routes(students, [('v1', 3), ('v2', 3)], '08:00', set())
        self.assertEqual(sorted(all_ids(result)), ['s1', 's2', 's3', 's4', 's5'])

    def test_no_vehicle_exceeds_its_capacity(self):
        "Araç (id, kapasite) listesi [('v1',2),('v2',3)] ve 5 öğrenciyle plan_routes sonucunda 'v1' ve 'v2' listelerinin uzunluğu kendi kapasitelerini aşmamalıdır."
        students = [('s1', 10), ('s2', 20), ('s3', 30), ('s4', 40), ('s5', 50)]
        result = plan_routes(students, [('v1', 2), ('v2', 3)], '08:00', set())
        self.assertLessEqual(len(result['v1']), 2)
        self.assertLessEqual(len(result['v2']), 3)

    def test_total_capacity_exactly_met_is_accepted(self):
        """Gereken koltuk sayısı toplam kapasiteye tam eşitse hata verilmez ve herkes atanır (4 öğrenci, toplam 4)."""
        students = [('s1', 10), ('s2', 20), ('s3', 30), ('s4', 40)]
        result = plan_routes(students, [('v1', 2), ('v2', 2)], '08:00', set())
        self.assertEqual(sorted(all_ids(result)), ['s1', 's2', 's3', 's4'])

    def test_single_vehicle_at_exact_capacity_is_accepted(self):
        """Tek araç, kapasitesi kadar öğrenci alabilir (kapasite 2, 2 öğrenci)."""
        result = plan_routes([('s1', 10), ('s2', 20)], [('v1', 2)], '08:00', set())
        self.assertEqual(sorted(all_ids(result)), ['s1', 's2'])

    def test_overflow_raises_value_error(self):
        """Gereken öğrenci sayısı toplam kapasiteyi aşarsa ValueError fırlatılır (3 öğrenci, toplam 2)."""
        students = [('s1', 10), ('s2', 20), ('s3', 30)]
        with self.assertRaises(ValueError):
            plan_routes(students, [('v1', 1), ('v2', 1)], '08:00', set())


class AbsentStudentTests(unittest.TestCase):
    def test_absent_student_appears_nowhere(self):
        "Gelmeyen id kümesindeki öğrenci ('s2') hiçbir araç listesinde, durak kaydında veya 'HH:MM' alınma saatinde bulunmamalı; kalan öğrenciler id'leriyle ['s1','s3'] olarak yer almalıdır."
        students = [('s1', 10), ('s2', 20), ('s3', 30)]
        result = plan_routes(students, [('v1', 3)], '08:00', {'s2'})
        ids = all_ids(result)
        self.assertNotIn('s2', ids)
        self.assertEqual(sorted(ids), ['s1', 's3'])

    def test_absent_students_do_not_use_capacity(self):
        """Gelmeyen öğrenciler kapasite hesabına girmez (3 öğrenci, 1 gelmiyor, toplam kapasite 2: hata yok)."""
        students = [('s1', 10), ('s2', 20), ('s3', 30)]
        result = plan_routes(students, [('v1', 1), ('v2', 1)], '08:00', {'s3'})
        self.assertEqual(sorted(all_ids(result)), ['s1', 's2'])

    def test_empty_absent_set_keeps_everyone(self):
        """Gelmeyen öğrenci kümesi boşsa tüm öğrenciler plana alınır."""
        students = [('s1', 10), ('s2', 20)]
        result = plan_routes(students, [('v1', 2)], '08:00', set())
        self.assertEqual(sorted(all_ids(result)), ['s1', 's2'])

    def test_result_has_vehicle_id_keys(self):
        """Sonuç sözlüğünün anahtarları araç kimlikleridir (her araç bir öğrenci alır)."""
        result = plan_routes([('s1', 10), ('s2', 20)], [('v1', 1), ('v2', 1)], '08:00', set())
        self.assertEqual(set(result.keys()), {'v1', 'v2'})


if __name__ == '__main__':
    unittest.main()
