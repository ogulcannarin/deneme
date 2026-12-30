import unittest
import uuid
from datetime import date
from store import Store
from program_runner import run_program


def new_path():
    return '/tmp/kurs_' + uuid.uuid4().hex + '.db'


def new_store():
    return Store(new_path())


def setup_basic(s):
    s.add_candidate('Ayşe Demir', 12)
    s.add_candidate('Mehmet Can', 12)
    s.add_instructor('Ali Kaya')
    s.add_instructor('Zeynep Su')
    s.add_vehicle('34 ABC 123')
    s.add_vehicle('06 XYZ 789')


class CandidateTests(unittest.TestCase):
    def test_candidate_ids_start_at_one(self):
        "add_candidate(ad, gerekli_saat) id döndürür; 'Ayşe Demir' ve sonra 'Mehmet Can' (ikisi de 12 saat) için id'ler sırayla 1 ve 2 olur."
        s = new_store()
        self.assertEqual(s.add_candidate('Ayşe Demir', 12), 1)
        self.assertEqual(s.add_candidate('Mehmet Can', 12), 2)

    def test_remaining_equals_required_hours(self):
        "remaining_hours(aday_id), 'Ayşe Demir' (gerekli saat 12) kaydından sonra 12 döndürür; kalan saat kayıttaki gerekli saate eşittir."
        s = new_store()
        cid = s.add_candidate('Ayşe Demir', 12)
        self.assertEqual(s.remaining_hours(cid), 12)

    def test_each_candidate_keeps_own_required_hours(self):
        "'Ayşe Demir' 12 saat, 'Mehmet Can' 20 saat ile kaydedilir; remaining_hours her aday için kendi gerekli saatini ayrı ayrı döndürür."
        s = new_store()
        a = s.add_candidate('Ayşe Demir', 12)
        b = s.add_candidate('Mehmet Can', 20)
        self.assertEqual(s.remaining_hours(a), 12)
        self.assertEqual(s.remaining_hours(b), 20)

    def test_unknown_candidate_remaining_is_key_error(self):
        '''Olmayan aday (99) için kalan saat sorgusu KeyError verir.'''
        s = new_store()
        with self.assertRaises(KeyError):
            s.remaining_hours(99)


class InstructorVehicleTests(unittest.TestCase):
    def test_instructor_and_vehicle_ids_start_at_one(self):
        "add_instructor('Ali Kaya') ve sonra add_instructor('Zeynep Su') id 1 ve 2; add_vehicle('34 ABC 123') ve sonra add_vehicle('06 XYZ 789') id 1 ve 2 döndürür."
        s = new_store()
        self.assertEqual(s.add_instructor('Ali Kaya'), 1)
        self.assertEqual(s.add_instructor('Zeynep Su'), 2)
        self.assertEqual(s.add_vehicle('34 ABC 123'), 1)
        self.assertEqual(s.add_vehicle('06 XYZ 789'), 2)


class LessonTests(unittest.TestCase):
    def test_schedule_returns_increasing_ids(self):
        "schedule_lesson(aday_id, eğitmen_id, araç_id, 'YYYY-AA-GG SS:DD') id döndürür; (aday 1, eğitmen 1, araç 1, '2026-05-04 09:00') ilk ders id 1, (aday 2, eğitmen 2, araç 2, '2026-05-04 10:00') id 2."
        s = new_store()
        setup_basic(s)
        a = s.schedule_lesson(1, 1, 1, '2026-05-04 09:00')
        b = s.schedule_lesson(2, 2, 2, '2026-05-04 10:00')
        self.assertEqual((a, b), (1, 2))

    def test_same_instructor_same_time_refused(self):
        "Eğitmen 1 için (aday 1, eğitmen 1, araç 1, '2026-05-04 10:00') planlandıktan sonra (aday 2, eğitmen 1, araç 2, '2026-05-04 10:00') ValueError fırlatır."
        s = new_store()
        setup_basic(s)
        s.schedule_lesson(1, 1, 1, '2026-05-04 10:00')
        with self.assertRaises(ValueError):
            s.schedule_lesson(2, 1, 2, '2026-05-04 10:00')

    def test_same_vehicle_same_time_refused(self):
        "Araç 1 için (aday 1, eğitmen 1, araç 1, '2026-05-04 10:00') planlandıktan sonra (aday 2, eğitmen 2, araç 1, '2026-05-04 10:00') ValueError fırlatır."
        s = new_store()
        setup_basic(s)
        s.schedule_lesson(1, 1, 1, '2026-05-04 10:00')
        with self.assertRaises(ValueError):
            s.schedule_lesson(2, 2, 1, '2026-05-04 10:00')

    def test_same_candidate_same_time_refused(self):
        "Aday 1 için (aday 1, eğitmen 1, araç 1, '2026-05-04 10:00') planlandıktan sonra (aday 1, eğitmen 2, araç 2, '2026-05-04 10:00') ValueError fırlatır."
        s = new_store()
        setup_basic(s)
        s.schedule_lesson(1, 1, 1, '2026-05-04 10:00')
        with self.assertRaises(ValueError):
            s.schedule_lesson(1, 2, 2, '2026-05-04 10:00')

    def test_half_hour_apart_clashes(self):
        "Eğitmen 1'in '2026-05-04 10:00' dersi varken aynı eğitmene '2026-05-04 10:30' ve '2026-05-04 09:30' dersleri ValueError fırlatır (her biri ayrı ayrı)."
        s = new_store()
        setup_basic(s)
        s.schedule_lesson(1, 1, 1, '2026-05-04 10:00')
        with self.assertRaises(ValueError):
            s.schedule_lesson(2, 1, 2, '2026-05-04 10:30')
        with self.assertRaises(ValueError):
            s.schedule_lesson(2, 1, 2, '2026-05-04 09:30')

    def test_one_hour_apart_does_not_clash(self):
        "Eğitmen 1'in '2026-05-04 10:00' dersi varken aynı eğitmene '2026-05-04 11:00' dersi eklenir ve schedule_lesson id 2 döndürür."
        s = new_store()
        setup_basic(s)
        s.schedule_lesson(1, 1, 1, '2026-05-04 10:00')
        self.assertEqual(s.schedule_lesson(2, 1, 2, '2026-05-04 11:00'), 2)

    def test_other_day_same_time_no_clash(self):
        "Eğitmen 1'in '2026-05-04 10:00' dersi varken aynı eğitmene '2026-05-05 10:00' dersi eklenir; çakışma sayılmaz ve schedule_lesson id 2 döndürür."
        s = new_store()
        setup_basic(s)
        s.schedule_lesson(1, 1, 1, '2026-05-04 10:00')
        self.assertEqual(s.schedule_lesson(2, 1, 2, '2026-05-05 10:00'), 2)

    def test_refused_lesson_stores_nothing(self):
        "Reddedilen '2026-05-04 10:00' dersi (ValueError) kaydedilmez; sonra complete_lesson(2) KeyError fırlatır, yani 2 numaralı ders yoktur."
        s = new_store()
        setup_basic(s)
        s.schedule_lesson(1, 1, 1, '2026-05-04 10:00')
        with self.assertRaises(ValueError):
            s.schedule_lesson(2, 1, 2, '2026-05-04 10:00')
        with self.assertRaises(KeyError):
            s.complete_lesson(2)

    def test_schedule_unknown_candidate_key_error(self):
        "schedule_lesson(99, 1, 1, '2026-05-04 10:00') with no candidate 99 must raise KeyError; args are candidate_id, instructor_id, vehicle_id, 'YYYY-MM-DD HH:MM' start."
        s = new_store()
        setup_basic(s)
        with self.assertRaises(KeyError):
            s.schedule_lesson(99, 1, 1, '2026-05-04 10:00')

    def test_scheduled_lesson_not_done(self):
        "After schedule_lesson(1, 1, 1, '2026-05-04 09:00') without completing it, remaining_hours(1) is 12; a scheduled lesson does not count as done."
        s = new_store()
        setup_basic(s)
        s.schedule_lesson(1, 1, 1, '2026-05-04 09:00')
        self.assertEqual(s.remaining_hours(1), 12)

    def test_done_lessons_reduce_remaining_one_hour_each(self):
        "Lessons scheduled at '2026-05-04 09:00' and '2026-05-04 11:00' for candidate 1, both completed via complete_lesson, leave remaining_hours(1) at 10; each done lesson counts one hour."
        s = new_store()
        setup_basic(s)
        s.schedule_lesson(1, 1, 1, '2026-05-04 09:00')
        s.schedule_lesson(1, 2, 2, '2026-05-04 11:00')
        s.complete_lesson(1)
        s.complete_lesson(2)
        self.assertEqual(s.remaining_hours(1), 10)

    def test_second_done_mark_refused(self):
        "Completing an already done lesson again via complete_lesson(1) raises ValueError, and remaining_hours(1) stays 11 after the lesson scheduled at '2026-05-04 10:00'."
        s = new_store()
        setup_basic(s)
        s.schedule_lesson(1, 1, 1, '2026-05-04 10:00')
        s.complete_lesson(1)
        with self.assertRaises(ValueError):
            s.complete_lesson(1)
        self.assertEqual(s.remaining_hours(1), 11)

    def test_unknown_lesson_done_key_error(self):
        '''Olmayan ders (99) işaretlenemez: KeyError.'''
        s = new_store()
        setup_basic(s)
        with self.assertRaises(KeyError):
            s.complete_lesson(99)


class ExamTests(unittest.TestCase):
    def test_exam_refused_while_hours_left(self):
        ''''Ayşe Demir' 2 saat, 'Ali Kaya', '34 ABC 123'; ders 2026-05-04 09:00 tamamlanır (kalan 1); record_exam(1,'direksiyon',True) ValueError verir ve exam_results(1) == [].'''
        s = new_store()
        s.add_candidate('Ayşe Demir', 2)
        s.add_instructor('Ali Kaya')
        s.add_vehicle('34 ABC 123')
        s.schedule_lesson(1, 1, 1, '2026-05-04 09:00')
        s.complete_lesson(1)
        with self.assertRaises(ValueError):
            s.record_exam(1, 'direksiyon', True)
        self.assertEqual(s.exam_results(1), [])

    def test_exam_allowed_at_zero_hours(self):
        ''''Ayşe Demir' 1 saat, 'Ali Kaya', '34 ABC 123'; ders 2026-05-04 09:00 planlanıp tamamlanır; record_exam(1,'trafik',True) 1 döner; exam_results(1) == [('trafik', True)].'''
        s = new_store()
        s.add_candidate('Ayşe Demir', 1)
        s.add_instructor('Ali Kaya')
        s.add_vehicle('34 ABC 123')
        s.schedule_lesson(1, 1, 1, '2026-05-04 09:00')
        s.complete_lesson(1)
        self.assertEqual(s.record_exam(1, 'trafik', True), 1)
        self.assertEqual(s.exam_results(1), [('trafik', True)])

    def test_exam_results_in_order_with_fail(self):
        ''''Ayşe Demir' 1 saat, 'Ali Kaya', '34 ABC 123'; ders tamamlanır; sınavlar direksiyon fail sonra trafik pass; exam_results(1) sırası [('direksiyon', False), ('trafik', True)].'''
        s = new_store()
        s.add_candidate('Ayşe Demir', 1)
        s.add_instructor('Ali Kaya')
        s.add_vehicle('34 ABC 123')
        s.schedule_lesson(1, 1, 1, '2026-05-04 09:00')
        s.complete_lesson(1)
        s.record_exam(1, 'direksiyon', False)
        s.record_exam(1, 'trafik', True)
        self.assertEqual(s.exam_results(1), [('direksiyon', False), ('trafik', True)])

    def test_exam_unknown_candidate_key_error(self):
        '''Olmayan aday (99) için sınav kaydı ve sonuç listesi KeyError verir.'''
        s = new_store()
        with self.assertRaises(KeyError):
            s.record_exam(99, 'trafik', True)
        with self.assertRaises(KeyError):
            s.exam_results(99)


class PaymentTests(unittest.TestCase):
    def test_installments_are_monthly_with_equal_amounts(self):
        ''''Ayşe Demir' 12 saat; create_installments(1,6000,3,date(2026,6,1)) 3 id; overdue_installments(date(2026,9,1)) = (1,id,date(2026,6,1),2000), (1,id,date(2026,7,1),2000), (1,id,date(2026,8,1),2000).'''
        s = new_store()
        cid = s.add_candidate('Ayşe Demir', 12)
        ids = s.create_installments(cid, 6000, 3, date(2026, 6, 1))
        self.assertEqual(len(ids), 3)
        rows = s.overdue_installments(date(2026, 9, 1))
        self.assertEqual(rows, [(cid, ids[0], date(2026, 6, 1), 2000), (cid, ids[1], date(2026, 7, 1), 2000), (cid, ids[2], date(2026, 8, 1), 2000)])

    def test_leftover_goes_to_last_installment(self):
        "'Ayşe Demir' 12 saat; create_installments(1,1000,3,date(2026,6,1)); overdue_installments(date(2026,12,1)) tuple'larının 4. alanı (tutar) sırayla 333, 333, 334."
        s = new_store()
        cid = s.add_candidate('Ayşe Demir', 12)
        s.create_installments(cid, 1000, 3, date(2026, 6, 1))
        rows = s.overdue_installments(date(2026, 12, 1))
        self.assertEqual([r[3] for r in rows], [333, 333, 334])

    def test_count_below_one_refused(self):
        'Aday 1 (Ayşe Demir, 12 saat); create_installments(1, 1000, count, date(2026,6,1)) count 0 ve -1 için ValueError verir.'
        s = new_store()
        cid = s.add_candidate('Ayşe Demir', 12)
        with self.assertRaises(ValueError):
            s.create_installments(cid, 1000, 0, date(2026, 6, 1))
        with self.assertRaises(ValueError):
            s.create_installments(cid, 1000, -1, date(2026, 6, 1))

    def test_single_installment_accepted(self):
        ''''Ayşe Demir' 12 saat; create_installments(1, 1000, 1, date(2026,6,1)) 1 id'lik liste; overdue_installments(date(2026,12,1)) == [(1, id, date(2026,6,1), 1000)] (cid, id, due, amount).'''
        s = new_store()
        cid = s.add_candidate('Ayşe Demir', 12)
        ids = s.create_installments(cid, 1000, 1, date(2026, 6, 1))
        self.assertEqual(len(ids), 1)
        self.assertEqual(s.overdue_installments(date(2026, 12, 1)), [(cid, ids[0], date(2026, 6, 1), 1000)])

    def test_installments_unknown_candidate_key_error(self):
        '''Olmayan aday (99) için taksit oluşturulamaz: KeyError.'''
        s = new_store()
        with self.assertRaises(KeyError):
            s.create_installments(99, 1000, 2, date(2026, 6, 1))

    def test_paid_installment_leaves_overdue(self):
        ''''Ayşe Demir' 12 saat; create_installments(1, 6000, 3, date(2026,6,1)); pay_installment(1, date(2026,6,10)); overdue_installments(date(2026,7,2)) yalnız (1, 2, date(2026,7,1), 2000) döner.'''
        s = new_store()
        cid = s.add_candidate('Ayşe Demir', 12)
        s.create_installments(cid, 6000, 3, date(2026, 6, 1))
        s.pay_installment(1, date(2026, 6, 10))
        self.assertEqual(s.overdue_installments(date(2026, 7, 2)), [(cid, 2, date(2026, 7, 1), 2000)])

    def test_due_date_equal_to_date_not_overdue(self):
        "Store: add_candidate('Ayşe Demir', 12); create_installments(1, 6000, 3, date(2026,6,1)); overdue_installments(date(2026,7,1)) is only [(1, 1, date(2026,6,1), 2000)], dates as datetime.date."
        s = new_store()
        cid = s.add_candidate('Ayşe Demir', 12)
        s.create_installments(cid, 6000, 3, date(2026, 6, 1))
        self.assertEqual(s.overdue_installments(date(2026, 7, 1)), [(cid, 1, date(2026, 6, 1), 2000)])

    def test_pay_unknown_installment_key_error(self):
        '''pay_installment(99, date(2026,6,10)) (ikinci argüman datetime.date) KeyError verir; taksit 99 yoktur.'''
        s = new_store()
        with self.assertRaises(KeyError):
            s.pay_installment(99, date(2026, 6, 10))


class PersistenceTests(unittest.TestCase):
    def test_lessons_and_hours_remain_for_new_instance(self):
        ''''Ayşe Demir' 12 saat, 'Ali Kaya', '34 ABC 123'; schedule_lesson(1,1,1,'2026-05-04 09:00'); yeni Store(aynı yol) ile complete_lesson(1) sonra remaining_hours(1) == 11.'''
        path = new_path()
        s = Store(path)
        s.add_candidate('Ayşe Demir', 12)
        s.add_instructor('Ali Kaya')
        s.add_vehicle('34 ABC 123')
        s.schedule_lesson(1, 1, 1, '2026-05-04 09:00')
        s2 = Store(path)
        s2.complete_lesson(1)
        self.assertEqual(s2.remaining_hours(1), 11)

    def test_exam_and_installments_remain_for_new_instance(self):
        ''''Ayşe Demir' 1 saat, 'Ali Kaya', '34 ABC 123'; ders tamamlanır; record_exam(1,'trafik',True); create_installments(1,1000,2,date(2026,6,1)); yeni Store(aynı yol) ikisini gösterir.'''
        path = new_path()
        s = Store(path)
        s.add_candidate('Ayşe Demir', 1)
        s.add_instructor('Ali Kaya')
        s.add_vehicle('34 ABC 123')
        s.schedule_lesson(1, 1, 1, '2026-05-04 09:00')
        s.complete_lesson(1)
        s.record_exam(1, 'trafik', True)
        s.create_installments(1, 1000, 2, date(2026, 6, 1))
        s2 = Store(path)
        self.assertEqual(s2.exam_results(1), [('trafik', True)])
        self.assertEqual(len(s2.overdue_installments(date(2026, 12, 1))), 2)


class ProgramTests(unittest.TestCase):
    def test_registered_records_are_listed_after_restart(self):
        ''''added candidate/instructor/vehicle 1' yazar; yeniden başlatmadan sonra list 'candidate 1: Ayşe Demir', 'instructor 1: Ali Kaya', 'vehicle 1: 34 ABC 123' gösterir.'''
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-candidate', 'Ayşe Demir', '12'], shows=['added candidate 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-instructor', 'Ali Kaya'], shows=['added instructor 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-vehicle', '34 ABC 123'], shows=['added vehicle 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'list'], shows=['candidate 1: Ayşe Demir', 'instructor 1: Ali Kaya', 'vehicle 1: 34 ABC 123'])

    def test_done_lesson_reduces_remaining_in_program(self):
        ''''added candidate/instructor/vehicle 1', 'scheduled lesson 1', 'done lesson 1' yazar; yeniden başlatmadan sonra remaining 1 'remaining: 11' gösterir, 'remaining: 12' göstermez.'''
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-candidate', 'Ayşe Demir', '12'], shows=['added candidate 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-instructor', 'Ali Kaya'], shows=['added instructor 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-vehicle', '34 ABC 123'], shows=['added vehicle 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'schedule', '1', '1', '1', '2026-05-04 10:00'], shows=['scheduled lesson 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'done', '1'], shows=['done lesson 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'remaining', '1'], shows=['remaining: 11'], hides=['remaining: 12'])

    def test_instructor_clash_refused_in_program(self):
        '''Kayıt 'added candidate/instructor/vehicle N' yazar; ders 'scheduled lesson 1'; aynı eğitmen 10:30 dersi 'refused: instructor busy at 2026-05-04 10:30' yazar.'''
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-candidate', 'Ayşe Demir', '12'], shows=['added candidate 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-candidate', 'Mehmet Can', '12'], shows=['added candidate 2'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-instructor', 'Ali Kaya'], shows=['added instructor 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-instructor', 'Zeynep Su'], shows=['added instructor 2'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-vehicle', '34 ABC 123'], shows=['added vehicle 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-vehicle', '06 XYZ 789'], shows=['added vehicle 2'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'schedule', '1', '1', '1', '2026-05-04 10:00'], shows=['scheduled lesson 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'schedule', '2', '1', '2', '2026-05-04 10:30'], shows=['refused: instructor busy at 2026-05-04 10:30'])

    def test_candidate_clash_refused_in_program(self):
        ''''added candidate/instructor/vehicle N' ve ders 'scheduled lesson 1' yazar; aday 1 için 10:30 dersi 'refused: candidate busy at 2026-05-04 10:30' yazar.'''
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-candidate', 'Ayşe Demir', '12'], shows=['added candidate 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-instructor', 'Ali Kaya'], shows=['added instructor 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-instructor', 'Zeynep Su'], shows=['added instructor 2'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-vehicle', '34 ABC 123'], shows=['added vehicle 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-vehicle', '06 XYZ 789'], shows=['added vehicle 2'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'schedule', '1', '1', '1', '2026-05-04 10:00'], shows=['scheduled lesson 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'schedule', '1', '2', '2', '2026-05-04 10:30'], shows=['refused: candidate busy at 2026-05-04 10:30'])

    def test_second_done_mark_refused_in_program(self):
        ''''scheduled lesson 1', 'done lesson 1' yazar; ikinci 'done 1' 'refused: lesson already done' gösterir; sonra remaining 1 'remaining: 11' (10 değil) gösterir.'''
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-candidate', 'Ayşe Demir', '12'], shows=['added candidate 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-instructor', 'Ali Kaya'], shows=['added instructor 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-vehicle', '34 ABC 123'], shows=['added vehicle 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'schedule', '1', '1', '1', '2026-05-04 10:00'], shows=['scheduled lesson 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'done', '1'], shows=['done lesson 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'done', '1'], shows=['refused: lesson already done'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'remaining', '1'], shows=['remaining: 11'], hides=['remaining: 10'])

    def test_exam_refused_with_hours_left_in_program(self):
        ''''Mehmet Can Yılmaz' 1 saat kaydı 'added candidate 1' yazar; kalan 1 iken 'refused: 1 hours remaining'; sonra 'scheduled lesson 1', 'done lesson 1', 'recorded exam 1', 'recorded exam 2'.'''
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-candidate', 'Mehmet Can Yılmaz', '1'], shows=['added candidate 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-instructor', 'Ali Kaya'], shows=['added instructor 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-vehicle', '34 ABC 123'], shows=['added vehicle 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'exam', '1', 'trafik', 'pass'], shows=['refused: 1 hours remaining'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'schedule', '1', '1', '1', '2026-05-04 09:00'], shows=['scheduled lesson 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'done', '1'], shows=['done lesson 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'exam', '1', 'trafik', 'pass'], shows=['recorded exam 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'exam', '1', 'direksiyon', 'fail'], shows=['recorded exam 2'])

    def test_exam_results_kept_after_restart_in_program(self):
        '''1 saatlik aday bir ders tamamlar; sınavlar 'recorded exam 1', 'recorded exam 2' yazar; yeniden başlatmadan sonra results 1 'trafik: passed' ve 'direksiyon: failed' gösterir.'''
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-candidate', 'Mehmet Can Yılmaz', '1'], shows=['added candidate 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-instructor', 'Ali Kaya'], shows=['added instructor 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-vehicle', '34 ABC 123'], shows=['added vehicle 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'schedule', '1', '1', '1', '2026-05-04 09:00'], shows=['scheduled lesson 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'done', '1'], shows=['done lesson 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'exam', '1', 'trafik', 'pass'], shows=['recorded exam 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'exam', '1', 'direksiyon', 'fail'], shows=['recorded exam 2'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'results', '1'], shows=['trafik: passed', 'direksiyon: failed'])

    def test_fee_payment_and_overdue_in_program(self):
        '''fee 1 6000 3 2026-06-01: 'installment 1: 2000 due 2026-06-01'; pay 1 2026-06-10: 'paid installment 1'; overdue 2026-07-15: 'installment 2 of candidate 1: 2000 due 2026-07-01' (1 ve 3 gösterilmez).'''
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'add-candidate', 'Ayşe Demir', '12'], shows=['added candidate 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'fee', '1', '6000', '3', '2026-06-01'], shows=['installment 1: 2000 due 2026-06-01'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'pay', '1', '2026-06-10'], shows=['paid installment 1'])
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'overdue', '2026-07-15'], shows=['installment 2 of candidate 1: 2000 due 2026-07-01'], hides=['installment 1 of candidate', 'installment 3 of candidate'])

    def test_unknown_candidate_message_in_program(self):
        '''Olmayan aday 9 için kalan saat sorgusu 'refused: unknown candidate 9' yazar.'''
        run_program(self, 'surucu_kursu.py', args=['--db', 'kurs.db', 'remaining', '9'], shows=['refused: unknown candidate 9'])
