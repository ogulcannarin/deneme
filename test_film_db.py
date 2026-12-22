import unittest
import uuid
from film_db import FilmDB
from program_runner import run_program


def _yeni_yol():
    return '/tmp/filmtest_' + uuid.uuid4().hex + '.db'


class FilmDBTests(unittest.TestCase):
    def setUp(self):
        self.db = FilmDB(_yeni_yol())

    def test_ekle_stores_film_without_ratings(self):
        'ekle ile eklenen film liste te tam olarak (Inception, 2010, None, 0) olarak görünür'
        self.db.ekle('Inception', 2010)
        self.assertEqual(self.db.liste(), [('Inception', 2010, None, 0)])

    def test_ekle_creates_tables_on_new_file(self):
        'FilmDB yeni bir dosya yolunda tabloları oluşturur, ekle ve liste çalışır'
        self.db.ekle('Heat', 1995)
        self.assertEqual(len(self.db.liste()), 1)

    def test_ekle_empty_name_raises_valueerror(self):
        'boş ad ile ekle ValueError verir'
        with self.assertRaises(ValueError):
            self.db.ekle('', 2010)

    def test_ekle_whitespace_only_name_raises_valueerror(self):
        'yalnız boşluklardan oluşan ad ile ekle ValueError verir'
        with self.assertRaises(ValueError):
            self.db.ekle('   ', 2010)

    def test_ekle_accepts_year_1888(self):
        "ekle('Eski Film', 1888) kabul edilmeli (yıl alt sınırı 1888 dahil); liste()[0][1] değeri 1888 olmalı."
        self.db.ekle('Eski Film', 1888)
        self.assertEqual(self.db.liste()[0][1], 1888)

    def test_ekle_accepts_year_2100(self):
        'ekle üst yıl sınırı 2100 ü kabul eder'
        self.db.ekle('Gelecek', 2100)
        self.assertEqual(self.db.liste()[0][1], 2100)

    def test_ekle_year_1887_raises_valueerror(self):
        'ekle yıl 1887 ile ValueError verir'
        with self.assertRaises(ValueError):
            self.db.ekle('Eski', 1887)

    def test_ekle_year_2101_raises_valueerror(self):
        'ekle yıl 2101 ile ValueError verir'
        with self.assertRaises(ValueError):
            self.db.ekle('Gelecek', 2101)

    def test_ekle_duplicate_raises_valueerror(self):
        'aynı ad ve yıllı film zaten varken ekle ValueError verir'
        self.db.ekle('Heat', 1995)
        with self.assertRaises(ValueError):
            self.db.ekle('Heat', 1995)

    def test_same_name_other_year_is_other_film(self):
        'aynı ad farklı yılla ayrı bir film olarak saklanır'
        self.db.ekle('Dune', 1984)
        self.db.ekle('Dune', 2021)
        self.assertEqual(len(self.db.liste()), 2)

    def test_duplicate_check_ignores_name_case(self):
        'dune varken aynı yıl için Dune eklemek ValueError verir'
        self.db.ekle('dune', 2021)
        with self.assertRaises(ValueError):
            self.db.ekle('Dune', 2021)

    def test_lookup_ignores_name_case(self):
        'puanla ve ortalama adı büyük/küçük harf farkı olmadan bulur'
        self.db.ekle('Dune', 2021)
        self.db.puanla('DUNE', 2021, 7)
        self.assertEqual(self.db.ortalama('dune', 2021), 7.0)

    def test_first_spelling_is_kept(self):
        "ekle('Dune', 2021) sonra puanla('dune', 2021, 5); liste()[0][0] tam olarak 'Dune' (ilk eklenen yazım) olmalı."
        self.db.ekle('Dune', 2021)
        self.db.puanla('dune', 2021, 5)
        self.assertEqual(self.db.liste()[0][0], 'Dune')

    def test_surrounding_spaces_are_removed(self):
        "ekle('  Dune ', 2021) ad 'Dune' olarak saklanmalı; ortalama(' dune ', 2021) boşluklu ad da aynı filmi bulmalı ve None dönmeli."
        self.db.ekle('  Dune ', 2021)
        self.assertEqual(self.db.liste()[0][0], 'Dune')
        self.assertIsNone(self.db.ortalama(' dune ', 2021))

    def test_two_ratings_give_mean(self):
        'puanlar 8 ve 7 iken ortalama 7.5 olur'
        self.db.ekle('Inception', 2010)
        self.db.puanla('Inception', 2010, 8)
        self.db.puanla('Inception', 2010, 7)
        self.assertEqual(self.db.ortalama('Inception', 2010), 7.5)

    def test_many_ratings_are_counted(self):
        'puanlar 10, 10, 1 iken liste ortalama 7.0 ve puan sayısı 3 verir'
        self.db.ekle('Heat', 1995)
        for puan in (10, 10, 1):
            self.db.puanla('Heat', 1995, puan)
        self.assertEqual(self.db.liste(), [('Heat', 1995, 7.0, 3)])

    def test_rating_limits_1_and_10_accepted(self):
        'puan 1 ve 10 kabul edilir, ortalamaları 5.5 olur'
        self.db.ekle('Heat', 1995)
        self.db.puanla('Heat', 1995, 1)
        self.db.puanla('Heat', 1995, 10)
        self.assertEqual(self.db.ortalama('Heat', 1995), 5.5)

    def test_rating_zero_raises_valueerror(self):
        'puan 0 ile puanla ValueError verir'
        self.db.ekle('Heat', 1995)
        with self.assertRaises(ValueError):
            self.db.puanla('Heat', 1995, 0)

    def test_rating_eleven_raises_valueerror(self):
        'puan 11 ile puanla ValueError verir'
        self.db.ekle('Heat', 1995)
        with self.assertRaises(ValueError):
            self.db.puanla('Heat', 1995, 11)

    def test_rating_fraction_raises_valueerror(self):
        'puan 5.5 ile puanla ValueError verir çünkü puan tam sayı olmalıdır'
        self.db.ekle('Heat', 1995)
        with self.assertRaises(ValueError):
            self.db.puanla('Heat', 1995, 5.5)

    def test_puanla_missing_film_raises_keyerror(self):
        'olmayan film için puanla KeyError verir'
        with self.assertRaises(KeyError):
            self.db.puanla('Yok', 2000, 5)

    def test_invalid_rating_checked_before_missing_film(self):
        'olmayan film ve geçersiz puan birlikteyse ValueError verilir, KeyError değil'
        with self.assertRaises(ValueError):
            self.db.puanla('Yok', 2000, 11)

    def test_ortalama_none_when_unrated(self):
        'puanı olmayan film için ortalama None döndürür'
        self.db.ekle('Heat', 1995)
        self.assertIsNone(self.db.ortalama('Heat', 1995))

    def test_ortalama_missing_film_raises_keyerror(self):
        'olmayan film için ortalama KeyError verir'
        with self.assertRaises(KeyError):
            self.db.ortalama('Yok', 2000)

    def test_ortalama_is_float(self):
        'ortalama bir float değer döndürür'
        self.db.ekle('Heat', 1995)
        self.db.puanla('Heat', 1995, 8)
        self.assertIsInstance(self.db.ortalama('Heat', 1995), float)

    def test_liste_sorted_by_average_descending(self):
        'liste ortalamaya göre azalan sıralar, puansız film en sona gelir'
        self.db.ekle('Alfa', 2000)
        self.db.ekle('Beta', 2001)
        self.db.ekle('Gama', 2002)
        self.db.puanla('Alfa', 2000, 8)
        self.db.puanla('Beta', 2001, 9)
        nomlar = [k[0] for k in self.db.liste()]
        self.assertEqual(nomlar, ['Beta', 'Alfa', 'Gama'])

    def test_liste_entry_shape(self):
        'puan 8 olan film liste de (ad, yıl, 8.0, 1) olarak görünür'
        self.db.ekle('Alfa', 2000)
        self.db.puanla('Alfa', 2000, 8)
        self.assertEqual(self.db.liste(), [('Alfa', 2000, 8.0, 1)])

    def test_liste_ties_by_name_then_year(self):
        'eşit ortalamalı filmler önce ada, eşitlikte yıla göre sıralanır'
        self.db.ekle('Beta', 2000)
        self.db.ekle('alpha', 2005)
        self.db.ekle('alpha', 1999)
        for ad, yil in (('Beta', 2000), ('alpha', 2005), ('alpha', 1999)):
            self.db.puanla(ad, yil, 7)
        sonuc = [(k[0], k[1]) for k in self.db.liste()]
        self.assertEqual(sonuc, [('alpha', 1999), ('alpha', 2005), ('Beta', 2000)])

    def test_liste_unrated_films_last_by_name_then_year(self):
        'puansız filmler tüm puanlı filmlerden sonra gelir ve ad, yıla göre sıralanır'
        self.db.ekle('Zeta', 2000)
        self.db.ekle('Able', 2010)
        self.db.ekle('Able', 1990)
        self.db.ekle('Mid', 2005)
        self.db.puanla('Mid', 2005, 3)
        sonuc = [(k[0], k[1]) for k in self.db.liste()]
        self.assertEqual(sonuc, [('Mid', 2005), ('Able', 1990), ('Able', 2010), ('Zeta', 2000)])

    def test_liste_name_order_ignores_case(self):
        'eşit ortalamada ad sıralaması büyük/küçük harfi dikkate almaz'
        self.db.ekle('bravo', 2000)
        self.db.ekle('Alpha', 2000)
        self.db.puanla('bravo', 2000, 5)
        self.db.puanla('Alpha', 2000, 5)
        nomlar = [k[0] for k in self.db.liste()]
        self.assertEqual(nomlar, ['Alpha', 'bravo'])

    def test_sil_removes_film_and_its_ratings(self):
        'sil filmi ve puanlarını siler; aynı film yeniden eklenince ortalama None olur'
        self.db.ekle('Heat', 1995)
        self.db.puanla('Heat', 1995, 9)
        self.db.sil('Heat', 1995)
        self.assertEqual(self.db.liste(), [])
        self.db.ekle('Heat', 1995)
        self.assertIsNone(self.db.ortalama('Heat', 1995))

    def test_sil_missing_film_raises_keyerror(self):
        'olmayan film için sil KeyError verir'
        with self.assertRaises(KeyError):
            self.db.sil('Yok', 2000)

    def test_sil_keeps_other_year(self):
        'sil yalnız verilen yıldaki filmi siler'
        self.db.ekle('Dune', 1984)
        self.db.ekle('Dune', 2021)
        self.db.sil('Dune', 1984)
        self.assertEqual([(k[0], k[1]) for k in self.db.liste()], [('Dune', 2021)])

    def test_failed_ekle_leaves_records_unchanged(self):
        'tekrarlı ekle ValueError verir ve kayıtlar değişmez'
        self.db.ekle('Heat', 1995)
        with self.assertRaises(ValueError):
            self.db.ekle('Heat', 1995)
        self.assertEqual(self.db.liste(), [('Heat', 1995, None, 0)])

    def test_failed_puanla_leaves_records_unchanged(self):
        'puan 11 ile puanla ValueError verir ve hiç puan eklenmez'
        self.db.ekle('Alfa', 2000)
        with self.assertRaises(ValueError):
            self.db.puanla('Alfa', 2000, 11)
        self.assertEqual(self.db.liste(), [('Alfa', 2000, None, 0)])


class ProgramTests(unittest.TestCase):
    def test_ekle_prints_eklendi(self):
        'ekle Inception 2010 çıktısında eklendi: Inception (2010) yazar'
        run_program(self, 'film.py', args=['ekle', 'Inception', '2010'], shows=['eklendi: Inception (2010)'])

    def test_ekle_multiword_name(self):
        'ekle The Matrix 1999 çıktısında eklendi: The Matrix (1999) yazar'
        run_program(self, 'film.py', args=['ekle', 'The Matrix', '1999'], shows=['eklendi: The Matrix (1999)'])

    def test_film_kept_after_restart(self):
        'bir başlatmada eklenen film sonraki başlatmada liste de - The Matrix (1999) olarak görünür'
        run_program(self, 'film.py', args=['ekle', 'The Matrix', '1999'], shows=['eklendi: The Matrix (1999)'])
        run_program(self, 'film.py', args=['liste'], shows=['- The Matrix (1999)'])

    def test_liste_creates_database_then_keeps_ekle(self):
        'ilk liste boş veritabanında Film yok. yazar; sonra eklenen film sonraki başlatmada - Heat (1995) olarak görünür'
        run_program(self, 'film.py', args=['liste'], shows=['Film yok.'])
        run_program(self, 'film.py', args=['ekle', 'Heat', '1995'], shows=['eklendi: Heat (1995)'])
        run_program(self, 'film.py', args=['liste'], shows=['- Heat (1995)'])

    def test_puanla_prints_new_average(self):
        'puanla 8 sonrası Inception (2010): 8.0, sonra 7 ile Inception (2010): 7.5 yazar'
        run_program(self, 'film.py', args=['ekle', 'Inception', '2010'], shows=['eklendi: Inception (2010)'])
        run_program(self, 'film.py', args=['puanla', 'Inception', '2010', '8'], shows=['Inception (2010): 8.0'])
        run_program(self, 'film.py', args=['puanla', 'Inception', '2010', '7'], shows=['Inception (2010): 7.5'])

    def test_puanla_shows_first_spelling(self):
        'puanla the matrix 1999 9 çıktısında ilk eklenen yazımla The Matrix (1999): 9.0 yazar'
        run_program(self, 'film.py', args=['ekle', 'The Matrix', '1999'], shows=['eklendi: The Matrix (1999)'])
        run_program(self, 'film.py', args=['puanla', 'the matrix', '1999', '9'], shows=['The Matrix (1999): 9.0'])

    def test_liste_shows_rated_and_unrated_lines(self):
        'liste puanlı filmi 7.5 Inception (2010) [2 puan], puansız filmi - Heat (1995) olarak yazar'
        run_program(self, 'film.py', args=['ekle', 'Inception', '2010'], shows=['eklendi: Inception (2010)'])
        run_program(self, 'film.py', args=['ekle', 'Heat', '1995'], shows=['eklendi: Heat (1995)'])
        run_program(self, 'film.py', args=['puanla', 'Inception', '2010', '8'], shows=['Inception (2010): 8.0'])
        run_program(self, 'film.py', args=['puanla', 'Inception', '2010', '7'], shows=['Inception (2010): 7.5'])
        run_program(self, 'film.py', args=['liste'], shows=['7.5 Inception (2010) [2 puan]', '- Heat (1995)'])

    def test_liste_en_az_filters_low_films(self):
        'liste --en-az 7 ortalaması 8.0 olan Inception i gösterir, 5.0 olan Heat i gizler'
        run_program(self, 'film.py', args=['ekle', 'Inception', '2010'], shows=['eklendi: Inception (2010)'])
        run_program(self, 'film.py', args=['ekle', 'Heat', '1995'], shows=['eklendi: Heat (1995)'])
        run_program(self, 'film.py', args=['puanla', 'Inception', '2010', '8'], shows=['Inception (2010): 8.0'])
        run_program(self, 'film.py', args=['puanla', 'Heat', '1995', '5'], shows=['Heat (1995): 5.0'])
        run_program(self, 'film.py', args=['liste', '--en-az', '7'], shows=['8.0 Inception (2010) [1 puan]'], hides=['Heat (1995)'])

    def test_liste_en_az_uses_unrounded_average(self):
        'puanlar 8, 8, 7 (ortalama 7.67, gösterilen 7.7) iken --en-az 7.7 Film yok., --en-az 7.6 7.7 Dune (2021) [3 puan] gösterir'
        run_program(self, 'film.py', args=['ekle', 'Dune', '2021'], shows=['eklendi: Dune (2021)'])
        run_program(self, 'film.py', args=['puanla', 'Dune', '2021', '8'], shows=['Dune (2021): 8.0'])
        run_program(self, 'film.py', args=['puanla', 'Dune', '2021', '8'], shows=['Dune (2021): 8.0'])
        run_program(self, 'film.py', args=['puanla', 'Dune', '2021', '7'], shows=['Dune (2021): 7.7'])
        run_program(self, 'film.py', args=['liste', '--en-az', '7.7'], shows=['Film yok.'], hides=['Dune'])
        run_program(self, 'film.py', args=['liste', '--en-az', '7.6'], shows=['7.7 Dune (2021) [3 puan]'])

    def test_liste_empty_prints_film_yok(self):
        'film yokken liste Film yok. yazar'
        run_program(self, 'film.py', args=['liste'], shows=['Film yok.'])

    def test_liste_en_az_hides_unrated_films(self):
        'yalnız puansız film varken liste --en-az 1 Film yok. yazar ve - Heat (1995) göstermez'
        run_program(self, 'film.py', args=['ekle', 'Heat', '1995'], shows=['eklendi: Heat (1995)'])
        run_program(self, 'film.py', args=['liste', '--en-az', '1'], shows=['Film yok.'], hides=['Heat (1995)'])

    def test_sil_prints_silindi(self):
        'sil Heat 1995 çıktısında silindi: Heat (1995) yazar'
        run_program(self, 'film.py', args=['ekle', 'Heat', '1995'], shows=['eklendi: Heat (1995)'])
        run_program(self, 'film.py', args=['sil', 'Heat', '1995'], shows=['silindi: Heat (1995)'])

    def test_sil_then_liste_shows_film_yok(self):
        'sil Heat 1995 sonrası liste Film yok. yazar ve Heat göstermez'
        run_program(self, 'film.py', args=['ekle', 'Heat', '1995'], shows=['eklendi: Heat (1995)'])
        run_program(self, 'film.py', args=['sil', 'Heat', '1995'], shows=['silindi: Heat (1995)'])
        run_program(self, 'film.py', args=['liste'], shows=['Film yok.'], hides=['Heat'])

    def test_puanla_missing_film_exit_2(self):
        'olmayan film için puanla film bulunamadı yazar ve çıkış kodu 2 olur'
        run_program(self, 'film.py', args=['puanla', 'Yok', '2000', '5'], shows=['film bulunamadı'], exit_code=2)

    def test_sil_missing_film_exit_2(self):
        'olmayan film için sil film bulunamadı yazar ve çıkış kodu 2 olur'
        run_program(self, 'film.py', args=['sil', 'Yok', '2000'], shows=['film bulunamadı'], exit_code=2)

    def test_invalid_rating_exit_2_without_traceback(self):
        'puanla Heat 1995 11 çıkış kodu 2 ile biter, Traceback göstermez ve Heat puansız kalır'
        run_program(self, 'film.py', args=['ekle', 'Heat', '1995'], shows=['eklendi: Heat (1995)'])
        run_program(self, 'film.py', args=['puanla', 'Heat', '1995', '11'], hides=['Traceback'], exit_code=2)
        run_program(self, 'film.py', args=['liste'], shows=['- Heat (1995)'], hides=['Traceback'])

    def test_invalid_year_exit_2_without_traceback(self):
        'ekle Heat 1800 çıkış kodu 2 ile biter, Traceback ve eklendi yazmaz'
        run_program(self, 'film.py', args=['ekle', 'Heat', '1800'], hides=['Traceback', 'eklendi'], exit_code=2)

    def test_duplicate_ekle_exit_2_keeps_record(self):
        'Heat 1995 varken ekle heat 1995 çıkış kodu 2 ile biter ve liste hâlâ - Heat (1995) gösterir'
        run_program(self, 'film.py', args=['ekle', 'Heat', '1995'], shows=['eklendi: Heat (1995)'])
        run_program(self, 'film.py', args=['ekle', 'heat', '1995'], hides=['Traceback'], exit_code=2)
        run_program(self, 'film.py', args=['liste'], shows=['- Heat (1995)'])

    def test_bad_en_az_value_exit_2(self):
        'liste --en-az abc çıkış kodu 2 ile biter ve Traceback göstermez'
        run_program(self, 'film.py', args=['liste', '--en-az', 'abc'], hides=['Traceback'], exit_code=2)

    def test_blank_name_exit_2(self):
        'yalnız boşluktan oluşan ad ile ekle çıkış kodu 2 ile biter ve Traceback göstermez'
        run_program(self, 'film.py', args=['ekle', '   ', '2010'], hides=['Traceback', 'eklendi'], exit_code=2)
