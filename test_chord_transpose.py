import unittest

from chord_transpose import transpose_chord, transpose_sheet, chords_used, capo_options

TYPES = ['', 'm', '7', 'm7', 'maj7', 'sus2', 'sus4', 'dim', 'aug', '6', '9', 'add9']

SHARP_PAIRS = [('C', 'C'), ('C#', 'C#'), ('Db', 'C#'), ('D', 'D'), ('D#', 'D#'), ('Eb', 'D#'), ('E', 'E'), ('F', 'F'), ('F#', 'F#'), ('Gb', 'F#'), ('G', 'G'), ('G#', 'G#'), ('Ab', 'G#'), ('A', 'A'), ('A#', 'A#'), ('Bb', 'A#'), ('B', 'B')]

FLAT_PAIRS = [('C', 'C'), ('C#', 'Db'), ('D', 'D'), ('D#', 'Eb'), ('E', 'E'), ('F', 'F'), ('F#', 'Gb'), ('G', 'G'), ('G#', 'Ab'), ('A', 'A'), ('A#', 'Bb'), ('B', 'B')]


class TransposeChordTests(unittest.TestCase):
    def test_example_d_slash_f_sharp(self):
        '''transpose_chord('D/F#', 3) 'F/A' dönmeli; kök ve bas birlikte kayar.'''
        self.assertEqual(transpose_chord('D/F#', 3), 'F/A')

    def test_zero_shift_respells_flat_root(self):
        '''Kaydırma 0 iken 'Bb' diyez yazımına çevrilmeli: 'A#'; flats=True ile 'Bb' kalmalı.'''
        self.assertEqual(transpose_chord('Bb', 0), 'A#')
        self.assertEqual(transpose_chord('Bb', 0, True), 'Bb')

    def test_sharp_spelling_table(self):
        '''flats=False iken her nota diyez tablosunda yazılmalı (C C# D D# E F F# G G# A A# B).'''
        for written, expected in SHARP_PAIRS:
            with self.subTest(written=written):
                self.assertEqual(transpose_chord(written, 0), expected)

    def test_flat_spelling_table(self):
        '''flats=True iken her nota bemol tablosunda yazılmalı (C Db D Eb E F Gb G Ab A Bb B).'''
        for written, expected in FLAT_PAIRS:
            with self.subTest(written=written):
                self.assertEqual(transpose_chord(written, 0, True), expected)

    def test_flats_option_shifts(self):
        '''transpose_chord('C', 1, True) 'Db' dönmeli; 'A', 3, True 'C' dönmeli.'''
        self.assertEqual(transpose_chord('C', 1, True), 'Db')
        self.assertEqual(transpose_chord('A', 3, True), 'C')

    def test_shift_wraps_around_octave(self):
        '''transpose_chord('B', 1) 'C', transpose_chord('G#', 1) 'A' dönmeli (oktav sarması).'''
        self.assertEqual(transpose_chord('B', 1), 'C')
        self.assertEqual(transpose_chord('G#', 1), 'A')

    def test_negative_shifts(self):
        '''Negatif kaydırma: 'C' -1 'B', 'A' -13 'G#', 'D/F#' -2 'C/E' dönmeli.'''
        self.assertEqual(transpose_chord('C', -1), 'B')
        self.assertEqual(transpose_chord('A', -13), 'G#')
        self.assertEqual(transpose_chord('D/F#', -2), 'C/E')

    def test_shifts_of_twelve_or_more(self):
        '''12 ve üzeri kaydırma: 'C' +12 'C', 'C' +25 'C#', 'C' -13 'B', 'A' +24 'A'.'''
        self.assertEqual(transpose_chord('C', 12), 'C')
        self.assertEqual(transpose_chord('C', 25), 'C#')
        self.assertEqual(transpose_chord('C', -13), 'B')
        self.assertEqual(transpose_chord('A', 24), 'A')

    def test_type_is_kept(self):
        '''Her tür (boş, m, 7, m7, maj7, sus2, sus4, dim, aug, 6, 9, add9) kaydırmada aynen korunmalı.'''
        for t in TYPES:
            with self.subTest(type=t):
                self.assertEqual(transpose_chord('G' + t, 2), 'A' + t)

    def test_bass_is_shifted(self):
        '''Bas notası da kök gibi kaydırılmalı: 'C/E' +2 'D/F#'.'''
        self.assertEqual(transpose_chord('C/E', 2), 'D/F#')

    def test_bass_with_flat_root_and_bass(self):
        '''transpose_chord('Ab/Eb', 1) 'A/E' dönmeli (diyez tablosu).'''
        self.assertEqual(transpose_chord('Ab/Eb', 1), 'A/E')

    def test_extra_notes_spelling(self):
        '''E# F, B# C, Cb B, Fb E sesleri olarak kaydırma 0'da yazılmalı.'''
        self.assertEqual(transpose_chord('E#', 0), 'F')
        self.assertEqual(transpose_chord('B#', 0), 'C')
        self.assertEqual(transpose_chord('Cb', 0), 'B')
        self.assertEqual(transpose_chord('Fb', 0), 'E')

    def test_extra_notes_shifted(self):
        '''E# +1 'F#', Cb +1 'C', B# +1 'C#', Fb +1 'F' dönmeli.'''
        self.assertEqual(transpose_chord('E#', 1), 'F#')
        self.assertEqual(transpose_chord('Cb', 1), 'C')
        self.assertEqual(transpose_chord('B#', 1), 'C#')
        self.assertEqual(transpose_chord('Fb', 1), 'F')

    def test_invalid_chords_raise_value_error(self):
        '''Geçersiz akorlar (kök, tür, bas hataları) ValueError fırlatmalı.'''
        bad = ['H', 'c', 'Cx', 'Ebb', 'A#b', 'Cmaj', 'Cmaj9', 'Cm7b5', 'Am/', 'C/H', 'C/b', 'C/E/G', '', ' C', 'Cm ']
        for chord in bad:
            with self.subTest(chord=chord):
                with self.assertRaises(ValueError):
                    transpose_chord(chord, 1)


class TransposeSheetTests(unittest.TestCase):
    def test_bracketed_chords_translated(self):
        '''Köşeli parantezdeki geçerli akorlar çevrilmeli: '[Am]...[F#m7]' +3 '[Cm]...[Am7]'.'''
        text = '[Am]Uzun ince bir [F#m7]yoldayım'
        self.assertEqual(transpose_sheet(text, 3), '[Cm]Uzun ince bir [Am7]yoldayım')

    def test_line_breaks_kept(self):
        "transpose_sheet('[Am]satır bir\\n\\n[G]ikinci\\r\\nson', 2) → '[Bm]satır bir\\n\\n[A]ikinci\\r\\nson' olmalı; LF ve CRLF satır sonları aynen kalır (\\n ve \\r\\n yazılı escape'ler)."
        text = '[Am]satır bir\n\n[G]ikinci\r\nson'
        self.assertEqual(transpose_sheet(text, 2), '[Bm]satır bir\n\n[A]ikinci\r\nson')

    def test_non_chord_brackets_unchanged(self):
        '''transpose_sheet: köşeli parantez içi geçerli akor değilse (örn. '[Nakarat]') aynen kalmalı; geçerli akor çevrilmeli ('[Nakarat] [Am]', 3 → '[Nakarat] [Cm]').'''
        self.assertEqual(transpose_sheet('[Nakarat] [Am]', 3), '[Nakarat] [Cm]')

    def test_spaced_or_lowercase_brackets_unchanged(self):
        ''''[ Am ]', '[am]' ve '[AM]' tam eşleşmediği için aynen kalmalı.'''
        text = '[ Am ] [am] [AM]'
        self.assertEqual(transpose_sheet(text, 3), text)

    def test_bare_chord_words_unchanged(self):
        '''transpose_sheet: köşeli parantez dışındaki geçerli akor kelimeleri (örn. 'A bir yol [C]') çevrilmemeli; yalnız parantez içindekiler çevrilmeli ('A bir yol [C]', 2 → 'A bir yol [D]').'''
        self.assertEqual(transpose_sheet('A bir yol [C]', 2), 'A bir yol [D]')

    def test_bracket_with_extra_text_unchanged(self):
        '''Parantez içinde ek karakter olan '[Am7b5]', '[C/H]', '[Cmaj]' aynen kalmalı.'''
        text = '[Am7b5] [C/H] [Cmaj]'
        self.assertEqual(transpose_sheet(text, 3), text)

    def test_sheet_flats_option(self):
        '''flats=True iken '[C#] [Db]' 0 kaydırmada '[Db] [Db]' olmalı; flats=False iken '[Db]' '[C#]' olmalı.'''
        self.assertEqual(transpose_sheet('[C#] [Db]', 0, True), '[Db] [Db]')
        self.assertEqual(transpose_sheet('[Db]', 0), '[C#]')

    def test_sheet_negative_and_zero_shift(self):
        ''''[C]' -1 '[B]' ve '[Bb]' 0 '[A#]' olmalı.'''
        self.assertEqual(transpose_sheet('[C]', -1), '[B]')
        self.assertEqual(transpose_sheet('[Bb]', 0), '[A#]')

    def test_empty_text_returns_empty(self):
        '''Boş metin boş metin olarak dönmeli.'''
        self.assertEqual(transpose_sheet('', 5), '')


class ChordsUsedTests(unittest.TestCase):
    def test_bracketed_chords_in_order(self):
        '''Köşeli parantezdeki akorlar ilk geçiş sırasıyla yazıldığı gibi dönmeli: ['Am', 'F#m7', 'C'].'''
        self.assertEqual(chords_used('[Am]Uzun [F#m7]yol [C]'), ['Am', 'F#m7', 'C'])

    def test_duplicates_removed_keeping_first(self):
        '''Tekrarlanan akor yalnız ilk geçişte yer almalı: '[G] [Am] [G] [Am]' -> ['G', 'Am'].'''
        self.assertEqual(chords_used('[G] [Am] [G] [Am]'), ['G', 'Am'])

    def test_bare_chord_words_counted(self):
        '''Köşeli parantez dışında da geçerli akor kelimesi sayılmalı: '[G] A bir yol' -> ['G', 'A'].'''
        self.assertEqual(chords_used('[G] A bir yol'), ['G', 'A'])

    def test_spelling_kept_distinct(self):
        '''Aynı sesli farklı yazımlar ayrı listelenmeli: '[Bb] [A#]' -> ['Bb', 'A#'].'''
        self.assertEqual(chords_used('[Bb] [A#]'), ['Bb', 'A#'])

    def test_bass_included(self):
        '''Bas dahil yazıldığı gibi listelenmeli: '[D/F#]' -> ['D/F#'].'''
        self.assertEqual(chords_used('[D/F#]'), ['D/F#'])

    def test_non_chords_ignored(self):
        '''Geçerli akor olmayan kelimeler ('Bir', 'Nakarat', '[am]') atlanmalı; yalnız 'Am' kalmalı.'''
        self.assertEqual(chords_used('[Nakarat] Bir Am ama [am]'), ['Am'])

    def test_empty_text_gives_empty_list(self):
        '''Akor içermeyen boş metin boş liste dönmeli.'''
        self.assertEqual(chords_used(''), [])


class CapoOptionsTests(unittest.TestCase):
    def test_single_chord_positions(self):
        ''''[C]' ve easy=['C','G','F'] için kapo 0, 5, 7 küçükten büyüğe dönmeli.'''
        self.assertEqual(capo_options('[C]', ['C', 'G', 'F']), [0, 5, 7])

    def test_sound_comparison_both_ways(self):
        ''''[Bb]' ile easy=['A#'] ve '[A#]' ile easy=['Bb'] eşleşmeli; sonuç [0] olmalı.'''
        self.assertEqual(capo_options('[Bb]', ['A#']), [0])
        self.assertEqual(capo_options('[A#]', ['Bb']), [0])

    def test_every_chord_must_fit(self):
        ''''[C][Am]' ve easy=['C','Am'] için yalnız kapo 0 uygun olmalı (tüm akorlar çalınabilmeli).'''
        self.assertEqual(capo_options('[C][Am]', ['C', 'Am']), [0])

    def test_type_must_match(self):
        ''''[Am]' için easy=['A'] hiçbir kapoda uygun değil (tür farklı): sonuç [].'''
        self.assertEqual(capo_options('[Am]', ['A']), [])

    def test_bare_chord_word_counts(self):
        '''"A bir yol [C]" için kelime 'A' da akor sayılmalı; easy=['A','C'] ile sonuç [0].'''
        self.assertEqual(capo_options('A bir yol [C]', ['A', 'C']), [0])

    def test_empty_text_all_positions(self):
        '''Boş metinde tüm akorlar (hiçbiri yok) çalınabilir: 0-11 hepsi dönmeli.'''
        self.assertEqual(capo_options('', ['C']), list(range(12)))

    def test_text_without_chords_all_positions(self):
        '''Akor içermeyen metinde sonuç 0-11 hepsi olmalı.'''
        self.assertEqual(capo_options('Bir yol var', ['C']), list(range(12)))

    def test_shape_is_transposed_down(self):
        '''"[D]" için easy=['C'] yalnız kapo 2'de uygun olmalı (D kapo 2 ile C şekli).'''
        self.assertEqual(capo_options('[D]', ['C']), [2])

    def test_bass_in_capo(self):
        '''"[D/F#]" için easy=['C/E'] yalnız kapo 2'de uygun olmalı (bas da kayar).'''
        self.assertEqual(capo_options('[D/F#]', ['C/E']), [2])

    def test_invalid_easy_raises_value_error(self):
        '''easy içinde geçersiz akor ('H', 'Cmaj') ValueError fırlatmalı.'''
        with self.assertRaises(ValueError):
            capo_options('[C]', ['H'])
        with self.assertRaises(ValueError):
            capo_options('[C]', ['Cmaj'])
