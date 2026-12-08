import unittest
from expression_calc import Evaluator


class EvaluatorArithmeticTests(unittest.TestCase):
    def test_basic_arithmetic(self):
        """Tam sayılarla +, -, *, / ve parantezli ifadeler doğru sonucu verir: '1+2' 3, '7-10' -3, '4*5' 20, '2*(3+4)' 14."""
        ev = Evaluator()
        self.assertEqual(ev.evaluate('1+2'), 3)
        self.assertEqual(ev.evaluate('7-10'), -3)
        self.assertEqual(ev.evaluate('4*5'), 20)
        self.assertEqual(ev.evaluate('2*(3+4)'), 14)

    def test_decimal_numbers(self):
        """Ondalıklı sayılar desteklenir: '1.5 + 2.25' sonucu 3.75 olur ve float tipindedir."""
        result = Evaluator().evaluate('1.5 + 2.25')
        self.assertAlmostEqual(result, 3.75)
        self.assertIsInstance(result, float)

    def test_unary_minus(self):
        """Tekli eksi: '-3' -3, '-(2+1)' -3, '2--3' 5, '2*-3' -6 verir."""
        ev = Evaluator()
        self.assertEqual(ev.evaluate('-3'), -3)
        self.assertEqual(ev.evaluate('-(2+1)'), -3)
        self.assertEqual(ev.evaluate('2--3'), 5)
        self.assertEqual(ev.evaluate('2*-3'), -6)

    def test_precedence(self):
        """'*' ve '/' önceliklidir: '2+3*4' 14 verir, '(2+3)*4' parantez sayesinde 20 verir."""
        ev = Evaluator()
        self.assertEqual(ev.evaluate('2+3*4'), 14)
        self.assertEqual(ev.evaluate('(2+3)*4'), 20)

    def test_left_to_right_same_precedence(self):
        """Aynı öncelikli işlemler soldan sağa uygulanır: '10-4-3' 3, '8/4/2' 1, '2*3/4' 1.5 verir."""
        ev = Evaluator()
        self.assertEqual(ev.evaluate('10-4-3'), 3)
        self.assertEqual(ev.evaluate('8/4/2'), 1)
        self.assertAlmostEqual(ev.evaluate('2*3/4'), 1.5)

    def test_integer_or_float_result_type(self):
        """Tam sayı değerli sonuç int döner ('6/3' int 2, '2.0*3' int 6); değilse float ('7/2' 3.5, '1/4' 0.25)."""
        ev = Evaluator()
        r = ev.evaluate('6/3')
        self.assertIs(type(r), int)
        self.assertEqual(r, 2)
        r = ev.evaluate('2.0*3')
        self.assertIs(type(r), int)
        self.assertEqual(r, 6)
        r = ev.evaluate('7/2')
        self.assertIs(type(r), float)
        self.assertEqual(r, 3.5)
        r = ev.evaluate('1/4')
        self.assertIs(type(r), float)
        self.assertEqual(r, 0.25)

    def test_whitespace_ignored(self):
        """Boşluk ve sekme karakterleri yok sayılır: '  1 +' + sekme + '2 ' ifadesi 3 verir."""
        self.assertEqual(Evaluator().evaluate('  1 +' + chr(9) + '2 '), 3)


class EvaluatorVariableTests(unittest.TestCase):
    def test_assignment_returns_value(self):
        """'x = 5' atanan değeri (5) döndürür ve sonraki ifadelerde x kullanılabilir: 'x*2' 10 verir."""
        ev = Evaluator()
        self.assertEqual(ev.evaluate('x = 5'), 5)
        self.assertEqual(ev.evaluate('x*2'), 10)

    def test_variable_in_expression_and_reassignment(self):
        """'x = 2' sonrası 'x + 3*x' 8 verir; 'x = 10' yeniden atar ve 'x' 10 döndürür."""
        ev = Evaluator()
        ev.evaluate('x = 2')
        self.assertEqual(ev.evaluate('x + 3*x'), 8)
        self.assertEqual(ev.evaluate('x = 10'), 10)
        self.assertEqual(ev.evaluate('x'), 10)

    def test_variable_names_start_with_letter(self):
        """'_x = 1' ValueError fırlatır ve position 0 olur; 'a1_b = 2' kabul edilir ve 2 döndürür."""
        ev = Evaluator()
        with self.assertRaises(ValueError) as cm:
            ev.evaluate('_x = 1')
        self.assertEqual(cm.exception.position, 0)
        self.assertEqual(ev.evaluate('a1_b = 2'), 2)


class EvaluatorErrorTests(unittest.TestCase):
    def test_syntax_error_position(self):
        """Sözdizimi hatası ValueError fırlatır; .position 0 tabanlı karakter indeksidir: '2 3' 2, '2 $ 3' 2, '1 + * 2' 4, '(1+2' 4, '' 0."""
        ev = Evaluator()
        cases = [('2 3', 2), ('2 $ 3', 2), ('1 + * 2', 4), ('(1+2', 4), ('', 0)]
        for text, pos in cases:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as cm:
                    ev.evaluate(text)
                self.assertEqual(cm.exception.position, pos)

    def test_division_by_zero(self):
        """Sıfıra bölme ZeroDivisionError fırlatır: '1/0', '1/(2-2)' ve '1.5/0.0' için."""
        ev = Evaluator()
        for text in ['1/0', '1/(2-2)', '1.5/0.0']:
            with self.subTest(text=text):
                with self.assertRaises(ZeroDivisionError):
                    ev.evaluate(text)

    def test_undefined_variable(self):
        """Tanımsız değişken NameError fırlatır ve .name hatalı adı tutar: 'y+1' için name 'y' olur."""
        with self.assertRaises(NameError) as cm:
            Evaluator().evaluate('y+1')
        self.assertEqual(cm.exception.name, 'y')

    def test_error_kinds_are_distinct(self):
        """'1/0' ValueError olmayan ZeroDivisionError; 'y' NameError olup ValueError/ZeroDivisionError olmayan; '2 3' ZeroDivisionError/NameError olmayan hata verir."""
        ev = Evaluator()
        with self.assertRaises(ZeroDivisionError) as cm:
            ev.evaluate('1/0')
        self.assertNotIsInstance(cm.exception, ValueError)
        with self.assertRaises(NameError) as cm2:
            ev.evaluate('y')
        self.assertNotIsInstance(cm2.exception, ValueError)
        self.assertNotIsInstance(cm2.exception, ZeroDivisionError)
        with self.assertRaises(ValueError) as cm3:
            ev.evaluate('2 3')
        self.assertNotIsInstance(cm3.exception, ZeroDivisionError)
        self.assertNotIsInstance(cm3.exception, NameError)


if __name__ == '__main__':
    unittest.main()
