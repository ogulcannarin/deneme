import unittest
from medication_cabinet import Medication, Cabinet


class MedicationTests(unittest.TestCase):
    def test_stores_name_count_and_times(self):
        "Medication(name, times, remaining) sınıfı: name, verilen times listesini aynen ve kalan sayıyı remaining özelliğinde saklar; örn. Medication('aspirin', ['08:00'], 10)."
        m = Medication('aspirin', ['08:00'], 10)
        self.assertEqual(m.name, 'aspirin')
        self.assertEqual(m.times, ['08:00'])
        self.assertEqual(m.remaining, 10)

    def test_times_returned_sorted(self):
        """times is returned as a sorted list of 'HH:MM' strings, so ['20:30', '08:00'] becomes ['08:00', '20:30']."""
        m = Medication('aspirin', ['20:30', '08:00'], 5)
        self.assertEqual(m.times, ['08:00', '20:30'])

    def test_zero_count_accepted(self):
        """A count of 0 is accepted and gives remaining == 0."""
        m = Medication('aspirin', ['08:00'], 0)
        self.assertEqual(m.remaining, 0)

    def test_negative_count_rejected(self):
        """A count of -1 raises ValueError."""
        with self.assertRaises(ValueError):
            Medication('aspirin', ['08:00'], -1)

    def test_boundary_times_accepted(self):
        """The times '00:00' and '23:59' are accepted and stored as given."""
        m = Medication('aspirin', ['00:00', '23:59'], 1)
        self.assertEqual(m.times, ['00:00', '23:59'])

    def test_hour_24_rejected(self):
        """The time '24:00' raises ValueError."""
        with self.assertRaises(ValueError):
            Medication('aspirin', ['24:00'], 1)

    def test_minute_60_rejected(self):
        """The time '23:60' raises ValueError."""
        with self.assertRaises(ValueError):
            Medication('aspirin', ['23:60'], 1)

    def test_bad_time_format_rejected(self):
        """The times '8:00', '0800' and 'ab:cd' are not 'HH:MM' and each raises ValueError."""
        for bad in ['8:00', '0800', 'ab:cd']:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    Medication('aspirin', [bad], 1)

    def test_take_decreases_by_one(self):
        """take() lowers remaining by exactly 1, from 3 to 2."""
        m = Medication('aspirin', ['08:00'], 3)
        m.take()
        self.assertEqual(m.remaining, 2)

    def test_take_down_to_zero(self):
        """Repeated take() calls lower remaining step by step, from 2 to 1 and then to 0."""
        m = Medication('aspirin', ['08:00'], 2)
        m.take()
        self.assertEqual(m.remaining, 1)
        m.take()
        self.assertEqual(m.remaining, 0)

    def test_take_with_no_pills_raises(self):
        """take() with remaining 0 raises ValueError and leaves remaining at 0."""
        m = Medication('aspirin', ['08:00'], 0)
        with self.assertRaises(ValueError):
            m.take()
        self.assertEqual(m.remaining, 0)

    def test_take_error_is_builtin_value_error(self):
        """take() with no pills left raises an exception whose type is exactly the builtin ValueError."""
        m = Medication('aspirin', ['08:00'], 0)
        with self.assertRaises(ValueError) as cm:
            m.take()
        self.assertIs(type(cm.exception), ValueError)


class CabinetTests(unittest.TestCase):
    def test_new_cabinet_is_empty(self):
        """A new Cabinet has no names, so names() returns an empty list."""
        self.assertEqual(Cabinet().names(), [])

    def test_add_and_get_returns_same_medication(self):
        """get(name) returns the Medication that was added under that name."""
        c = Cabinet()
        m = Medication('aspirin', ['08:00'], 4)
        c.add(m)
        self.assertIs(c.get('aspirin'), m)

    def test_add_stores_under_name(self):
        "Cabinet.add(Medication('aspirin', ['08:00'], 4)) sonrası names() koleksiyonunda ilacın adı 'aspirin' bulunmalı; names() ilaç adlarını içeren bir koleksiyon döndürmeli."
        c = Cabinet()
        c.add(Medication('aspirin', ['08:00'], 4))
        self.assertIn('aspirin', c.names())

    def test_several_medicines_kept_separately(self):
        """Two medicines in one cabinet keep their own schedules and counts; taking one does not change the other."""
        c = Cabinet()
        c.add(Medication('aspirin', ['08:00'], 4))
        c.add(Medication('vitamin', ['12:00', '20:00'], 9))
        c.get('aspirin').take()
        self.assertEqual(c.get('aspirin').remaining, 3)
        self.assertEqual(c.get('vitamin').remaining, 9)
        self.assertEqual(c.get('vitamin').times, ['12:00', '20:00'])

    def test_names_sorted(self):
        """names() returns the stored medicine names in sorted order."""
        c = Cabinet()
        c.add(Medication('vitamin', ['12:00'], 1))
        c.add(Medication('aspirin', ['08:00'], 1))
        self.assertEqual(c.names(), ['aspirin', 'vitamin'])

    def test_get_unknown_raises_keyerror(self):
        """get() with a name that is not stored raises KeyError."""
        c = Cabinet()
        with self.assertRaises(KeyError):
            c.get('missing')

    def test_add_non_medication_raises_typeerror(self):
        """add() with a plain string instead of a Medication raises TypeError."""
        c = Cabinet()
        with self.assertRaises(TypeError):
            c.add('aspirin')

    def test_remaining_tracked_through_cabinet(self):
        """Over several takes, the remaining count seen through get() goes 3, 2, 1, 0 and stays readable."""
        c = Cabinet()
        c.add(Medication('aspirin', ['08:00'], 3))
        seen = [c.get('aspirin').remaining]
        for _ in range(3):
            c.get('aspirin').take()
            seen.append(c.get('aspirin').remaining)
        self.assertEqual(seen, [3, 2, 1, 0])

    def test_take_visible_through_cabinet(self):
        """A take() on the stored object is visible in the count returned by get() on the cabinet."""
        c = Cabinet()
        c.add(Medication('aspirin', ['08:00'], 2))
        c.get('aspirin').take()
        self.assertEqual(c.get('aspirin').remaining, 1)


if __name__ == '__main__':
    unittest.main()
