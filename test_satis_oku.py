import unittest

from satis_oku import oku
from satis_grup import grupla, suz
from satis_tablo import tablo

H = 'tarih,urun,bolge,adet,fiyat'


def doc(tarih='2024-01-05', urun='kalem', bolge='Ankara', adet=1, kurus=1000):
    return {'tarih': tarih, 'urun': urun, 'bolge': bolge, 'adet': adet, 'kurus': kurus}


class OkuTests(unittest.TestCase):
    def test_header_any_order_is_accepted(self):
        """Header columns in any order (fiyat,adet,bolge,urun,tarih) give one dict with tarih, urun, bolge, adet 2 and kurus 1250 for fiyat 12.5."""
        metin = 'fiyat,adet,bolge,urun,tarih\n12.5,2,Ankara,kalem,2024-01-05'
        self.assertEqual(oku(metin), [{'tarih': '2024-01-05', 'urun': 'kalem', 'bolge': 'Ankara', 'adet': 2, 'kurus': 1250}])

    def test_rows_in_order_with_types(self):
        "oku her veri satırı için bir sözlük döndürür, satır sırasıyla; 2. veri satırı: tarih '2024-02-07', urun 'defter', bolge 'Izmir', adet 5, kurus 350 (fiyat '3.5'); adet ve kurus int, diğerleri metin."
        metin = H + '\n2024-01-05,kalem,Ankara,2,1\n2024-02-07,defter,Izmir,5,3.5'
        r = oku(metin)
        self.assertEqual(len(r), 2)
        self.assertEqual(r[0]['urun'], 'kalem')
        self.assertEqual(r[1]['urun'], 'defter')
        self.assertEqual(r[1]['tarih'], '2024-02-07')
        self.assertEqual(r[1]['bolge'], 'Izmir')
        self.assertIsInstance(r[0]['adet'], int)
        self.assertIsInstance(r[0]['kurus'], int)
        self.assertEqual(r[1]['adet'], 5)
        self.assertEqual(r[1]['kurus'], 350)

    def test_quoted_field_with_comma(self):
        """A quoted field containing a comma, such as \"Kalem, mavi\", is read as one urun value 'Kalem, mavi'."""
        metin = H + '\n2024-01-05,"Kalem, mavi",Ankara,1,2'
        self.assertEqual(oku(metin)[0]['urun'], 'Kalem, mavi')

    def test_fields_are_stripped(self):
        "Her alanın baş ve sondaki boşlukları atılsın: '  2024-01-05 ,  kalem  , Ankara ,  3 , 1.5 ' satırı tarih '2024-01-05', urun 'kalem', bolge 'Ankara', adet 3, kurus 150 vermeli."
        metin = H + '\n  2024-01-05 ,  kalem  , Ankara ,  3 , 1.5 '
        r = oku(metin)[0]
        self.assertEqual(r['tarih'], '2024-01-05')
        self.assertEqual(r['urun'], 'kalem')
        self.assertEqual(r['bolge'], 'Ankara')
        self.assertEqual(r['adet'], 3)
        self.assertEqual(r['kurus'], 150)

    def test_price_12_5_is_1250(self):
        """fiyat '12.5' becomes kurus 1250."""
        self.assertEqual(oku(H + '\n2024-01-05,kalem,Ankara,1,12.5')[0]['kurus'], 1250)

    def test_price_12_50_and_12(self):
        """fiyat '12.50' becomes kurus 1250 and fiyat '12' becomes kurus 1200."""
        metin = H + '\n2024-01-05,kalem,Ankara,1,12.50\n2024-01-05,kalem,Ankara,1,12'
        r = oku(metin)
        self.assertEqual(r[0]['kurus'], 1250)
        self.assertEqual(r[1]['kurus'], 1200)

    def test_price_two_decimals(self):
        """fiyat '0.01' becomes kurus 1 and '0.10' becomes kurus 10."""
        metin = H + '\n2024-01-05,kalem,Ankara,1,0.01\n2024-01-05,kalem,Ankara,1,0.10'
        r = oku(metin)
        self.assertEqual(r[0]['kurus'], 1)
        self.assertEqual(r[1]['kurus'], 10)

    def test_price_zero_is_accepted(self):
        """fiyat '0' is valid and gives kurus 0."""
        self.assertEqual(oku(H + '\n2024-01-05,kalem,Ankara,1,0')[0]['kurus'], 0)

    def test_price_negative_rejected(self):
        """A negative fiyat '-1' raises ValueError whose message contains 'satır 2'."""
        with self.assertRaises(ValueError) as cm:
            oku(H + '\n2024-01-05,kalem,Ankara,1,-1')
        self.assertIn('satır 2', str(cm.exception))

    def test_price_three_decimals_rejected(self):
        """fiyat '1.005' with more than two decimal digits raises ValueError whose message contains 'satır 2'."""
        with self.assertRaises(ValueError) as cm:
            oku(H + '\n2024-01-05,kalem,Ankara,1,1.005')
        self.assertIn('satır 2', str(cm.exception))

    def test_price_malformed_rejected(self):
        """A fiyat 'abc' raises ValueError whose message contains 'satır 2'."""
        with self.assertRaises(ValueError) as cm:
            oku(H + '\n2024-01-05,kalem,Ankara,1,abc')
        self.assertIn('satır 2', str(cm.exception))

    def test_blank_and_whitespace_lines_skipped(self):
        """Completely empty lines and lines with only spaces are skipped, leaving exactly one record."""
        metin = H + '\n\n2024-01-05,kalem,Ankara,1,1\n   \n'
        self.assertEqual(len(oku(metin)), 1)

    def test_header_missing_column_rejected(self):
        """A header without the fiyat column raises ValueError."""
        with self.assertRaises(ValueError):
            oku('tarih,urun,bolge,adet\n2024-01-05,kalem,Ankara,1')

    def test_header_extra_column_rejected(self):
        """A header with an extra column raises ValueError."""
        with self.assertRaises(ValueError):
            oku(H + ',extra\n2024-01-05,kalem,Ankara,1,1,x')

    def test_header_wrong_name_rejected(self):
        """A header with the name miktar instead of adet raises ValueError."""
        with self.assertRaises(ValueError):
            oku('tarih,urun,bolge,miktar,fiyat\n2024-01-05,kalem,Ankara,1,1')

    def test_header_names_trimmed(self):
        """Header names are matched after trimming spaces: ' tarih , urun,bolge,adet,fiyat ' is accepted and gives urun 'kalem'."""
        metin = ' tarih , urun,bolge,adet,fiyat \n2024-01-05,kalem,Ankara,1,1'
        self.assertEqual(oku(metin)[0]['urun'], 'kalem')

    def test_row_wrong_field_count_rejected(self):
        """A data row with four fields raises ValueError whose message contains 'satır 2'."""
        with self.assertRaises(ValueError) as cm:
            oku(H + '\n2024-01-05,kalem,Ankara,1')
        self.assertIn('satır 2', str(cm.exception))

    def test_invalid_date_rejected(self):
        """A date 2024-13-01 raises ValueError whose message contains 'satır 2'."""
        with self.assertRaises(ValueError) as cm:
            oku(H + '\n2024-13-01,kalem,Ankara,1,1')
        self.assertIn('satır 2', str(cm.exception))

    def test_nonexistent_date_rejected(self):
        """Dates 2024-02-30 and 2023-02-29, with the right shape but not in the calendar, each raise ValueError."""
        with self.assertRaises(ValueError):
            oku(H + '\n2024-02-30,kalem,Ankara,1,1')
        with self.assertRaises(ValueError):
            oku(H + '\n2023-02-29,kalem,Ankara,1,1')

    def test_leap_day_accepted(self):
        """The date 2024-02-29 is a real date and is accepted with tarih '2024-02-29'."""
        self.assertEqual(oku(H + '\n2024-02-29,kalem,Ankara,1,1')[0]['tarih'], '2024-02-29')

    def test_adet_one_accepted(self):
        """adet 1 is the smallest positive integer and is accepted with adet 1."""
        self.assertEqual(oku(H + '\n2024-01-05,kalem,Ankara,1,1')[0]['adet'], 1)

    def test_adet_zero_rejected(self):
        """adet 0 raises ValueError whose message contains 'satır 2'."""
        with self.assertRaises(ValueError) as cm:
            oku(H + '\n2024-01-05,kalem,Ankara,0,1')
        self.assertIn('satır 2', str(cm.exception))

    def test_adet_negative_rejected(self):
        """adet -2 raises ValueError whose message contains 'satır 2'."""
        with self.assertRaises(ValueError) as cm:
            oku(H + '\n2024-01-05,kalem,Ankara,-2,1')
        self.assertIn('satır 2', str(cm.exception))

    def test_adet_text_rejected(self):
        """adet 'iki' raises ValueError whose message contains 'satır 2'."""
        with self.assertRaises(ValueError) as cm:
            oku(H + '\n2024-01-05,kalem,Ankara,iki,1')
        self.assertIn('satır 2', str(cm.exception))

    def test_empty_urun_rejected(self):
        """An empty urun raises ValueError whose message contains 'satır 2'."""
        with self.assertRaises(ValueError) as cm:
            oku(H + '\n2024-01-05,,Ankara,1,1')
        self.assertIn('satır 2', str(cm.exception))

    def test_empty_bolge_rejected(self):
        """A bolge that is only spaces raises ValueError whose message contains 'satır 2'."""
        with self.assertRaises(ValueError) as cm:
            oku(H + '\n2024-01-05,kalem,   ,1,1')
        self.assertIn('satır 2', str(cm.exception))

    def test_error_message_contains_physical_line_number(self):
        """Blank lines count as physical lines: a bad row after two blank lines raises ValueError whose message contains 'satır 4'."""
        with self.assertRaises(ValueError) as cm:
            oku(H + '\n\n\n2024-01-05,kalem,Ankara,0,1')
        self.assertIn('satır 4', str(cm.exception))


class GruplaTests(unittest.TestCase):
    def test_group_urun_totals(self):
        """grupla by urun sums adet and adet*kurus per key and sorts by ciro descending: defter (1, 4000) before kalem (5, 3500)."""
        recs = [doc(urun='kalem', adet=2, kurus=1000), doc(urun='kalem', adet=3, kurus=500), doc(urun='defter', adet=1, kurus=4000)]
        self.assertEqual(grupla(recs, 'urun'), [('defter', 1, 4000), ('kalem', 5, 3500)])

    def test_group_ciro_is_adet_times_kurus(self):
        """ciro of a group is the sum of adet times kurus: adet 3 and kurus 250 give ciro 750."""
        self.assertEqual(grupla([doc(bolge='Ankara', adet=3, kurus=250)], 'bolge'), [('Ankara', 3, 750)])

    def test_group_bolge_ties_alphabetical(self):
        """Groups with equal ciro are sorted alphabetically by key: Ankara before Izmir."""
        recs = [doc(bolge='Izmir', adet=1, kurus=1000), doc(bolge='Ankara', adet=1, kurus=1000)]
        self.assertEqual([k for k, _, _ in grupla(recs, 'bolge')], ['Ankara', 'Izmir'])

    def test_group_bolge_case_variants_merge(self):
        """Bolge spellings that differ only in letter case form one group with summed adet 3 and ciro 300."""
        recs = [doc(bolge='Ankara', adet=1, kurus=100), doc(bolge='ANKARA', adet=2, kurus=100)]
        r = grupla(recs, 'bolge')
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0][1], 3)
        self.assertEqual(r[0][2], 300)

    def test_group_ay_keys_are_year_month(self):
        """For alan 'ay' the key is the YYYY-AA part of tarih, such as '2024-01'."""
        r = grupla([doc(tarih='2024-01-05'), doc(tarih='2024-01-30')], 'ay')
        self.assertEqual(r, [('2024-01', 2, 2000)])

    def test_group_ay_oldest_first_regardless_of_ciro(self):
        """For alan 'ay' groups are ordered oldest to newest even when a newer group has bigger ciro."""
        recs = [doc(tarih='2024-03-01', kurus=9999), doc(tarih='2024-01-01', kurus=1), doc(tarih='2023-12-01', kurus=500)]
        self.assertEqual([k for k, _, _ in grupla(recs, 'ay')], ['2023-12', '2024-01', '2024-03'])

    def test_group_invalid_alan_rejected(self):
        """An alan other than urun, bolge or ay, such as 'tarih', raises ValueError."""
        with self.assertRaises(ValueError):
            grupla([doc()], 'tarih')

    def test_group_empty_list(self):
        """grupla of an empty list returns an empty list."""
        self.assertEqual(grupla([], 'urun'), [])


class SuzTests(unittest.TestCase):
    def setUp(self):
        self.recs = [
            doc(tarih='2024-01-01', bolge='Ankara'),
            doc(tarih='2024-01-15', bolge='Izmir'),
            doc(tarih='2024-01-31', bolge='Ankara'),
            doc(tarih='2024-02-01', bolge='Izmir'),
        ]

    def tarihler(self, lst):
        return [r['tarih'] for r in lst]

    def test_suz_date_range_inclusive(self):
        """Records whose tarih equals bas or son are included: 2024-01-01 to 2024-01-31 keeps three records."""
        r = suz(self.recs, bas='2024-01-01', son='2024-01-31')
        self.assertEqual(self.tarihler(r), ['2024-01-01', '2024-01-15', '2024-01-31'])

    def test_suz_bas_only(self):
        """With only bas given, records on or after bas are kept."""
        r = suz(self.recs, bas='2024-01-15')
        self.assertEqual(self.tarihler(r), ['2024-01-15', '2024-01-31', '2024-02-01'])

    def test_suz_son_only(self):
        """With only son given, records on or before son are kept."""
        r = suz(self.recs, son='2024-01-15')
        self.assertEqual(self.tarihler(r), ['2024-01-01', '2024-01-15'])

    def test_suz_bas_equals_son_accepted(self):
        """bas equal to son is accepted and keeps the records of that exact date."""
        r = suz(self.recs, bas='2024-01-15', son='2024-01-15')
        self.assertEqual(self.tarihler(r), ['2024-01-15'])

    def test_suz_bas_after_son_rejected(self):
        """bas later than son raises ValueError."""
        with self.assertRaises(ValueError):
            suz(self.recs, bas='2024-02-01', son='2024-01-01')

    def test_suz_bolge_filter(self):
        """With only bolge given, only records of that bolge are kept, in original order."""
        r = suz(self.recs, bolge='Izmir')
        self.assertEqual(self.tarihler(r), ['2024-01-15', '2024-02-01'])

    def test_suz_bolge_case_insensitive(self):
        """Bolge matching ignores letter case: 'ANKARA' and 'ankara' both match the two 'Ankara' records."""
        self.assertEqual(len(suz(self.recs, bolge='ANKARA')), 2)
        self.assertEqual(len(suz(self.recs, bolge='ankara')), 2)

    def test_suz_bolge_casefold_sharp_s(self):
        """Matching uses plain Unicode casefold: bolge 'STRASSE' matches a record with bolge 'Stra\u00dfe' and not 'Ankara'."""
        recs = [doc(bolge='Stra\u00dfe'), doc(bolge='Ankara')]
        self.assertEqual(len(suz(recs, bolge='STRASSE')), 1)

    def test_suz_no_criteria_returns_all(self):
        """With no criteria given, suz returns all records in original order as a new list."""
        r = suz(self.recs)
        self.assertEqual(r, self.recs)
        self.assertIsNot(r, self.recs)

    def test_suz_keeps_original_order(self):
        """Combined date and bolge criteria keep the original record order."""
        r = suz(self.recs, bas='2024-01-01', son='2024-02-01', bolge='ankara')
        self.assertEqual(self.tarihler(r), ['2024-01-01', '2024-01-31'])

    def test_grupla_and_suz_importable_from_satis_grup(self):
        """grupla and suz are importable from satis_grup, and suz returns the matching records when called."""
        r = suz([doc(bolge='Ankara')], bolge='ankara')
        self.assertEqual(len(r), 1)
        self.assertEqual(grupla([doc(urun='x')], 'urun'), [('x', 1, 1000)])


class TabloTests(unittest.TestCase):
    def test_tablo_exact_text(self):
        """tablo([('kalem', 2, 1000)], 'Urun') gives exactly 'Urun    Adet   Ciro', '------  ----  -----', 'kalem      2  10.00', 'Toplam     2  10.00' joined by newlines with no trailing newline."""
        expected = 'Urun    Adet   Ciro\n------  ----  -----\nkalem      2  10.00\nToplam     2  10.00'
        self.assertEqual(tablo([('kalem', 2, 1000)], 'Urun'), expected)

    def test_tablo_header_and_dash_lines(self):
        """The first line holds the words baslik, Adet and Ciro; the second line holds dashes under each column separated by two spaces."""
        lines = tablo([('kalem', 2, 1000)], 'Urun').split('\n')
        self.assertEqual(lines[0].split(), ['Urun', 'Adet', 'Ciro'])
        self.assertRegex(lines[1], r'^-+  -+  -+$')

    def test_tablo_toplam_sums(self):
        """The last line is Toplam with the sum of adet and of ciro: 5 and 12.50 for the groups (2, 1000) and (3, 250)."""
        lines = tablo([('a', 2, 1000), ('b', 3, 250)], 'Urun').split('\n')
        self.assertEqual(lines[-1].split(), ['Toplam', '5', '12.50'])

    def test_tablo_ciro_two_decimals(self):
        """Ciro in kurus is written as lira with exactly two decimals: 123450 gives 1234.50 and 5 gives 0.05."""
        self.assertIn('1234.50', tablo([('a', 1, 123450)], 'Urun'))
        self.assertIn('0.05', tablo([('a', 1, 5)], 'Urun'))

    def test_tablo_first_column_left_aligned(self):
        "tablo ilk sütunu sola yaslar: anahtarlar 'ab' ve 'abcdef' ise 'ab' satırı 'ab' + 4 boşlukla ('ab    '), 'abcdef' satırı 'abcdef' + 2 boşlukla ('abcdef  ') başlar."
        lines = tablo([('ab', 1, 100), ('abcdef', 2, 100)], 'U').split('\n')
        self.assertTrue(lines[2].startswith('ab    '))
        self.assertTrue(lines[3].startswith('abcdef  '))

    def test_tablo_numbers_right_aligned(self):
        """Adet column is right-aligned: 1 and 100 both end at the last column position of the Adet header."""
        lines = tablo([('ab', 1, 100), ('abcdef', 100, 100)], 'U').split('\n')
        e = lines[0].index('Adet') + 4
        self.assertEqual(lines[2][e - 1], '1')
        self.assertEqual(lines[3][e - 3:e], '100')

    def test_tablo_all_lines_same_width(self):
        "tablo(satirlar, baslik) ttek bir str döndürür; satırlar '\\n' ile ayrılır, her satır aynı uzunlukta olur (sütun genişliği en uzun metin kadar, Toplam dahil); satır sonu yoktur."
        lines = tablo([('ab', 1, 100), ('abcdef', 100, 123450)], 'U').split('\n')
        self.assertEqual(len(set(len(x) for x in lines)), 1)

    def test_tablo_no_trailing_spaces_or_newline(self):
        """No line ends with a space and the text does not end with a newline."""
        text = tablo([('ab', 1, 100), ('abcdef', 100, 123450)], 'U')
        for line in text.split('\n'):
            self.assertFalse(line.endswith(' '))
        self.assertFalse(text.endswith('\n'))

    def test_tablo_empty_groups(self):
        "tablo([], 'Urun') '\\n' ile ayrılmış tek str döndürür: 1. satır 'Urun', 'Adet', 'Ciro' başlığı; 2. satır her sütun için tire grubu, gruplar iki boşlukla ayrılır; 3. satır 'Toplam', '0', '0.00' içerir."
        lines = tablo([], 'Urun').split('\n')
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[0].split(), ['Urun', 'Adet', 'Ciro'])
        self.assertRegex(lines[1], r'^-+  -+  -+$')
        self.assertEqual(lines[2].split(), ['Toplam', '0', '0.00'])

    def test_tablo_returns_str(self):
        """tablo returns the table as a str whose first line starts with the baslik word."""
        self.assertTrue(tablo([], 'Urun').startswith('Urun'))


if __name__ == '__main__':
    unittest.main()
