import unittest
import uuid
from aidat_kayit import Kayit
from program_runner import run_program


def yeni_kayit():
    return Kayit('/tmp/aidat_test_' + uuid.uuid4().hex + '.json')


class KayitTests(unittest.TestCase):

    def test_daire_ekle_yeni_daire_borcsuz(self):
        """Yeni eklenen daire 1 icin borc(1) bos liste [] doner."""
        k = yeni_kayit()
        k.daire_ekle(1)
        self.assertEqual(k.borc(1), [])

    def test_daire_ekle_tekrar_valueerror(self):
        """Ayni daire numarasi ikinci kez eklenirse ValueError firlatilir."""
        k = yeni_kayit()
        k.daire_ekle(1)
        with self.assertRaises(ValueError):
            k.daire_ekle(1)

    def test_daire_ekle_sifir_valueerror(self):
        """Daire numarasi 0 ise daire_ekle ValueError firlatir."""
        k = yeni_kayit()
        with self.assertRaises(ValueError):
            k.daire_ekle(0)

    def test_daire_ekle_negatif_valueerror(self):
        """Daire numarasi -1 ise daire_ekle ValueError firlatir."""
        k = yeni_kayit()
        with self.assertRaises(ValueError):
            k.daire_ekle(-1)

    def test_aidat_belirle_gecersiz_ay_valueerror(self):
        """Ay 2024-13, 2024-00, 2024-1, 2024/01 veya abcd-ef ise aidat_belirle ValueError firlatir."""
        for ay in ['2024-13', '2024-00', '2024-1', '2024/01', 'abcd-ef']:
            with self.subTest(ay=ay):
                k = yeni_kayit()
                with self.assertRaises(ValueError):
                    k.aidat_belirle(ay, 500)

    def test_aidat_belirle_ay_sinirlari_kabul(self):
        """Ay 2024-01 ve 2024-12 kabul edilir; ozet bu aylar icin (0, 0) doner."""
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 500)
        k.aidat_belirle('2024-12', 500)
        self.assertEqual(k.ozet('2024-01'), (0, 0))
        self.assertEqual(k.ozet('2024-12'), (0, 0))

    def test_aidat_belirle_gecersiz_tutar_valueerror(self):
        "Kayit.aidat_belirle(ay, tutar), ay 'YYYY-AA' metni (örn. '2024-01') iken tutar 0 veya -5 ise ValueError fırlatmalı."
        for tutar in [0, -5]:
            with self.subTest(tutar=tutar):
                k = yeni_kayit()
                with self.assertRaises(ValueError):
                    k.aidat_belirle('2024-01', tutar)

    def test_aidat_belirle_tutar_bir_kabul(self):
        """Tutar 1 kabul edilir; daire 1 icin borc [('2024-01', 1)] doner."""
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 1)
        k.daire_ekle(1)
        self.assertEqual(k.borc(1), [('2024-01', 1)])

    def test_aidat_belirle_tekrar_valueerror(self):
        "aidat_belirle('2024-01', 500) sonrasında aynı ay için aidat_belirle('2024-01', 300) çağrısı ValueError fırlatmalı; ay 'YYYY-AA' metni."
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 500)
        with self.assertRaises(ValueError):
            k.aidat_belirle('2024-01', 300)

    def test_ode_kalan_doner(self):
        "aidat_belirle('2024-01', 500) ve daire 1 varken ode(1, '2024-01', 200) ödemeden sonra kalan borcu (tam sayı) döndürmeli."
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 500)
        k.daire_ekle(1)
        self.assertEqual(k.ode(1, '2024-01', 200), 300)

    def test_ode_tam_odeme_sifir_doner(self):
        "ode(1, '2024-01', kalan borç kadar tutar) 0 döndürmeli; ardından borc(1) borcu biten ayı içermeyen boş liste [] dönmeli."
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 500)
        k.daire_ekle(1)
        self.assertEqual(k.ode(1, '2024-01', 500), 0)
        self.assertEqual(k.borc(1), [])

    def test_ode_bilinmeyen_daire_keyerror(self):
        "Daire eklenmemişken (aidat '2024-01' için belirli) ode(9, '2024-01', 100) çağrısı KeyError fırlatmalı."
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 500)
        with self.assertRaises(KeyError):
            k.ode(9, '2024-01', 100)

    def test_ode_tanimsiz_ay_keyerror(self):
        "Daire 1 eklenmiş, '2024-01' ayının aidatı belirlenmemişken ode(1, '2024-01', 100) KeyError fırlatmalı."
        k = yeni_kayit()
        k.daire_ekle(1)
        with self.assertRaises(KeyError):
            k.ode(1, '2024-01', 100)

    def test_ode_tanimsiz_ay_daire_once_keyerror(self):
        "Daire 1 var, '2024-01' aidatı belirlenmemişken ode(1, '2024-01', 0) KeyError fırlatmalı (eksik aidat kontrolü tutar kontrolünden önce, ValueError değil)."
        k = yeni_kayit()
        k.daire_ekle(1)
        with self.assertRaises(KeyError):
            k.ode(1, '2024-01', 0)

    def test_ode_gecersiz_tutar_valueerror(self):
        "Aidat '2024-01' için 500 ve daire 1 varken ode(1, '2024-01', tutar) tutar 0 veya -1 ise ValueError fırlatmalı."
        for tutar in [0, -1]:
            with self.subTest(tutar=tutar):
                k = yeni_kayit()
                k.aidat_belirle('2024-01', 500)
                k.daire_ekle(1)
                with self.assertRaises(ValueError):
                    k.ode(1, '2024-01', tutar)

    def test_ode_kalandan_fazla_valueerror(self):
        "Aidat 500 iken ode(1, '2024-01', 501) ValueError; ardından 300 ödeme kalanı döndürür; kalandan fazla ödeme ValueError; kalan tam tutar ödenince 0 döner."
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 500)
        k.daire_ekle(1)
        with self.assertRaises(ValueError):
            k.ode(1, '2024-01', 501)
        self.assertEqual(k.ode(1, '2024-01', 300), 200)
        with self.assertRaises(ValueError):
            k.ode(1, '2024-01', 201)
        self.assertEqual(k.ode(1, '2024-01', 200), 0)

    def test_ode_parcali_odemeler_toplanir(self):
        """Aidat 500 iken 100 ve 150 odenirse borc(1) icinde 2024-01 icin kalan 250 gorunur."""
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 500)
        k.daire_ekle(1)
        k.ode(1, '2024-01', 100)
        k.ode(1, '2024-01', 150)
        self.assertEqual(k.borc(1), [('2024-01', 250)])

    def test_borc_eskiden_yeniye_sirali(self):
        """Aidatlar 2024-03, 2024-01, 2024-02 sirasiyla belirlenirse borc eskiden yeniye sirali doner."""
        k = yeni_kayit()
        k.aidat_belirle('2024-03', 100)
        k.aidat_belirle('2024-01', 100)
        k.aidat_belirle('2024-02', 100)
        k.daire_ekle(1)
        self.assertEqual(k.borc(1), [('2024-01', 100), ('2024-02', 100), ('2024-03', 100)])

    def test_borc_odenen_ay_listede_yok(self):
        """2024-01 tamamen odenirse borc(1) yalniz 2024-02 ayini kalan borcuyla listeler."""
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 500)
        k.aidat_belirle('2024-02', 300)
        k.daire_ekle(1)
        k.ode(1, '2024-01', 500)
        self.assertEqual(k.borc(1), [('2024-02', 300)])

    def test_borc_bilinmeyen_daire_keyerror(self):
        """Daire yoksa borc KeyError firlatir."""
        k = yeni_kayit()
        with self.assertRaises(KeyError):
            k.borc(5)

    def test_borc_sonradan_eklenen_daire_eski_aylari_borclu(self):
        """Aidat 2024-01 icin daire 2 eklenmeden once belirlenmisse daire 2 bu ayi borclu gorunur."""
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 500)
        k.daire_ekle(2)
        self.assertEqual(k.borc(2), [('2024-01', 500)])

    def test_ozet_toplanan_ve_kalan(self):
        """Iki dairede 200 ve 500 odeme yapilirsa aidat 500 iken ozet('2024-01') (700, 300) doner."""
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 500)
        k.daire_ekle(1)
        k.daire_ekle(2)
        k.ode(1, '2024-01', 200)
        k.ode(2, '2024-01', 500)
        self.assertEqual(k.ozet('2024-01'), (700, 300))

    def test_ozet_tanimsiz_ay_keyerror(self):
        "ozet('2024-01') ayın aidatı belirlenmemişse KeyError fırlatmalı; ay 'YYYY-AA' metni olarak verilir."
        k = yeni_kayit()
        k.daire_ekle(1)
        with self.assertRaises(KeyError):
            k.ozet('2024-01')

    def test_ozet_odenmemis_tum_daireler_borclu(self):
        "Aidat '2024-01' için 500, üç daire eklenmiş ve hiç ödeme yokken ozet('2024-01') (toplanan, kalan) tuple'ı dönmeli; kalan, tüm dairelerin toplam borcu; sonradan eklenen daireler de borçlu."
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 500)
        k.daire_ekle(1)
        k.daire_ekle(2)
        k.daire_ekle(3)
        self.assertEqual(k.ozet('2024-01'), (0, 1500))

    def test_ozet_aylar_birbirinden_bagimsiz(self):
        """2024-01 icin yapilan odeme 2024-02 ozetini etkilemez: ozet('2024-02') (0, 200) doner."""
        k = yeni_kayit()
        k.aidat_belirle('2024-01', 100)
        k.aidat_belirle('2024-02', 200)
        k.daire_ekle(1)
        k.ode(1, '2024-01', 100)
        self.assertEqual(k.ozet('2024-02'), (0, 200))


class ProgramTests(unittest.TestCase):

    def test_program_daire_ekler(self):
        """Komut 'daire 1' ekrana 'daire eklendi: 1' yazar."""
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])

    def test_program_aidat_belirler(self):
        """Komut 'aidat 2024-01 500' ekrana 'aidat: 2024-01 500 TL' yazar."""
        run_program(self, "aidat.py", args=["aidat", "2024-01", "500"], shows=["aidat: 2024-01 500 TL"])

    def test_program_kalan_gosterir(self):
        """Aidat 500 iken 'ode 1 2024-01 200' ekrana 'kalan: 300 TL' yazar ve 'ödendi' yazmaz."""
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])
        run_program(self, "aidat.py", args=["aidat", "2024-01", "500"], shows=["aidat: 2024-01 500 TL"])
        run_program(self, "aidat.py", args=["ode", "1", "2024-01", "200"], shows=["kalan: 300 TL"], hides=["ödendi"])

    def test_program_odeme_tamamlaninca_odendi(self):
        """Aidat 500 iken 'ode 1 2024-01 500' ekrana 'ödendi: 2024-01' yazar."""
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])
        run_program(self, "aidat.py", args=["aidat", "2024-01", "500"], shows=["aidat: 2024-01 500 TL"])
        run_program(self, "aidat.py", args=["ode", "1", "2024-01", "500"], shows=["ödendi: 2024-01"])

    def test_program_borc_listeler(self):
        """Daire 1 icin 'borc 1' her borclu ayi '<ay>: <kalan> TL' ve sonunda 'toplam: 800 TL' yazar."""
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])
        run_program(self, "aidat.py", args=["aidat", "2024-01", "500"], shows=["aidat: 2024-01 500 TL"])
        run_program(self, "aidat.py", args=["aidat", "2024-02", "300"], shows=["aidat: 2024-02 300 TL"])
        run_program(self, "aidat.py", args=["borc", "1"], shows=["2024-01: 500 TL", "2024-02: 300 TL", "toplam: 800 TL"], hides=["Borç yok."])

    def test_program_borc_yok(self):
        """Borcu biten daire icin 'borc 1' yalniz 'Borç yok.' yazar ve 'toplam' yazmaz."""
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])
        run_program(self, "aidat.py", args=["aidat", "2024-01", "500"], shows=["aidat: 2024-01 500 TL"])
        run_program(self, "aidat.py", args=["ode", "1", "2024-01", "500"], shows=["ödendi: 2024-01"])
        run_program(self, "aidat.py", args=["borc", "1"], shows=["Borç yok."], hides=["toplam"])

    def test_program_ozet(self):
        """Daire 1 ve 2, aidat 500, odemeler 200 ve 500 iken 'ozet 2024-01' 'toplanan: 700 TL' ve 'kalan: 300 TL' yazar."""
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])
        run_program(self, "aidat.py", args=["daire", "2"], shows=["daire eklendi: 2"])
        run_program(self, "aidat.py", args=["aidat", "2024-01", "500"], shows=["aidat: 2024-01 500 TL"])
        run_program(self, "aidat.py", args=["ode", "1", "2024-01", "200"], shows=["kalan: 300 TL"])
        run_program(self, "aidat.py", args=["ode", "2", "2024-01", "500"], shows=["ödendi: 2024-01"])
        run_program(self, "aidat.py", args=["ozet", "2024-01"], shows=["toplanan: 700 TL", "kalan: 300 TL"])

    def test_program_kayit_kalici(self):
        """Program kapandiktan sonra yeni baslatmada odeme kaydi kalir: 'borc 1' 'kalan' 300 gosterir."""
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])
        run_program(self, "aidat.py", args=["aidat", "2024-01", "500"], shows=["aidat: 2024-01 500 TL"])
        run_program(self, "aidat.py", args=["ode", "1", "2024-01", "200"], shows=["kalan: 300 TL"])
        run_program(self, "aidat.py", args=["borc", "1"], shows=["2024-01: 300 TL", "toplam: 300 TL"])

    def test_program_sonradan_daire_borclu(self):
        """Aidat 2024-01 500 iken sonradan eklenen daire 1 'borc 1' ile '2024-01: 500 TL' gosterir."""
        run_program(self, "aidat.py", args=["aidat", "2024-01", "500"], shows=["aidat: 2024-01 500 TL"])
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])
        run_program(self, "aidat.py", args=["borc", "1"], shows=["2024-01: 500 TL"])

    def test_program_daire_tekrar_hata(self):
        """Ayni daire 1 ikinci kez eklenirse program cikis kodu 2 ile biter ve Traceback gostermez."""
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])
        run_program(self, "aidat.py", args=["daire", "1"], exit_code=2, hides=["Traceback"])

    def test_program_bilinmeyen_daire_borc(self):
        """'borc 9' olmayan daire icin 'daire bulunamadı' yazar ve cikis kodu 2 olur."""
        run_program(self, "aidat.py", args=["borc", "9"], exit_code=2, shows=["daire bulunamadı"])

    def test_program_bilinmeyen_daire_ode(self):
        """'ode 9 2024-01 100' icin daire ve aidat ikisi de yoksa 'daire bulunamadı' yazar ve cikis kodu 2 olur."""
        run_program(self, "aidat.py", args=["ode", "9", "2024-01", "100"], exit_code=2, shows=["daire bulunamadı"])

    def test_program_aidat_belirlenmemis_ode(self):
        """Daire var ama aidat belirlenmemisken 'ode 1 2024-01 100' 'aidat belirlenmemiş' yazar ve cikis kodu 2 olur."""
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])
        run_program(self, "aidat.py", args=["ode", "1", "2024-01", "100"], exit_code=2, shows=["aidat belirlenmemiş"])

    def test_program_aidat_belirlenmemis_ozet(self):
        """'ozet 2024-05' aidati belirlenmemis bir ay icin 'aidat belirlenmemiş' yazar ve cikis kodu 2 olur."""
        run_program(self, "aidat.py", args=["ozet", "2024-05"], exit_code=2, shows=["aidat belirlenmemiş"])

    def test_program_gecersiz_daire_hata(self):
        """'daire abc' gecersiz girdidir: cikis kodu 2 olur ve Traceback gosterilmez."""
        run_program(self, "aidat.py", args=["daire", "abc"], exit_code=2, hides=["Traceback"])

    def test_program_eksik_arguman_hata(self):
        """'ode' komutu argumansiz verilirse cikis kodu 2 olur ve Traceback gosterilmez."""
        run_program(self, "aidat.py", args=["ode"], exit_code=2, hides=["Traceback"])

    def test_program_gecersiz_ay_hata(self):
        """'aidat 2024-13 500' gecersiz ay oldugu icin cikis kodu 2 olur ve Traceback gosterilmez."""
        run_program(self, "aidat.py", args=["aidat", "2024-13", "500"], exit_code=2, hides=["Traceback"])

    def test_program_aidat_sifir_hata(self):
        """'aidat 2024-01 0' tutari 0 oldugu icin cikis kodu 2 olur ve Traceback gosterilmez."""
        run_program(self, "aidat.py", args=["aidat", "2024-01", "0"], exit_code=2, hides=["Traceback"])

    def test_program_ondalik_tutar_hata(self):
        """Odeme 'ode 1 2024-01 1.5' tam lira degildir: cikis kodu 2 olur ve Traceback gosterilmez."""
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])
        run_program(self, "aidat.py", args=["aidat", "2024-01", "500"], shows=["aidat: 2024-01 500 TL"])
        run_program(self, "aidat.py", args=["ode", "1", "2024-01", "1.5"], exit_code=2, hides=["Traceback"])

    def test_program_hatali_odeme_kayit_degismez(self):
        """Kalan 500 iken 'ode 1 2024-01 900' cikis kodu 2 ile biter; sonraki 'borc 1' hala '2024-01: 500 TL' gosterir."""
        run_program(self, "aidat.py", args=["daire", "1"], shows=["daire eklendi: 1"])
        run_program(self, "aidat.py", args=["aidat", "2024-01", "500"], shows=["aidat: 2024-01 500 TL"])
        run_program(self, "aidat.py", args=["ode", "1", "2024-01", "900"], exit_code=2, hides=["Traceback"])
        run_program(self, "aidat.py", args=["borc", "1"], shows=["2024-01: 500 TL", "toplam: 500 TL"])
