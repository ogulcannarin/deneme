import unittest
from chord_transpose import transpose_chord, transpose_sheet, chords_used, capo_options

TYPES = ['', 'm', '7', 'm7', 'maj7', 'sus2', 'sus4', 'dim', 'aug', '6', '9', 'add9']
SHARP = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
FLAT = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']


class TransposeChordTests(unittest.TestCase):
    def test_ornek_d_slash_f_sharp(self):
        '''D/F# 3 yari ses kaydirilinca F/A olmali.'''
        self.assertEqual(transpose_chord('D/F#', 3), 'F/A')

    def test_buyuk_akor_yukari(self):
        '''C akoru 2 yari ses yukari D olmali.'''
        self.assertEqual(transpose_chord('C', 2), 'D')

    def test_tur_korunur(self):
        '''Her akor turu kaydirmada aynen korunmali (C'den D'ye 2 yari ses).'''
        for t in TYPES:
            with self.subTest(type=t):
                self.assertEqual(transpose_chord('C' + t, 2), 'D' + t)

    def test_bas_kaydirilir(self):
        '''Bas notasi da kokle birlikte kaydirilmali: G/B 5 kaydirmada C/E olmali.'''
        self.assertEqual(transpose_chord('G/B', 5), 'C/E')

    def test_sifir_kaydirma_bb_a_sharp(self):
        '''0 kaydirmada Bb diyez yazimiyla A# olmali.'''
        self.assertEqual(transpose_chord('Bb', 0), 'A#')

    def test_sifir_kaydirma_diyez_tablo(self):
        '''0 kaydirmada F#m7 degismeden F#m7 kalmali.'''
        self.assertEqual(transpose_chord('F#m7', 0), 'F#m7')

    def test_bemol_tablosu_sifir(self):
        '''flats=True ve 0 kaydirmada F# Gb, C ise C olmali.'''
        self.assertEqual(transpose_chord('F#', 0, flats=True), 'Gb')
        self.assertEqual(transpose_chord('C', 0, flats=True), 'C')

    def test_diyez_tablosu_tum_perdeler(self):
        '''flats=False ile C'den 0..11 kaydirmada C C# D ... B tablosu donmeli.'''
        for s in range(12):
            with self.subTest(semitones=s):
                self.assertEqual(transpose_chord('C', s), SHARP[s])

    def test_bemol_tablosu_tum_perdeler(self):
        '''flats=True ile C'den 0..11 kaydirmada C Db D ... B tablosu donmeli.'''
        for s in range(12):
            with self.subTest(semitones=s):
                self.assertEqual(transpose_chord('C', s, flats=True), FLAT[s])

    def test_negatif_kaydirma(self):
        '''Negatif kaydirma: C -1 B, D -3 B, E/G -4 C/D# olmali.'''
        self.assertEqual(transpose_chord('C', -1), 'B')
        self.assertEqual(transpose_chord('D', -3), 'B')
        self.assertEqual(transpose_chord('E/G', -4), 'C/D#')

    def test_12den_buyuk_kaydirma(self):
        '''12den buyuk kaydirmada C 14 ve 26 icin D, Am 12 icin Am olmali.'''
        self.assertEqual(transpose_chord('C', 14), 'D')
        self.assertEqual(transpose_chord('C', 26), 'D')
        self.assertEqual(transpose_chord('Am', 12), 'Am')

    def test_kenar_kokler(self):
        '''E# F, B# C, Cb B, Fb E olarak calinmali; E#m 0 kaydirmada Fm olmali.'''
        for c, exp in [('E#', 'F'), ('B#', 'C'), ('Cb', 'B'), ('Fb', 'E')]:
            with self.subTest(chord=c):
                self.assertEqual(transpose_chord(c, 0), exp)
        self.assertEqual(transpose_chord('E#m', 0), 'Fm')

    def test_gecersiz_akor_valueerror(self):
        '''Gecersiz akor metinleri ValueError firlatmali.'''
        for c in ['H', 'c', '', ' Am', 'Am ', 'C#b', 'C/', 'Cm7/', 'Cadd7']:
            with self.subTest(chord=c):
                with self.assertRaises(ValueError):
                    transpose_chord(c, 1)

    def test_gecersiz_bas_valueerror(self):
        '''Gecersiz bas notasi (C/H, C/c) ValueError firlatmali.'''
        for c in ['C/H', 'C/c']:
            with self.subTest(chord=c):
                with self.assertRaises(ValueError):
                    transpose_chord(c, 1)

    def test_tur_listesi_disi_valueerror(self):
        '''Tur listesinde olmayan turler (Cmaj, Am7b5, Cm9, C13, Csus) ValueError firlatmali.'''
        for c in ['Cmaj', 'Am7b5', 'Cm9', 'C13', 'Csus', 'Cmaj7b5']:
            with self.subTest(chord=c):
                with self.assertRaises(ValueError):
                    transpose_chord(c, 1)


class SheetTests(unittest.TestCase):
    def test_sheet_akorlar_cevrilir_sozler_kalir(self):
        '''[Am] ve [F#m7] 2 yari ses cevrilir, parantez disindaki metin aynen kalmali.'''
        self.assertEqual(transpose_sheet('[Am]Uzun ince bir [F#m7]yoldayim', 2), '[Bm]Uzun ince bir [G#m7]yoldayim')

    def test_sheet_satir_sonlari_kalir(self):
        r'''transpose_sheet: '[C] satir bir\n\n[G] satir iki\r\n' kaydirma 2 ile '[D] satir bir\n\n[A] satir iki\r\n' olmali; satir sonlari ve bos satirlar aynen kalir.'''
        self.assertEqual(transpose_sheet('[C] satir bir\n\n[G] satir iki\r\n', 2), '[D] satir bir\n\n[A] satir iki\r\n')

    def test_sheet_gecersiz_koseli_parantez_kalir(self):
        r'''transpose_sheet: girdi '[Nakarat]\n[C] [Cmaj]', kaydirma 2, cikti '[Nakarat]\n[D] [Cmaj]' olmali; gecerli akor olmayan parantezler aynen kalir.'''
        self.assertEqual(transpose_sheet('[Nakarat]\n[C] [Cmaj]', 2), '[Nakarat]\n[D] [Cmaj]')

    def test_sheet_bosluklu_parantez_degismez(self):
        r'''transpose_sheet: '[ Am ] [Am]' kaydirma 2 ile '[ Am ] [Bm]' olmali; bosluklu parantez gecerli akor sayilmaz ve aynen kalir.'''
        self.assertEqual(transpose_sheet('[ Am ] [Am]', 2), '[ Am ] [Bm]')

    def test_sheet_bemol_secenegi(self):
        r'''transpose_sheet flats=True: '[A]x [Bb]' kaydirma 1 ile '[Bb]x [B]' olmali; yeni notalar bemol yazimiyla yazilir.'''
        self.assertEqual(transpose_sheet('[A]x [Bb]', 1, flats=True), '[Bb]x [B]')

    def test_sheet_varsayilan_diyez(self):
        r'''transpose_sheet flats verilmezse (False): '[A]x [Bb]' kaydirma 1 ile '[A#]x [B]' olmali; yeni notalar diyez yazimiyla yazilir.'''
        self.assertEqual(transpose_sheet('[A]x [Bb]', 1), '[A#]x [B]')

    def test_sheet_bas_ile(self):
        '''Parantez icindeki bas notasi da cevrilmeli: [D/F#] 3 -> [F/A].'''
        self.assertEqual(transpose_sheet('[D/F#]', 3), '[F/A]')

    def test_sheet_negatif_kaydirma(self):
        '''Negatif kaydirma metinde de calismali: [C] -1 -> [B].'''
        self.assertEqual(transpose_sheet('[C]', -1), '[B]')

    def test_sheet_bos_metin(self):
        '''Bos metin bos metin olarak donmeli.'''
        self.assertEqual(transpose_sheet('', 3), '')

    def test_sheet_parantez_yok(self):
        '''transpose_sheet: koseli parantez icermeyen 'duz metin, akor yok' metni kaydirma 5 ile hic degismeden donmeli.'''
        self.assertEqual(transpose_sheet('duz metin, akor yok', 5), 'duz metin, akor yok')

    def test_sheet_sifir_kaydirma_yeniden_yazar(self):
        r'''transpose_sheet kaydirma 0: '[Bb] metin' flats verilmeden '[A#] metin' olmali; bemol yazimi diyeze cevrilir.'''
        self.assertEqual(transpose_sheet('[Bb] metin', 0), '[A#] metin')


class ChordsUsedTests(unittest.TestCase):
    def test_chords_used_sira_ve_tekrar(self):
        '''Gecerli akorlar ilk gecis sirasiyla, tekrarsiz ve yazildigi gibi donmeli.'''
        self.assertEqual(chords_used('[Am] a [F] b [Am] c [C/G]'), ['Am', 'F', 'C/G'])

    def test_chords_used_yazim_korunur(self):
        '''Bb ve A# ayni sesli olsa da yazim farkli oldugu icin ikisi de listelenmeli.'''
        self.assertEqual(chords_used('[Bb] [A#] [Bb]'), ['Bb', 'A#'])

    def test_chords_used_gecersizler_atlanir(self):
        '''Gecersiz parantezler ([Nakarat], [ C ], [Cmaj]) listeye girmemeli.'''
        self.assertEqual(chords_used('[Nakarat] [ C ] [Cmaj] [D]'), ['D'])

    def test_chords_used_parantezsiz_atlanir(self):
        '''Koseli parantez disindaki akorlar listeye girmemeli.'''
        self.assertEqual(chords_used('Am F [C]'), ['C'])

    def test_chords_used_bos(self):
        '''Akor icermeyen metin icin bos liste donmeli.'''
        self.assertEqual(chords_used('yok'), [])


class CapoTests(unittest.TestCase):
    def test_capo_ornek_d_c_g(self):
        '''[D] icin kapo 2 (C sekli) ve 7 (G sekli) donmeli; liste artan sirada olmali.'''
        self.assertEqual(capo_options('[D]', ['C', 'G']), [2, 7])

    def test_capo_bas_dahil(self):
        '''Kapo sekline bas notasi da dahil: [D/F#] icin sadece kapo 2 (C/E) gecerli.'''
        self.assertEqual(capo_options('[D/F#]', ['C/E']), [2])

    def test_capo_bas_eslesmesi(self):
        '''Bas notasi olan akor, bas notasi olmayan kolay akorla eslesmemeli.'''
        self.assertEqual(capo_options('[C/E]', ['G']), [])

    def test_capo_ses_esitligi(self):
        '''Ses esitligi: Bb ile A#, E# ile F, Cb ile B ayni akor sayilmali (kapo 0).'''
        self.assertEqual(capo_options('[Bb]', ['A#']), [0])
        self.assertEqual(capo_options('[E#]', ['F']), [0])
        self.assertEqual(capo_options('[Cb]', ['B']), [0])

    def test_capo_tum_akorlar_eslesmeli(self):
        '''Metindeki TUM akorlar calinabilmeli; [C] [D] icin easy=[C] ile hic kapo gecerli degil.'''
        self.assertEqual(capo_options('[C] [D]', ['C']), [])

    def test_capo_tur_eslesmeli(self):
        '''Akor turu da eslesmeli: [Am] icin easy=[A] gecersiz, easy=[Am] kapo 0 gecerli.'''
        self.assertEqual(capo_options('[Am]', ['A']), [])
        self.assertEqual(capo_options('[Am]', ['Am']), [0])

    def test_capo_gecersiz_parantez_atlanir(self):
        '''Gecersiz parantezler kapo hesabina girmemeli: [Nakarat] [C] icin easy=[G] kapo 5.'''
        self.assertEqual(capo_options('[Nakarat] [C]', ['G']), [5])

    def test_capo_gecersiz_easy_valueerror(self):
        '''easy listesinde gecersiz akor varsa ValueError firlatmali.'''
        with self.assertRaises(ValueError):
            capo_options('[C]', ['C', 'Hm'])
        with self.assertRaises(ValueError):
            capo_options('[C]', ['Cmaj'])

    def test_capo_bos_metin_tum_perdeler(self):
        '''Metinde gecerli akor yoksa (bos metin ya da parantezsiz metin) 0..11 hepsi donmeli.'''
        self.assertEqual(capo_options('', ['C']), list(range(12)))
        self.assertEqual(capo_options('no chords', ['C']), list(range(12)))

    def test_capo_artan_sirada_0_11(self):
        '''Tum perdeler kolay listede varsa [C] icin sonuc 0..11 artan sirada olmali.'''
        result = capo_options('[C]', SHARP)
        self.assertEqual(result, list(range(12)))
        self.assertEqual(result, sorted(result))
