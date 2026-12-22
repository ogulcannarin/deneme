import unittest
import uuid
from weight_tracker import WeightTracker, bmi
from program_runner import run_program


def _path():
    return '/tmp/wt_' + uuid.uuid4().hex + '.json'


class BmiFormulaTests(unittest.TestCase):
    def test_bmi_formula(self):
        """bmi(weight_kg, height_m) returns weight_kg / height_m squared, so bmi(70, 1.75) is about 22.857."""
        self.assertAlmostEqual(bmi(70, 1.75), 22.857142857, places=6)

    def test_bmi_rejects_nonpositive_weight(self):
        """bmi raises ValueError when weight_kg is 0 or negative."""
        with self.assertRaises(ValueError):
            bmi(0, 1.7)
        with self.assertRaises(ValueError):
            bmi(-1, 1.7)

    def test_bmi_rejects_nonpositive_height(self):
        """bmi raises ValueError when height_m is 0 or negative."""
        with self.assertRaises(ValueError):
            bmi(70, 0)
        with self.assertRaises(ValueError):
            bmi(70, -1.0)

    def test_bmi_accepts_small_positive_values(self):
        """bmi accepts small positive values: bmi(0.1, 0.1) is about 10.0."""
        self.assertAlmostEqual(bmi(0.1, 0.1), 10.0, places=6)


class WeightTrackerTests(unittest.TestCase):
    def test_add_stores_entry(self):
        """add('2024-01-02', 80.0) makes entries() return [('2024-01-02', 80.0)]."""
        t = WeightTracker(_path())
        t.add('2024-01-02', 80.0)
        self.assertEqual(t.entries(), [('2024-01-02', 80.0)])

    def test_entries_sorted_oldest_first(self):
        """entries() returns (date, weight_kg) tuples sorted by date, oldest first, even when added out of order."""
        t = WeightTracker(_path())
        t.add('2024-03-01', 78.0)
        t.add('2024-01-01', 80.0)
        self.assertEqual(t.entries(), [('2024-01-01', 80.0), ('2024-03-01', 78.0)])

    def test_add_rejects_nonpositive_weight(self):
        "WeightTracker.add(date, weight_kg) raises ValueError when weight_kg is 0 or a negative number such as -2 (date like '2024-01-01')."
        t = WeightTracker(_path())
        with self.assertRaises(ValueError):
            t.add('2024-01-01', 0)
        with self.assertRaises(ValueError):
            t.add('2024-01-01', -2)

    def test_add_accepts_tiny_positive_weight(self):
        "WeightTracker.add('2024-01-01', 0.1) is accepted and entries() then returns [('2024-01-01', 0.1)], i.e. a list of (date, weight_kg) tuples."
        t = WeightTracker(_path())
        t.add('2024-01-01', 0.1)
        self.assertEqual(t.entries(), [('2024-01-01', 0.1)])

    def test_add_rejects_invalid_date(self):
        """add raises ValueError when the date is not a valid YYYY-MM-DD date."""
        t = WeightTracker(_path())
        for bad in ['bad', '2024/01/02', '2024-13-01', '2024-02-30']:
            with self.assertRaises(ValueError):
                t.add(bad, 80.0)

    def test_set_height_rejects_nonpositive(self):
        """set_height raises ValueError when height_m is 0 or negative."""
        t = WeightTracker(_path())
        with self.assertRaises(ValueError):
            t.set_height(0)
        with self.assertRaises(ValueError):
            t.set_height(-1)

    def test_bmi_uses_latest_entry(self):
        """bmi() uses the latest weight by date: with 80 on 2024-01-01 and 90 on 2024-02-01 and height 2.0 it is 22.5."""
        t = WeightTracker(_path())
        t.add('2024-02-01', 90.0)
        t.add('2024-01-01', 80.0)
        t.set_height(2.0)
        self.assertAlmostEqual(t.bmi(), 22.5, places=6)

    def test_bmi_without_entry_raises(self):
        """bmi() raises ValueError when no weight is recorded."""
        t = WeightTracker(_path())
        t.set_height(1.8)
        with self.assertRaises(ValueError):
            t.bmi()

    def test_bmi_without_height_raises(self):
        "WeightTracker.bmi() raises ValueError when no height has been set (set_height not called); weight added as add('2024-01-01', 80.0) with date format YYYY-MM-DD."
        t = WeightTracker(_path())
        t.add('2024-01-01', 80.0)
        with self.assertRaises(ValueError):
            t.bmi()

    def test_change_since_start_latest_minus_first(self):
        """change_since_start() returns latest weight minus first weight by date: 80 then 78.5 gives -1.5."""
        t = WeightTracker(_path())
        t.add('2024-03-01', 78.5)
        t.add('2024-01-01', 80.0)
        self.assertAlmostEqual(t.change_since_start(), -1.5, places=6)

    def test_change_single_entry_zero(self):
        "WeightTracker.change_since_start() returns 0.0 when exactly one entry exists, added as add('2024-01-01', 80.0) with date format 'YYYY-MM-DD'."
        t = WeightTracker(_path())
        t.add('2024-01-01', 80.0)
        self.assertAlmostEqual(t.change_since_start(), 0.0, places=6)

    def test_change_without_entries_raises(self):
        """change_since_start() raises ValueError when there are no entries."""
        t = WeightTracker(_path())
        with self.assertRaises(ValueError):
            t.change_since_start()

    def test_missing_file_is_empty(self):
        """A tracker on a path that does not exist has no entries and no height: entries() is [] and bmi() raises ValueError."""
        t = WeightTracker(_path())
        self.assertEqual(t.entries(), [])
        with self.assertRaises(ValueError):
            t.bmi()

    def test_entries_persist_across_instances(self):
        """Entries and height are stored in the file: a new tracker on the same path sees the weight and the height."""
        p = _path()
        t = WeightTracker(p)
        t.add('2024-01-01', 80.0)
        t.set_height(2.0)
        t2 = WeightTracker(p)
        self.assertEqual(t2.entries(), [('2024-01-01', 80.0)])
        self.assertAlmostEqual(t2.bmi(), 20.0, places=6)


class BmiProgramTests(unittest.TestCase):
    def test_program_shows_bmi_from_latest_weight(self):
        """Typed 'boy 1.80', 'ekle 2024-01-01 80', 'ekle 2024-02-01 81', then 'bmi' shows 25.0 (latest weight 81, one decimal)."""
        run_program(self, "bmi_tracker.py", stdin="boy 1.80\nekle 2024-01-01 80\nekle 2024-02-01 81\nbmi\ncikis\n", shows=["25.0"])

    def test_program_lists_entries_with_dates(self):
        """Typed 'ekle' twice then 'liste' shows both dates 2024-01-01 and 2024-02-01."""
        run_program(self, "bmi_tracker.py", stdin="ekle 2024-01-01 80\nekle 2024-02-01 79\nliste\ncikis\n", shows=["2024-01-01", "2024-02-01"])

    def test_program_shows_change_in_kg(self):
        """Typed 'ekle 2024-01-01 80', 'ekle 2024-03-01 78.5', then 'degisim' shows -1.5."""
        run_program(self, "bmi_tracker.py", stdin="ekle 2024-01-01 80\nekle 2024-03-01 78.5\ndegisim\ncikis\n", shows=["-1.5"])

    def test_program_keeps_weights_after_restart(self):
        """Weight and height entered in one run are still there in a later run: 'liste' shows 2024-03-01 and 'bmi' shows 21.6."""
        run_program(self, "bmi_tracker.py", stdin="boy 1.80\nekle 2024-03-01 70\ncikis\n", shows=[])
        run_program(self, "bmi_tracker.py", stdin="liste\ncikis\n", shows=["2024-03-01"])
        run_program(self, "bmi_tracker.py", stdin="bmi\ncikis\n", shows=["21.6"])

    def test_program_continues_after_invalid_input(self):
        """After an invalid date 2024-13-01 is typed, the program continues: a later valid 'ekle 2024-01-01 80' is listed by 'liste'."""
        run_program(self, "bmi_tracker.py", stdin="ekle 2024-13-01 80\nekle 2024-01-01 80\nliste\ncikis\n", shows=["2024-01-01"])
