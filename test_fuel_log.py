import unittest
import uuid

from fuel_log import FuelLog
from program_runner import run_program


def fresh_path():
    return '/tmp/fuel_' + uuid.uuid4().hex + '.db'


class FuelLogTest(unittest.TestCase):
    def test_add_refuel_is_listed_in_entry_order(self):
        """add_refuel(liters, amount, odometer) stores each refuel; refuels() returns (liters, amount, odometer) float tuples in the order entered."""
        log = FuelLog(fresh_path())
        log.add_refuel(30, 600, 1000)
        log.add_refuel(5, 75, 1100)
        self.assertEqual(log.refuels(), [(30.0, 600.0, 1000.0), (5.0, 75.0, 1100.0)])

    def test_refuel_keeps_three_values(self):
        """A refuel added as (liters, amount, odometer) is listed by refuels() as the tuple (liters, amount, odometer) with the same numbers."""
        log = FuelLog(fresh_path())
        log.add_refuel(42.5, 380.0, 12345.0)
        self.assertEqual(log.refuels(), [(42.5, 380.0, 12345.0)])

    def test_refuels_empty_when_nothing_added(self):
        """refuels() returns an empty list when no refuel has been added."""
        log = FuelLog(fresh_path())
        self.assertEqual(log.refuels(), [])

    def test_average_none_with_no_refuels(self):
        """average_consumption() returns None when no refuel is stored."""
        log = FuelLog(fresh_path())
        self.assertIsNone(log.average_consumption())

    def test_average_none_with_one_refuel(self):
        """average_consumption() returns None when only one refuel is stored."""
        log = FuelLog(fresh_path())
        log.add_refuel(30, 600, 1000)
        self.assertIsNone(log.average_consumption())

    def test_average_two_refuels_is_a_value(self):
        """Litres per 100 km = litres after the first refuel / (last odometer - first odometer) * 100: 20 litres over 200 km gives 10.0."""
        log = FuelLog(fresh_path())
        log.add_refuel(10, 100, 1000)
        log.add_refuel(20, 200, 1200)
        self.assertAlmostEqual(log.average_consumption(), 10.0)

    def test_average_excludes_first_refuel_litres(self):
        """Only litres after the first refuel count: 30 l first, then 5 and 45 l over 1000 to 1500 km gives 10.0 l/100km (50 * 100 / 500)."""
        log = FuelLog(fresh_path())
        log.add_refuel(30, 600, 1000)
        log.add_refuel(5, 75, 1100)
        log.add_refuel(45, 675, 1500)
        self.assertAlmostEqual(log.average_consumption(), 10.0)

    def test_average_uses_first_to_last_distance(self):
        """Distance is last odometer minus first odometer: 25 + 25 litres after the first refuel over 1000 to 2000 km gives 5.0 l/100km."""
        log = FuelLog(fresh_path())
        log.add_refuel(20, 300, 1000)
        log.add_refuel(25, 350, 1500)
        log.add_refuel(25, 350, 2000)
        self.assertAlmostEqual(log.average_consumption(), 5.0)

    def test_average_changes_after_new_refuel(self):
        """After refuels (30 l, 1000 km), (5 l, 1100 km) the average is 5.0; adding (45 l, 1500 km) makes it 10.0 (50 * 100 / 500)."""
        log = FuelLog(fresh_path())
        log.add_refuel(30, 600, 1000)
        log.add_refuel(5, 75, 1100)
        self.assertAlmostEqual(log.average_consumption(), 5.0)
        log.add_refuel(45, 675, 1500)
        self.assertAlmostEqual(log.average_consumption(), 10.0)

    def test_refuels_survive_new_instance_on_same_file(self):
        """A new FuelLog on the same file path lists the refuels stored by the earlier instance, in entry order."""
        path = fresh_path()
        first = FuelLog(path)
        first.add_refuel(30, 600, 1000)
        first.add_refuel(5, 75, 1100)
        second = FuelLog(path)
        self.assertEqual(second.refuels(), [(30.0, 600.0, 1000.0), (5.0, 75.0, 1100.0)])

    def test_average_same_after_restart(self):
        """After a restart on the same file, average_consumption() gives the same 10.0 l/100km value."""
        path = fresh_path()
        first = FuelLog(path)
        first.add_refuel(30, 600, 1000)
        first.add_refuel(5, 75, 1100)
        first.add_refuel(45, 675, 1500)
        second = FuelLog(path)
        self.assertAlmostEqual(second.average_consumption(), 10.0)


class FuelTrackerProgramTest(unittest.TestCase):
    def test_program_add_confirms_and_shows_average(self):
        """Typing three 'add' lines then 'average' prints 'added' and the line 'average: 10.0 l/100km'."""
        run_program(self, "fuel_tracker.py", args=["fuel.db"], stdin="add 30 600 1000\nadd 5 75 1100\nadd 45 675 1500\naverage\nquit\n", shows=["added", "average: 10.0 l/100km"])

    def test_program_keeps_refuels_across_starts(self):
        """Refuels added in one start are still there in a later start: 'average' then shows 'average: 10.0 l/100km' using all three."""
        run_program(self, "fuel_tracker.py", args=["fuel.db"], stdin="add 30 600 1000\nadd 5 75 1100\nquit\n", shows=["added"])
        run_program(self, "fuel_tracker.py", args=["fuel.db"], stdin="add 45 675 1500\naverage\nquit\n", shows=["average: 10.0 l/100km"])

    def test_program_one_refuel_asks_for_two(self):
        """With only one refuel stored, 'average' prints the line 'two refuels are needed'."""
        run_program(self, "fuel_tracker.py", args=["fuel.db"], stdin="add 30 600 1000\naverage\nquit\n", shows=["two refuels are needed"])

    def test_program_two_refuels_show_average(self):
        """With exactly two refuels (20 litres over 200 km), 'average' prints 'average: 10.0 l/100km'."""
        run_program(self, "fuel_tracker.py", args=["fuel.db"], stdin="add 10 100 1000\nadd 20 200 1200\naverage\nquit\n", shows=["average: 10.0 l/100km"])
