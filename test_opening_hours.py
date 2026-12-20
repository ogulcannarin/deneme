import unittest
from opening_hours import is_open

MAIN = 'Pzt-Cum 09:00-18:00; Cmt 10:00-14:00'


class OpeningHoursTest(unittest.TestCase):

    def test_opening_time_is_inclusive(self):
        """Pzt-Cum 09:00-18:00 metninde Pzt 09:00 açık (açılış saati dahil) olmalı."""
        self.assertIs(is_open(MAIN, 'Pzt', '09:00'), True)

    def test_closing_time_is_exclusive(self):
        """Pzt 17:59 açık, Pzt 18:00 kapalı olmalı (kapanış saati dahil değil; 09:00 <= saat < 18:00)."""
        self.assertIs(is_open(MAIN, 'Pzt', '17:59'), True)
        self.assertIs(is_open(MAIN, 'Pzt', '18:00'), False)

    def test_before_opening_is_closed(self):
        """Pzt 08:59 ve Pzt 00:00 kapalı, Pzt 09:00 açık olmalı."""
        self.assertIs(is_open(MAIN, 'Pzt', '08:59'), False)
        self.assertIs(is_open(MAIN, 'Pzt', '00:00'), False)
        self.assertIs(is_open(MAIN, 'Pzt', '09:00'), True)

    def test_day_range_covers_every_day_from_first_to_last(self):
        """Pzt-Cum aralığı Pzt, Sal, Çar, Per, Cum günlerinin hepsini kapsamalı; 12:00'de hepsi açık olmalı."""
        for day in ['Pzt', 'Sal', 'Çar', 'Per', 'Cum']:
            self.assertIs(is_open(MAIN, day, '12:00'), True, day)
        self.assertIs(is_open(MAIN, 'Cmt', '12:00'), True)
        self.assertIs(is_open('Pzt-Cum 09:00-18:00', 'Cmt', '12:00'), False)

    def test_unmentioned_day_is_closed(self):
        """Metinde yazılmayan gün (Paz) kapalı olmalı; yazılan gün (Pzt 12:00) açık olmalı."""
        self.assertIs(is_open('Pzt-Cum 09:00-18:00', 'Paz', '12:00'), False)
        self.assertIs(is_open('Pzt-Cum 09:00-18:00', 'Pzt', '12:00'), True)

    def test_second_segment_applies_to_its_day(self):
        """Cmt 10:00-14:00 segmenti yalnızca Cmt için geçerli: Cmt 13:45 açık, Cmt 14:00 ve 09:59 kapalı, Cmt 10:00 açık olmalı."""
        self.assertIs(is_open(MAIN, 'Cmt', '13:45'), True)
        self.assertIs(is_open(MAIN, 'Cmt', '10:00'), True)
        self.assertIs(is_open(MAIN, 'Cmt', '14:00'), False)
        self.assertIs(is_open(MAIN, 'Cmt', '09:59'), False)
        self.assertIs(is_open(MAIN, 'Pzt', '13:45'), True)

    def test_single_day_segment(self):
        """'Çar 08:00-12:00' yalnızca Çarşamba için: Çar 08:00 ve 11:59 açık, Çar 12:00 kapalı, Per ve Sal 10:00 kapalı olmalı."""
        text = 'Çar 08:00-12:00'
        self.assertIs(is_open(text, 'Çar', '08:00'), True)
        self.assertIs(is_open(text, 'Çar', '11:59'), True)
        self.assertIs(is_open(text, 'Çar', '12:00'), False)
        self.assertIs(is_open(text, 'Per', '10:00'), False)
        self.assertIs(is_open(text, 'Sal', '10:00'), False)

    def test_overnight_part_after_midnight_is_open_next_day(self):
        """'Cmt 20:00-02:00' ise Paz 01:00 ve 01:59 açık, Paz 02:00 kapalı olmalı."""
        text = 'Cmt 20:00-02:00'
        self.assertIs(is_open(text, 'Paz', '01:00'), True)
        self.assertIs(is_open(text, 'Paz', '01:59'), True)
        self.assertIs(is_open(text, 'Paz', '02:00'), False)

    def test_overnight_evening_part_is_open_same_day(self):
        """'Cmt 20:00-02:00' ise Cmt 20:00 ve 23:59 açık, Cmt 19:59 kapalı olmalı."""
        text = 'Cmt 20:00-02:00'
        self.assertIs(is_open(text, 'Cmt', '20:00'), True)
        self.assertIs(is_open(text, 'Cmt', '23:59'), True)
        self.assertIs(is_open(text, 'Cmt', '19:59'), False)

    def test_overnight_does_not_open_early_on_its_own_day(self):
        """'Cmt 20:00-02:00' ise Cmt 01:00 kapalı (önceki gün Per yazılmadı), Paz 20:00 kapalı, Cmt 20:00 açık olmalı."""
        text = 'Cmt 20:00-02:00'
        self.assertIs(is_open(text, 'Cmt', '01:00'), False)
        self.assertIs(is_open(text, 'Paz', '20:00'), False)
        self.assertIs(is_open(text, 'Cmt', '20:00'), True)

    def test_overnight_wraps_from_sunday_to_monday(self):
        """'Paz 23:00-02:00' ise Pzt 01:00 açık, Paz 23:30 açık, Pzt 02:00 kapalı olmalı."""
        text = 'Paz 23:00-02:00'
        self.assertIs(is_open(text, 'Pzt', '01:00'), True)
        self.assertIs(is_open(text, 'Paz', '23:30'), True)
        self.assertIs(is_open(text, 'Pzt', '02:00'), False)

    def test_overnight_day_range(self):
        """'Cum-Cmt 22:00-03:00' ise Cum 22:00 açık, Paz 02:00 açık (Cmt'den taşma), Pzt 01:00 kapalı olmalı."""
        text = 'Cum-Cmt 22:00-03:00'
        self.assertIs(is_open(text, 'Cum', '22:00'), True)
        self.assertIs(is_open(text, 'Paz', '02:00'), True)
        self.assertIs(is_open(text, 'Pzt', '01:00'), False)

    def test_midnight_start_boundary(self):
        """'Pzt 00:00-06:00' ise Pzt 00:00 ve 05:59 açık, Pzt 06:00 kapalı olmalı."""
        text = 'Pzt 00:00-06:00'
        self.assertIs(is_open(text, 'Pzt', '00:00'), True)
        self.assertIs(is_open(text, 'Pzt', '05:59'), True)
        self.assertIs(is_open(text, 'Pzt', '06:00'), False)

    def test_returns_boolean(self):
        """is_open açık için tam True, kapalı için tam False döndürmeli."""
        self.assertIs(is_open(MAIN, 'Pzt', '10:00'), True)
        self.assertIs(is_open(MAIN, 'Paz', '10:00'), False)
