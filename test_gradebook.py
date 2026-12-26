import unittest
from gradebook import Gradebook


def _letter_for(scores):
    g = Gradebook()
    for s in scores:
        g.add_grade('s', s)
    return g.letter_grade('s')


class GradebookTests(unittest.TestCase):
    def test_add_grade_and_average_rounding(self):
        """add_grade None döndürür; notlar 1,2,2 iken average 1.67 (2 ondalığa yuvarlanmış float) döndürür."""
        g = Gradebook()
        self.assertIsNone(g.add_grade('ayse', 1))
        g.add_grade('ayse', 2)
        g.add_grade('ayse', 2)
        self.assertEqual(g.average('ayse'), 1.67)
        self.assertIsInstance(g.average('ayse'), float)

    def test_average_two_decimal_rounding(self):
        """Notlar 85,86 iken average 85.5; notlar 90,91,91 iken average 90.67 döndürür."""
        g = Gradebook()
        g.add_grade('a', 85)
        g.add_grade('a', 86)
        self.assertEqual(g.average('a'), 85.5)
        g2 = Gradebook()
        for s in (90, 91, 91):
            g2.add_grade('b', s)
        self.assertEqual(g2.average('b'), 90.67)

    def test_empty_student_name_rejected(self):
        """Boş dize öğrenci adıyla add_grade ValueError fırlatır."""
        g = Gradebook()
        with self.assertRaises(ValueError):
            g.add_grade('', 50)

    def test_score_lower_bound_accepted(self):
        """Not 0 kabul edilir ve average 0.0 olarak döner."""
        g = Gradebook()
        g.add_grade('z', 0)
        self.assertEqual(g.average('z'), 0.0)

    def test_score_upper_bound_accepted(self):
        """Not 100 kabul edilir ve average 100.0 olarak döner."""
        g = Gradebook()
        g.add_grade('y', 100)
        self.assertEqual(g.average('y'), 100.0)

    def test_score_below_range_rejected(self):
        """Not -1 ile add_grade ValueError fırlatır."""
        g = Gradebook()
        with self.assertRaises(ValueError):
            g.add_grade('x', -1)

    def test_score_above_range_rejected(self):
        """Not 101 ile add_grade ValueError fırlatır."""
        g = Gradebook()
        with self.assertRaises(ValueError):
            g.add_grade('x', 101)

    def test_non_integer_score_rejected(self):
        """Tam sayı olmayan notlar ("85" metni, 7.5 ondalık sayı) ValueError fırlatır."""
        g = Gradebook()
        with self.assertRaises(ValueError):
            g.add_grade('x', '85')
        with self.assertRaises(ValueError):
            g.add_grade('x', 7.5)

    def test_average_unknown_student_keyerror(self):
        """Hiç notu olmayan öğrenci için average KeyError fırlatır."""
        g = Gradebook()
        with self.assertRaises(KeyError):
            g.average('nobody')

    def test_top_orders_by_average_then_name(self):
        """top ortalamaya göre azalan, eşitlikte ada göre artan sıralı (ad, ortalama) listesi döndürür."""
        g = Gradebook()
        g.add_grade('c', 90)
        g.add_grade('b', 80)
        g.add_grade('a', 90)
        self.assertEqual(g.top(3), [('a', 90.0), ('c', 90.0), ('b', 80.0)])

    def test_top_n_boundary_and_below(self):
        """n=1 bir öğrenci döndürür; n=0 ve n=-1 ValueError fırlatır."""
        g = Gradebook()
        g.add_grade('a', 90)
        g.add_grade('b', 80)
        self.assertEqual(g.top(1), [('a', 90.0)])
        with self.assertRaises(ValueError):
            g.top(0)
        with self.assertRaises(ValueError):
            g.top(-1)

    def test_top_n_larger_than_count_returns_all(self):
        """n öğrenci sayısından büyükse tüm öğrenciler döndürülür."""
        g = Gradebook()
        g.add_grade('a', 90)
        g.add_grade('b', 80)
        result = g.top(10)
        self.assertEqual(result, [('a', 90.0), ('b', 80.0)])

    def test_error_leaves_records_unchanged(self):
        """Hatalı add_grade çağrıları mevcut kayıtları ve yeni öğrenci oluşumunu değiştirmez."""
        g = Gradebook()
        g.add_grade('a', 90)
        with self.assertRaises(ValueError):
            g.add_grade('a', 101)
        with self.assertRaises(ValueError):
            g.add_grade('', 50)
        self.assertEqual(g.average('a'), 90.0)
        self.assertEqual(g.top(10), [('a', 90.0)])

    def test_letter_grade_thresholds(self):
        """letter_grade ortalama 100,90 'A'; 89,80 'B'; 79,70 'C'; 69,60 'D'; 59,0 'F' döndürür (alt sınırlar dahil)."""
        cases = [(100, 'A'), (90, 'A'), (89, 'B'), (80, 'B'), (79, 'C'),
                 (70, 'C'), (69, 'D'), (60, 'D'), (59, 'F'), (0, 'F')]
        for score, letter in cases:
            with self.subTest(score=score):
                self.assertEqual(_letter_for([score]), letter)

    def test_letter_grade_fractional_average_uses_lower_bound(self):
        """Notlar 89,90 iken ortalama 89.5 ve harf 'B'; notlar 79,80 iken ortalama 79.5 ve harf 'C'."""
        self.assertEqual(_letter_for([89, 90]), 'B')
        self.assertEqual(_letter_for([79, 80]), 'C')

    def test_letter_grade_uses_rounded_average(self):
        """Notlar 89,90,90 iken ortalama 89.67 ve harf 'B'; 999 kez 90 ile 86 iken average 90.0 olduğundan harf 'A'."""
        self.assertEqual(_letter_for([89, 90, 90]), 'B')
        scores = [90] * 999 + [86]
        self.assertEqual(_letter_for(scores), 'A')

    def test_letter_grade_unknown_student_keyerror(self):
        """Hiç notu olmayan öğrenci için letter_grade KeyError fırlatır."""
        g = Gradebook()
        with self.assertRaises(KeyError):
            g.letter_grade('nobody')

    def test_letter_grade_does_not_change_state(self):
        """letter_grade çağrısı average ve top sonuçlarını değiştirmez."""
        g = Gradebook()
        g.add_grade('a', 90)
        g.add_grade('b', 80)
        self.assertEqual(g.letter_grade('a'), 'A')
        self.assertEqual(g.letter_grade('b'), 'B')
        self.assertEqual(g.average('a'), 90.0)
        self.assertEqual(g.top(10), [('a', 90.0), ('b', 80.0)])
