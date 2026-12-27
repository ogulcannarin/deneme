import datetime
import unittest

from clinic import Clinic
from klinik import main
from program_runner import run_program

D = datetime.date
DT = datetime.datetime
TABLE = {'cat': [(0, 12), (12, 36)], 'dog': [(0, 24)]}


def add_pets(c, count):
    ids = []
    for i in range(count):
        ids.append(c.add_animal('Pet ' + str(i + 1), 'cat', D(2023, 4, 1), 'Owner ' + str(i + 1)))
    return ids


class ClinicTests(unittest.TestCase):
    def test_add_animal_returns_distinct_int_ids(self):
        """add_animal(ad, tur, dogum, sahip) her cagrida farkli int id dondurur; ornek ('Can Dost','cat',2023-04-01,'Ayse Demir') ve ('Pamuk','cat',2023-04-01,'Mehmet Ok')."""
        c = Clinic(TABLE)
        a = c.add_animal('Can Dost', 'cat', D(2023, 4, 1), 'Ayse Demir')
        b = c.add_animal('Pamuk', 'cat', D(2023, 4, 1), 'Mehmet Ok')
        self.assertIsInstance(a, int)
        self.assertIsInstance(b, int)
        self.assertNotEqual(a, b)

    def test_next_vaccine_eleven_months_uses_first_band(self):
        """add_animal('Can Dost','cat',2023-04-01,'Ayse Demir') ve record_vaccine(id,'Karma',2024-03-01) sonrasi next_vaccine_date 2025-03-01 dondurur (yas 11 ay, ilk aralik)."""
        c = Clinic(TABLE)
        aid = c.add_animal('Can Dost', 'cat', D(2023, 4, 1), 'Ayse Demir')
        c.record_vaccine(aid, 'Karma', D(2024, 3, 1))
        self.assertEqual(c.next_vaccine_date(aid), D(2025, 3, 1))

    def test_next_vaccine_one_day_under_twelve_months_uses_first_band(self):
        """add_animal('Can Dost','cat',2023-03-02,'Ayse Demir') ve record_vaccine(id,'Karma',2024-03-01): yas 11 tam ay oldugu icin ilk aralik, sonuc 2025-03-01."""
        c = Clinic(TABLE)
        aid = c.add_animal('Can Dost', 'cat', D(2023, 3, 2), 'Ayse Demir')
        c.record_vaccine(aid, 'Karma', D(2024, 3, 1))
        self.assertEqual(c.next_vaccine_date(aid), D(2025, 3, 1))

    def test_next_vaccine_exactly_twelve_months_uses_second_band(self):
        """add_animal('Can Dost','cat',2023-03-01,'Ayse Demir') ve record_vaccine(id,'Karma',2024-03-01): yas tam 12 ay, ikinci aralik, sonuc 2027-03-01."""
        c = Clinic(TABLE)
        aid = c.add_animal('Can Dost', 'cat', D(2023, 3, 1), 'Ayse Demir')
        c.record_vaccine(aid, 'Karma', D(2024, 3, 1))
        self.assertEqual(c.next_vaccine_date(aid), D(2027, 3, 1))

    def test_next_vaccine_uses_latest_vaccination_date(self):
        """add_animal('Can Dost','cat',2023-03-01,'Ayse Demir'); record_vaccine 'Karma' 2024-03-01 ve 'Losemi' 2023-06-01: en gec tarih (2024-03-01, yas 12 ay) esas, sonuc 2027-03-01."""
        c = Clinic(TABLE)
        aid = c.add_animal('Can Dost', 'cat', D(2023, 3, 1), 'Ayse Demir')
        c.record_vaccine(aid, 'Karma', D(2024, 3, 1))
        c.record_vaccine(aid, 'Losemi', D(2023, 6, 1))
        self.assertEqual(c.next_vaccine_date(aid), D(2027, 3, 1))

    def test_next_vaccine_dog_uses_species_table(self):
        """add_animal('Karabas','dog',2023-04-01,'Mehmet Ok') ve record_vaccine 'Kuduz' 2024-03-01: kopek satiri (24 ay) kullanilir, sonuc 2026-03-01."""
        c = Clinic(TABLE)
        aid = c.add_animal('Karabas', 'dog', D(2023, 4, 1), 'Mehmet Ok')
        c.record_vaccine(aid, 'Kuduz', D(2024, 3, 1))
        self.assertEqual(c.next_vaccine_date(aid), D(2026, 3, 1))

    def test_overdue_lists_late_animal_with_owner_and_vaccine(self):
        """overdue(2025-03-02): 'Can Dost' (sahip 'Ayse Demir', asi 'Karma', 2024-03-01 asisi) icin tuple ('Can Dost','Ayse Demir','Karma',2025-03-01) doner."""
        c = Clinic(TABLE)
        aid = c.add_animal('Can Dost', 'cat', D(2023, 4, 1), 'Ayse Demir')
        c.record_vaccine(aid, 'Karma', D(2024, 3, 1))
        self.assertEqual(c.overdue(D(2025, 3, 2)), [('Can Dost', 'Ayse Demir', 'Karma', D(2025, 3, 1))])

    def test_overdue_not_listed_when_due_after_reference(self):
        """'Can Dost' (sahip 'Ayse Demir', asi 'Karma' 2024-03-01) icin overdue(2025-02-28) bos liste [] doner; sonraki tarih 2025-03-01 referanstan sonra."""
        c = Clinic(TABLE)
        aid = c.add_animal('Can Dost', 'cat', D(2023, 4, 1), 'Ayse Demir')
        c.record_vaccine(aid, 'Karma', D(2024, 3, 1))
        self.assertEqual(c.overdue(D(2025, 2, 28)), [])

    def test_overdue_not_listed_when_due_on_reference_date(self):
        """'Can Dost' (sahip 'Ayse Demir', asi 'Karma' 2024-03-01) icin sonraki tarih 2025-03-01 ise overdue(2025-03-01) bos liste [] doner."""
        c = Clinic(TABLE)
        aid = c.add_animal('Can Dost', 'cat', D(2023, 4, 1), 'Ayse Demir')
        c.record_vaccine(aid, 'Karma', D(2024, 3, 1))
        self.assertEqual(c.overdue(D(2025, 3, 1)), [])

    def test_overdue_lists_in_id_order_and_skips_current(self):
        """'Can Dost'/'Ayse Demir' (Karma 2024-03-01), 'Pamuk'/'Mehmet Ok' (Karma 2024-12-01), 'Karabas'/'Mehmet Ok' (Kuduz 2024-02-01): overdue(2025-03-02) id sirasiyla 2 tuple doner, Pamuk yok."""
        c = Clinic(TABLE)
        a1 = c.add_animal('Can Dost', 'cat', D(2023, 4, 1), 'Ayse Demir')
        c.record_vaccine(a1, 'Karma', D(2024, 3, 1))
        a2 = c.add_animal('Pamuk', 'cat', D(2023, 4, 1), 'Mehmet Ok')
        c.record_vaccine(a2, 'Karma', D(2024, 12, 1))
        a3 = c.add_animal('Karabas', 'cat', D(2023, 4, 1), 'Mehmet Ok')
        c.record_vaccine(a3, 'Kuduz', D(2024, 2, 1))
        result = c.overdue(D(2025, 3, 2))
        self.assertEqual(result, [('Can Dost', 'Ayse Demir', 'Karma', D(2025, 3, 1)), ('Karabas', 'Mehmet Ok', 'Kuduz', D(2025, 2, 1))])

    def test_book_overlapping_same_vet_refused(self):
        """Hekim 'Dr Ali': 10:00 + 30 dk randevusu varken 10:15 + 30 dk ayni hekim icin ValueError verir (hayvanlar add_animal ile eklenir)."""
        c = Clinic(TABLE)
        a1, a2 = add_pets(c, 2)
        c.book('Dr Ali', DT(2025, 3, 1, 10, 0), 30, a1)
        with self.assertRaises(ValueError):
            c.book('Dr Ali', DT(2025, 3, 1, 10, 15), 30, a2)

    def test_book_one_minute_inside_end_refused(self):
        """Hekim 'Dr Ali': 10:00 + 30 dk varken 10:29 + 1 dk (bitisten 1 dk once baslayan) ValueError verir; sure dakika cinsinden."""
        c = Clinic(TABLE)
        a1, a2 = add_pets(c, 2)
        c.book('Dr Ali', DT(2025, 3, 1, 10, 0), 30, a1)
        with self.assertRaises(ValueError):
            c.book('Dr Ali', DT(2025, 3, 1, 10, 29), 1, a2)

    def test_book_range_containing_existing_refused(self):
        """Hekim 'Dr Ali': 10:00 + 30 dk varken 09:30 + 120 dk (mevcutu kapsayan) ayni hekim icin ValueError verir."""
        c = Clinic(TABLE)
        a1, a2 = add_pets(c, 2)
        c.book('Dr Ali', DT(2025, 3, 1, 10, 0), 30, a1)
        with self.assertRaises(ValueError):
            c.book('Dr Ali', DT(2025, 3, 1, 9, 30), 120, a2)

    def test_book_different_vets_do_not_conflict(self):
        """'Dr Ali' ve 'Dr Veli' ayni saatte (10:00, 30 dk) randevu alabilir; iki kayit da farkli int id alir."""
        c = Clinic(TABLE)
        a1, a2 = add_pets(c, 2)
        a = c.book('Dr Ali', DT(2025, 3, 1, 10, 0), 30, a1)
        b = c.book('Dr Veli', DT(2025, 3, 1, 10, 0), 30, a2)
        self.assertNotEqual(a, b)

    def test_book_back_to_back_allowed(self):
        """'Dr Ali' icin 10:00+30, 10:30+30 ve 09:30+30 (bitisik sinirlar) uc ayri id alir; hayvanlar add_animal ile eklenir."""
        c = Clinic(TABLE)
        p1, p2, p3 = add_pets(c, 3)
        ids = [c.book('Dr Ali', DT(2025, 3, 1, 10, 0), 30, p1), c.book('Dr Ali', DT(2025, 3, 1, 10, 30), 30, p2), c.book('Dr Ali', DT(2025, 3, 1, 9, 30), 30, p3)]
        self.assertEqual(len(set(ids)), 3)

    def test_book_returns_int_id(self):
        """book('Dr Ali', 2025-03-01 10:00, 30 dk) ve book('Dr Veli', ayni saat) int id doner; ikinci id birincisinden farklidir."""
        c = Clinic(TABLE)
        a1, a2 = add_pets(c, 2)
        a = c.book('Dr Ali', DT(2025, 3, 1, 10, 0), 30, a1)
        b = c.book('Dr Veli', DT(2025, 3, 1, 10, 0), 30, a2)
        self.assertIsInstance(a, int)
        self.assertNotEqual(a, b)


class ProgramTests(unittest.TestCase):
    def test_program_keeps_animal_vaccine_and_exam_across_starts(self):
        """Program (intervals.txt satir 'cat 0 12'): 'added animal 1', 'recorded'; sonraki baslatmada history 'vaccine Karma 2024-03-01' ve 'exam 2024-05-01 Yillik kontrol' gosterir."""
        run_program(self, 'klinik.py', args=['add-animal', 'Can Dost', 'cat', '2023-04-01', 'Ayse Demir'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['added animal 1'])
        run_program(self, 'klinik.py', args=['vaccine', '1', 'Karma', '2024-03-01'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['recorded'])
        run_program(self, 'klinik.py', args=['exam', '1', '2024-05-01', 'Yillik kontrol'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['recorded'])
        run_program(self, 'klinik.py', args=['history', '1'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['vaccine Karma 2024-03-01', 'exam 2024-05-01 Yillik kontrol'])

    def test_program_shows_next_vaccine_date(self):
        """Program (intervals.txt 'cat 0 12'): 'added animal 1', 'recorded'; sonra 'next 1' satiri 'next vaccine: 2025-03-01' gosterir."""
        run_program(self, 'klinik.py', args=['add-animal', 'Can Dost', 'cat', '2023-04-01', 'Ayse Demir'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['added animal 1'])
        run_program(self, 'klinik.py', args=['vaccine', '1', 'Karma', '2024-03-01'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['recorded'])
        run_program(self, 'klinik.py', args=['next', '1'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['next vaccine: 2025-03-01'])

    def test_program_lists_overdue_with_owner_and_hides_current(self):
        """Program: overdue 2025-03-02 'Can Dost | Ayse Demir | Karma | 2025-03-01' satirini gosterir; guncel asisi olan 'Pamuk' gosterilmez."""
        run_program(self, 'klinik.py', args=['add-animal', 'Can Dost', 'cat', '2023-04-01', 'Ayse Demir'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['added animal 1'])
        run_program(self, 'klinik.py', args=['add-animal', 'Pamuk', 'cat', '2023-04-01', 'Mehmet Ok'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['added animal 2'])
        run_program(self, 'klinik.py', args=['vaccine', '1', 'Karma', '2024-03-01'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['recorded'])
        run_program(self, 'klinik.py', args=['vaccine', '2', 'Karma', '2024-12-01'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['recorded'])
        run_program(self, 'klinik.py', args=['overdue', '2025-03-02'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['Can Dost | Ayse Demir | Karma | 2025-03-01'], hides=['Pamuk'])

    def test_program_shows_no_overdue(self):
        """Program: overdue 2025-02-01 (Can Dost, Karma 2024-03-01, sonraki 2025-03-01) satiri 'no overdue vaccinations' yazar."""
        run_program(self, 'klinik.py', args=['add-animal', 'Can Dost', 'cat', '2023-04-01', 'Ayse Demir'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['added animal 1'])
        run_program(self, 'klinik.py', args=['vaccine', '1', 'Karma', '2024-03-01'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['recorded'])
        run_program(self, 'klinik.py', args=['overdue', '2025-02-01'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['no overdue vaccinations'])

    def test_program_refuses_overlapping_booking(self):
        """Program: 'Dr Ali' 2025-03-01 10:00 30 dk 'booked appointment 1' yazar; 10:15 30 dk cakisan randevu cikis kodu 2 ve 'appointment overlaps an existing appointment of this vet' yazar."""
        run_program(self, 'klinik.py', args=['add-animal', 'Can Dost', 'cat', '2023-04-01', 'Ayse Demir'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['added animal 1'])
        run_program(self, 'klinik.py', args=['book', 'Dr Ali', '2025-03-01 10:00', '30', '1'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, shows=['booked appointment 1'])
        run_program(self, 'klinik.py', args=['book', 'Dr Ali', '2025-03-01 10:15', '30', '1'], files={'intervals.txt': 'cat 0 12\ncat 12 36\ndog 0 24\n'}, exit_code=2, shows=['appointment overlaps an existing appointment of this vet'])
