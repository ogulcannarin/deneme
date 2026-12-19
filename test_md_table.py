import unittest
from md_table import parse, render, tidy

BS = chr(92)
NL = chr(10)


class ParseTests(unittest.TestCase):
    def test_parse_splits_header_delimiter_and_data(self):
        '''İlk satır başlık, ikinci satır ayraç, kalan satırlar veri satırıdır; sonuç (başlıklar, hizalar, satırlar) olur.'''
        self.assertEqual(parse('a|b\n--|--\n1|2'), (['a', 'b'], ['none', 'none'], [['1', '2']]))

    def test_parse_multiple_data_rows(self):
        '''Birden çok veri satırı sırasıyla satır listesine eklenir.'''
        r = parse('a|b\n-|-\n1|2\n3|4\n5|6')
        self.assertEqual(r[2], [['1', '2'], ['3', '4'], ['5', '6']])

    def test_parse_returns_tuple_of_three_lists(self):
        '''parse üç öğeli bir tuple döndürür: başlık listesi, hizalama listesi ve satır listesi.'''
        r = parse('a|b\n-|-\n1|2')
        self.assertIsInstance(r, tuple)
        self.assertEqual(len(r), 3)
        self.assertIsInstance(r[0], list)
        self.assertIsInstance(r[1], list)
        self.assertIsInstance(r[2], list)

    def test_zero_data_rows(self):
        '''Yalnızca başlık ve ayraç satırı varsa satır listesi boştur.'''
        self.assertEqual(parse('a|b\n-|-'), (['a', 'b'], ['none', 'none'], []))

    def test_leading_and_trailing_blank_lines_ignored(self):
        '''Metnin başındaki ve sonundaki tamamen boş satırlar yok sayılır.'''
        self.assertEqual(parse('\n\na|b\n-|-\n1|2\n\n'), (['a', 'b'], ['none', 'none'], [['1', '2']]))

    def test_trailing_whitespace_line_is_a_row(self):
        '''Yalnızca boşluktan oluşan satır boş satır değildir; sondaki böyle bir satır veri satırı olarak boş hücrelerle tamamlanır.'''
        self.assertEqual(parse('a|b\n-|-\n1|2\n  ')[2], [['1', '2'], ['', '']])

    def test_optional_outer_pipes(self):
        '''Satır başındaki ve sonundaki boru karakteri isteğe bağlıdır; ikisi de yokken ya da varken aynı sonuç çıkar.'''
        self.assertEqual(parse('| a | b |\n| - | - |\n| 1 | 2 |'), (['a', 'b'], ['none', 'none'], [['1', '2']]))
        self.assertEqual(parse('a|b|\n-|-\n1|2'), (['a', 'b'], ['none', 'none'], [['1', '2']]))

    def test_cell_spaces_removed(self):
        '''Her hücrenin iki yanındaki boşluklar atılır.'''
        self.assertEqual(parse('  x  |  y  \n--|--\n 1 | 2 '), (['x', 'y'], ['none', 'none'], [['1', '2']]))

    def test_escaped_pipe_is_literal_pipe(self):
        '''Hücredeki ters bölü ve boru çifti tek bir gerçek boru karakterine dönüşür.'''
        text = 'a' + BS + '|b|c\n--|--\n1' + BS + '|2|3'
        self.assertEqual(parse(text), (['a|b', 'c'], ['none', 'none'], [['1|2', '3']]))

    def test_other_backslashes_kept(self):
        '''Kaçış dizisi olmayan ters bölüler olduğu gibi kalır.'''
        text = 'a' + BS + 'd|c\n--|--\nx' + BS + '*|z'
        self.assertEqual(parse(text), (['a' + BS + 'd', 'c'], ['none', 'none'], [['x' + BS + '*', 'z']]))

    def test_short_row_padded_with_empty_strings(self):
        '''Hücre sayısı başlıktan az olan veri satırı boş metinlerle başlık sayısına tamamlanır.'''
        self.assertEqual(parse('a|b|c\n-|-|-\n1')[2], [['1', '', '']])

    def test_alignment_markers(self):
        '''Ayraç hücresi :-- sol, --: sağ, :-: orta ve --- hiç hizalama olmadan none sonucunu verir.'''
        self.assertEqual(parse('a|b|c|d\n:--|--:|:-:|---')[1], ['left', 'right', 'center', 'none'])
        self.assertEqual(parse('a|b|c\n:-----|------:|:----:')[1], ['left', 'right', 'center'])

    def test_single_dash_alignment_forms(self):
        '''Tek tire ile :- sol, -: sağ, :-: orta ve - hiç hizalama (none) anlamına gelir.'''
        self.assertEqual(parse('a|b|c|d\n:-|-:|:-:|-')[1], ['left', 'right', 'center', 'none'])

    def test_invalid_delimiter_raises(self):
        '''Geçersiz ayraç hücresi ValueError verir.'''
        for text in ['a|b\n-x|--\n1|2', 'a|b\n:|--\n1|2', 'a|b\n- -|--\n1|2', 'a|b\n-|  |\n1|2']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse(text)

    def test_delimiter_count_differs_raises(self):
        '''Ayraç satırının hücre sayısı başlıktan farklıysa ValueError verilir.'''
        with self.assertRaises(ValueError):
            parse('a|b\n--\n1|2')
        with self.assertRaises(ValueError):
            parse('a\n-|-\n1')

    def test_row_with_more_cells_raises(self):
        '''Başlıktan fazla hücresi olan veri satırı ValueError verir.'''
        with self.assertRaises(ValueError):
            parse('a|b\n-|-\n1|2|3')

    def test_fewer_than_two_lines_raises(self):
        '''Baştaki ve sondaki boş satırlar sayılmadan iki satırdan kısa metin ValueError verir.'''
        for text in ['a|b', '', '\n\n', 'a|b\n\n']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse(text)

    def test_exactly_two_lines_accepted(self):
        '''Tam iki satırlık metin (başlık ve ayraç) kabul edilir ve satır listesi boştur.'''
        self.assertEqual(parse('a\n-'), (['a'], ['none'], []))


class RenderTests(unittest.TestCase):
    def test_render_basic_layout(self):
        '''Her satır '| a | b |' biçimindedir; sütun genişliği en az 3 olur.'''
        self.assertEqual(render(['a', 'b'], ['none', 'none'], [['1', '2']]), '| a   | b   |\n| --- | --- |\n| 1   | 2   |')

    def test_render_no_trailing_newline(self):
        '''render satırları yeni satır karakteriyle ayırır ve sonda satır sonu bırakmaz.'''
        out = render(['a'], ['none'], [['1'], ['2']])
        self.assertFalse(out.endswith('\n'))
        self.assertEqual(len(out.split('\n')), 4)

    def test_min_width_three(self):
        '''render(['a'],['none'],[['b']]) tam olarak üç satır döndürmeli: '| a   |', ardından satır sonu, '| --- |', ardından satır sonu, '| b   |' (sonda satır sonu yok). Genişlik en az 3'tür.'''
        expected = '| a   |' + NL + '| --- |' + NL + '| b   |'
        self.assertEqual(render(['a'], ['none'], [['b']]), expected)

    def test_width_is_longest_cell_with_header(self):
        '''Sütun genişliği başlık dahil en uzun hücreye göre belirlenir.'''
        self.assertEqual(render(['ad'], ['none'], [['longer']]), '| ad     |\n| ------ |\n| longer |')

    def test_escaped_pipe_written_and_counted(self):
        '''Hücredeki boru karakteri render çıktısında ters bölü ile yazılır ve genişliğe bu hâliyle girer.'''
        self.assertEqual(render(['a'], ['none'], [['x|y']]), '| a    |\n| ---- |\n| x' + BS + '|y |')

    def test_right_alignment(self):
        '''right hizalaması hücre metnini sağa yaslar.'''
        self.assertEqual(render(['a'], ['right'], [['1'], ['22']]), '|   a |\n| --: |\n|   1 |\n|  22 |')

    def test_center_alignment_extra_space_right(self):
        '''center hizalamasında fazla boşluk sağa eklenir.'''
        self.assertEqual(render(['wxyz'], ['center'], [['ab'], ['x']]), '| wxyz |\n| :--: |\n|  ab  |\n|  x   |')

    def test_left_and_none_align_left(self):
        "render(['a'],['left'],[['x']]) tam olarak '| a   |\\n| :-- |\\n| x   |' döndürmeli (\\n satır sonu, sonda yok); ['none'] için aynı yapı, ayraç '| --- |'."
        self.assertEqual(render(['a'], ['left'], [['x']]), '| a   |' + NL + '| :-- |' + NL + '| x   |')
        self.assertEqual(render(['a'], ['none'], [['x']]), '| a   |' + NL + '| --- |' + NL + '| x   |')

    def test_header_aligned_like_column(self):
        '''render(['h'],['right'],[['abcd']]) tam olarak üç satır döndürmeli: '|    h |', ardından satır sonu, '| ---: |', ardından satır sonu, '| abcd |'. Başlık sütun gibi sağa yaslanır.'''
        self.assertEqual(render(['h'], ['right'], [['abcd']]), '|    h |' + NL + '| ---: |' + NL + '| abcd |')

    def test_delimiter_cells_match_width(self):
        '''Dört sütunlu (left, right, center, none; genişlik 4) tabloda ikinci satır tam olarak '| :--- | ---: | :--: | ---- |' olmalı; ayraç hücreleri genişlik kadar uzunlukta.'''
        out = render(['wxyz', 'wxyz', 'wxyz', 'wxyz'], ['left', 'right', 'center', 'none'], [])
        self.assertEqual(out.split('\n')[1], '| :--- | ---: | :--: | ---- |')

    def test_zero_data_rows_render_header_and_delimiter_only(self):
        '''render(['a'],['none'],[]) tam olarak iki satır döndürmeli: '| a   |', ardından satır sonu, '| --- |' (sonda satır sonu yok).'''
        self.assertEqual(render(['a'], ['none'], []), '| a   |' + NL + '| --- |')

    def test_every_line_has_pipe_form(self):
        '''Çıktının her satırı '| ' ile başlar ve ' |' ile biter.'''
        out = render(['a', 'b'], ['left', 'right'], [['x|y', '1'], ['2', '3']])
        for line in out.split('\n'):
            self.assertTrue(line.startswith('| '))
            self.assertTrue(line.endswith(' |'))


class TidyTests(unittest.TestCase):
    def test_tidy_matches_request_example(self):
        '''tidy örnek girdiyi '| ad  | puan |', '| --- | ---: |' ve '| ece |    7 |' satırlarına dönüştürür.'''
        self.assertEqual(tidy('ad|puan\n--|-:\nece|7'), '| ad  | puan |\n| --- | ---: |\n| ece |    7 |')

    def test_tidy_equals_render_of_parse(self):
        '''tidy(text), render(*parse(text)) ile aynı sonucu verir.'''
        text = 'a|b\n:-|-:\nx|yy'
        self.assertEqual(tidy(text), render(*parse(text)))

    def test_tidy_propagates_value_error(self):
        '''parse ValueError verdiğinde tidy de ValueError verir.'''
        with self.assertRaises(ValueError):
            tidy('a|b')

    def test_tidy_keeps_escaped_pipe(self):
        '''tidy, hücredeki kaçışlı boru karakterini koruyarak hizalı çıktı üretir.'''
        text = 'a' + BS + '|b|c\n--|--\n1' + BS + '|2|3'
        expected = '| a' + BS + '|b | c   |\n| ---- | --- |\n| 1' + BS + '|2 | 3   |'
        self.assertEqual(tidy(text), expected)


if __name__ == '__main__':
    unittest.main()
