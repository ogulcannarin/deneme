import unittest
from asmaca_oyun import Oyun
from program_runner import run_program


class OyunKurallariTest(unittest.TestCase):
    def test_bos_kelime_valueerror(self):
        'Boş kelime ile Oyun oluşturulunca ValueError fırlatılır.'
        with self.assertRaises(ValueError):
            Oyun('')

    def test_a_z_disi_kelime_valueerror(self):
        'a-z dışında karakter içeren kelime (rakam, boşluk, tire, ç, büyük harf) ValueError fırlatır.'
        for kelime in ['ab1', 'a b', 'a-b', 'çay', 'Abc']:
            with self.assertRaises(ValueError):
                Oyun(kelime)

    def test_kurucu_gecerli_kelime_kabul(self):
        "Oyun('abc') kurulur; gorunum() tam olarak '_ _ _' döndürmeli (harfler tek boşlukla ayrılır, bilinmeyen her harf '_')."
        oyun = Oyun('abc')
        self.assertEqual(oyun.gorunum(), '_ _ _')

    def test_varsayilan_can_altı(self):
        'can verilmezse Oyun kelime ile kurulur ve can özniteliği başlangıçta 6 olur.'
        self.assertEqual(Oyun('kedi').can, 6)

    def test_can_sinir_degerleri(self):
        'can 1 kabul edilir; can 0 ve can -1 için ValueError fırlatılır.'
        self.assertEqual(Oyun('abc', can=1).can, 1)
        with self.assertRaises(ValueError):
            Oyun('abc', can=0)
        with self.assertRaises(ValueError):
            Oyun('abc', can=-1)

    def test_buyuk_harf_kucuk_harfe_cevrilir(self):
        'Büyük harf tahmini küçük harfe çevrilir: Oyun(abc).tahmin(A) True döner ve gorunum a _ _ olur.'
        oyun = Oyun('abc')
        self.assertTrue(oyun.tahmin('A'))
        self.assertEqual(oyun.gorunum(), 'a _ _')

    def test_ayni_harf_buyuk_kucuk_denenmis(self):
        'a denendikten sonra A ValueError verir ve can değişmez.'
        oyun = Oyun('abc')
        oyun.tahmin('a')
        with self.assertRaises(ValueError):
            oyun.tahmin('A')
        self.assertEqual(oyun.can, 6)

    def test_gecersiz_tahmin_valueerror_can_degismez(self):
        'Rakam, boş, iki harfli, a-z dışı harf tahmini ValueError verir ve can değişmez.'
        oyun = Oyun('abc')
        for girdi in ['1', '', 'ab', 'é', '-']:
            with self.assertRaises(ValueError):
                oyun.tahmin(girdi)
        self.assertEqual(oyun.can, 6)

    def test_bitmis_oyunda_tahmin_valueerror(self):
        'Kaybedilen ya da kazanılan oyundan sonra tahmin ValueError verir ve can değişmez.'
        kaybedilen = Oyun('a', can=1)
        self.assertFalse(kaybedilen.tahmin('b'))
        with self.assertRaises(ValueError):
            kaybedilen.tahmin('c')
        self.assertEqual(kaybedilen.can, 0)
        kazanilan = Oyun('a')
        self.assertTrue(kazanilan.tahmin('a'))
        with self.assertRaises(ValueError):
            kazanilan.tahmin('b')
        self.assertEqual(kazanilan.can, 6)

    def test_denenmis_harf_valueerror(self):
        'Yanlış tahmin edilmiş harf tekrar denenince ValueError verir ve can bir kez azalmış kalır.'
        oyun = Oyun('abc', can=3)
        self.assertFalse(oyun.tahmin('x'))
        with self.assertRaises(ValueError):
            oyun.tahmin('x')
        self.assertEqual(oyun.can, 2)

    def test_dogru_tahmin_true_can_degismez(self):
        'Kelimede olan harf için tahmin True döner ve can değişmez.'
        oyun = Oyun('abc')
        self.assertTrue(oyun.tahmin('a'))
        self.assertEqual(oyun.can, 6)

    def test_yanlis_tahmin_false_can_bir_azalir(self):
        'Kelimede olmayan harf için tahmin False döner ve can tam olarak bir azalır.'
        oyun = Oyun('abc')
        self.assertFalse(oyun.tahmin('x'))
        self.assertEqual(oyun.can, 5)

    def test_gorunum_bicimi(self):
        "gorunum() harfleri tek boşlukla ayırıp bilinmeyenleri '_' gösterir: Oyun('aba') başta '_ _ _', 'a' sonrası 'a _ a', 'b' sonrası tam olarak 'a b a' döndürmeli."
        oyun = Oyun('aba')
        self.assertEqual(oyun.gorunum(), '_ _ _')
        oyun.tahmin('a')
        self.assertEqual(oyun.gorunum(), 'a _ a')
        oyun.tahmin('b')
        self.assertEqual(oyun.gorunum(), 'a b a')

    def test_can_ozniteligi_kalan_can(self):
        'can özniteliği kalan canı verir: 4 candan iki yanlış tahminden sonra 2.'
        oyun = Oyun('abc', can=4)
        oyun.tahmin('x')
        oyun.tahmin('y')
        self.assertEqual(oyun.can, 2)

    def test_durum_surerken(self):
        'Yeni oyunun durum() değeri sürüyor olur.'
        self.assertEqual(Oyun('ab').durum(), 'sürüyor')

    def test_durum_kazandi(self):
        'Bütün harfler bulununca durum() kazandı döner.'
        oyun = Oyun('ab')
        oyun.tahmin('a')
        self.assertEqual(oyun.durum(), 'sürüyor')
        oyun.tahmin('b')
        self.assertEqual(oyun.durum(), 'kazandı')

    def test_durum_kaybetti_can_sifir(self):
        'can 0 olunca durum() kaybetti döner; can 1 iken sürüyor kalır.'
        oyun = Oyun('ab', can=2)
        oyun.tahmin('z')
        self.assertEqual(oyun.durum(), 'sürüyor')
        self.assertEqual(oyun.can, 1)
        oyun.tahmin('y')
        self.assertEqual(oyun.durum(), 'kaybetti')
        self.assertEqual(oyun.can, 0)


class AsmacaProgramTest(unittest.TestCase):
    def test_program_baslangic_ve_tahmin_satiri(self):
        'Başlangıçta _ _ _ | can: 6 yazılır; a tahmininden sonra a _ _ | can: 6 yazılır.'
        run_program(self, 'asmaca.py', args=['abc'], stdin='a\n', shows=['_ _ _ | can: 6', 'a _ _ | can: 6', 'oyun yarıda kaldı'])

    def test_program_buyuk_harf_tahmini(self):
        'Büyük harf A tahmini küçük harf gibi işlenir: a _ _ | can: 6 yazılır ve hata yazılmaz.'
        run_program(self, 'asmaca.py', args=['abc'], stdin='A\n', shows=['a _ _ | can: 6'], hides=['hata:'])

    def test_program_varsayilan_can(self):
        'can verilmezse can 6 kabul edilir: x yanlış tahmininden sonra _ _ _ | can: 5 yazılır.'
        run_program(self, 'asmaca.py', args=['abc'], stdin='x\n', shows=['_ _ _ | can: 5'])

    def test_program_can_secenegi_sinir(self):
        '--can 1 kabul edilir: tek yanlış tahmin can 0 yapar ve kaybettin, kelime: abc yazılır.'
        run_program(self, 'asmaca.py', args=['abc', '--can', '1'], stdin='x\n', shows=['_ _ _ | can: 0', 'kaybettin, kelime: abc'])

    def test_program_hata_satiri_durum_satiri(self):
        'Geçersiz 1 girdisi hata: ile başlayan satır yazar, ardından _ _ | can: 5 durum satırı yazılır.'
        run_program(self, 'asmaca.py', args=['ab'], stdin='x\n1\n', shows=['hata:', '_ _ | can: 5', 'oyun yarıda kaldı'])

    def test_program_buyuk_harf_tekrar_hata(self):
        'a sonra A girildiğinde ikinci tahmin denenmiş harf sayılır ve hata: yazılır.'
        run_program(self, 'asmaca.py', args=['abc'], stdin='a\nA\n', shows=['hata:'])

    def test_program_kazanma_kalan_girdi_okunmaz(self):
        'Kazanınca a b c | can: 6 ve kazandın yazılır; sonraki x girdisi okunmaz.'
        run_program(self, 'asmaca.py', args=['abc'], stdin='a\nb\nc\nx\n', shows=['a b c | can: 6', 'kazandın'], hides=['oyun yarıda kaldı', 'can: 5'])

    def test_program_kaybetme(self):
        'Kaybedince _ _ | can: 0 ve kaybettin, kelime: ab yazılır; program normal biter.'
        run_program(self, 'asmaca.py', args=['ab', '--can', '2'], stdin='x\ny\n', shows=['_ _ | can: 0', 'kaybettin, kelime: ab'], hides=['oyun yarıda kaldı'])

    def test_program_girdi_biterse_yarida_kaldi(self):
        'Oyun bitmeden girdi tükenirse oyun yarıda kaldı yazılır ve program 0 koduyla biter.'
        run_program(self, 'asmaca.py', args=['abc'], stdin='a\n', shows=['oyun yarıda kaldı'], exit_code=0)

    def test_program_bos_satirlar_atlanir(self):
        'Boş ve sadece boşluklu satırlar atlanır: hata: yazılmaz, A sonrası a _ _ | can: 6 yazılır.'
        run_program(self, 'asmaca.py', args=['abc'], stdin='\n   \nA\n', shows=['a _ _ | can: 6'], hides=['hata:'])

    def test_program_gecersiz_kelime_kodu_2(self):
        'Rakam içeren kelime ile program çıkış kodu 2 ile biter ve Traceback yazmaz.'
        run_program(self, 'asmaca.py', args=['ab1'], exit_code=2, hides=['Traceback'])

    def test_program_gecersiz_can_kodu_2(self):
        '--can 0 ile program çıkış kodu 2 ile biter ve Traceback yazmaz.'
        run_program(self, 'asmaca.py', args=['abc', '--can', '0'], exit_code=2, hides=['Traceback'])

    def test_program_sayi_olmayan_can_kodu_2(self):
        '--can abc ile program çıkış kodu 2 ile biter ve Traceback yazmaz.'
        run_program(self, 'asmaca.py', args=['abc', '--can', 'abc'], exit_code=2, hides=['Traceback'])
