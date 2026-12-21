import unittest

from pill_schedule_store import Tracker, save_tracker, load_tracker
from program_runner import run_program


class TrackerTests(unittest.TestCase):
    def test_add_stores_name_with_spaces(self):
        '''add('Aspirin 500 mg', ['08:00'], 12) ile eklenen ilacin adi (bosluklu) summary()[0] satirinda metin olarak gorunur.'''
        t = Tracker()
        t.add('Aspirin 500 mg', ['08:00'], 12)
        self.assertIn('Aspirin 500 mg', t.summary()[0])

    def test_add_shows_all_times(self):
        '''add('Aspirin 500 mg', ['08:00', '20:00'], 12) ile eklenen ilacin her iki saati ('08:00' ve '20:00') summary()[0] satirinda metin olarak gorunur.'''
        t = Tracker()
        t.add('Aspirin 500 mg', ['08:00', '20:00'], 12)
        line = t.summary()[0]
        self.assertIn('08:00', line)
        self.assertIn('20:00', line)

    def test_add_records_count(self):
        '''add('Aspirin 500 mg', ['08:00'], 12) ile eklenen kalan adet 12, summary()[0] satirinda '12' metni olarak gorunur.'''
        t = Tracker()
        t.add('Aspirin 500 mg', ['08:00'], 12)
        self.assertIn('12', t.summary()[0])

    def test_count_does_not_change_by_itself(self):
        '''add('Aspirin 500 mg', ['08:00'], 12) ile eklenen kalan adet 12, summary() birden fazla kez cagrilsa da summary()[0] satirinda '12' olarak kalir.'''
        t = Tracker()
        t.add('Aspirin 500 mg', ['08:00'], 12)
        t.summary()
        self.assertIn('12', t.summary()[0])

    def test_set_count_replaces_count(self):
        '''add('Aspirin 500 mg', ['08:00'], 12) ve sonra set_count('Aspirin 500 mg', 7) cagrildiginda summary()[0] satirinda eski '12' metni yer almaz, yeni '7' metni yer alir.'''
        t = Tracker()
        t.add('Aspirin 500 mg', ['08:00'], 12)
        t.set_count('Aspirin 500 mg', 7)
        line = t.summary()[0]
        self.assertNotIn('12', line)
        self.assertIn('7', line)

    def test_set_count_keeps_other_medications(self):
        '''add('Aspirin 500 mg', ['08:00'], 12), add('Vitamin D', ['09:00'], 30), sonra set_count('Aspirin 500 mg', 7) cagrildiginda summary()[1] satirinda '30' metni yer alir.'''
        t = Tracker()
        t.add('Aspirin 500 mg', ['08:00'], 12)
        t.add('Vitamin D', ['09:00'], 30)
        t.set_count('Aspirin 500 mg', 7)
        self.assertIn('30', t.summary()[1])

    def test_summary_lists_all_medications(self):
        "add('Aspirin 500 mg',['08:00'],12), add('Vitamin D',['09:00'],30), add('Demir',['13:00','21:00'],5) sonrası summary() 3 satırlık liste döner; satırlar sırayla bu ilaç adlarını içerir."
        t = Tracker()
        t.add('Aspirin 500 mg', ['08:00'], 12)
        t.add('Vitamin D', ['09:00'], 30)
        t.add('Demir', ['13:00', '21:00'], 5)
        lines = t.summary()
        self.assertEqual(len(lines), 3)
        self.assertIn('Aspirin 500 mg', lines[0])
        self.assertIn('Vitamin D', lines[1])
        self.assertIn('Demir', lines[2])

    def test_store_round_trip(self):
        "t: Aspirin 500 mg ['08:00','20:00'] 12 ve Vitamin D ['09:00'] 30 içeren Tracker; save_tracker(t,'/tmp/pill_schedule_store_test.json') sonra load_tracker ile yüklenince summary() aynı kalır."
        path = '/tmp/pill_schedule_store_test.json'
        t = Tracker()
        t.add('Aspirin 500 mg', ['08:00', '20:00'], 12)
        t.add('Vitamin D', ['09:00'], 30)
        save_tracker(t, path)
        loaded = load_tracker(path)
        self.assertEqual(loaded.summary(), t.summary())


class ProgramTests(unittest.TestCase):
    def test_program_lists_times_and_counts(self):
        '''Komutlar 'add Aspirin 500 mg 08:00,20:00 12' ve 'add Vitamin D 09:00 30' yazilip 'list' verilince listede tum adlar, saatler (08:00, 20:00, 09:00) ve kalan adetler (12, 30) gorunur.'''
        run_program(self, 'pill_schedule_app.py', args=['meds.json'], stdin='add Aspirin 500 mg 08:00,20:00 12\nadd Vitamin D 09:00 30\nlist\nquit\n', shows=['Aspirin 500 mg', '08:00', '20:00', '12', 'Vitamin D', '09:00', '30'])

    def test_program_accepts_multiword_name(self):
        '''Komut 'add Aspirin 500 mg 08:00 12' ile eklenen, bosluklu ad 'Aspirin 500 mg' listede oldugu gibi gorunur.'''
        run_program(self, 'pill_schedule_app.py', args=['meds.json'], stdin='add Aspirin 500 mg 08:00 12\nlist\nquit\n', shows=['Aspirin 500 mg'])

    def test_program_keeps_medications_after_restart(self):
        '''Komut 'add Aspirin 500 mg 08:00,20:00 12' ile eklenen ilac program kapatilip acildiginda 'list' ile 'Aspirin 500 mg', '08:00' ve '20:00' metinleri gorunur.'''
        run_program(self, 'pill_schedule_app.py', args=['meds.json'], stdin='add Aspirin 500 mg 08:00,20:00 12\nquit\n', shows=[])
        run_program(self, 'pill_schedule_app.py', args=['meds.json'], stdin='list\nquit\n', shows=['Aspirin 500 mg', '08:00', '20:00'])

    def test_program_keeps_counts_after_restart(self):
        '''Komutlar 'add Aspirin 500 mg 08:00 12' ve 'count Aspirin 500 mg 27' ile kalan adet 27 yapilir; program yeniden acilip 'list' verilince '27' gorunur, '12' gorunmez.'''
        run_program(self, 'pill_schedule_app.py', args=['meds.json'], stdin='add Aspirin 500 mg 08:00 12\ncount Aspirin 500 mg 27\nquit\n', shows=[], hides=[])
        run_program(self, 'pill_schedule_app.py', args=['meds.json'], stdin='list\nquit\n', shows=['Aspirin 500 mg', '27'], hides=['12'])

    def test_program_requires_data_file_path(self):
        '''Veri dosyasi yolu verilmeden program baslatilirsa program hata kodu 2 ile biter.'''
        run_program(self, 'pill_schedule_app.py', args=[], exit_code=2)

    def test_program_ends_at_end_of_input(self):
        '''Komut 'add Vitamin D 09:00 30' ve 'list' yazilip 'quit' yazilmadan girdi bittiginde program normal biter (exit 0) ve listede 'Vitamin D' ile '09:00' gorunur.'''
        run_program(self, 'pill_schedule_app.py', args=['meds.json'], stdin='add Vitamin D 09:00 30\nlist\n', exit_code=0, shows=['Vitamin D', '09:00'])
