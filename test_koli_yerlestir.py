import unittest
from koli_yerlestir import yerlestir
from program_runner import run_program


class YerlestirTests(unittest.TestCase):
    def test_heavier_items_first(self):
        'Items are sorted heaviest first: capacity 10, items b(5), c(3), a(1) give one box with names b, c, a and total 9.'
        sonuc = yerlestir([('a', 1), ('b', 5), ('c', 3)], 10)
        self.assertEqual(sonuc, [{'esyalar': ['b', 'c', 'a'], 'agirlik': 9}])

    def test_equal_weights_keep_input_order(self):
        'Items of equal weight keep their input order: x, y, z of weight 2 with capacity 4 give boxes [x, y] total 4 and [z] total 2.'
        sonuc = yerlestir([('x', 2), ('y', 2), ('z', 2)], 4)
        self.assertEqual(sonuc, [{'esyalar': ['x', 'y'], 'agirlik': 4}, {'esyalar': ['z'], 'agirlik': 2}])

    def test_first_fit_not_next_fit(self):
        'Each item goes into the first open box where it fits: a6,b5,c4,d1 with capacity 10 give [a, c] total 10 and [b, d] total 6.'
        sonuc = yerlestir([('a', 6), ('b', 5), ('c', 4), ('d', 1)], 10)
        self.assertEqual(sonuc, [{'esyalar': ['a', 'c'], 'agirlik': 10}, {'esyalar': ['b', 'd'], 'agirlik': 6}])

    def test_new_box_opened_at_end(self):
        'When no open box fits, a new box is opened at the end: a6 and b6 with capacity 10 give two boxes.'
        sonuc = yerlestir([('a', 6), ('b', 6)], 10)
        self.assertEqual(sonuc, [{'esyalar': ['a'], 'agirlik': 6}, {'esyalar': ['b'], 'agirlik': 6}])

    def test_exact_full_box_accepts_item(self):
        'An item that makes a box exactly full fits: a2 and b3 with capacity 5 give one box [b, a] with total 5.'
        sonuc = yerlestir([('a', 2), ('b', 3)], 5)
        self.assertEqual(sonuc, [{'esyalar': ['b', 'a'], 'agirlik': 5}])

    def test_returns_boxes_with_names_and_total(self):
        'Each returned box is a dict with exactly the keys esyalar (names in placement order) and agirlik (total weight).'
        sonuc = yerlestir([('a', 2)], 5)
        self.assertIsInstance(sonuc, list)
        self.assertEqual(set(sonuc[0].keys()), {'esyalar', 'agirlik'})
        self.assertEqual(sonuc[0]['esyalar'], ['a'])
        self.assertEqual(sonuc[0]['agirlik'], 2)

    def test_no_items_gives_empty_list(self):
        'With no items yerlestir returns an empty list for capacity 10.'
        self.assertEqual(yerlestir([], 10), [])

    def test_item_equal_to_capacity_accepted(self):
        'An item weighing exactly the capacity is accepted: a10 with capacity 10 gives one box of total 10, and a1 with capacity 1 is accepted.'
        self.assertEqual(yerlestir([('a', 10)], 10), [{'esyalar': ['a'], 'agirlik': 10}])
        self.assertEqual(yerlestir([('a', 1)], 1), [{'esyalar': ['a'], 'agirlik': 1}])

    def test_item_heavier_than_capacity_raises(self):
        'An item heavier than the capacity raises ValueError: a11 with capacity 10.'
        with self.assertRaises(ValueError):
            yerlestir([('a', 11)], 10)

    def test_non_positive_weight_raises(self):
        'A weight that is zero or negative raises ValueError: a0 and a-1 with capacity 10.'
        with self.assertRaises(ValueError):
            yerlestir([('a', 0)], 10)
        with self.assertRaises(ValueError):
            yerlestir([('a', -1)], 10)

    def test_non_positive_capacity_raises(self):
        'A capacity that is zero or negative raises ValueError: capacity 0 and -5 with item a1.'
        with self.assertRaises(ValueError):
            yerlestir([('a', 1)], 0)
        with self.assertRaises(ValueError):
            yerlestir([('a', 1)], -5)


class KoliProgramTests(unittest.TestCase):
    def test_name_spaces_removed_and_utf8_read(self):
        'Spaces around name and weight are removed: lines ekmek;5, sut;3, peynir;4 with --kapasite 10 show koli 1: ekmek, peynir (9 g), koli 2: sut (3 g), toplam: 2 koli, 12 g.'
        run_program(self, 'koli.py', args=['esyalar.txt', '--kapasite', '10'], files={'esyalar.txt': '  ekmek ; 5 \nsut;3\npeynir;4\n'}, shows=['koli 1: ekmek, peynir (9 g)', 'koli 2: sut (3 g)', 'toplam: 2 koli, 12 g'])

    def test_utf8_name_read(self):
        'The file is read as UTF-8: the line çay;3 with --kapasite 5 shows koli 1: çay (3 g).'
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '5'], files={'liste.txt': 'çay;3\n'}, shows=['koli 1: çay (3 g)', 'toplam: 1 koli, 3 g'])

    def test_name_with_semicolon(self):
        'Only the text after the last semicolon is the weight: the line bir;iki kutu ; 4 shows koli 1: bir;iki kutu (4 g) and toplam: 1 koli, 4 g.'
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '10'], files={'liste.txt': 'bir;iki kutu ; 4\n'}, shows=['koli 1: bir;iki kutu (4 g)', 'toplam: 1 koli, 4 g'])

    def test_empty_lines_counted_in_line_number(self):
        'Empty lines are skipped but counted: in a file a;1, empty, empty, b;x the program shows satır 4: geçersiz with exit code 2 and no traceback.'
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '10'], files={'liste.txt': 'a;1\n\n\nb;x\n'}, shows=['satır 4: geçersiz'], hides=['koli 1', 'Traceback'], exit_code=2)

    def test_weight_not_plain_digits_invalid(self):
        'A weight that is not plain digits (a;+5, a;1_000, a;0, a;-3) is invalid: the program shows satır 1: geçersiz with exit code 2.'
        run_program(self, 'koli.py', args=['p.txt', '--kapasite', '10'], files={'p.txt': 'a;+5\n'}, shows=['satır 1: geçersiz'], hides=['Traceback'], exit_code=2)
        run_program(self, 'koli.py', args=['u.txt', '--kapasite', '10'], files={'u.txt': 'a;1_000\n'}, shows=['satır 1: geçersiz'], hides=['Traceback'], exit_code=2)
        run_program(self, 'koli.py', args=['z.txt', '--kapasite', '10'], files={'z.txt': 'a;0\n'}, shows=['satır 1: geçersiz'], hides=['Traceback'], exit_code=2)
        run_program(self, 'koli.py', args=['n.txt', '--kapasite', '10'], files={'n.txt': 'a;-3\n'}, shows=['satır 1: geçersiz'], hides=['Traceback'], exit_code=2)

    def test_leading_zero_weight_valid(self):
        'A weight with a leading zero is valid: the line a;007 with --kapasite 10 shows koli 1: a (7 g) and toplam: 1 koli, 7 g.'
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '10'], files={'liste.txt': 'a;007\n'}, shows=['koli 1: a (7 g)', 'toplam: 1 koli, 7 g'])

    def test_name_empty_or_no_semicolon_invalid(self):
        'A line with an empty name (;5) or without a semicolon (a 5) is invalid: the program shows satır 1: geçersiz with exit code 2.'
        run_program(self, 'koli.py', args=['e.txt', '--kapasite', '10'], files={'e.txt': ';5\n'}, shows=['satır 1: geçersiz'], hides=['Traceback'], exit_code=2)
        run_program(self, 'koli.py', args=['s.txt', '--kapasite', '10'], files={'s.txt': 'a 5\n'}, shows=['satır 1: geçersiz'], hides=['Traceback'], exit_code=2)

    def test_invalid_line_beats_oversized_item(self):
        'An invalid line is reported before an oversized item in either order: big;11 then bad shows satır 2: geçersiz; bad then big;11 shows satır 1: geçersiz; both exit 2.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '10'], files={'a.txt': 'big;11\nbad\n'}, shows=['satır 2: geçersiz'], hides=['sığmıyor', 'Traceback'], exit_code=2)
        run_program(self, 'koli.py', args=['b.txt', '--kapasite', '10'], files={'b.txt': 'bad\nbig;11\n'}, shows=['satır 1: geçersiz'], hides=['sığmıyor', 'Traceback'], exit_code=2)

    def test_oversized_item_message_and_exit(self):
        'An item heavier than the capacity makes the program show sığmıyor: big with exit code 2, no box line, for a;5 and big;11 with --kapasite 10.'
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '10'], files={'liste.txt': 'a;5\nbig;11\n'}, shows=['sığmıyor: big'], hides=['koli 1', 'Traceback'], exit_code=2)

    def test_first_oversized_item_named(self):
        'The program names the first oversized item in the file: x;11 then y;12 with --kapasite 10 shows sığmıyor: x and not sığmıyor: y.'
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '10'], files={'liste.txt': 'x;11\ny;12\n'}, shows=['sığmıyor: x'], hides=['sığmıyor: y', 'Traceback'], exit_code=2)

    def test_missing_file_message(self):
        'A file that does not exist makes the program show dosya bulunamadı: yok.txt with exit code 2 and no traceback.'
        run_program(self, 'koli.py', args=['yok.txt', '--kapasite', '10'], shows=['dosya bulunamadı: yok.txt'], hides=['Traceback'], exit_code=2)

    def test_invalid_capacity_exit_2(self):
        'Capacity 0, -3, 2.5 or abc is an invalid capacity: the program exits with code 2 and shows no traceback.'
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '0'], files={'liste.txt': 'a;1\n'}, hides=['Traceback'], exit_code=2)
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '-3'], files={'liste.txt': 'a;1\n'}, hides=['Traceback'], exit_code=2)
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '2.5'], files={'liste.txt': 'a;1\n'}, hides=['Traceback'], exit_code=2)
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', 'abc'], files={'liste.txt': 'a;1\n'}, hides=['Traceback'], exit_code=2)

    def test_box_lines_numbered_and_named(self):
        'Box lines are numbered from 1 with names in placement order: a;5, b;3, c;4 with --kapasite 10 show koli 1: a, c (9 g) and koli 2: b (3 g).'
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '10'], files={'liste.txt': 'a;5\nb;3\nc;4\n'}, shows=['koli 1: a, c (9 g)', 'koli 2: b (3 g)'])

    def test_total_line(self):
        'The last line is toplam: <box count> koli, <total weight> g: a;4 and b;6 with --kapasite 10 show koli 1: b, a (10 g) and toplam: 1 koli, 10 g.'
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '10'], files={'liste.txt': 'a;4\nb;6\n'}, shows=['koli 1: b, a (10 g)', 'toplam: 1 koli, 10 g'])

    def test_empty_input_total_line(self):
        'A file with no items (only blank or space-only lines) makes the program show toplam: 0 koli, 0 g and no box line.'
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '10'], files={'liste.txt': '  \n\n'}, shows=['toplam: 0 koli, 0 g'], hides=['koli 1'])

    def test_space_only_line_skipped(self):
        'A line with only spaces is skipped like an empty line: a;1, a space-only line, b;2 with --kapasite 10 show koli 1: b, a (3 g); a bad line after it is numbered by its file line 3.'
        run_program(self, 'koli.py', args=['liste.txt', '--kapasite', '10'], files={'liste.txt': 'a;1\n   \nb;2\n'}, shows=['koli 1: b, a (3 g)', 'toplam: 1 koli, 3 g'])
        run_program(self, 'koli.py', args=['bad.txt', '--kapasite', '10'], files={'bad.txt': 'a;1\n   \nb;x\n'}, shows=['satır 3: geçersiz'], hides=['Traceback'], exit_code=2)
