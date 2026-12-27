import unittest
from spreadsheet import Sheet


class CellValueTests(unittest.TestCase):
    def test_number_is_stored_and_returned(self):
        'Ondalıklı bir sayı yazılıp okunduğunda aynı değer döner (r1, r2): set(A1, 3.5) sonrası get(A1) 3.5.'
        s = Sheet()
        s.set('A1', 3.5)
        self.assertEqual(s.get('A1'), 3.5)

    def test_integer_is_stored_and_returned(self):
        'Tam sayı yazılıp okunduğunda aynı değer döner (r2): set(A1, 42) sonrası get(A1) 42.'
        s = Sheet()
        s.set('A1', 42)
        self.assertEqual(s.get('A1'), 42)

    def test_number_zero_is_stored(self):
        'Sıfır sayısı hücreye yazılır ve okunur (r2): set(A1, 0) sonrası get(A1) 0.'
        s = Sheet()
        s.set('A1', 0)
        self.assertEqual(s.get('A1'), 0)

    def test_text_is_stored_and_returned(self):
        'Metin yazılıp okunduğunda aynı metin döner (r1, r2): set(A1, merhaba) sonrası get(A1) merhaba.'
        s = Sheet()
        s.set('A1', 'merhaba')
        self.assertEqual(s.get('A1'), 'merhaba')

    def test_text_overwrites_number(self):
        'Sayı içeren hücreye metin yazılınca yeni metin okunur (r2): A1=1, sonra A1=x, get(A1) x.'
        s = Sheet()
        s.set('A1', 1)
        s.set('A1', 'x')
        self.assertEqual(s.get('A1'), 'x')


class FormulaTests(unittest.TestCase):
    def test_formula_precedence(self):
        'Formül çarpımı toplamadan önce hesaplar ve parantez önceliği uygulanır (r1, r3): =1+2*3 değeri 7, =(1+2)*3 değeri 9.'
        s = Sheet()
        s.set('A1', '=1+2*3')
        s.set('B1', '=(1+2)*3')
        self.assertEqual(s.get('A1'), 7)
        self.assertEqual(s.get('B1'), 9)

    def test_division(self):
        'Bölme formülü ondalıklı sonuç döner (r3): =7/2 sonucu 3.5.'
        s = Sheet()
        s.set('A1', '=7/2')
        self.assertEqual(s.get('A1'), 3.5)

    def test_formula_reads_cell(self):
        'Formül tek bir hücrenin değerini adıyla kullanır (r3, r4): A1=4, B1 =A1*2 ise B1 değeri 8.'
        s = Sheet()
        s.set('A1', 4)
        s.set('B1', '=A1*2')
        self.assertEqual(s.get('B1'), 8)

    def test_sum_over_range(self):
        'SUM bir hücre aralığının toplamını verir (r5, q1): A1..A3 = 1,2,3 ise =SUM(A1:A3) değeri 6.'
        s = Sheet()
        s.set('A1', 1)
        s.set('A2', 2)
        s.set('A3', 3)
        s.set('B1', '=SUM(A1:A3)')
        self.assertEqual(s.get('B1'), 6)

    def test_average(self):
        'AVERAGE bir aralığın ortalamasını verir (q1): A1=2, A2=4 ise =AVERAGE(A1:A2) değeri 3.'
        s = Sheet()
        s.set('A1', 2)
        s.set('A2', 4)
        s.set('B1', '=AVERAGE(A1:A2)')
        self.assertEqual(s.get('B1'), 3)

    def test_min_max(self):
        "Sheet: A1..A3 = 5,-2,7; set B1 to '=MIN(A1:A3)' and B2 to '=MAX(A1:A3)' so get('B1') returns -2 and get('B2') returns 7 (Python, Sheet.set/get)."
        s = Sheet()
        s.set('A1', 5)
        s.set('A2', -2)
        s.set('A3', 7)
        s.set('B1', '=MIN(A1:A3)')
        s.set('B2', '=MAX(A1:A3)')
        self.assertEqual(s.get('B1'), -2)
        self.assertEqual(s.get('B2'), 7)

    def test_sum_2d_range(self):
        'Aralık birden çok sütun ve satırı kapsar (r5, q1): A1=1, B1=2, A2=3, B2=4 ise =SUM(A1:B2) değeri 10.'
        s = Sheet()
        s.set('A1', 1)
        s.set('B1', 2)
        s.set('A2', 3)
        s.set('B2', 4)
        s.set('C1', '=SUM(A1:B2)')
        self.assertEqual(s.get('C1'), 10)

    def test_formula_replaced_rewires_dependency(self):
        'Formül değiştirilince yeni başvurular bağımlılık olur (r6): B1 =A1 iken B1 =A2 yapılır, sonra A2=9 ise B1 9.'
        s = Sheet()
        s.set('A1', 1)
        s.set('A2', 2)
        s.set('B1', '=A1')
        s.set('B1', '=A2')
        self.assertEqual(s.get('B1'), 2)
        s.set('A2', 9)
        self.assertEqual(s.get('B1'), 9)


class RecalculationTests(unittest.TestCase):
    def test_dependent_recalculated_after_change(self):
        'Bir hücre değişince ona bağlı formüller kendiliğinden yenilenir (r4, r6): A1=1, B1=A1+1, C1=B1*10; A1=5 sonrası B1 6, C1 60.'
        s = Sheet()
        s.set('A1', 1)
        s.set('B1', '=A1+1')
        s.set('C1', '=B1*10')
        s.set('A1', 5)
        self.assertEqual(s.get('B1'), 6)
        self.assertEqual(s.get('C1'), 60)

    def test_range_dependent_recalculated(self):
        'Aralığa bağlı SUM, aralıktaki bir hücre değişince yenilenir (r5, r6): A2=10 sonrası =SUM(A1:A3) 14.'
        s = Sheet()
        s.set('A1', 1)
        s.set('A2', 2)
        s.set('A3', 3)
        s.set('B1', '=SUM(A1:A3)')
        s.set('A2', 10)
        self.assertEqual(s.get('B1'), 14)

    def test_chain_and_diamond(self):
        'Ortak kaynaklı iki yollu bağımlılıklar doğru yenilenir (r6): A1=1, B1=A1+1, C1=A1+2, D1=B1+C1; A1=2 sonrası D1 7.'
        s = Sheet()
        s.set('A1', 1)
        s.set('B1', '=A1+1')
        s.set('C1', '=A1+2')
        s.set('D1', '=B1+C1')
        self.assertEqual(s.get('D1'), 5)
        s.set('A1', 2)
        self.assertEqual(s.get('D1'), 7)

    def test_overwrite_formula_with_number_stops_dependency(self):
        'Formül yerine sayı yazılan hücre artık değişikliklerden etkilenmez (r6): B1 sayı 5 yapılınca A1 değişse de B1 5 kalır.'
        s = Sheet()
        s.set('A1', 1)
        s.set('B1', '=A1+1')
        s.set('B1', 5)
        s.set('A1', 10)
        self.assertEqual(s.get('B1'), 5)


class ErrorTests(unittest.TestCase):
    def test_invalid_cell_name_rejected(self):
        'Harf ve rakamdan oluşmayan hücre adı ValueError verir (r1): 1A, boş metin, A-1 ve A1B için set ve get ValueError.'
        s = Sheet()
        for bad in ['1A', '', 'A-1', 'A1B']:
            with self.subTest(name=bad):
                with self.assertRaises(ValueError):
                    s.set(bad, 1)
                with self.assertRaises(ValueError):
                    s.get(bad)

    def test_bad_formula_rejected(self):
        'Ayrıştırılamayan formül set sırasında ValueError verir (r3): =1+, =, =A1 A2, =SUM(A1), =1 $ 2.'
        s = Sheet()
        for bad in ['=1+', '=', '=A1 A2', '=SUM(A1)', '=1 $ 2']:
            with self.subTest(formula=bad):
                with self.assertRaises(ValueError):
                    s.set('B1', bad)

    def test_text_in_arithmetic_raises(self):
        'Metin içeren hücre aritmetikte kullanılınca ValueError verilir (q4): A1=abc iken B1 =A1+1 yazma veya okuma ValueError.'
        s = Sheet()
        s.set('A1', 'abc')
        with self.assertRaises(ValueError):
            s.set('B1', '=A1+1')
            s.get('B1')

    def test_text_change_breaks_dependent_raises(self):
        'Bağımlı formülün girdisi metne dönünce ValueError verilir (q4): A1=1, B1=A1+1 iken A1=abc yazma veya okuma ValueError.'
        s = Sheet()
        s.set('A1', 1)
        s.set('B1', '=A1+1')
        with self.assertRaises(ValueError):
            s.set('A1', 'abc')
            s.get('B1')


class CycleTests(unittest.TestCase):
    def test_direct_cycle_rejected(self):
        'İki formülün birbirini çağırması ValueError ile reddedilir ve B1 önceki değerinde kalır (r7, q2, q6): A1=B1 varken B1=A1 ValueError, get(B1) None.'
        s = Sheet()
        s.set('A1', '=B1')
        with self.assertRaises(ValueError):
            s.set('B1', '=A1')
        self.assertIsNone(s.get('B1'))

    def test_self_reference_rejected(self):
        'Hücrenin kendi kendine başvurması ValueError ile reddedilir (r7, q2): A1 =A1 yazımı ValueError verir.'
        s = Sheet()
        with self.assertRaises(ValueError):
            s.set('A1', '=A1')

    def test_long_cycle_rejected(self):
        'Üç hücrelik döngü ValueError ile reddedilir (r7, q2): A1=B1, B1=C1 varken C1=A1 ValueError verir.'
        s = Sheet()
        s.set('A1', '=B1')
        s.set('B1', '=C1')
        with self.assertRaises(ValueError):
            s.set('C1', '=A1')

    def test_cycle_leaves_sheet_unchanged(self):
        'Döngü yaratan yazma reddedilir ve tüm sayfa önceki haline kalır (r7, q3, q6, q7): A1=5, B1=A1*2, C1=B1+1; A1=C1 ValueError, sonra A1 5, B1 10, C1 11.'
        s = Sheet()
        s.set('A1', 5)
        s.set('B1', '=A1*2')
        s.set('C1', '=B1+1')
        with self.assertRaises(ValueError):
            s.set('A1', '=C1')
        self.assertEqual(s.get('A1'), 5)
        self.assertEqual(s.get('B1'), 10)
        self.assertEqual(s.get('C1'), 11)

    def test_cycle_keeps_previous_value_of_cell(self):
        'Döngü yaratan yazmada hedef hücrenin önceki değeri korunur (r7, q3): A1=1 iken A1 =A1+1 ValueError, get(A1) 1.'
        s = Sheet()
        s.set('A1', 1)
        with self.assertRaises(ValueError):
            s.set('A1', '=A1+1')
        self.assertEqual(s.get('A1'), 1)

    def test_shared_refs_are_not_a_cycle(self):
        'Aynı hücreye iki kez başvuru döngü sayılmaz (r7, q7): A1=1, B1=A1, C1=A1, D1=B1+C1 için D1 değeri 2.'
        s = Sheet()
        s.set('A1', 1)
        s.set('B1', '=A1')
        s.set('C1', '=A1')
        s.set('D1', '=B1+C1')
        self.assertEqual(s.get('D1'), 2)
