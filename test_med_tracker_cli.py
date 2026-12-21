import unittest
import uuid
from medication_tracker import Tracker
from program_runner import run_program


def fresh_path():
    return '/tmp/med_' + uuid.uuid4().hex + '.json'


class TrackerTests(unittest.TestCase):
    def test_add_stores_remaining_count(self):
        '''add_medication('milk', 2) stores milk so that remaining('milk') returns 2.'''
        t = Tracker(fresh_path())
        t.add_medication('milk', 2)
        self.assertEqual(t.remaining('milk'), 2)

    def test_zero_count_is_stored(self):
        '''add_medication('milk', 0) is accepted and remaining('milk') then returns 0.'''
        t = Tracker(fresh_path())
        t.add_medication('milk', 0)
        self.assertEqual(t.remaining('milk'), 0)

    def test_two_medications_are_kept_separately(self):
        '''Adding milk with 2 and bread with 5 gives remaining('milk') 2 and remaining('bread') 5.'''
        t = Tracker(fresh_path())
        t.add_medication('milk', 2)
        t.add_medication('bread', 5)
        self.assertEqual(t.remaining('milk'), 2)
        self.assertEqual(t.remaining('bread'), 5)

    def test_new_medication_has_no_dose_times(self):
        '''A medication just added has dose_times() equal to an empty list.'''
        t = Tracker(fresh_path())
        t.add_medication('milk', 2)
        self.assertEqual(t.dose_times('milk'), [])

    def test_record_dose_reduces_remaining_by_one(self):
        '''After add_medication('milk', 3) and record_dose('milk', '08:00'), remaining('milk') is 2.'''
        t = Tracker(fresh_path())
        t.add_medication('milk', 3)
        t.record_dose('milk', '08:00')
        self.assertEqual(t.remaining('milk'), 2)

    def test_record_dose_appends_times_in_order(self):
        '''Recording 08:00 then 20:00 makes dose_times('milk') equal ['08:00', '20:00'].'''
        t = Tracker(fresh_path())
        t.add_medication('milk', 3)
        t.record_dose('milk', '08:00')
        t.record_dose('milk', '20:00')
        self.assertEqual(t.dose_times('milk'), ['08:00', '20:00'])

    def test_each_dose_reduces_count_by_one(self):
        "Tracker(yol) sınıfı; add_medication(ad, sayı), record_dose(ad, 'HH:MM'), remaining(ad) ve dose_times(ad) (saat listesi) içerir. 08:00, 14:00, 20:00 dozları sayıyı ve saat listesini günceller."
        t = Tracker(fresh_path())
        t.add_medication('milk', 3)
        t.record_dose('milk', '08:00')
        t.record_dose('milk', '14:00')
        t.record_dose('milk', '20:00')
        self.assertEqual(t.remaining('milk'), 0)
        self.assertEqual(len(t.dose_times('milk')), 3)

    def test_last_unit_can_be_taken(self):
        '''With remaining 1, record_dose('milk', '08:00') succeeds and leaves remaining 0.'''
        t = Tracker(fresh_path())
        t.add_medication('milk', 1)
        t.record_dose('milk', '08:00')
        self.assertEqual(t.remaining('milk'), 0)

    def test_zero_remaining_refuses_dose_with_value_error(self):
        '''With remaining 0, record_dose('milk', '08:00') raises ValueError.'''
        t = Tracker(fresh_path())
        t.add_medication('milk', 0)
        with self.assertRaises(ValueError):
            t.record_dose('milk', '08:00')

    def test_refused_dose_keeps_count_zero_and_times_unchanged(self):
        "record_dose(ad, 'HH:MM') kalan sayısı sıfırken ValueError fırlatır; sonra remaining(ad) 0 kalır ve dose_times(ad) boş liste [] döner."
        t = Tracker(fresh_path())
        t.add_medication('milk', 0)
        with self.assertRaises(ValueError):
            t.record_dose('milk', '08:00')
        self.assertEqual(t.remaining('milk'), 0)
        self.assertEqual(t.dose_times('milk'), [])

    def test_dose_on_one_medication_does_not_change_another(self):
        "add_medication('milk', 1) ve add_medication('bread', 1) sonrası record_dose('milk', '08:00') çağrısı remaining('bread') değerini değiştirmez."
        t = Tracker(fresh_path())
        t.add_medication('milk', 1)
        t.add_medication('bread', 1)
        t.record_dose('milk', '08:00')
        self.assertEqual(t.remaining('bread'), 1)

    def test_medication_and_count_survive_new_instance(self):
        '''A Tracker created on the same file after add_medication('milk', 2) returns remaining('milk') 2.'''
        path = fresh_path()
        Tracker(path).add_medication('milk', 2)
        self.assertEqual(Tracker(path).remaining('milk'), 2)

    def test_doses_survive_new_instance(self):
        '''After a dose of 08:00 is recorded, a new Tracker on the same file gives remaining 1 and dose_times ['08:00'].'''
        path = fresh_path()
        t1 = Tracker(path)
        t1.add_medication('milk', 2)
        t1.record_dose('milk', '08:00')
        t2 = Tracker(path)
        self.assertEqual(t2.remaining('milk'), 1)
        self.assertEqual(t2.dose_times('milk'), ['08:00'])

    def test_dose_recorded_after_reload_is_saved(self):
        "Tracker(yol) ile eklenen ilaca, yeniden açılan Tracker üzerinden record_dose(ad, '08:00') ile doz kaydedilir; aynı dosyadaki yeni Tracker remaining(ad) ile bu değişikliği görür."
        path = fresh_path()
        Tracker(path).add_medication('milk', 1)
        Tracker(path).record_dose('milk', '08:00')
        self.assertEqual(Tracker(path).remaining('milk'), 0)


class MedicationProgramTests(unittest.TestCase):
    def test_show_prints_remaining_after_add(self):
        '''add milk 2 prints 'added: milk'; then show milk prints the line 'remaining: 2'.'''
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'add', 'milk', '2'], shows=['added: milk'])
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'show', 'milk'], shows=['remaining: 2'])

    def test_take_then_show_after_restart(self):
        '''Add milk 2, take milk 08:00 (prints 'taken: milk') in separate runs; show milk then prints 'remaining: 1' and '08:00'.'''
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'add', 'milk', '2'], shows=['added: milk'])
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'take', 'milk', '08:00'], shows=['taken: milk'])
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'show', 'milk'], shows=['remaining: 1', '08:00'])

    def test_two_doses_are_both_shown(self):
        '''Add milk 3, take 08:00 and take 20:00 in separate runs; show milk prints 'remaining: 1' and '20:00'.'''
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'add', 'milk', '3'])
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'take', 'milk', '08:00'])
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'take', 'milk', '20:00'])
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'show', 'milk'], shows=['remaining: 1', '20:00'])

    def test_take_with_zero_remaining_exits_with_code_two(self):
        '''Add milk 0, then take milk 08:00 ends with exit code 2; show milk afterwards prints 'remaining: 0' and not '08:00'.'''
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'add', 'milk', '0'], shows=['added: milk'])
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'take', 'milk', '08:00'], exit_code=2)
        run_program(self, 'med_tracker_cli.py', args=['meds.json', 'show', 'milk'], shows=['remaining: 0'], hides=['08:00'])
