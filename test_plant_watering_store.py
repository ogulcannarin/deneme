import datetime
import unittest
import uuid

from plant_watering_store import PlantTracker
from program_runner import run_program


class TestPlantTracker(unittest.TestCase):
    def new_tracker(self):
        return PlantTracker('/tmp/plants_' + uuid.uuid4().hex + '.json')

    def test_add_plant_has_no_watering_yet(self):
        """Yeni eklenen bitkinin son sulama tarihi None olmalı (hiç sulanmadı)."""
        t = self.new_tracker()
        t.add_plant('Kaktus', 3)
        self.assertIsNone(t.last_watered('Kaktus'))

    def test_add_plant_rejects_zero_interval(self):
        """Aralık 0 gün ise add_plant ValueError fırlatmalı."""
        t = self.new_tracker()
        with self.assertRaises(ValueError):
            t.add_plant('Gul', 0)

    def test_add_plant_rejects_negative_interval(self):
        """Aralık -1 gün ise add_plant ValueError fırlatmalı."""
        t = self.new_tracker()
        with self.assertRaises(ValueError):
            t.add_plant('Gul', -1)

    def test_add_plant_accepts_one_day_interval(self):
        """Aralık 1 gün kabul edilmeli; hata fırlatılmamalı ve bitki eklenmiş olmalı."""
        t = self.new_tracker()
        t.add_plant('Feslegen', 1)
        self.assertIsNone(t.last_watered('Feslegen'))

    def test_water_sets_last_watering_date(self):
        """water bitkinin son sulama tarihini verilen tarih olarak kaydetmeli."""
        t = self.new_tracker()
        t.add_plant('Gul', 5)
        t.water('Gul', datetime.date(2024, 6, 1))
        self.assertEqual(t.last_watered('Gul'), datetime.date(2024, 6, 1))

    def test_water_replaces_previous_date(self):
        """Aynı bitki ikinci kez sulanınca son sulama tarihi yeni tarihle değiştirilmeli."""
        t = self.new_tracker()
        t.add_plant('Gul', 5)
        t.water('Gul', datetime.date(2024, 6, 10))
        t.water('Gul', datetime.date(2024, 6, 1))
        self.assertEqual(t.last_watered('Gul'), datetime.date(2024, 6, 1))

    def test_water_unknown_plant_raises_keyerror(self):
        """Listede olmayan bir bitki sulanmaya çalışılınca KeyError fırlatılmalı."""
        t = self.new_tracker()
        with self.assertRaises(KeyError):
            t.water('Yok', datetime.date(2024, 6, 1))

    def test_last_watered_unknown_plant_raises_keyerror(self):
        """Listede olmayan bir bitkinin son sulama tarihi sorulunca KeyError fırlatılmalı."""
        t = self.new_tracker()
        with self.assertRaises(KeyError):
            t.last_watered('Yok')

    def test_never_watered_plant_is_due(self):
        "Python: add_plant('Kaktus', 3) without any water call; due(datetime.date(2024, 6, 1)) must return a collection containing the name string 'Kaktus'."
        t = self.new_tracker()
        t.add_plant('Kaktus', 3)
        self.assertIn('Kaktus', t.due(datetime.date(2024, 6, 1)))

    def test_due_on_exact_boundary_day(self):
        "Python: add_plant('Gul', 3), water('Gul', date 2024-06-01); due(2024-06-03) must not contain 'Gul' and due(2024-06-04) must contain the name string 'Gul'."
        t = self.new_tracker()
        t.add_plant('Gul', 3)
        t.water('Gul', datetime.date(2024, 6, 1))
        self.assertNotIn('Gul', t.due(datetime.date(2024, 6, 3)))
        self.assertIn('Gul', t.due(datetime.date(2024, 6, 4)))

    def test_due_uses_each_plant_own_interval(self):
        """Her bitki kendi aralığını kullanmalı: 1 Haziran'da sulanan 2 günlük Asma 3 Haziran'da due, 7 günlük Zeytin due değil."""
        t = self.new_tracker()
        t.add_plant('Asma', 2)
        t.add_plant('Zeytin', 7)
        t.water('Asma', datetime.date(2024, 6, 1))
        t.water('Zeytin', datetime.date(2024, 6, 1))
        due = t.due(datetime.date(2024, 6, 3))
        self.assertIn('Asma', due)
        self.assertNotIn('Zeytin', due)

    def test_due_lists_in_addition_order(self):
        """due listesi bitkilerin eklenme sırasıyla dönmeli."""
        t = self.new_tracker()
        t.add_plant('Zeytin', 2)
        t.add_plant('Asma', 2)
        t.add_plant('Biber', 2)
        self.assertEqual(t.due(datetime.date(2024, 6, 1)), ['Zeytin', 'Asma', 'Biber'])

    def test_multi_word_name_library(self):
        "Python: add_plant('Aloe Vera', 4), water('Aloe Vera', date 2024-05-20); last_watered('Aloe Vera') must return the datetime.date 2024-05-20, using the full two-word name as the key."
        t = self.new_tracker()
        t.add_plant('Aloe Vera', 4)
        t.water('Aloe Vera', datetime.date(2024, 5, 20))
        self.assertEqual(t.last_watered('Aloe Vera'), datetime.date(2024, 5, 20))


class TestPlantProgram(unittest.TestCase):
    def test_program_add_two_and_list_shows_both(self):
        """'add' ile iki bitki eklenip 'list' çalıştırılınca her iki bitki adı da gösterilmeli."""
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'add', 'Kaktus', '3'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'add', 'Aloe Vera', '5'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'list'], shows=['Kaktus', 'Aloe Vera'])

    def test_program_water_then_list_shows_date(self):
        """Gul 'water' ile 2024-06-01 tarihinde sulanınca 'list' çıktısında ad ve tarih 2024-06-01 olarak görünmeli."""
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'add', 'Gul', '5'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'water', 'Gul', '2024-06-01'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'list'], shows=['Gul', '2024-06-01'])

    def test_program_data_kept_after_restart(self):
        """Program kapatılıp yeniden başlatıldıktan sonra bitki, sulama tarihi ve aralık hâlâ görünmeli."""
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'add', 'Gul', '5'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'water', 'Gul', '2024-06-01'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'list'], shows=['Gul', '2024-06-01'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'due', '2024-06-06'], shows=['Gul'])

    def test_program_due_shows_due_and_hides_others(self):
        """'due 2024-06-03' çıktısında hiç sulanmamış Kaktus görünmeli; 1 Haziran'da sulanan 5 günlük Gul görünmemeli."""
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'add', 'Kaktus', '3'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'add', 'Gul', '5'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'water', 'Gul', '2024-06-01'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'due', '2024-06-03'], shows=['Kaktus'], hides=['Gul'])

    def test_program_due_boundary(self):
        """1 Haziran'da sulanan 5 günlük Gul 5 Haziran'da due listesinde görünmemeli, 6 Haziran'da görünmeli."""
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'add', 'Gul', '5'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'water', 'Gul', '2024-06-01'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'due', '2024-06-05'], hides=['Gul'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'due', '2024-06-06'], shows=['Gul'])

    def test_program_never_watered_due(self):
        """Hiç sulanmamış Kaktus, 'due 2024-06-01' çıktısında görünmeli."""
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'add', 'Kaktus', '3'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'due', '2024-06-01'], shows=['Kaktus'])

    def test_program_multi_word_name(self):
        """İki kelimeli 'Aloe Vera' adı eklenip sulanınca 'list' çıktısında ad ve tarih birlikte görünmeli."""
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'add', 'Aloe Vera', '3'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'water', 'Aloe Vera', '2024-06-01'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'list'], shows=['Aloe Vera', '2024-06-01'])

    def test_program_zero_interval_exit_2(self):
        """Aralık 0 ile 'add' çalıştırılınca program çıkış kodu 2 ile bitmeli."""
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'add', 'Gul', '0'], exit_code=2)

    def test_program_invalid_date_exit_2(self):
        """Tarih YYYY-MM-DD biçiminde değilse 'water' çıkış kodu 2 ile bitmeli."""
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'add', 'Gul', '3'])
        run_program(self, 'plant_watering_program.py', args=['plants.json', 'water', 'Gul', '01-06-2024'], exit_code=2)
