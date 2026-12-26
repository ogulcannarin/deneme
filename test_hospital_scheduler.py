import unittest
from datetime import datetime
from hospital_scheduler import Scheduler


def dt(hour, minute=0):
    return datetime(2030, 1, 1, hour, minute)


def make_scheduler():
    s = Scheduler()
    s.add_doctor('d1', 'cardio', dt(8), dt(17))
    s.add_doctor('d2', 'cardio', dt(8), dt(17))
    s.add_doctor('d3', 'neuro', dt(8), dt(17))
    return s


class BookingTests(unittest.TestCase):
    def setUp(self):
        self.s = make_scheduler()

    def test_book_record(self):
        'book(p1, cardio, d1, 09:00, 10:00, 2) dönen randevu patient_id, branch, doctor_id, start, end, urgency=2 ve status=booked alanlarını taşır; zamanlar datetime değeridir.'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 2)
        self.assertEqual(a.patient_id, 'p1')
        self.assertEqual(a.branch, 'cardio')
        self.assertEqual(a.doctor_id, 'd1')
        self.assertEqual(a.start, dt(9))
        self.assertEqual(a.end, dt(10))
        self.assertEqual(a.urgency, 2)
        self.assertEqual(a.status, 'booked')

    def test_branch_mismatch(self):
        'add_doctor ile cardio branşına tanımlı d1, neuro branşı için book çağrıldığında ValueError fırlatır.'
        with self.assertRaises(ValueError):
            self.s.book('p1', 'neuro', 'd1', dt(9), dt(10), 1)

    def test_unknown_doctor(self):
        'add_doctor ile tanımlanmamış doktor kimliği (zz) için book ValueError fırlatır.'
        with self.assertRaises(ValueError):
            self.s.book('p1', 'cardio', 'zz', dt(9), dt(10), 1)

    def test_before_availability(self):
        'randevunun başlangıcı doktorun çalışma başlangıcından (08:00) önceyse book ValueError fırlatır; zaman argümanları datetime değeridir.'
        with self.assertRaises(ValueError):
            self.s.book('p1', 'cardio', 'd1', dt(7, 59), dt(8, 30), 1)

    def test_at_availability_bounds_accepted(self):
        'çalışma saatinin tam başlangıcı (08:00) ve tam bitişi (17:00) için randevu kabul edilir ve status booked olur; zaman argümanları datetime değeridir.'
        a = self.s.book('p1', 'cardio', 'd1', dt(8), dt(9), 1)
        b = self.s.book('p2', 'cardio', 'd1', dt(16), dt(17), 1)
        self.assertEqual(a.status, 'booked')
        self.assertEqual(b.status, 'booked')

    def test_after_availability_end(self):
        'randevunun bitişi doktorun çalışma bitişinden (17:00) bir dakika sonraysa book ValueError fırlatır; zaman argümanları datetime değeridir.'
        with self.assertRaises(ValueError):
            self.s.book('p1', 'cardio', 'd1', dt(16, 30), dt(17, 1), 1)


class OverlapTests(unittest.TestCase):
    def setUp(self):
        self.s = make_scheduler()

    def test_same_doctor_partial_overlap_refused(self):
        'aynı doktorun kısmen çakışan ikinci randevusu ValueError ile reddedilir.'
        self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        with self.assertRaises(ValueError):
            self.s.book('p2', 'cardio', 'd1', dt(9, 30), dt(10, 30), 1)

    def test_same_doctor_contained_overlap_refused(self):
        'aynı doktorun mevcut randevunun içinde kalan randevusu ValueError ile reddedilir.'
        self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        with self.assertRaises(ValueError):
            self.s.book('p2', 'cardio', 'd1', dt(9, 15), dt(9, 45), 1)

    def test_back_to_back_accepted(self):
        'bitişi mevcut randevunun başlangıcına eşit olan ve başlangıcı mevcut bitişe eşit olan randevular kabul edilir (status booked).'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        b = self.s.book('p2', 'cardio', 'd1', dt(10), dt(11), 1)
        c = self.s.book('p3', 'cardio', 'd1', dt(8), dt(9), 1)
        self.assertEqual(a.status, 'booked')
        self.assertEqual(b.status, 'booked')
        self.assertEqual(c.status, 'booked')

    def test_same_patient_overlap_other_doctor_refused(self):
        'aynı hastanın farklı doktorla çakışan randevusu ValueError ile reddedilir.'
        self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        with self.assertRaises(ValueError):
            self.s.book('p1', 'cardio', 'd2', dt(9, 30), dt(10, 30), 1)

    def test_refused_booking_creates_nothing(self):
        'reddedilen çakışan randevu hastanın appointments_of listesine eklenmez; p1 için liste 1 kayıt içerir.'
        self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        with self.assertRaises(ValueError):
            self.s.book('p1', 'cardio', 'd2', dt(9, 30), dt(10, 30), 1)
        self.assertEqual(len(self.s.appointments_of('p1')), 1)

    def test_different_doctor_same_time_accepted(self):
        'farklı hastalar aynı saatte farklı doktorlardan randevu alabilir (status booked).'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        b = self.s.book('p2', 'cardio', 'd2', dt(9), dt(10), 1)
        self.assertEqual(a.status, 'booked')
        self.assertEqual(b.status, 'booked')


class CancelTests(unittest.TestCase):
    def setUp(self):
        self.s = make_scheduler()

    def test_cancel_none_when_nobody_waits(self):
        'bekleme listesinde kimse yoksa cancel(id) None döndürür; id, book ile dönen randevu kaydının id alanıdır.'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        self.assertIsNone(self.s.cancel(a.id))

    def test_cancelled_appointment_not_listed(self):
        'iptal edilen randevu appointments_of listesinde yer almaz; yalnızca iptal edilmiş randevusu olan hastanın listesi boştur (uzunluk 0).'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        self.s.cancel(a.id)
        self.assertEqual(len(self.s.appointments_of('p1')), 0)

    def test_cancelled_slot_bookable_again(self):
        'cancel(id) sonrası aynı doktor ve aynı saat için book(p2, cardio, d1, 09:00, 10:00, 1) yeni bir randevu döndürür ve status booked olur.'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        self.s.cancel(a.id)
        b = self.s.book('p2', 'cardio', 'd1', dt(9), dt(10), 1)
        self.assertEqual(b.status, 'booked')

    def test_cancel_moves_waiting_patient(self):
        'join_waitlist(p2, cardio, d1, 09:00, 10:00, 2) ile bekleyen hasta iptalde yerleşir: cancel p2 döndürür; appointments_of(p2) aynı start, end, urgency=2 ve status=booked bir randevu içerir.'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        self.s.join_waitlist('p2', 'cardio', 'd1', dt(9), dt(10), 2)
        moved = self.s.cancel(a.id)
        self.assertEqual(moved, 'p2')
        mine = self.s.appointments_of('p2')
        self.assertEqual(len(mine), 1)
        self.assertEqual(mine[0].start, dt(9))
        self.assertEqual(mine[0].end, dt(10))
        self.assertEqual(mine[0].urgency, 2)
        self.assertEqual(mine[0].status, 'booked')

    def test_moved_patient_not_placed_twice(self):
        'bekleme listesinden yerleştirilen hasta için oluşan randevunun id si ile cancel çağrısı, kimse beklemiyorsa None döndürür.'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        self.s.join_waitlist('p2', 'cardio', 'd1', dt(9), dt(10), 2)
        self.s.cancel(a.id)
        mine = self.s.appointments_of('p2')
        self.assertIsNone(self.s.cancel(mine[0].id))

    def test_urgency_highest_first(self):
        'bekleyenler arasında en yüksek aciliyet önce yerleşir: p2 (1), p3 (3), p4 (3) bekliyorsa iptallerde sırayla p3, p4, p2 döner.'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        self.s.join_waitlist('p2', 'cardio', 'd1', dt(9), dt(10), 1)
        self.s.join_waitlist('p3', 'cardio', 'd1', dt(9), dt(10), 3)
        self.s.join_waitlist('p4', 'cardio', 'd1', dt(9), dt(10), 3)
        self.assertEqual(self.s.cancel(a.id), 'p3')
        b = self.s.appointments_of('p3')[0]
        self.assertEqual(self.s.cancel(b.id), 'p4')
        c = self.s.appointments_of('p4')[0]
        self.assertEqual(self.s.cancel(c.id), 'p2')

    def test_equal_urgency_arrival_order(self):
        'eşit aciliyetli (2) bekleyenlerde önce katılan hasta yerleşir: iptallerde sırayla p2, sonra p3 döner.'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        self.s.join_waitlist('p2', 'cardio', 'd1', dt(9), dt(10), 2)
        self.s.join_waitlist('p3', 'cardio', 'd1', dt(9), dt(10), 2)
        self.assertEqual(self.s.cancel(a.id), 'p2')
        b = self.s.appointments_of('p2')[0]
        self.assertEqual(self.s.cancel(b.id), 'p3')

    def test_other_time_waiter_not_moved(self):
        'join_waitlist(p2, cardio, d1, 10:00, 11:00, 1) ile farklı saat için bekleyen hasta, 09:00-10:00 iptalinde yerleşmez; cancel None döndürür.'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        self.s.join_waitlist('p2', 'cardio', 'd1', dt(10), dt(11), 1)
        self.assertIsNone(self.s.cancel(a.id))

    def test_other_doctor_waiter_not_moved(self):
        'join_waitlist(p2, cardio, d2, 09:00, 10:00, 1) ile farklı doktor için bekleyen hasta, d1 randevusunun iptalinde yerleşmez; cancel None döndürür.'
        a = self.s.book('p1', 'cardio', 'd1', dt(9), dt(10), 1)
        self.s.join_waitlist('p2', 'cardio', 'd2', dt(9), dt(10), 1)
        self.assertIsNone(self.s.cancel(a.id))


class WaitlistTests(unittest.TestCase):
    def setUp(self):
        self.s = make_scheduler()

    def test_join_entry_fields(self):
        'join_waitlist(p1, cardio, d1, 09:00, 10:00, 4) dönen kayıt patient_id, doctor_id, start, end ve urgency=4 alanlarını girilen değerlerle taşır.'
        w = self.s.join_waitlist('p1', 'cardio', 'd1', dt(9), dt(10), 4)
        self.assertEqual(w.patient_id, 'p1')
        self.assertEqual(w.doctor_id, 'd1')
        self.assertEqual(w.start, dt(9))
        self.assertEqual(w.end, dt(10))
        self.assertEqual(w.urgency, 4)
