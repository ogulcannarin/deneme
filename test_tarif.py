import unittest
from fractions import Fraction
from program_runner import run_program
from tarif_miktar import miktar_oku, miktar_yaz
from tarif_oku import tarif_oku
from tarif_liste import olcekle, birlestir
from tarif import main

KEK = '# Kek\nkişi: 4\n\n2 | kg | un\n1/2 | | yumurta\n1 1/2 | su | süt\n'


class MiktarOkuTests(unittest.TestCase):
    def test_miktar_oku_tam_sayi(self):
        'miktar_oku returns a Fraction equal to 2 for the text 2.'
        v = miktar_oku('2')
        self.assertIsInstance(v, Fraction)
        self.assertEqual(v, Fraction(2))

    def test_miktar_oku_ondalik(self):
        'miktar_oku returns Fraction(1, 2) for the text 0.5.'
        self.assertEqual(miktar_oku('0.5'), Fraction(1, 2))

    def test_miktar_oku_kesir(self):
        'miktar_oku returns Fraction(1, 2) for the text 1/2.'
        self.assertEqual(miktar_oku('1/2'), Fraction(1, 2))

    def test_miktar_oku_karma(self):
        'miktar_oku returns Fraction(3, 2) for the text 1 1/2.'
        self.assertEqual(miktar_oku('1 1/2'), Fraction(3, 2))

    def test_miktar_oku_bicim_hatasi(self):
        'miktar_oku raises ValueError for texts of other forms, such as abc, 1/ and 1,5.'
        for metin in ['abc', '1/', '1,5']:
            with self.assertRaises(ValueError):
                miktar_oku(metin)

    def test_miktar_oku_sifir_hatasi(self):
        'miktar_oku raises ValueError for the amounts 0 and 0/3.'
        for metin in ['0', '0/3']:
            with self.assertRaises(ValueError):
                miktar_oku(metin)

    def test_miktar_oku_eksi_hatasi(self):
        'miktar_oku raises ValueError for the negative amounts -1 and -1/2.'
        for metin in ['-1', '-1/2']:
            with self.assertRaises(ValueError):
                miktar_oku(metin)

    def test_miktar_oku_sifir_payda(self):
        'miktar_oku raises ValueError for the text 1/0 with a zero denominator.'
        with self.assertRaises(ValueError):
            miktar_oku('1/0')

    def test_miktar_oku_en_kucuk_pozitif(self):
        'miktar_oku accepts the small positive amount 1/1000 as Fraction(1, 1000).'
        self.assertEqual(miktar_oku('1/1000'), Fraction(1, 1000))


class MiktarYazTests(unittest.TestCase):
    def test_miktar_yaz_tam(self):
        'miktar_yaz writes Fraction(6, 2) as 3.'
        self.assertEqual(miktar_yaz(Fraction(6, 2)), '3')

    def test_miktar_yaz_kesir(self):
        'miktar_yaz writes Fraction(1, 2) as 1/2.'
        self.assertEqual(miktar_yaz(Fraction(1, 2)), '1/2')

    def test_miktar_yaz_karma(self):
        'miktar_yaz writes Fraction(3, 2) as 1 1/2 and Fraction(7, 4) as 1 3/4.'
        self.assertEqual(miktar_yaz(Fraction(3, 2)), '1 1/2')
        self.assertEqual(miktar_yaz(Fraction(7, 4)), '1 3/4')

    def test_miktar_yaz_sade(self):
        'miktar_yaz writes Fraction(2, 4) in simplest form as 1/2.'
        self.assertEqual(miktar_yaz(Fraction(2, 4)), '1/2')

    def test_miktar_yaz_gidis_donus(self):
        'miktar_yaz of the value read by miktar_oku from 1 1/2 gives the text 1 1/2.'
        self.assertEqual(miktar_yaz(miktar_oku('1 1/2')), '1 1/2')


class TarifOkuTests(unittest.TestCase):
    def test_tarif_oku_yapi(self):
        'tarif_oku(metin) döndürür: {"ad": tarif adı (ilk satır \'# \' sonrası), "kisi": int, "malzemeler": dosya sırasıyla (Fraction miktar, birim str, malzeme adı str) demetleri}; örnek ad \'Kek\'.'
        t = tarif_oku(KEK)
        self.assertEqual(t['ad'], 'Kek')
        self.assertEqual(t['kisi'], 4)
        self.assertEqual(t['malzemeler'], [(Fraction(2), 'kg', 'un'), (Fraction(1, 2), '', 'yumurta'), (Fraction(3, 2), 'su', 'süt')])

    def test_tarif_oku_bosluk_ve_bos_satir(self):
        "tarif_oku: boş satırlar her yerde atlanır, parçaların çevresindeki boşluklar silinir; ad 'Kek' ve '# Kek' başlığı, 'kişi: 4' satırı, '2 | kg | un' ve '1/2 | | yumurta' malzemeleri doğru okunur."
        t = tarif_oku('\n  # Kek  \n\n  kişi: 4  \n\n  2 | kg | un  \n   \n1/2 | | yumurta\n')
        self.assertEqual(t['ad'], 'Kek')
        self.assertEqual(t['kisi'], 4)
        self.assertEqual(t['malzemeler'], [(Fraction(2), 'kg', 'un'), (Fraction(1, 2), '', 'yumurta')])

    def test_tarif_oku_bos_birim(self):
        'tarif_oku accepts an empty unit: the line 3 | | yumurta gives (Fraction(3), empty unit, yumurta).'
        t = tarif_oku('# K\nkişi: 3\n3 | | yumurta\n')
        self.assertEqual(t['malzemeler'], [(Fraction(3), '', 'yumurta')])

    def test_tarif_oku_satir_numarasi(self):
        'tarif_oku error for an ingredient on file line 6 (blank lines counted) has a message containing satır 6:.'
        with self.assertRaises(ValueError) as cm:
            tarif_oku('# X\n\nkişi: 2\n\n1 | kg | un\nabc | kg | x\n')
        self.assertIn('satır 6:', str(cm.exception))

    def test_tarif_oku_baslik_hatasi(self):
        'tarif_oku raises ValueError when the first line is not a # header or the kişi line is missing.'
        for metin in ['Kek\nkişi: 2\n1 | kg | un\n', '# Kek\n']:
            with self.assertRaises(ValueError):
                tarif_oku(metin)

    def test_tarif_oku_kisi_sinir(self):
        'tarif_oku accepts kişi: 1 and raises ValueError for kişi: 0, kişi: -2 and kişi: abc.'
        self.assertEqual(tarif_oku('# K\nkişi: 1\n')['kisi'], 1)
        for metin in ['# K\nkişi: 0\n', '# K\nkişi: -2\n', '# K\nkişi: abc\n']:
            with self.assertRaises(ValueError):
                tarif_oku(metin)

    def test_tarif_oku_eksik_alan(self):
        'tarif_oku raises ValueError for an ingredient line with only two parts, such as 1 | kg.'
        with self.assertRaises(ValueError):
            tarif_oku('# K\nkişi: 2\n1 | kg\n')

    def test_tarif_oku_gecersiz_miktar(self):
        'tarif_oku raises ValueError for the amount 0 on file line 3, and the message contains satır 3:.'
        with self.assertRaises(ValueError) as cm:
            tarif_oku('# K\nkişi: 2\n0 | kg | un\n')
        self.assertIn('satır 3:', str(cm.exception))


class OlcekleTests(unittest.TestCase):
    def test_olcekle_oranli(self):
        'olcekle from 4 to 2 servings halves each amount, and from 4 to 8 doubles it.'
        t = tarif_oku(KEK)
        h = olcekle(t, 2)
        self.assertEqual(h['kisi'], 2)
        self.assertEqual(h['ad'], 'Kek')
        self.assertEqual(h['malzemeler'], [(Fraction(1), 'kg', 'un'), (Fraction(1, 4), '', 'yumurta'), (Fraction(3, 4), 'su', 'süt')])
        d = olcekle(t, 8)
        self.assertEqual(d['malzemeler'][0][0], Fraction(4))

    def test_olcekle_degistirmez(self):
        'olcekle returns a new dict and leaves the given recipe with kisi 4 and the same ingredients.'
        t = tarif_oku(KEK)
        before = list(t['malzemeler'])
        olcekle(t, 2)
        self.assertEqual(t['kisi'], 4)
        self.assertEqual(t['malzemeler'], before)

    def test_olcekle_kisi_hatasi(self):
        'olcekle raises ValueError when kisi is 0 or -2.'
        t = tarif_oku(KEK)
        for k in [0, -2]:
            with self.assertRaises(ValueError):
                olcekle(t, k)

    def test_olcekle_bir_kisi(self):
        'olcekle accepts kisi 1: the result has kisi 1 and the amount of 1 1/2 su becomes Fraction(3, 8).'
        h = olcekle(tarif_oku(KEK), 1)
        self.assertEqual(h['kisi'], 1)
        self.assertEqual(h['malzemeler'][2][0], Fraction(3, 8))


class BirlestirTests(unittest.TestCase):
    def test_birlestir_toplar(self):
        'birlestir sums the same name and unit across two recipes into one (Fraction, unit, name) tuple.'
        t1 = tarif_oku('# A\nkişi: 2\n1 | kg | un\n')
        t2 = tarif_oku('# B\nkişi: 2\n1/2 | kg | un\n')
        self.assertEqual(birlestir([t1, t2]), [(Fraction(3, 2), 'kg', 'un')])

    def test_birlestir_buyuk_kucuk_harf(self):
        'birlestir ignores letter case of name and unit and keeps the first spelling seen: KG and Un.'
        t1 = tarif_oku('# A\nkişi: 2\n2 | KG | Un\n')
        t2 = tarif_oku('# B\nkişi: 2\n1 | kg | un\n')
        self.assertEqual(birlestir([t1, t2]), [(Fraction(3), 'KG', 'Un')])

    def test_birlestir_farkli_birim_ayri(self):
        'birlestir keeps the same name with different units as separate entries, sorted by lower-cased unit.'
        t1 = tarif_oku('# A\nkişi: 2\n1 | kg | un\n')
        t2 = tarif_oku('# B\nkişi: 2\n2 | g | un\n')
        self.assertEqual(birlestir([t1, t2]), [(Fraction(2), 'g', 'un'), (Fraction(1), 'kg', 'un')])

    def test_birlestir_bos_birim(self):
        'birlestir sums ingredients with an empty unit: 1 | | tuz and 2 | | Tuz give (Fraction(3), empty unit, tuz).'
        t1 = tarif_oku('# A\nkişi: 2\n1 | | tuz\n')
        t2 = tarif_oku('# B\nkişi: 2\n2 | | Tuz\n')
        self.assertEqual(birlestir([t1, t2]), [(Fraction(3), '', 'tuz')])

    def test_birlestir_siralama(self):
        'birlestir sorts by lower-cased name: Biber, then elma, then Süt.'
        t = tarif_oku('# A\nkişi: 1\n1 | kg | Süt\n2 | adet | elma\n1 | | Biber\n')
        self.assertEqual(birlestir([t]), [(Fraction(1), '', 'Biber'), (Fraction(2), 'adet', 'elma'), (Fraction(1), 'kg', 'Süt')])


class ProgramTests(unittest.TestCase):
    def test_program_goster(self):
        'goster prints the header Ev Yapımı Kek (4 kişi) and each ingredient as - amount unit name in file order.'
        run_program(self, 'tarif.py', args=['goster', 'kek.txt'], files={'kek.txt': '# Ev Yapımı Kek\nkişi: 4\n\n2 | kg | un\n1/2 | | yumurta\n1 1/2 | su | süt\n'}, shows=['Ev Yapımı Kek (4 kişi)', '- 2 kg un', '- 1/2 yumurta', '- 1 1/2 su süt'])

    def test_program_goster_kisi(self):
        'goster with --kisi 2 prints the header Ev Yapımı Kek (2 kişi) with amounts 1 kg un, 1/4 yumurta and 3/4 su süt.'
        run_program(self, 'tarif.py', args=['goster', 'kek.txt', '--kisi', '2'], files={'kek.txt': '# Ev Yapımı Kek\nkişi: 4\n\n2 | kg | un\n1/2 | | yumurta\n1 1/2 | su | süt\n'}, shows=['Ev Yapımı Kek (2 kişi)', '- 1 kg un', '- 1/4 yumurta', '- 3/4 su süt'], hides=['(4 kişi)'])

    def test_program_liste(self):
        'liste of two recipe files prints one combined list where 1 adet Un from a and 1/2 adet un from b give - 1 1/2 adet Un.'
        run_program(self, 'tarif.py', args=['liste', 'a.txt', 'b.txt'], files={'a.txt': '# A\nkişi: 2\n1 | adet | Un\n', 'b.txt': '# B\nkişi: 1\n1/2 | adet | un\n'}, shows=['- 1 1/2 adet Un'])

    def test_program_liste_kisi(self):
        'liste with --kisi 1 scales each recipe to 1 serving first, so the combined line is - 1 adet Un.'
        run_program(self, 'tarif.py', args=['liste', 'a.txt', 'b.txt', '--kisi', '1'], files={'a.txt': '# A\nkişi: 2\n1 | adet | Un\n', 'b.txt': '# B\nkişi: 1\n1/2 | adet | un\n'}, shows=['- 1 adet Un'], hides=['1 1/2'])

    def test_program_dosya_yok(self):
        'A missing recipe file gives the message dosya bulunamadı: yok.txt and no traceback.'
        run_program(self, 'tarif.py', args=['goster', 'yok.txt'], shows=['dosya bulunamadı: yok.txt'], hides=['Traceback'])

    def test_program_bozuk_tarif(self):
        'A broken recipe file gives a message starting with bozuk.txt: and containing satır 5 (blank lines counted), with no traceback.'
        run_program(self, 'tarif.py', args=['goster', 'bozuk.txt'], files={'bozuk.txt': '# X\n\nkişi: 2\n\n1 | kg\n'}, shows=['bozuk.txt:', 'satır 5'], hides=['Traceback'])

    def test_program_gecersiz_kisi_goster(self):
        'goster with --kisi 0 or --kisi -3 ends with exit code 2.'
        run_program(self, 'tarif.py', args=['goster', 'kek.txt', '--kisi', '0'], files={'kek.txt': '# Kek\nkişi: 4\n2 | kg | un\n'}, exit_code=2)
        run_program(self, 'tarif.py', args=['goster', 'kek.txt', '--kisi', '-3'], files={'kek.txt': '# Kek\nkişi: 4\n2 | kg | un\n'}, exit_code=2)

    def test_program_gecersiz_kisi_liste(self):
        'liste with --kisi 0 ends with exit code 2.'
        run_program(self, 'tarif.py', args=['liste', 'kek.txt', '--kisi', '0'], files={'kek.txt': '# Kek\nkişi: 4\n2 | kg | un\n'}, exit_code=2)


class ZincirTests(unittest.TestCase):
    def test_olcekle_sonra_birlestir(self):
        'birlestir of the recipe scaled by olcekle to 2 servings gives (3/4, su, süt), (1, kg, un), (1/4, empty unit, yumurta) in that order.'
        t = olcekle(tarif_oku(KEK), 2)
        self.assertEqual(birlestir([t]), [(Fraction(3, 4), 'su', 'süt'), (Fraction(1), 'kg', 'un'), (Fraction(1, 4), '', 'yumurta')])
