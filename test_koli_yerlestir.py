import unittest

from koli_yerlestir import yerlestir
from program_runner import run_program


class YerlestirTests(unittest.TestCase):
    def test_sorts_heavy_first_then_first_fit(self):
        'Eşyalar ağırdan hafife sıralanır ve her biri sığdığı ilk koliye konur; sonuç koli sırasıyla döner.'
        sonuc = yerlestir([('a', 3), ('b', 5), ('c', 2)], 6)
        self.assertEqual(sonuc, [{'esyalar': ['b'], 'agirlik': 5}, {'esyalar': ['a', 'c'], 'agirlik': 5}])

    def test_equal_weights_keep_input_order(self):
        'Eşit ağırlıktaki eşyalar verildikleri sırada konur: p ve q ilk koliye, r yeni koliye.'
        sonuc = yerlestir([('p', 2), ('q', 2), ('r', 2)], 4)
        self.assertEqual(sonuc, [{'esyalar': ['p', 'q'], 'agirlik': 4}, {'esyalar': ['r'], 'agirlik': 2}])

    def test_first_fit_uses_earliest_box(self):
        'Bir eşya sığdığı ilk uygun koliye konur, sonraki bir koliye değil.'
        sonuc = yerlestir([('a', 6), ('b', 5), ('c', 4), ('d', 3)], 10)
        self.assertEqual(sonuc, [{'esyalar': ['a', 'c'], 'agirlik': 10}, {'esyalar': ['b', 'd'], 'agirlik': 8}])

    def test_full_box_accepts_exact_fill(self):
        'Koliyi tam dolduran eşya sığar: 4 ve 6 gramlık eşyalar 10 kapasiteli tek koliye girer.'
        sonuc = yerlestir([('x', 4), ('y', 6)], 10)
        self.assertEqual(sonuc, [{'esyalar': ['y', 'x'], 'agirlik': 10}])

    def test_item_equal_capacity_accepted(self):
        'Ağırlığı kapasiteye eşit tek eşya kabul edilir ve tek koliye konur.'
        self.assertEqual(yerlestir([('a', 10)], 10), [{'esyalar': ['a'], 'agirlik': 10}])

    def test_result_shape_and_box_order(self):
        'Sonuç her koli için esyalar (ad listesi) ve agirlik (toplam) anahtarlı sözlüklerin koli sırasıyla listesidir.'
        sonuc = yerlestir([('a', 3), ('b', 5), ('c', 2)], 6)
        self.assertEqual(len(sonuc), 2)
        self.assertEqual(sonuc[0]['esyalar'], ['b'])
        self.assertEqual(sonuc[0]['agirlik'], 5)
        self.assertEqual(sonuc[1]['esyalar'], ['a', 'c'])
        self.assertEqual(sonuc[1]['agirlik'], 5)

    def test_no_items_gives_empty_list(self):
        'Eşya yoksa yerlestir boş liste döndürür.'
        self.assertEqual(yerlestir([], 10), [])

    def test_item_heavier_than_capacity_raises(self):
        'Tek başına kapasiteyi aşan eşya ValueError fırlatır.'
        with self.assertRaises(ValueError):
            yerlestir([('a', 11)], 10)

    def test_zero_weight_raises(self):
        'Ağırlığı 0 olan eşya ValueError fırlatır.'
        with self.assertRaises(ValueError):
            yerlestir([('a', 0)], 10)

    def test_negative_weight_raises(self):
        'Ağırlığı -1 olan eşya ValueError fırlatır.'
        with self.assertRaises(ValueError):
            yerlestir([('a', -1)], 10)

    def test_zero_capacity_raises(self):
        'Kapasite 0 ise ValueError fırlatır.'
        with self.assertRaises(ValueError):
            yerlestir([('a', 1)], 0)

    def test_negative_capacity_raises(self):
        'Negatif kapasite -5 ise ValueError fırlatır.'
        with self.assertRaises(ValueError):
            yerlestir([('a', 1)], -5)

    def test_weight_one_and_capacity_one_accepted(self):
        'Ağırlık 1 ve kapasite 1 sınır değerleri kabul edilir ve tek koliye konur.'
        self.assertEqual(yerlestir([('a', 1)], 1), [{'esyalar': ['a'], 'agirlik': 1}])


class ProgramTests(unittest.TestCase):
    def test_lists_boxes_and_total(self):
        'Her koli için koli satırı ve sonunda toplam satırı yazılır: koli 2 satırı peynir ve ekmek adlarını içerir.'
        run_program(self, 'koli.py', args=['esyalar.txt', '--kapasite', '1000'], files={'esyalar.txt': 'ekmek;300\nsut;1000\npeynir;500\n'}, shows=['koli 1: sut (1000 g)', 'koli 2: peynir, ekmek (800 g)', 'toplam: 2 koli, 1800 g'])

    def test_empty_file_shows_zero_total(self):
        'Eşya yoksa yalnız toplam: 0 koli, 0 g satırı yazılır.'
        run_program(self, 'koli.py', args=['bos.txt', '--kapasite', '10'], files={'bos.txt': '\n\n'}, shows=['toplam: 0 koli, 0 g'], hides=['koli 1'])

    def test_name_with_spaces_and_semicolon(self):
        'Ad birden çok kelime ve noktalı virgül içerebilir; son noktalı virgülden sonrası ağırlıktır, baş ve son boşluklar atılır.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': '  kırmızı elma; x ;  200  \n'}, shows=['koli 1: kırmızı elma; x (200 g)', 'toplam: 1 koli, 200 g'])

    def test_blank_lines_skipped_but_counted(self):
        'Boş satırlar atlanır ama numaralamada sayılır: dördüncü satırdaki geçersiz ağırlık satır 4: geçersiz gösterir.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': 'ekmek;100\n\n\nsut;0\n'}, shows=['satır 4: geçersiz'], hides=['koli 1'], exit_code=2)

    def test_line_without_semicolon_invalid(self):
        'Noktalı virgülü olmayan satır satır 1: geçersiz gösterir ve çıkış kodu 2 olur.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': 'ekmek 100\n'}, shows=['satır 1: geçersiz'], hides=['toplam'], exit_code=2)

    def test_empty_name_invalid(self):
        'Adı boş olan satır satır 1: geçersiz gösterir ve çıkış kodu 2 olur.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': ';100\n'}, shows=['satır 1: geçersiz'], exit_code=2)

    def test_weight_zero_invalid(self):
        'Ağırlığı 0 olan satır satır 1: geçersiz gösterir ve çıkış kodu 2 olur.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': 'ekmek;0\n'}, shows=['satır 1: geçersiz'], exit_code=2)

    def test_weight_negative_invalid(self):
        'Ağırlığı -5 olan satır satır 1: geçersiz gösterir ve çıkış kodu 2 olur.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': 'ekmek;-5\n'}, shows=['satır 1: geçersiz'], exit_code=2)

    def test_weight_fraction_invalid(self):
        'Ağırlığı 2.5 olan satır tam sayı değildir, satır 1: geçersiz gösterir ve çıkış kodu 2 olur.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': 'ekmek;2.5\n'}, shows=['satır 1: geçersiz'], exit_code=2)

    def test_first_invalid_line_stops_output(self):
        'İlk geçersiz satırda durulur: satır 1: geçersiz gösterilir, hiç koli yazılmaz.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': 'a;x\nb;5\nc;y\n'}, shows=['satır 1: geçersiz'], hides=['koli 1', 'toplam'], exit_code=2)

    def test_oversized_item_shows_first_and_no_boxes(self):
        'Tek başına kapasiteyi aşan ilk eşya sığmıyor: buyuk olarak gösterilir, hiç koli yazılmaz ve çıkış kodu 2 olur.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': 'kucuk;5\nbuyuk;2000\nbuyuk2;3000\n'}, shows=['sığmıyor: buyuk'], hides=['koli 1', 'buyuk2'], exit_code=2)

    def test_item_one_gram_over_capacity_refused(self):
        'Ağırlığı kapasiteden 1 fazla olan eşya sığmıyor: a ile reddedilir ve çıkış kodu 2 olur.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': 'a;1001\n'}, shows=['sığmıyor: a'], hides=['koli 1'], exit_code=2)

    def test_program_item_exactly_capacity_fits(self):
        'Ağırlığı kapasiteye tam eşit olan eşya sığar: koli 1: a (1000 g) yazılır.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': 'a;1000\n'}, shows=['koli 1: a (1000 g)', 'toplam: 1 koli, 1000 g'])

    def test_invalid_line_before_oversized_wins(self):
        'Önce geçersiz satır, sonra sığmayan eşya varsa satır 1: geçersiz gösterilir ve sığmıyor gösterilmez.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': 'bozuk\nbuyuk;2000\n'}, shows=['satır 1: geçersiz'], hides=['sığmıyor'], exit_code=2)

    def test_invalid_line_after_oversized_wins(self):
        'Önce sığmayan eşya, sonra geçersiz satır varsa yine satır 2: geçersiz gösterilir ve sığmıyor gösterilmez.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '1000'], files={'a.txt': 'buyuk;2000\nbozuk\n'}, shows=['satır 2: geçersiz'], hides=['sığmıyor'], exit_code=2)

    def test_missing_file_message(self):
        'Dosya yoksa standart çıktıda dosya bulunamadı: yok.txt gösterilir, çıkış kodu 2 olur ve traceback görünmez.'
        run_program(self, 'koli.py', args=['yok.txt', '--kapasite', '10'], shows=['dosya bulunamadı: yok.txt'], hides=['Traceback'], exit_code=2)

    def test_capacity_zero_exit_2(self):
        'Kapasite 0 ise çıkış kodu 2 olur, hiç koli yazılmaz ve traceback görünmez.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '0'], files={'a.txt': 'a;5\n'}, hides=['Traceback', 'toplam'], exit_code=2)

    def test_capacity_negative_exit_2(self):
        'Kapasite -5 ise çıkış kodu 2 olur, hiç koli yazılmaz ve traceback görünmez.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '-5'], files={'a.txt': 'a;5\n'}, hides=['Traceback', 'toplam'], exit_code=2)

    def test_capacity_missing_exit_2(self):
        'Kapasite verilmezse çıkış kodu 2 olur ve traceback görünmez.'
        run_program(self, 'koli.py', args=['a.txt'], files={'a.txt': 'a;5\n'}, hides=['Traceback'], exit_code=2)

    def test_same_weight_order_kept_in_program(self):
        'Eşit ağırlıklı eşyalar dosyadaki sırayla konur: koli 1: a (5 g) ve koli 2: b (5 g) yazılır.'
        run_program(self, 'koli.py', args=['a.txt', '--kapasite', '5'], files={'a.txt': 'a;5\nb;5\n'}, shows=['koli 1: a (5 g)', 'koli 2: b (5 g)', 'toplam: 2 koli, 10 g'])
