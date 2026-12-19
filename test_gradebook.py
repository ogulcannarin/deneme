import unittest
from gradebook import Category, Gradebook, category_percent, letter


def _book(drop=0):
    return Gradebook([Category('exams', 3), Category('homework', 1, drop), Category('projects', 1)])


class CategoryTests(unittest.TestCase):
    def test_category_fields_and_default_drop(self):
        'Category with name hw and weight 1 has name hw, weight 1 and drop_lowest 0.'
        c = Category('hw', 1)
        self.assertEqual(c.name, 'hw')
        self.assertEqual(c.weight, 1)
        self.assertEqual(c.drop_lowest, 0)

    def test_category_is_frozen(self):
        'Assigning a new weight to a Category raises AttributeError because Category is frozen.'
        c = Category('hw', 1)
        with self.assertRaises(AttributeError):
            c.weight = 2

    def test_category_weight_zero_rejected(self):
        'Category with weight 0 raises ValueError.'
        with self.assertRaises(ValueError):
            Category('hw', 0)

    def test_category_negative_weight_rejected(self):
        'Category with weight -1 raises ValueError.'
        with self.assertRaises(ValueError):
            Category('hw', -1)

    def test_category_weight_one_accepted(self):
        'Category with weight 1 is accepted and keeps weight 1.'
        self.assertEqual(Category('hw', 1).weight, 1)

    def test_category_negative_drop_rejected(self):
        'Category with drop_lowest -1 raises ValueError.'
        with self.assertRaises(ValueError):
            Category('hw', 1, -1)

    def test_category_drop_zero_accepted(self):
        'Category with drop_lowest 0 is accepted and keeps drop_lowest 0.'
        self.assertEqual(Category('hw', 1, 0).drop_lowest, 0)


class CategoryPercentTests(unittest.TestCase):
    def test_percent_empty_is_none(self):
        'category_percent of an empty list returns None.'
        self.assertIsNone(category_percent([], 0))

    def test_percent_without_dropping(self):
        'category_percent of (8,10) and (18,20) with drop_lowest 0 returns 26/30*100, about 86.67.'
        self.assertAlmostEqual(category_percent([(8, 10), (18, 20)], 0), 86.6666667, places=4)

    def test_percent_drops_lowest_percentage(self):
        'category_percent of (5,10),(9,10),(10,10) with drop_lowest 1 drops the 50 percent score and returns 95.0.'
        self.assertAlmostEqual(category_percent([(5, 10), (9, 10), (10, 10)], 1), 95.0)

    def test_percent_tie_drops_earlier_score(self):
        'With equal percentages the earlier score is dropped first: category_percent of (5,10),(10,20),(9,10) with drop_lowest 1 is about 63.33.'
        self.assertAlmostEqual(category_percent([(5, 10), (10, 20), (9, 10)], 1), 63.3333333, places=4)

    def test_percent_keeps_one_score_when_dropping_all(self):
        'category_percent with drop_lowest 5 and two scores keeps the best score and returns 90.0.'
        self.assertAlmostEqual(category_percent([(5, 10), (9, 10)], 5), 90.0)

    def test_percent_drop_equal_to_count_keeps_one(self):
        'category_percent with drop_lowest equal to the number of scores keeps one score and returns 90.0.'
        self.assertAlmostEqual(category_percent([(5, 10), (9, 10)], 2), 90.0)


class LetterTests(unittest.TestCase):
    def test_letter_lower_bounds_inclusive(self):
        'letter gives A from 90, B from 80, C from 70 and D from 60, bounds included; 0 gives F.'
        self.assertEqual(letter(90), 'A')
        self.assertEqual(letter(80), 'B')
        self.assertEqual(letter(70), 'C')
        self.assertEqual(letter(60), 'D')
        self.assertEqual(letter(0), 'F')

    def test_letter_just_below_bounds(self):
        'letter gives B for 89.99, C for 79.99, D for 69.99 and F for 59.99.'
        self.assertEqual(letter(89.99), 'B')
        self.assertEqual(letter(79.99), 'C')
        self.assertEqual(letter(69.99), 'D')
        self.assertEqual(letter(59.99), 'F')


class GradebookInitTests(unittest.TestCase):
    def test_no_categories_rejected(self):
        'Gradebook with an empty category list raises ValueError.'
        with self.assertRaises(ValueError):
            Gradebook([])

    def test_duplicate_category_rejected(self):
        'Gradebook with two categories of the same name raises ValueError.'
        with self.assertRaises(ValueError):
            Gradebook([Category('hw', 1), Category('hw', 2)])


class RecordTests(unittest.TestCase):
    def test_worked_example_final(self):
        'exams 80 of 100 (weight 3) and homework 100 of 100 (weight 1), projects empty: final is 85.0 and report letter is B.'
        g = _book()
        g.record('ann', 'exams', 'e1', 80, 100)
        g.record('ann', 'homework', 'h1', 100, 100)
        self.assertEqual(g.final('ann'), 85.0)
        self.assertEqual(g.report(), [('ann', 85.0, 'B')])

    def test_record_again_replaces_score(self):
        'Recording the same student, category and title again replaces the score: final becomes 90.0 after 50/100 is replaced by 90/100.'
        g = _book()
        g.record('ann', 'exams', 'e1', 50, 100)
        g.record('ann', 'exams', 'e1', 90, 100)
        self.assertEqual(g.final('ann'), 90.0)

    def test_replaced_score_keeps_list_position(self):
        'A replaced score keeps its place: with drop_lowest 1 the replaced first score is still the earliest tie and is dropped, final 63.33.'
        g = Gradebook([Category('hw', 1, 1)])
        g.record('ann', 'hw', 'a', 5, 10)
        g.record('ann', 'hw', 'b', 10, 20)
        g.record('ann', 'hw', 'c', 9, 10)
        g.record('ann', 'hw', 'a', 3, 6)
        self.assertEqual(g.final('ann'), 63.33)

    def test_record_zero_points_accepted(self):
        'record with points 0 and out_of 10 is accepted; the final of that single score is 0.0.'
        g = Gradebook([Category('hw', 1)])
        g.record('ann', 'hw', 'h1', 0, 10)
        self.assertEqual(g.final('ann'), 0.0)

    def test_record_bonus_points_accepted(self):
        'record with points 12 above out_of 10 is accepted as bonus; the final is 120.0.'
        g = Gradebook([Category('hw', 1)])
        g.record('ann', 'hw', 'h1', 12, 10)
        self.assertEqual(g.final('ann'), 120.0)

    def test_record_tiny_out_of_accepted(self):
        'record with points 0.001 and out_of 0.001 is accepted; the final is 100.0.'
        g = Gradebook([Category('hw', 1)])
        g.record('ann', 'hw', 'h1', 0.001, 0.001)
        self.assertEqual(g.final('ann'), 100.0)

    def test_record_out_of_zero_rejected(self):
        'record with out_of 0 raises ValueError.'
        g = _book()
        with self.assertRaises(ValueError):
            g.record('ann', 'homework', 'h1', 5, 0)

    def test_record_out_of_negative_rejected(self):
        'record with out_of -5 raises ValueError.'
        g = _book()
        with self.assertRaises(ValueError):
            g.record('ann', 'homework', 'h1', 5, -5)

    def test_record_negative_points_rejected(self):
        'record with points -1 raises ValueError.'
        g = _book()
        with self.assertRaises(ValueError):
            g.record('ann', 'homework', 'h1', -1, 10)

    def test_record_unknown_category_keyerror(self):
        'record with a category that does not exist raises KeyError.'
        g = _book()
        with self.assertRaises(KeyError):
            g.record('ann', 'quizzes', 'q1', 5, 10)


class ExcuseTests(unittest.TestCase):
    def test_excuse_removes_score(self):
        'After excuse removes the 5/10 homework score, final goes from 70.0 to 90.0.'
        g = Gradebook([Category('hw', 1)])
        g.record('ann', 'hw', 'h1', 5, 10)
        g.record('ann', 'hw', 'h2', 9, 10)
        self.assertEqual(g.final('ann'), 70.0)
        g.excuse('ann', 'hw', 'h1')
        self.assertEqual(g.final('ann'), 90.0)

    def test_excuse_missing_score_keyerror(self):
        'excuse of a score that is not recorded, or already excused, raises KeyError.'
        g = _book()
        with self.assertRaises(KeyError):
            g.excuse('ann', 'homework', 'h1')
        g.record('ann', 'homework', 'h1', 5, 10)
        g.excuse('ann', 'homework', 'h1')
        with self.assertRaises(KeyError):
            g.excuse('ann', 'homework', 'h1')


class FinalTests(unittest.TestCase):
    def test_final_none_without_scores(self):
        'final of a student with no scores at all returns None.'
        g = _book()
        self.assertIsNone(g.final('nobody'))

    def test_final_none_after_all_scores_excused(self):
        'final returns None after every score of the student has been excused.'
        g = _book()
        g.record('ann', 'homework', 'h1', 5, 10)
        g.excuse('ann', 'homework', 'h1')
        self.assertIsNone(g.final('ann'))

    def test_final_excludes_categories_without_scores(self):
        'With only a homework score of 100/100, the empty exams and projects categories are left out and final is 100.0.'
        g = _book()
        g.record('ann', 'homework', 'h1', 100, 100)
        self.assertEqual(g.final('ann'), 100.0)

    def test_final_weighted_with_projects(self):
        'exams 80/100 (weight 3) and projects 50/100 (weight 1) give final 72.5.'
        g = _book()
        g.record('ann', 'exams', 'e1', 80, 100)
        g.record('ann', 'projects', 'p1', 50, 100)
        self.assertEqual(g.final('ann'), 72.5)

    def test_final_uses_category_drop_lowest(self):
        'A category with drop_lowest 1 and scores 5/10 and 9/10 gives final 90.0, so each category percentage uses its drop_lowest.'
        g = Gradebook([Category('hw', 1, 1)])
        g.record('ann', 'hw', 'h1', 5, 10)
        g.record('ann', 'hw', 'h2', 9, 10)
        self.assertEqual(g.final('ann'), 90.0)

    def test_final_rounds_two_decimals(self):
        'A single score of 2 of 3 gives final 66.67 (rounded to 2 decimals).'
        g = Gradebook([Category('hw', 1)])
        g.record('ann', 'hw', 'h1', 2, 3)
        self.assertEqual(g.final('ann'), 66.67)


class ReportTests(unittest.TestCase):
    def test_report_orders_best_first_ties_by_name(self):
        'report lists (student, final, letter) best first, ties ordered by name: ann and bob at 90.0 A, then cy at 80.0 B.'
        g = Gradebook([Category('hw', 1)])
        g.record('cy', 'hw', 'h1', 8, 10)
        g.record('bob', 'hw', 'h1', 9, 10)
        g.record('ann', 'hw', 'h1', 9, 10)
        self.assertEqual(g.report(), [('ann', 90.0, 'A'), ('bob', 90.0, 'A'), ('cy', 80.0, 'B')])

    def test_report_letter_uses_rounded_final(self):
        'A final of 89.996 is rounded to 90.0 first, so the report gives letter A.'
        g = Gradebook([Category('hw', 1)])
        g.record('ann', 'hw', 'h1', 89.996, 100)
        self.assertEqual(g.report(), [('ann', 90.0, 'A')])

    def test_report_empty_gradebook_is_empty_list(self):
        'report of a gradebook with no scores is an empty list.'
        self.assertEqual(_book().report(), [])

    def test_report_omits_students_without_scores(self):
        'A student whose scores were all excused is not listed in report.'
        g = Gradebook([Category('hw', 1)])
        g.record('ann', 'hw', 'h1', 9, 10)
        g.excuse('ann', 'hw', 'h1')
        g.record('bob', 'hw', 'h1', 8, 10)
        self.assertEqual(g.report(), [('bob', 80.0, 'B')])
