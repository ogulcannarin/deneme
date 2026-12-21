import unittest
from datetime import datetime, timedelta
from uuid import uuid4
from plant_store import Tracker
from program_runner import run_program

T0 = datetime(2030, 1, 1, 8, 0, 0)


class TrackerTests(unittest.TestCase):
    def new(self):
        return Tracker(':memory:')

    def test_add_plant_starts_never_watered(self):
        """Eklenen bitki için last_watered None döner; henüz sulanmamıştır."""
        t = self.new()
        t.add_plant('kaktus', 30)
        self.assertIsNone(t.last_watered('kaktus'))

    def test_add_plant_rejects_empty_name(self):
        """Boş isimle add_plant ValueError fırlatır."""
        t = self.new()
        with self.assertRaises(ValueError):
            t.add_plant('', 3)

    def test_interval_zero_is_rejected(self):
        """interval_days 0 ise add_plant ValueError fırlatır."""
        t = self.new()
        with self.assertRaises(ValueError):
            t.add_plant('fidan', 0)

    def test_interval_one_is_accepted(self):
        """interval_days 1 kabul edilir ve bitki eklenir."""
        t = self.new()
        t.add_plant('fidan', 1)
        self.assertIsNone(t.last_watered('fidan'))

    def test_duplicate_name_is_rejected(self):
        """Aynı isimde ikinci bitki eklenirse ValueError fırlatır."""
        t = self.new()
        t.add_plant('kaktus', 30)
        with self.assertRaises(ValueError):
            t.add_plant('kaktus', 10)

    def test_water_records_time(self):
        """water verilen zamanı kaydeder; last_watered aynı datetime'ı döndürür."""
        t = self.new()
        t.add_plant('kaktus', 30)
        t.water('kaktus', T0)
        self.assertEqual(t.last_watered('kaktus'), T0)

    def test_water_replaces_previous_time(self):
        """İkinci water çağrısı önceki sulama zamanını yenisiyle değiştirir."""
        t = self.new()
        t.add_plant('kaktus', 30)
        t.water('kaktus', T0)
        later = T0 + timedelta(days=5)
        t.water('kaktus', later)
        self.assertEqual(t.last_watered('kaktus'), later)

    def test_water_unknown_plant_raises_keyerror(self):
        """Eklenmemiş bitki için water KeyError fırlatır."""
        t = self.new()
        with self.assertRaises(KeyError):
            t.water('yok', T0)

    def test_last_watered_unknown_plant_raises_keyerror(self):
        """Eklenmemiş bitki için last_watered KeyError fırlatır."""
        t = self.new()
        with self.assertRaises(KeyError):
            t.last_watered('yok')

    def test_due_includes_never_watered(self):
        """Hiç sulanmamış bitki due listesinde yer alır."""
        t = self.new()
        t.add_plant('kaktus', 30)
        self.assertEqual(t.due(T0), ['kaktus'])

    def test_due_boundary_at_interval_days(self):
        """Son sulamadan interval_days kadar gün geçince bitki due olur; daha az gün geçince olmaz."""
        t = self.new()
        t.add_plant('fidan', 3)
        t.water('fidan', T0)
        self.assertEqual(t.due(T0 + timedelta(days=2)), [])
        self.assertEqual(t.due(T0 + timedelta(days=3)), ['fidan'])

    def test_interval_one_due_after_one_day(self):
        """interval_days 1 ise bir gün sonra bitki due olur, aynı gün olmaz."""
        t = self.new()
        t.add_plant('x', 1)
        t.water('x', T0)
        self.assertEqual(t.due(T0), [])
        self.assertEqual(t.due(T0 + timedelta(days=1)), ['x'])

    def test_due_sorted_and_excludes_recent(self):
        """due isimleri sıralı döndürür ve aralığı dolmamış bitkileri içermez."""
        t = self.new()
        t.add_plant('b', 2)
        t.add_plant('a', 2)
        t.add_plant('c', 10)
        t.water('b', T0)
        t.water('a', T0)
        t.water('c', T0)
        self.assertEqual(t.due(T0 + timedelta(days=2)), ['a', 'b'])

    def test_records_kept_between_tracker_instances(self):
        """Veritabanı dosyası yolu verilen Tracker kapatılıp açılınca sulama kaydı korunur."""
        path = '/tmp/plants_' + uuid4().hex + '.db'
        t1 = Tracker(path)
        t1.add_plant('kaktus', 30)
        t1.water('kaktus', T0)
        t2 = Tracker(path)
        self.assertEqual(t2.last_watered('kaktus'), T0)


class ProgramTests(unittest.TestCase):
    def test_program_add_then_due_shows_plant(self):
        """'add kaktus 30' sonra 'due' komutu kaktus'u sulama bekleyenler arasında gösterir."""
        run_program(self, "plant_tracker.py", stdin="add kaktus 30\nquit\n", shows=["kaktus"])
        run_program(self, "plant_tracker.py", stdin="due\nquit\n", shows=["kaktus"])

    def test_program_watered_plant_not_due(self):
        """Sulanan kaktus, ayrı çalıştırmada due listesinden çıkar; eklenen fidan hâlâ listelenir."""
        run_program(self, "plant_tracker.py", stdin="add kaktus 30\nadd fidan 7\nquit\n", shows=["fidan"])
        run_program(self, "plant_tracker.py", stdin="water kaktus\nquit\n")
        run_program(self, "plant_tracker.py", stdin="due\nquit\n", shows=["fidan"], hides=["kaktus"])

    def test_program_unknown_plant_does_not_stop(self):
        """Bilinmeyen bitki için 'water' programı durdurmaz; sonraki 'due' komutu çalışır."""
        run_program(self, "plant_tracker.py", stdin="add kaktus 30\nquit\n")
        run_program(self, "plant_tracker.py", stdin="water nope\nquit\n")
        run_program(self, "plant_tracker.py", stdin="due\nquit\n", shows=["kaktus"])

    def test_program_invalid_days_does_not_stop(self):
        """Gün sayısı sayı değilse program durmaz; sonraki geçerli 'add' ve 'due' çalışır."""
        run_program(self, "plant_tracker.py", stdin="add fidan abc\nadd kaktus 30\ndue\nquit\n", shows=["kaktus"])

    def test_program_ends_at_end_of_input(self):
        """'quit' yazılmadan girdi bitince program normal sonlanır ve veri bir sonraki çalıştırmada kalır."""
        run_program(self, "plant_tracker.py", stdin="add kaktus 30\n", shows=["kaktus"])
        run_program(self, "plant_tracker.py", stdin="due\n", shows=["kaktus"])

    def test_program_records_kept_between_runs(self):
        """Eklenen bitki bir sonraki çalıştırmada due listesinde hâlâ görünür."""
        run_program(self, "plant_tracker.py", stdin="add fidan 7\nquit\n")
        run_program(self, "plant_tracker.py", stdin="due\nquit\n", shows=["fidan"])
