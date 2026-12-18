import unittest
import ini_reader
from ini_reader import IniError, parse_ini, get_typed

BS = chr(92)

EXAMPLE = ('[paths]\nroot = /srv/app\nlogs = ${root}/logs\n'
           '[app]\nname = "  My App  "\nlog_dir = ${paths.logs}\n')


class ErrorTypeTests(unittest.TestCase):
    def test_ini_error_is_value_error(self):
        'IniError sinifi ValueError alt sinifidir.'
        self.assertTrue(issubclass(IniError, ValueError))

    def test_parse_error_carries_line(self):
        'Ayristirma hatasi, hatanin goruldugu 1-tabanli satir numarasini line ozniteliginde tasir (2).'
        with self.assertRaises(IniError) as cm:
            parse_ini('[a]\nbogus\n')
        self.assertEqual(cm.exception.line, 2)


class ParseTests(unittest.TestCase):
    def test_sections_and_keys(self):
        'Her [bolum] bir sozluk olur; anahtar = deger satirlari o bolume yazilir.'
        self.assertEqual(parse_ini('[a]\nx = 1\n[b]\ny = 2\n'),
                         {'a': {'x': '1'}, 'b': {'y': '2'}})

    def test_whitespace_ignored(self):
        'Satir basi ve sonu bosluklari yok sayilir.'
        self.assertEqual(parse_ini('   [a]   \n   k   =   v   \n'), {'a': {'k': 'v'}})

    def test_blank_and_comment_lines_skipped(self):
        'Bos satirlar ile ; veya # ile baslayan satirlar atlanir.'
        text = '; yorum\n# baska\n\n[a]\n  ; x = 1\n\nk = v\n'
        self.assertEqual(parse_ini(text), {'a': {'k': 'v'}})

    def test_section_name_stripped(self):
        'Bolum adi kirpilir: [  a b  ] bolumu a b adiyla acilir.'
        self.assertEqual(parse_ini('[  a b  ]\nk=v\n'), {'a b': {'k': 'v'}})

    def test_empty_section_name_error(self):
        'Bos bolum adi [ ] IniError verir; line = 1.'
        with self.assertRaises(IniError) as cm:
            parse_ini('[ ]\n')
        self.assertEqual(cm.exception.line, 1)

    def test_duplicate_section_error(self):
        'Ayni bolum ikinci kez acilirsa IniError verir; line = 4.'
        with self.assertRaises(IniError) as cm:
            parse_ini('[a]\nx=1\n\n[a]\n')
        self.assertEqual(cm.exception.line, 4)

    def test_key_lowercased_value_kept(self):
        'Anahtar kucuk harfe cevrilir, degerin buyuk harfleri korunur.'
        self.assertEqual(parse_ini('[a]\nNAME = Hello\n'), {'a': {'name': 'Hello'}})

    def test_split_at_first_equals(self):
        'Satir ilk = isaretinden bolunur; degerde kalan = korunur.'
        self.assertEqual(parse_ini('[a]\nk = x=y\n'), {'a': {'k': 'x=y'}})

    def test_empty_key_error(self):
        'Bos anahtar ( = v ) IniError verir; line = 2.'
        with self.assertRaises(IniError) as cm:
            parse_ini('[a]\n = v\n')
        self.assertEqual(cm.exception.line, 2)

    def test_key_before_section_error(self):
        'Bolumden once gelen anahtar IniError verir; line = 1.'
        with self.assertRaises(IniError) as cm:
            parse_ini('k=v\n[a]\n')
        self.assertEqual(cm.exception.line, 1)

    def test_duplicate_key_error(self):
        'Ayni bolumde tekrarlanan anahtar (buyuk/kucuk harf farksiz) IniError verir; line = 3.'
        with self.assertRaises(IniError) as cm:
            parse_ini('[a]\nk=1\nK=2\n')
        self.assertEqual(cm.exception.line, 3)

    def test_same_key_in_different_sections_ok(self):
        'Ayni anahtar farkli bolumlerde hata degildir.'
        self.assertEqual(parse_ini('[a]\nk=1\n[b]\nk=2\n'),
                         {'a': {'k': '1'}, 'b': {'k': '2'}})

    def test_line_without_equals_error(self):
        'Esittir isareti olmayan ve bolum basligi olmayan satir IniError verir; line = 2.'
        with self.assertRaises(IniError) as cm:
            parse_ini('[a]\nbogus\n')
        self.assertEqual(cm.exception.line, 2)

    def test_bracket_without_close_error(self):
        'Kapanmamis [a satiri bolum basligi degildir; = yoksa IniError verir; line = 1.'
        with self.assertRaises(IniError) as cm:
            parse_ini('[a\n')
        self.assertEqual(cm.exception.line, 1)

    def test_quoted_value_unwrapped_keeps_spaces(self):
        'Tamamen tirnak icindeki deger tirnaksiz olur, ic bosluklar korunur.'
        self.assertEqual(parse_ini('[a]\nname = "  My App  "\n'),
                         {'a': {'name': '  My App  '}})

    def test_quoted_escapes(self):
        'Tirnak icinde backslash-quote ve backslash-backslash sirasiyla quote ve backslash olur.'
        text = '[a]\nv = "say ' + BS + '"hi' + BS + '" ' + BS + BS + ' x"\n'
        expected = 'say "hi" ' + BS + ' x'
        self.assertEqual(parse_ini(text), {'a': {'v': expected}})

    def test_backslash_other_kept_in_quotes(self):
        'Tirnak icinde backslash ve quote disindaki karakter ile backslash degismeden kalir: C:\\new.'
        text = '[a]\nv = "C:' + BS + 'new"\n'
        self.assertEqual(parse_ini(text), {'a': {'v': 'C:' + BS + 'new'}})

    def test_unclosed_quote_error(self):
        'Kapanmayan tirnak IniError verir; line = 2.'
        with self.assertRaises(IniError) as cm:
            parse_ini('[a]\nv = "abc\n')
        self.assertEqual(cm.exception.line, 2)

    def test_escaped_closing_quote_unclosed_error(self):
        'Sondaki quote kacisli ise deger kapanmamis sayilir ve IniError verir; line = 2.'
        with self.assertRaises(IniError) as cm:
            parse_ini('[a]\nv = "abc' + BS + '"\n')
        self.assertEqual(cm.exception.line, 2)

    def test_reference_same_section(self):
        'Ayni bolumdeki ${anahtar} basvurusu o anahtarin degeriyle degistirilir.'
        self.assertEqual(parse_ini('[a]\nx = 1\ny = ${x}\n'), {'a': {'x': '1', 'y': '1'}})

    def test_reference_other_section(self):
        "parse_ini: `[p]` altında `root = /srv`, `[a]` altında `d = ${p.root}/logs` ise `['a']['d']` değeri tam olarak `/srv/logs` olmalı."
        text = '[p]\nroot = /srv\n[a]\nd = ${p.root}/logs\n'
        self.assertEqual(parse_ini(text)['a']['d'], '/srv/logs')

    def test_reference_chain_and_forward(self):
        'Basvurular ileri yonde de olabilir ve zincirleme cozulur; birden fazla basvuru birlikte cozulur.'
        text = '[a]\nx = ${y}-${z}\ny = ${z}\nz = end\n'
        self.assertEqual(parse_ini(text)['a'], {'x': 'end-end', 'y': 'end', 'z': 'end'})

    def test_reference_split_at_first_dot(self):
        "parse_ini: `[a]` altında `b.c = 5` ve `[x]` altında `v = ${a.b.c}` ise (ilk noktaya göre bölünerek) `['x']['v']` tam olarak `'5'` (metin) olmalı."
        text = '[a]\nb.c = 5\n[x]\nv = ${a.b.c}\n'
        self.assertEqual(parse_ini(text)['x']['v'], '5')

    def test_reference_in_quoted_value(self):
        'parse_ini: `[a]` altında `k = 1` ve `v = "n=${k}"` ise, tırnak içindeki başvuru değiştirilmeli ve `[\'a\'][\'v\']` tam olarak `n=1` olmalı.'
        self.assertEqual(parse_ini('[a]\nk = 1\nv = "n=${k}"\n')['a']['v'], 'n=1')

    def test_example_from_request(self):
        'Istekteki ornek dogru sozluge cozulur; ${root} ve ${paths.logs} cozulur, tirnakli ad bosluklarini korur.'
        self.assertEqual(parse_ini(EXAMPLE), {
            'paths': {'root': '/srv/app', 'logs': '/srv/app/logs'},
            'app': {'name': '  My App  ', 'log_dir': '/srv/app/logs'},
        })

    def test_missing_section_reference_error(self):
        'Olmayan bolume basvuru IniError verir; line = basvuruyu iceren satir (2).'
        with self.assertRaises(IniError) as cm:
            parse_ini('[a]\nv = ${nope.k}\n')
        self.assertEqual(cm.exception.line, 2)

    def test_missing_key_reference_error(self):
        'Olmayan anahtara basvuru IniError verir; line = 3.'
        with self.assertRaises(IniError) as cm:
            parse_ini('[a]\nk = 1\nv = ${missing}\n')
        self.assertEqual(cm.exception.line, 3)

    def test_missing_reference_line_is_referencing_line(self):
        'Hata satiri, eksik basvuruyu iceren satirdir (5).'
        text = '[a]\nx = 1\n[b]\ny = ${a.x}\nz = ${a.q}\n'
        with self.assertRaises(IniError) as cm:
            parse_ini(text)
        self.assertEqual(cm.exception.line, 5)

    def test_circular_reference_error(self):
        'Iki anahtar birbirine basvurursa dongusel basvuru IniError verir; line = donguyu kapatan satir (3).'
        with self.assertRaises(IniError) as cm:
            parse_ini('[a]\nx = ${y}\ny = ${x}\n')
        self.assertEqual(cm.exception.line, 3)

    def test_self_reference_error(self):
        'Anahtarin kendine basvurusu dongusel basvurudur ve IniError verir.'
        with self.assertRaises(IniError):
            parse_ini('[a]\nx = ${x}\n')


class GetTypedTests(unittest.TestCase):
    def test_int_value(self):
        'kind int degeri int olarak dondurur; 42 -> 42, -7 -> -7.'
        self.assertEqual(get_typed({'a': {'n': '42'}}, 'a', 'n', 'int'), 42)
        self.assertEqual(get_typed({'a': {'n': '-7'}}, 'a', 'n', 'int'), -7)

    def test_int_invalid_value_error(self):
        'Tam sayi olmayan deger (4x ve 1.5) kind int icin ValueError verir.'
        for bad in ['4x', '1.5']:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    get_typed({'a': {'n': bad}}, 'a', 'n', 'int')

    def test_bool_true_words(self):
        'true, yes, on, 1 (buyuk/kucuk harf farksiz) icin True dondurulur.'
        for word in ['true', 'YES', 'On', '1']:
            with self.subTest(word=word):
                self.assertIs(get_typed({'a': {'b': word}}, 'a', 'b', 'bool'), True)

    def test_bool_false_words(self):
        'false, no, off, 0 (buyuk/kucuk harf farksiz) icin False dondurulur.'
        for word in ['false', 'No', 'OFF', '0']:
            with self.subTest(word=word):
                self.assertIs(get_typed({'a': {'b': word}}, 'a', 'b', 'bool'), False)

    def test_bool_invalid_error(self):
        'Bool sozcugu olmayan deger (maybe) ValueError verir.'
        with self.assertRaises(ValueError):
            get_typed({'a': {'b': 'maybe'}}, 'a', 'b', 'bool')

    def test_list_split_stripped_nonempty(self):
        'kind list virgule gore boler, ogeleri kirpar, bos ogeleri atar.'
        self.assertEqual(get_typed({'a': {'l': 'a, b ,,c,'}}, 'a', 'l', 'list'), ['a', 'b', 'c'])

    def test_list_empty_value(self):
        'Bos deger kind list icin bos liste dondurur.'
        self.assertEqual(get_typed({'a': {'l': ''}}, 'a', 'l', 'list'), [])

    def test_missing_section_key_error(self):
        'Olmayan bolum veya anahtar icin KeyError verilir.'
        cfg = {'a': {'n': '1'}}
        with self.assertRaises(KeyError):
            get_typed(cfg, 'nope', 'n', 'int')
        with self.assertRaises(KeyError):
            get_typed(cfg, 'a', 'missing', 'int')

    def test_unknown_kind_error(self):
        'Bilinmeyen kind (float) ValueError verir.'
        with self.assertRaises(ValueError):
            get_typed({'a': {'n': '1'}}, 'a', 'n', 'float')


if __name__ == '__main__':
    unittest.main()
