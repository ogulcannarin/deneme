import unittest

from tracker import Tracker
from program_runner import run_program


class TrackerTests(unittest.TestCase):
    def test_times_kept_in_order_added(self):
        "Tracker sınıfı: add('Vitamin D', ['08:00','20:30'], 12) sonrası times('Vitamin D') eklenen sırayla ['08:00','20:30'] (HH:MM metin listesi) döndürmeli."
        t = Tracker()
        t.add('Vitamin D', ['08:00', '20:30'], 12)
        self.assertEqual(t.times('Vitamin D'), ['08:00', '20:30'])

    def test_remaining_is_count_as_added(self):
        "Tracker sınıfı: add('Vitamin D', ['08:00'], 12) sonrası remaining('Vitamin D') eklenen sayıyı (12) sayı olarak döndürmeli."
        t = Tracker()
        t.add('Vitamin D', ['08:00'], 12)
        self.assertEqual(t.remaining('Vitamin D'), 12)

    def test_set_remaining_replaces_count(self):
        "Tracker sınıfı: set_remaining(ilaç_adı, sayı) kalan sayıyı verilen sayıyla değiştirmeli; add ile 12 eklenip set_remaining('Vitamin D', 5) sonrası remaining('Vitamin D') 5 olmalı."
        t = Tracker()
        t.add('Vitamin D', ['08:00'], 12)
        t.set_remaining('Vitamin D', 5)
        self.assertEqual(t.remaining('Vitamin D'), 5)

    def test_set_remaining_keeps_times(self):
        "Tracker sınıfı: set_remaining('Vitamin D', 5) çağrısından sonra times('Vitamin D') değişmeden ['08:00','20:30'] listesini aynı sırayla döndürmeli."
        t = Tracker()
        t.add('Vitamin D', ['08:00', '20:30'], 12)
        t.set_remaining('Vitamin D', 5)
        self.assertEqual(t.times('Vitamin D'), ['08:00', '20:30'])

    def test_medicines_are_independent(self):
        "Tracker sınıfı: add ile 'Vitamin D' (12) ve 'Aspirin' (10) eklenip set_remaining('Vitamin D', 5) yapılınca remaining('Aspirin') hâlâ 10 olmalı."
        t = Tracker()
        t.add('Vitamin D', ['08:00'], 12)
        t.add('Aspirin', ['09:15'], 10)
        t.set_remaining('Vitamin D', 5)
        self.assertEqual(t.remaining('Aspirin'), 10)

    def test_remaining_not_changed_by_time_reading(self):
        "Tracker sınıfı: add('Vitamin D', ['08:00','20:30'], 12) sonrası times('Vitamin D') okumak remaining('Vitamin D') değerini değiştirmemeli, 12 kalmalı."
        t = Tracker()
        t.add('Vitamin D', ['08:00', '20:30'], 12)
        t.times('Vitamin D')
        self.assertEqual(t.remaining('Vitamin D'), 12)


class MedicineTrackerProgramTests(unittest.TestCase):
    def test_add_multi_word_medicine_shows_times_and_count(self):
        "Girilen 'add Vitamin D 08:00,20:30 37', ardından 'list' ve 'quit' satırları ile program çalıştırıldığında çıktı Vitamin D adını, 08:00 ve 20:30 saatlerini ve 37 sayısını göstermeli."
        run_program(self, "medicine_tracker.py", stdin="add Vitamin D 08:00,20:30 37\nlist\nquit\n", shows=["Vitamin D", "08:00", "20:30", "37"])

    def test_two_medicines_both_listed(self):
        "Girilen 'add Aspirin 09:15 10', 'add Vitamin D 08:00,20:30 37', 'list' ve 'quit' satırları ile program çalıştırıldığında çıktı hem Aspirin hem Vitamin D adını ve 09:15 saatini göstermeli."
        run_program(self, "medicine_tracker.py", stdin="add Aspirin 09:15 10\nadd Vitamin D 08:00,20:30 37\nlist\nquit\n", shows=["Aspirin", "Vitamin D", "09:15", "08:00"])

    def test_set_changes_shown_count(self):
        "Girilen 'add Aspirin 09:15 10', 'set Aspirin 42', 'list' ve 'quit' satırları ile program çalıştırıldığında çıktı 42 sayısını göstermeli ve 10 sayısını göstermemeli."
        run_program(self, "medicine_tracker.py", stdin="add Aspirin 09:15 10\nset Aspirin 42\nlist\nquit\n", shows=["42"], hides=["10"])
