import unittest
import uuid

from turkish_text import transliterate_text, convert_file
from program_runner import run_program


def _new_path():
    return '/tmp/tt_' + uuid.uuid4().hex + '.txt'


def _write(path, text):
    with open(path, 'w', encoding='utf-8', newline='') as handle:
        handle.write(text)


def _read(path):
    with open(path, 'r', encoding='utf-8', newline='') as handle:
        return handle.read()


class TransliterateTextTests(unittest.TestCase):
    def test_lowercase_turkish_letters_map_to_ascii(self):
        "transliterate_text(text: str) -> str: 'çğıöşü' girdisi 'cgiosu' döndürmeli; ç ğ ı ö ş ü harfleri sırasıyla c g i o s u olur."
        self.assertEqual(transliterate_text('çğıöşü'), 'cgiosu')

    def test_uppercase_turkish_letters_map_to_ascii(self):
        "transliterate_text('ÇĞİÖŞÜ') 'CGIOSU' döndürmeli (Ç→C, Ğ→G, İ→I, Ö→O, Ş→S, Ü→U); sonuç str tipinde olur."
        self.assertEqual(transliterate_text('ÇĞİÖŞÜ'), 'CGIOSU')

    def test_other_characters_unchanged(self):
        "transliterate_text('Abc-123 iI!') girdiyi değişmeden 'Abc-123 iI!' olarak döndürmeli; ASCII harfler, rakamlar, boşluk ve noktalama korunur."
        self.assertEqual(transliterate_text('Abc-123 iI!'), 'Abc-123 iI!')

    def test_every_occurrence_is_replaced(self):
        "transliterate_text('şeker şekerler') 'seker sekerler' döndürmeli; bir Türkçe harfin metinde geçtiği tüm yerler değişir, yalnız ilki değil."
        self.assertEqual(transliterate_text('şeker şekerler'), 'seker sekerler')

    def test_empty_text_gives_empty_text(self):
        '''Boş bir metin boş bir metin olarak döner.'''
        self.assertEqual(transliterate_text(''), '')

    def test_mixed_sentence_converted_and_others_kept(self):
        "transliterate_text('Çılgın öğrenci ŞİİR ü') 'Cilgin ogrenci SIIR u' döndürmeli; büyük ve küçük Türkçe harfler çevrilir, diğer karakterler kalır."
        self.assertEqual(transliterate_text('Çılgın öğrenci ŞİİR ü'), 'Cilgin ogrenci SIIR u')

    def test_non_listed_accented_letters_unchanged(self):
        "transliterate_text('é ñ') 'é ñ' olarak aynen döndürmeli; ç ğ ı ö ş ü İ Ç Ğ Ö Ş Ü dışındaki aksanlı harfler (é, ñ) değişmez."
        self.assertEqual(transliterate_text('é ñ'), 'é ñ')


class ConvertFileTests(unittest.TestCase):
    def test_converted_text_written_to_target(self):
        '''convert_file kaynak dosyanın dönüştürülmüş metnini hedef dosyaya yazar.'''
        original = 'çilek şeker\n'
        source = _new_path()
        target = _new_path()
        _write(source, original)
        convert_file(source, target)
        self.assertEqual(_read(target), transliterate_text(original))

    def test_source_file_not_changed(self):
        '''convert_file sonrası kaynak dosya özgün metnini korur, hedef transliterate_text sonucunu tutar.'''
        original = 'çilek şeker\n'
        source = _new_path()
        target = _new_path()
        _write(source, original)
        convert_file(source, target)
        self.assertEqual(_read(source), original)
        self.assertEqual(_read(target), transliterate_text(original))

    def test_existing_target_is_overwritten(self):
        '''Var olan hedef dosyanın eski içeriği gider, sadece dönüştürülmüş metin kalır.'''
        original = 'şeker'
        source = _new_path()
        target = _new_path()
        _write(source, original)
        _write(target, 'OLD TEXT THAT IS MUCH LONGER THAN THE RESULT')
        convert_file(source, target)
        self.assertEqual(_read(target), transliterate_text(original))

    def test_utf8_encoding_for_both_files(self):
        '''Kaynak UTF-8 okunur, hedef UTF-8 bayt olarak yazılır.'''
        original = 'şçğ'
        source = _new_path()
        target = _new_path()
        with open(source, 'wb') as handle:
            handle.write(original.encode('utf-8'))
        convert_file(source, target)
        with open(target, 'rb') as handle:
            data = handle.read()
        self.assertEqual(data, transliterate_text(original).encode('utf-8'))


class TransliterateProgramTests(unittest.TestCase):
    def test_program_converts_file_and_keeps_result(self):
        '''SOURCE ve TARGET ile başlatılan program dönüştürülmüş metni TARGET'a yazar ve SOURCE'u değiştirmez.'''
        run_program(self, 'transliterate.py', args=['in.txt', 'out.txt'], files={'in.txt': 'çilek şeker\n'}, creates={'out.txt': ['cilek seker'], 'in.txt': ['çilek şeker']})

    def test_program_keeps_converted_file_for_later_start(self):
        '''Bir başlatmanın yazdığı dönüştürülmüş dosya, sonraki bir başlatmanın okuyacağı yerde durur.'''
        run_program(self, 'transliterate.py', args=['in.txt', 'out.txt'], files={'in.txt': 'öğrenci ÇİLEK\n'}, creates={'out.txt': ['ogrenci CILEK']})
        run_program(self, 'transliterate.py', args=['out.txt', 'check.txt'], creates={'check.txt': ['CILEK']})

    def test_program_overwrites_existing_target(self):
        '''TARGET dosyası zaten varsa program onu dönüştürülmüş metinle üzerine yazar.'''
        run_program(self, 'transliterate.py', args=['in.txt', 'out.txt'], files={'in.txt': 'çilek\n', 'out.txt': 'eski metin\n'}, creates={'out.txt': ['cilek']})

    def test_program_uppercase_letters_converted(self):
        '''Girdideki büyük Ğ Ü Ç harfleri program tarafından G U C olarak çevrilir.'''
        run_program(self, 'transliterate.py', args=['in.txt', 'out.txt'], files={'in.txt': 'ĞÜÇ\n'}, creates={'out.txt': ['GUC']})

    def test_program_with_missing_argument_exits_2(self):
        '''Yalnız bir yol verilirse program kullanım hatası gösterir ve çıkış kodu 2 olur.'''
        run_program(self, 'transliterate.py', args=['in.txt'], exit_code=2)


if __name__ == '__main__':
    unittest.main()
