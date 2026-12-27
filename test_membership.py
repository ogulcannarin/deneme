import unittest
from datetime import date
from membership import Membership
from gym_schedule import GymSchedule
from attendance_report import monthly_attendance


class MembershipEndDateTest(unittest.TestCase):
    def test_end_date_is_start_plus_duration(self):
        '''Başlangıç 2026-06-01, süre 30 gün olan üyeliğin end_date değeri 2026-07-01 olmalı (başlangıç + süre).'''
        m = Membership('m1', date(2026, 6, 1), 30)
        self.assertEqual(m.end_date, date(2026, 7, 1))

    def test_status_active_before_end_date(self):
        '''end_date gününden önce (2026-06-30) üyelik durumu 'active' olmalı.'''
        m = Membership('m1', date(2026, 6, 1), 30)
        self.assertEqual(m.status(date(2026, 6, 30)), 'active')

    def test_status_expired_from_end_date(self):
        '''end_date gününde (2026-07-01) durum 'expired' olmalı.'''
        m = Membership('m1', date(2026, 6, 1), 30)
        self.assertEqual(m.status(date(2026, 7, 1)), 'expired')


class MembershipFreezeTest(unittest.TestCase):
    def test_freeze_extends_end_by_frozen_days(self):
        '''Üyelik 2026-07-01'de biterken 2026-07-01 ile 2026-07-10 arası dondurulursa end_date 9 gün ileri (2026-07-10) olmalı.'''
        m = Membership('m1', date(2026, 6, 1), 30)
        m.freeze(date(2026, 7, 1), date(2026, 7, 10))
        self.assertEqual(m.end_date, date(2026, 7, 10))

    def test_zero_day_freeze_keeps_end_date(self):
        '''freeze_start ile freeze_end aynı gün olduğunda end_date değişmemeli (0 gün uzatma).'''
        m = Membership('m1', date(2026, 6, 1), 30)
        m.freeze(date(2026, 7, 1), date(2026, 7, 1))
        self.assertEqual(m.end_date, date(2026, 7, 1))

    def test_status_frozen_inside_freeze_period(self):
        '''Dondurma başlangıç gününde ve son gününden önce durum 'frozen' olmalı.'''
        m = Membership('m1', date(2026, 6, 1), 60)
        m.freeze(date(2026, 7, 1), date(2026, 7, 10))
        self.assertEqual(m.status(date(2026, 7, 1)), 'frozen')
        self.assertEqual(m.status(date(2026, 7, 9)), 'frozen')

    def test_status_active_on_freeze_end_date(self):
        '''freeze_end gününde (2026-07-10) üyelik artık dondurulmamış, durum 'active' olmalı.'''
        m = Membership('m1', date(2026, 6, 1), 60)
        m.freeze(date(2026, 7, 1), date(2026, 7, 10))
        self.assertEqual(m.status(date(2026, 7, 10)), 'active')

    def test_early_unfreeze_extends_by_days_actually_frozen(self):
        '''1 Mart-31 Mart planlı dondurma 11 Mart'ta bitirilirse end_date 10 gün uzar ve bitiş 11 Mart olur (2026-04-12).'''
        m = Membership('m1', date(2026, 2, 1), 60)
        m.freeze(date(2026, 3, 1), date(2026, 3, 31))
        m.unfreeze(date(2026, 3, 11))
        self.assertEqual(m.end_date, date(2026, 4, 12))

    def test_status_after_early_unfreeze(self):
        '''Erken dönüşte 10 Mart hâlâ 'frozen', 11 Mart'ta durum 'active' olmalı.'''
        m = Membership('m1', date(2026, 2, 1), 60)
        m.freeze(date(2026, 3, 1), date(2026, 3, 31))
        m.unfreeze(date(2026, 3, 11))
        self.assertEqual(m.status(date(2026, 3, 10)), 'frozen')
        self.assertEqual(m.status(date(2026, 3, 11)), 'active')


class GymCapacityTest(unittest.TestCase):
    def test_bookings_up_to_capacity_are_booked(self):
        '''Kontenjan 2 olan derste ilk iki üye 'booked' almalı.'''
        g = GymSchedule()
        g.add_session('Yoga', date(2026, 6, 3), 2)
        self.assertEqual(g.book('m1', 'Yoga', date(2026, 6, 3), date(2026, 6, 1)), 'booked')
        self.assertEqual(g.book('m2', 'Yoga', date(2026, 6, 3), date(2026, 6, 1)), 'booked')

    def test_full_class_waitlists_extra_member(self):
        '''Dolu derste üçüncü üye 'waitlisted' almalı; bookings ['m1','m2'], waitlist ['m3'] olmalı.'''
        g = GymSchedule()
        g.add_session('Yoga', date(2026, 6, 3), 2)
        g.book('m1', 'Yoga', date(2026, 6, 3), date(2026, 6, 1))
        g.book('m2', 'Yoga', date(2026, 6, 3), date(2026, 6, 1))
        self.assertEqual(g.book('m3', 'Yoga', date(2026, 6, 3), date(2026, 6, 1)), 'waitlisted')
        self.assertEqual(g.bookings('Yoga', date(2026, 6, 3)), ['m1', 'm2'])
        self.assertEqual(g.waitlist('Yoga', date(2026, 6, 3)), ['m3'])

    def test_bookings_never_exceed_capacity_and_waitlist_keeps_arrival_order(self):
        '''Kontenjan 2 iken 5 istekte bookings yalnızca ['m1','m2'] olmalı; bekleme listesi geliş sırasıyla ['m3','m4','m5'] olmalı.'''
        g = GymSchedule()
        g.add_session('Yoga', date(2026, 6, 3), 2)
        for member in ['m1', 'm2', 'm3', 'm4', 'm5']:
            g.book(member, 'Yoga', date(2026, 6, 3), date(2026, 6, 1))
        self.assertEqual(g.bookings('Yoga', date(2026, 6, 3)), ['m1', 'm2'])
        self.assertEqual(g.waitlist('Yoga', date(2026, 6, 3)), ['m3', 'm4', 'm5'])

    def test_cancel_promotes_first_waiting_member(self):
        '''Bir üye iptal ettiğinde bekleme listesinin ilk üyesi derse otomatik yazılmalı; bookings ['m2','m3'], waitlist ['m4','m5'] olmalı.'''
        g = GymSchedule()
        g.add_session('Yoga', date(2026, 6, 3), 2)
        for member in ['m1', 'm2', 'm3', 'm4', 'm5']:
            g.book(member, 'Yoga', date(2026, 6, 3), date(2026, 6, 1))
        g.cancel('m1', 'Yoga', date(2026, 6, 3))
        self.assertEqual(g.bookings('Yoga', date(2026, 6, 3)), ['m2', 'm3'])
        self.assertEqual(g.waitlist('Yoga', date(2026, 6, 3)), ['m4', 'm5'])

    def test_cancel_without_waitlist_frees_seat(self):
        '''Bekleme listesi yokken iptal edilen yer serbest kalmalı; sonraki istek 'booked' almalı.'''
        g = GymSchedule()
        g.add_session('Yoga', date(2026, 6, 3), 1)
        g.book('m1', 'Yoga', date(2026, 6, 3), date(2026, 6, 1))
        g.cancel('m1', 'Yoga', date(2026, 6, 3))
        self.assertEqual(g.book('m2', 'Yoga', date(2026, 6, 3), date(2026, 6, 1)), 'booked')

    def test_sessions_on_different_dates_have_separate_capacity(self):
        '''Aynı dersin farklı tarihli seansları ayrı kontenjana sahip olmalı; ikisi de 'booked' almalı.'''
        g = GymSchedule()
        g.add_session('Yoga', date(2026, 6, 3), 1)
        g.add_session('Yoga', date(2026, 6, 4), 1)
        self.assertEqual(g.book('m1', 'Yoga', date(2026, 6, 3), date(2026, 6, 1)), 'booked')
        self.assertEqual(g.book('m2', 'Yoga', date(2026, 6, 4), date(2026, 6, 1)), 'booked')


class NoShowBlockTest(unittest.TestCase):
    def test_no_show_without_notice_blocks_booking_on_6th_day(self):
        '''Habersiz gelmeme (3 Haziran) sonrası 6 gün içinde (9 Haziran) yeni ayırtma PermissionError vermeli.'''
        g = GymSchedule()
        g.add_session('Yoga', date(2026, 6, 3), 5)
        g.record_no_show('m1', 'Yoga', date(2026, 6, 3), False)
        with self.assertRaises(PermissionError):
            g.book('m1', 'Yoga', date(2026, 6, 3), date(2026, 6, 9))

    def test_block_ends_exactly_7_days_after_no_show(self):
        '''Habersiz gelmemeden tam 7 gün sonra (10 Haziran) ayırtmaya izin verilmeli; sonuç 'booked' olmalı.'''
        g = GymSchedule()
        g.add_session('Yoga', date(2026, 6, 3), 5)
        g.record_no_show('m1', 'Yoga', date(2026, 6, 3), False)
        self.assertEqual(g.book('m1', 'Yoga', date(2026, 6, 3), date(2026, 6, 10)), 'booked')

    def test_block_applies_to_other_classes(self):
        '''Engel tüm derslere uygulanmalı; başka bir derse ayırtma da 4 Haziran'da PermissionError vermeli.'''
        g = GymSchedule()
        g.add_session('Yoga', date(2026, 6, 3), 5)
        g.add_session('Pilates', date(2026, 6, 10), 5)
        g.record_no_show('m1', 'Yoga', date(2026, 6, 3), False)
        with self.assertRaises(PermissionError):
            g.book('m1', 'Pilates', date(2026, 6, 10), date(2026, 6, 4))

    def test_no_show_with_notice_does_not_block(self):
        '''Önceden haber verilerek yapılan gelmeme engel oluşturmamalı; ayırtma 4 Haziran'da 'booked' olmalı.'''
        g = GymSchedule()
        g.add_session('Yoga', date(2026, 6, 3), 5)
        g.record_no_show('m1', 'Yoga', date(2026, 6, 3), True)
        self.assertEqual(g.book('m1', 'Yoga', date(2026, 6, 3), date(2026, 6, 4)), 'booked')

    def test_block_is_per_member(self):
        '''Engel yalnızca gelmeyen üyeye uygulanmalı; m2 aynı gün 'booked' almalı.'''
        g = GymSchedule()
        g.add_session('Yoga', date(2026, 6, 3), 5)
        g.record_no_show('m1', 'Yoga', date(2026, 6, 3), False)
        self.assertEqual(g.book('m2', 'Yoga', date(2026, 6, 3), date(2026, 6, 4)), 'booked')


class MonthlyAttendanceTest(unittest.TestCase):
    def test_counts_attended_classes_per_member(self):
        '''Kayıtlar (member_id, class_name, on, attended) biçiminde; Haziran raporunda katılınan ders sayısı m1 için 2, m2 için 1 olmalı.'''
        records = [
            ('m1', 'Yoga', date(2026, 6, 3), True),
            ('m1', 'Yoga', date(2026, 6, 5), True),
            ('m1', 'Yoga', date(2026, 6, 10), False),
            ('m2', 'Pilates', date(2026, 6, 4), True),
        ]
        report = monthly_attendance(2026, 6, records)
        self.assertEqual(report.get('m1', 0), 2)
        self.assertEqual(report.get('m2', 0), 1)

    def test_ignores_other_months_and_years(self):
        '''Kayıtlar (member_id, class_name, on, attended) biçiminde; Haziran 2026 raporu 30 Mayıs, 1 Temmuz ve Haziran 2025 katılımlarını saymamalı, m1 için sonuç 1 olmalı.'''
        records = [
            ('m1', 'Yoga', date(2026, 5, 30), True),
            ('m1', 'Yoga', date(2026, 6, 3), True),
            ('m1', 'Yoga', date(2026, 7, 1), True),
            ('m1', 'Yoga', date(2025, 6, 3), True),
        ]
        report = monthly_attendance(2026, 6, records)
        self.assertEqual(report.get('m1', 0), 1)

    def test_month_boundaries_are_included(self):
        '''Kayıtlar (member_id, class_name, on, attended) biçiminde; Ocak raporu 1 Ocak ve 31 Ocak katılımlarını sayar, 1 Şubat'ı saymaz; m1 için sonuç 2.'''
        records = [
            ('m1', 'Yoga', date(2026, 1, 1), True),
            ('m1', 'Yoga', date(2026, 1, 31), True),
            ('m1', 'Yoga', date(2026, 2, 1), True),
        ]
        report = monthly_attendance(2026, 1, records)
        self.assertEqual(report.get('m1', 0), 2)

    def test_missed_classes_are_not_counted(self):
        '''Kayıt (member_id, class_name, on, attended) biçiminde; attended False olan kayıtlar sayılmamalı, m3 için sonuç 0 olmalı.'''
        records = [('m3', 'Yoga', date(2026, 6, 3), False)]
        report = monthly_attendance(2026, 6, records)
        self.assertEqual(report.get('m3', 0), 0)


if __name__ == '__main__':
    unittest.main()
