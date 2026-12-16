import unittest

from expense_record import Expense
from expense_repo import ExpenseRepo
from expense_service import ExpenseService

HEADER = 'id,day,category,cents'


def _repo(*rows):
    repo = ExpenseRepo()
    for row in rows:
        repo.add(Expense(*row))
    return repo


def _text(*lines):
    return '\n'.join(lines)


class ExpenseRecordTests(unittest.TestCase):
    def test_attributes_hold_arguments(self):
        "Expense(id, day, category, cents) stores the arguments as attributes id, day, category, cents; e.g. Expense(1, '2024-03-05', 'food', 250) gives e.day '2024-03-05' and e.category 'food'."
        e = Expense(1, '2024-03-05', 'food', 250)
        self.assertEqual(e.id, 1)
        self.assertEqual(e.day, '2024-03-05')
        self.assertEqual(e.category, 'food')
        self.assertEqual(e.cents, 250)

    def test_equal_when_all_fields_equal(self):
        """Two Expense objects with identical id, day, category and cents compare equal; a different cents value makes them unequal."""
        self.assertEqual(Expense(1, '2024-03-05', 'food', 250), Expense(1, '2024-03-05', 'food', 250))
        self.assertNotEqual(Expense(1, '2024-03-05', 'food', 250), Expense(1, '2024-03-05', 'food', 251))

    def test_id_below_one_rejected(self):
        """Expense raises ValueError when id is 0; id 1 is accepted."""
        with self.assertRaises(ValueError):
            Expense(0, '2024-03-05', 'food', 250)
        self.assertEqual(Expense(1, '2024-03-05', 'food', 250).id, 1)

    def test_day_bad_format_rejected(self):
        """Expense raises ValueError when day is not YYYY-AA-GG, e.g. '2024/03/05', '24-03-05', '2024-3-05'; '2024-03-05' is accepted."""
        for day in ['2024/03/05', '24-03-05', '2024-3-05', '20240305']:
            with self.assertRaises(ValueError):
                Expense(1, day, 'food', 250)
        self.assertEqual(Expense(1, '2024-03-05', 'food', 250).day, '2024-03-05')

    def test_day_month_range(self):
        "Expense raises ValueError when day month is '00' or '13' (e.g. '2024-00-05', '2024-13-05'); days '2024-01-01' and '2024-12-31' are accepted and stored unchanged in .day."
        for day in ['2024-00-05', '2024-13-05']:
            with self.assertRaises(ValueError):
                Expense(1, day, 'food', 250)
        self.assertEqual(Expense(1, '2024-01-01', 'food', 250).day, '2024-01-01')
        self.assertEqual(Expense(1, '2024-12-31', 'food', 250).day, '2024-12-31')

    def test_day_day_range(self):
        "Expense raises ValueError when day-of-month is '00' or '32' (e.g. '2024-03-00', '2024-03-32'); '2024-03-01' and '2024-03-31' are accepted and stored unchanged in .day."
        for day in ['2024-03-00', '2024-03-32']:
            with self.assertRaises(ValueError):
                Expense(1, day, 'food', 250)
        self.assertEqual(Expense(1, '2024-03-01', 'food', 250).day, '2024-03-01')
        self.assertEqual(Expense(1, '2024-03-31', 'food', 250).day, '2024-03-31')

    def test_day_no_calendar_check(self):
        """Expense accepts day '2024-02-31': only the month range 01-12 and day range 01-31 are checked, not the calendar."""
        self.assertEqual(Expense(1, '2024-02-31', 'food', 250).day, '2024-02-31')

    def test_category_empty_rejected(self):
        """Expense raises ValueError when category is the empty string."""
        with self.assertRaises(ValueError):
            Expense(1, '2024-03-05', '', 250)

    def test_category_non_lowercase_rejected(self):
        """Expense raises ValueError for category 'Food', 'food1', 'fo od' or 'food-x'; 'food' and 'a' are accepted."""
        for category in ['Food', 'food1', 'fo od', 'food-x']:
            with self.assertRaises(ValueError):
                Expense(1, '2024-03-05', category, 250)
        self.assertEqual(Expense(1, '2024-03-05', 'food', 250).category, 'food')
        self.assertEqual(Expense(1, '2024-03-05', 'a', 250).category, 'a')

    def test_cents_below_one_rejected(self):
        """Expense raises ValueError when cents is 0; cents 1 is accepted."""
        with self.assertRaises(ValueError):
            Expense(1, '2024-03-05', 'food', 0)
        self.assertEqual(Expense(1, '2024-03-05', 'food', 1).cents, 1)


class ExpenseRepoTests(unittest.TestCase):
    def test_add_then_all_contains(self):
        """After add(expense), all() returns a list containing that expense."""
        repo = ExpenseRepo()
        e = Expense(1, '2024-03-05', 'food', 250)
        repo.add(e)
        self.assertEqual(repo.all(), [e])

    def test_add_duplicate_id_rejected(self):
        """add raises ValueError when an expense with the same id is already stored."""
        repo = _repo((1, '2024-03-05', 'food', 250))
        with self.assertRaises(ValueError):
            repo.add(Expense(1, '2024-04-01', 'rent', 900))

    def test_delete_removes(self):
        """The method named delete(id) (remove is not callable in the suite) removes the expense with that id from all(), and keeps the others."""
        repo = _repo((1, '2024-03-05', 'food', 250), (2, '2024-03-06', 'rent', 900))
        repo.delete(1)
        self.assertEqual([e.id for e in repo.all()], [2])

    def test_delete_missing_raises_keyerror(self):
        """delete(id) raises KeyError when no expense has that id."""
        repo = _repo((1, '2024-03-05', 'food', 250))
        with self.assertRaises(KeyError):
            repo.delete(9)

    def test_all_sorted_by_day_then_id(self):
        """all() sorts expenses by day, and by id when days are equal."""
        repo = _repo((3, '2024-05-01', 'food', 5), (1, '2024-03-09', 'food', 5),
                     (2, '2024-03-09', 'rent', 5), (4, '2024-01-01', 'bus', 5))
        self.assertEqual([e.id for e in repo.all()], [4, 1, 2, 3])

    def test_to_csv_exact_text(self):
        """to_csv returns the header 'id,day,category,cents' then one line per expense in id order, joined by newlines, with no trailing newline."""
        repo = _repo((2, '2024-03-05', 'food', 250), (1, '2024-03-01', 'rent', 90000))
        expected = _text(HEADER, '1,2024-03-01,rent,90000', '2,2024-03-05,food,250')
        self.assertEqual(repo.to_csv(), expected)

    def test_from_csv_round_trip(self):
        """ExpenseRepo.from_csv(repo.to_csv()).all() equals repo.all() for a repository with several expenses."""
        repo = _repo((2, '2024-03-05', 'food', 250), (1, '2024-03-01', 'rent', 90000),
                     (3, '2024-02-28', 'bus', 7))
        back = ExpenseRepo.from_csv(repo.to_csv())
        self.assertEqual(back.all(), repo.all())

    def test_from_csv_wrong_header(self):
        """from_csv raises ValueError when the header line is not exactly 'id,day,category,cents'."""
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(_text('id,day,category', '1,2024-03-01,food,5'))
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(_text('ID,day,category,cents', '1,2024-03-01,food,5'))

    def test_from_csv_wrong_field_count(self):
        """from_csv raises ValueError when a record line does not have exactly 4 fields (3 or 5 fields are rejected)."""
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(_text(HEADER, '1,2024-03-01,food'))
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(_text(HEADER, '1,2024-03-01,food,5,extra'))

    def test_from_csv_non_integer_number(self):
        """from_csv raises ValueError when the id or cents field is 'x' or '1.5'."""
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(_text(HEADER, 'x,2024-03-01,food,5'))
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(_text(HEADER, '1,2024-03-01,food,1.5'))

    def test_from_csv_invalid_record(self):
        """from_csv raises ValueError when a record breaks the Expense rules, e.g. day '2024-13-01' or cents 0."""
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(_text(HEADER, '1,2024-13-01,food,5'))
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(_text(HEADER, '1,2024-03-01,food,0'))

    def test_from_csv_duplicate_id(self):
        """from_csv raises ValueError when the same id appears on two record lines."""
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(_text(HEADER, '1,2024-03-01,food,5', '1,2024-03-02,rent,6'))


class ExpenseServiceTests(unittest.TestCase):
    def setUp(self):
        self.repo = ExpenseRepo()
        self.service = ExpenseService(self.repo)

    def test_service_keeps_repo(self):
        """ExpenseService(repo).repo is the repository that was passed in."""
        self.assertIs(self.service.repo, self.repo)

    def test_record_first_id_is_one(self):
        "service.record('2024-03-05', 'food', 250) on an empty repo returns an Expense whose id is 1."
        e = self.service.record('2024-03-05', 'food', 250)
        self.assertEqual(e.id, 1)

    def test_record_id_is_max_plus_one(self):
        "With Expense(5, ...) already in repo.add, service.record('2024-03-06', 'rent', 900) returns an Expense with id 6 (largest id + 1)."
        self.repo.add(Expense(5, '2024-03-05', 'food', 250))
        e = self.service.record('2024-03-06', 'rent', 900)
        self.assertEqual(e.id, 6)

    def test_record_returns_and_stores(self):
        "service.record('2024-03-05', 'food', 250) returns an Expense instance with day '2024-03-05', category 'food', cents 250, and that same expense appears in repo.all()."
        e = self.service.record('2024-03-05', 'food', 250)
        self.assertIsInstance(e, Expense)
        self.assertEqual((e.day, e.category, e.cents), ('2024-03-05', 'food', 250))
        self.assertIn(e, self.repo.all())

    def test_record_invalid_day_raises(self):
        """record raises ValueError for an invalid day such as '2024-13-01'."""
        with self.assertRaises(ValueError):
            self.service.record('2024-13-01', 'food', 250)

    def test_month_total_sums_month(self):
        """month_total('2024-03') sums cents of expenses dated in 2024-03 only, not those in 2024-04 or 2023-03."""
        _repo_rows = [(1, '2024-03-01', 'food', 100), (2, '2024-03-20', 'rent', 900),
                      (3, '2024-04-01', 'food', 70), (4, '2023-03-02', 'rent', 5)]
        for row in _repo_rows:
            self.repo.add(Expense(*row))
        self.assertEqual(self.service.month_total('2024-03'), 1000)

    def test_month_total_empty_zero(self):
        """month_total('2024-03') returns 0 when no expense falls in that month."""
        self.repo.add(Expense(1, '2024-04-01', 'food', 70))
        self.assertEqual(self.service.month_total('2024-03'), 0)

    def test_month_total_bad_format(self):
        """month_total raises ValueError when month is not YYYY-AA, e.g. '2024-3', '03-2024' or '2024/03'."""
        for month in ['2024-3', '03-2024', '2024/03']:
            with self.assertRaises(ValueError):
                self.service.month_total(month)

    def test_month_number_range(self):
        """month_total and by_category raise ValueError for months '2024-00' and '2024-13'; '2024-01' and '2024-12' are accepted and give 0 or {} when empty."""
        for month in ['2024-00', '2024-13']:
            with self.assertRaises(ValueError):
                self.service.month_total(month)
            with self.assertRaises(ValueError):
                self.service.by_category(month)
        self.assertEqual(self.service.month_total('2024-01'), 0)
        self.assertEqual(self.service.by_category('2024-12'), {})

    def test_by_category_totals(self):
        """by_category('2024-03') (month as YYYY-AA, e.g. '2024-03') returns a dict mapping each category to the cents total of its expenses in that month: {'food': 150, 'rent': 900}."""
        rows = [(1, '2024-03-01', 'food', 100), (2, '2024-03-09', 'food', 50),
                (3, '2024-03-20', 'rent', 900), (4, '2024-04-01', 'food', 70),
                (5, '2023-03-02', 'rent', 5)]
        for row in rows:
            self.repo.add(Expense(*row))
        self.assertEqual(self.service.by_category('2024-03'), {'food': 150, 'rent': 900})

    def test_by_category_omits_empty(self):
        """by_category('2024-03') has no key for a category that has no expense in that month."""
        self.repo.add(Expense(1, '2024-03-01', 'food', 100))
        result = self.service.by_category('2024-03')
        self.assertEqual(result, {'food': 100})
        self.assertNotIn('rent', result)

    def test_by_category_bad_format(self):
        """by_category raises ValueError when month is not YYYY-AA, e.g. '2024-3'."""
        with self.assertRaises(ValueError):
            self.service.by_category('2024-3')

    def test_largest_order(self):
        """largest(n) returns the n expenses with the largest cents, sorted by cents descending then id ascending."""
        for row in [(1, '2024-03-01', 'food', 300), (2, '2024-03-02', 'rent', 900),
                    (3, '2024-03-03', 'fun', 300), (4, '2024-03-04', 'bus', 50)]:
            self.repo.add(Expense(*row))
        self.assertEqual([e.id for e in self.service.largest(3)], [2, 1, 3])

    def test_largest_zero_empty(self):
        """largest(0) returns an empty list."""
        self.repo.add(Expense(1, '2024-03-01', 'food', 300))
        self.assertEqual(self.service.largest(0), [])

    def test_largest_negative_rejected(self):
        """largest(-1) raises ValueError."""
        with self.assertRaises(ValueError):
            self.service.largest(-1)
