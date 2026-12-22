import unittest
from not_modeller import Degerlendirme, Ogrenci
from not_hesap import agirlikli_ortalama, harf_notu
from sinif import Sinif
from not_rapor import rapor_metni

NL = chr(10)


def standart_sinif():
    return Sinif([Degerlendirme('vize', 40), Degerlendirme('final', 60)])


def final_sinif():
    return Sinif([Degerlendirme('vize', 60), Degerlendirme('final', 40)])


class TestDegerlendirme(unittest.TestCase):
    def test_ad_bos_reddedilir(self):
        'Degerlendirme adi bos metin oldugunda ValueError firlatilir.'
        with self.assertRaises(ValueError):
            Degerlendirme('', 40)

    def test_agirlik_sifir_reddedilir(self):
        'Degerlendirme agirligi tam 0 oldugunda ValueError firlatilir.'
        with self.assertRaises(ValueError):
            Degerlendirme('vize', 0)

    def test_agirlik_kucuk_pozitif_kabul(self):
        'Degerlendirme agirligi 0.01 kabul edilir ve agirlik ozelligi 0.01 olur.'
        self.assertEqual(Degerlendirme('vize', 0.01).agirlik, 0.01)

    def test_agirlik_yuz_kabul(self):
        'Degerlendirme agirligi tam 100 kabul edilir ve agirlik ozelligi 100 olur.'
        self.assertEqual(Degerlendirme('final', 100).agirlik, 100)

    def test_agirlik_yuzun_ustu_reddedilir(self):
        'Degerlendirme agirligi 100.01 oldugunda ValueError firlatilir.'
        with self.assertRaises(ValueError):
            Degerlendirme('final', 100.01)

    def test_agirlik_negatif_reddedilir(self):
        'Degerlendirme agirligi -5 oldugunda ValueError firlatilir.'
        with self.assertRaises(ValueError):
            Degerlendirme('vize', -5)

    def test_degerlendirme_ozellikleri(self):
        'Degerlendirme ad ve agirlik ozellikleri verilen degerleri tutar: vize ve 40.'
        d = Degerlendirme('vize', 40)
        self.assertEqual(d.ad, 'vize')
        self.assertEqual(d.agirlik, 40)


class TestOgrenci(unittest.TestCase):
    def test_numara_bir_hane_kabul(self):
        'Ogrenci numarasi tek rakamli 1 kabul edilir ve numara ozelligi 1 olur.'
        self.assertEqual(Ogrenci('1', 'Ali').numara, '1')

    def test_numara_on_hane_kabul(self):
        'Ogrenci numarasi 10 rakamli 1234567890 kabul edilir ve numara ozelligi ayni metin olur.'
        self.assertEqual(Ogrenci('1234567890', 'Ali').numara, '1234567890')

    def test_numara_on_bir_hane_reddedilir(self):
        'Ogrenci numarasi 11 rakamli 12345678901 oldugunda ValueError firlatilir.'
        with self.assertRaises(ValueError):
            Ogrenci('12345678901', 'Ali')

    def test_numara_bos_reddedilir(self):
        'Ogrenci numarasi bos metin oldugunda ValueError firlatilir.'
        with self.assertRaises(ValueError):
            Ogrenci('', 'Ali')

    def test_numara_harf_icerirse_reddedilir(self):
        'Ogrenci numarasi 12a4 gibi rakam olmayan karakter iceriyorsa ValueError firlatilir.'
        with self.assertRaises(ValueError):
            Ogrenci('12a4', 'Ali')

    def test_ogrenci_ad_bos_reddedilir(self):
        'Ogrenci adi bos metin oldugunda ValueError firlatilir, numara 202301 gecerli olsa bile.'
        with self.assertRaises(ValueError):
            Ogrenci('202301', '')

    def test_ogrenci_ozellikleri(self):
        'Ogrenci numara ve ad ozellikleri verilen degerleri tutar: 202301 ve Ayse Kaya.'
        o = Ogrenci('202301', 'Ayse Kaya')
        self.assertEqual(o.numara, '202301')
        self.assertEqual(o.ad, 'Ayse Kaya')


class TestAgirlikliOrtalama(unittest.TestCase):
    def test_agirlikli_hesap(self):
        'Sonuc puan x agirlik toplaminin 100e bolumu: vize 80 (%40) ve final 70 (%60) ile 74.0.'
        deg = [Degerlendirme('vize', 40), Degerlendirme('final', 60)]
        self.assertEqual(agirlikli_ortalama({'vize': 80, 'final': 70}, deg), 74.0)

    def test_agirlik_toplami_100_degilse_hata(self):
        'Agirliklarin toplami 99 ya da 101 oldugunda agirlikli_ortalama ValueError firlatir.'
        with self.assertRaises(ValueError):
            agirlikli_ortalama({'vize': 50}, [Degerlendirme('vize', 40), Degerlendirme('final', 59)])
        with self.assertRaises(ValueError):
            agirlikli_ortalama({'vize': 50}, [Degerlendirme('vize', 40), Degerlendirme('final', 61)])

    def test_eksik_puan_sifir_sayilir(self):
        'Notlarda bulunmayan final puani 0 sayilir: yalniz vize 80 ile sonuc 32.0.'
        deg = [Degerlendirme('vize', 40), Degerlendirme('final', 60)]
        self.assertEqual(agirlikli_ortalama({'vize': 80}, deg), 32.0)

    def test_none_puan_sifir_sayilir(self):
        'Puani None olan final 0 sayilir: vize 80 ve final None ile sonuc 32.0.'
        deg = [Degerlendirme('vize', 40), Degerlendirme('final', 60)]
        self.assertEqual(agirlikli_ortalama({'vize': 80, 'final': None}, deg), 32.0)

    def test_puan_sinirlari_kabul(self):
        'Puan 0 ve 100 kabul edilir: vize 0 final 100 ile 60.0, ikisi 100 ile 100.0.'
        deg = [Degerlendirme('vize', 40), Degerlendirme('final', 60)]
        self.assertEqual(agirlikli_ortalama({'vize': 0, 'final': 100}, deg), 60.0)
        self.assertEqual(agirlikli_ortalama({'vize': 100, 'final': 100}, deg), 100.0)

    def test_puan_eksi_reddedilir(self):
        'Puan -1 oldugunda agirlikli_ortalama ValueError firlatir.'
        deg = [Degerlendirme('vize', 40), Degerlendirme('final', 60)]
        with self.assertRaises(ValueError):
            agirlikli_ortalama({'vize': -1, 'final': 50}, deg)

    def test_puan_yuzun_ustu_reddedilir(self):
        'Puan 101 oldugunda agirlikli_ortalama ValueError firlatir.'
        deg = [Degerlendirme('vize', 40), Degerlendirme('final', 60)]
        with self.assertRaises(ValueError):
            agirlikli_ortalama({'vize': 101, 'final': 50}, deg)

    def test_iki_ondalik_yuvarlanir(self):
        'Sonuc round ile iki ondalige yuvarlanir: vize 33.333 (%40) ile 13.33.'
        deg = [Degerlendirme('vize', 40), Degerlendirme('final', 60)]
        self.assertEqual(agirlikli_ortalama({'vize': 33.333}, deg), 13.33)


class TestHarfNotu(unittest.TestCase):
    def test_esik_degerleri(self):
        'Esikler dahildir: 90 AA, 89.99 BA, 85 BA, 84.99 BB, 80 BB, 79.99 CB, 75 CB, 74.99 CC, 70 CC, 69.99 DC, 65 DC, 64.99 DD, 60 DD, 59.99 FD, 50 FD, 49.99 FF, 0 FF, 100 AA.'
        pairs = [(90, 'AA'), (89.99, 'BA'), (85, 'BA'), (84.99, 'BB'), (80, 'BB'), (79.99, 'CB'),
                 (75, 'CB'), (74.99, 'CC'), (70, 'CC'), (69.99, 'DC'), (65, 'DC'), (64.99, 'DD'),
                 (60, 'DD'), (59.99, 'FD'), (50, 'FD'), (49.99, 'FF'), (0, 'FF'), (100, 'AA')]
        for ort, beklenen in pairs:
            with self.subTest(ortalama=ort):
                self.assertEqual(harf_notu(ort), beklenen)

    def test_final_40_altinda_ff(self):
        'final_notu 40 dan kucukse ortalama ne olursa olsun FF: (95, 39.99) ve (100, 0) FF doner.'
        self.assertEqual(harf_notu(95, 39.99), 'FF')
        self.assertEqual(harf_notu(100, 0), 'FF')

    def test_final_40_ve_ustu_normal(self):
        'final_notu tam 40 ise normal harf uygulanir: (95, 40) AA, (75, 40) CB.'
        self.assertEqual(harf_notu(95, 40), 'AA')
        self.assertEqual(harf_notu(75, 40), 'CB')

    def test_final_verilmezse_normal(self):
        'final_notu verilmez ya da None ise normal harf uygulanir: harf_notu(95) ve harf_notu(95, None) AA.'
        self.assertEqual(harf_notu(95), 'AA')
        self.assertEqual(harf_notu(95, None), 'AA')


class TestSinifKurulus(unittest.TestCase):
    def test_sinif_agirlik_toplami_hata(self):
        'Degerlendirme agirliklari toplami 90 ya da 110 ise Sinif ValueError firlatir.'
        with self.assertRaises(ValueError):
            Sinif([Degerlendirme('vize', 40), Degerlendirme('final', 50)])
        with self.assertRaises(ValueError):
            Sinif([Degerlendirme('vize', 40), Degerlendirme('final', 70)])

    def test_sinif_ayni_ad_hata(self):
        'Iki degerlendirmenin adi ayni ise Sinif ValueError firlatir.'
        with self.assertRaises(ValueError):
            Sinif([Degerlendirme('vize', 50), Degerlendirme('vize', 50)])

    def test_gecerli_sinif_kurulur(self):
        'Agirlik toplami 100 ve adlar farkliysa Sinif hata vermeden kurulur ve ogrenci eklenebilir.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 100)
        self.assertEqual(s.ortalama('202301'), 40.0)


class TestOgrenciEkle(unittest.TestCase):
    def test_ayni_numara_ikinci_kez_hata(self):
        "Sinif.ogrenci_ekle ayni numarali ikinci ogrenci icin ValueError atar; ilk 'Ayse Kaya' ogrenci kalir ve siralama()[0][1] 'Ayse Kaya' olur."
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        with self.assertRaises(ValueError):
            s.ogrenci_ekle(Ogrenci('202301', 'Baska Ad'))
        self.assertEqual(s.siralama()[0][1], 'Ayse Kaya')

    def test_farkli_numara_eklenir(self):
        'Farkli numarali iki ogrenci eklenir: 202302 vize 100 ile ortalama 40.0, 202301 ise 0.0.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.ogrenci_ekle(Ogrenci('202302', 'Veli Demir'))
        s.not_gir('202302', 'vize', 100)
        self.assertEqual(s.ortalama('202302'), 40.0)
        self.assertEqual(s.ortalama('202301'), 0.0)


class TestNotGir(unittest.TestCase):
    def test_not_gir_bilinmeyen_ogrenci_keyerror(self):
        'Olmayan numaraya not girilirse KeyError firlatilir; mevcut ogrencinin ortalamasi 32.0 kalir.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 80)
        with self.assertRaises(KeyError):
            s.not_gir('999', 'vize', 50)
        self.assertEqual(s.ortalama('202301'), 32.0)

    def test_not_gir_bilinmeyen_degerlendirme_keyerror(self):
        'Olmayan degerlendirme adina not girilirse KeyError firlatilir; mevcut ortalama 32.0 kalir.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 80)
        with self.assertRaises(KeyError):
            s.not_gir('202301', 'quiz', 50)
        self.assertEqual(s.ortalama('202301'), 32.0)

    def test_not_sinirlari_kabul(self):
        'Puan 100 ve 0 kabul edilir: vize 100 ile ortalama 40.0, sonra vize 0 ile 0.0.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 100)
        self.assertEqual(s.ortalama('202301'), 40.0)
        s.not_gir('202301', 'vize', 0)
        self.assertEqual(s.ortalama('202301'), 0.0)

    def test_not_eksi_reddedilir(self):
        'Puan -0.5 oldugunda not_gir ValueError firlatir ve onceki ortalama 40.0 korunur.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 100)
        with self.assertRaises(ValueError):
            s.not_gir('202301', 'vize', -0.5)
        self.assertEqual(s.ortalama('202301'), 40.0)

    def test_not_yuzun_ustu_reddedilir(self):
        'Puan 100.5 oldugunda not_gir ValueError firlatir ve onceki ortalama 40.0 korunur.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 100)
        with self.assertRaises(ValueError):
            s.not_gir('202301', 'vize', 100.5)
        self.assertEqual(s.ortalama('202301'), 40.0)

    def test_not_none_reddedilir(self):
        'Puan None oldugunda not_gir ValueError firlatir ve onceki ortalama 40.0 korunur.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 100)
        with self.assertRaises(ValueError):
            s.not_gir('202301', 'vize', None)
        self.assertEqual(s.ortalama('202301'), 40.0)

    def test_tekrar_giris_eskisinin_yerine(self):
        'Ayni ogrenci ve degerlendirmeye ikinci not girilince eski puan yerine gecer: 50 sonra 80 ile ortalama 32.0.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 50)
        s.not_gir('202301', 'vize', 80)
        self.assertEqual(s.ortalama('202301'), 32.0)


class TestSinifHesap(unittest.TestCase):
    def test_ortalama_agirlikli(self):
        'ortalama numara icin agirlikli ortalamayi doner: vize 80, final 70 ile 74.0.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 80)
        s.not_gir('202301', 'final', 70)
        self.assertEqual(s.ortalama('202301'), 74.0)

    def test_bilinmeyen_ogrenci_ortalama_keyerror(self):
        'ortalama icin olmayan ogrenci numarasi KeyError firlatir; mevcut ogrenci 32.0 ortalamasini korur.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 80)
        with self.assertRaises(KeyError):
            s.ortalama('999')
        self.assertEqual(s.ortalama('202301'), 32.0)

    def test_bilinmeyen_ogrenci_harf_keyerror(self):
        'harf icin olmayan ogrenci numarasi KeyError firlatir; mevcut ogrenci 32.0 ortalamasini korur.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 80)
        with self.assertRaises(KeyError):
            s.harf('999')
        self.assertEqual(s.ortalama('202301'), 32.0)

    def test_final_yoksa_normal_harf(self):
        'Adi final olan degerlendirme yoksa harf normal uygulanir: vize 100 (%60) ile ortalama 60, harf DD.'
        s = Sinif([Degerlendirme('vize', 60), Degerlendirme('odev', 40)])
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 100)
        self.assertEqual(s.harf('202301'), 'DD')

    def test_final_girilmemisse_ff(self):
        'final degerlendirmesi var ama ogrenci icin girilmemisse final 0 sayilir: vize 100 ile ortalama 60 olsa da harf FF.'
        s = final_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 100)
        self.assertEqual(s.ortalama('202301'), 60.0)
        self.assertEqual(s.harf('202301'), 'FF')

    def test_final_40_ve_ustu_normal_harf(self):
        'final puani 40 ise normal harf uygulanir: vize 100 ve final 40 ile ortalama 76, harf CB.'
        s = final_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 100)
        s.not_gir('202301', 'final', 40)
        self.assertEqual(s.harf('202301'), 'CB')

    def test_final_40_altinda_ff_harf(self):
        'final puani 39 ise harf FF: vize 100 ve final 39 ile ortalama 75.6 olsa da FF.'
        s = final_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 100)
        s.not_gir('202301', 'final', 39)
        self.assertEqual(s.ortalama('202301'), 75.6)
        self.assertEqual(s.harf('202301'), 'FF')

    def test_final_adi_tam_final_olmali(self):
        'Yalniz adi tam olarak final olan degerlendirme ozel islem gorur: Final adli degerlendirmede harf normal, ortalama 58 icin FD.'
        s = Sinif([Degerlendirme('vize', 40), Degerlendirme('Final', 60)])
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 100)
        s.not_gir('202301', 'Final', 30)
        self.assertEqual(s.ortalama('202301'), 58.0)
        self.assertEqual(s.harf('202301'), 'FD')


class TestSiralama(unittest.TestCase):
    def test_ortalamaya_gore_azalan(self):
        'siralama ortalamaya gore buyukten kucuge siralar; satirlar (numara, ad, ortalama, harf) tuple dir.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.ogrenci_ekle(Ogrenci('202302', 'Veli Demir'))
        s.ogrenci_ekle(Ogrenci('202303', 'Can Yildiz'))
        for no, v, f in [('202301', 50, 50), ('202302', 100, 100), ('202303', 80, 80)]:
            s.not_gir(no, 'vize', v)
            s.not_gir(no, 'final', f)
        self.assertEqual(s.siralama(), [
            ('202302', 'Veli Demir', 100.0, 'AA'),
            ('202303', 'Can Yildiz', 80.0, 'BB'),
            ('202301', 'Ayse Kaya', 50.0, 'FD'),
        ])

    def test_esitlikte_numara_sayisal(self):
        'Ortalamalar esitse numara sayisal olarak artan siralanir: 9, 10, 100 sirasinda.'
        s = standart_sinif()
        for no in ['10', '9', '100']:
            s.ogrenci_ekle(Ogrenci(no, 'Ogrenci'))
            s.not_gir(no, 'vize', 70)
            s.not_gir(no, 'final', 70)
        self.assertEqual([r[0] for r in s.siralama()], ['9', '10', '100'])

    def test_bos_sinif_siralama(self):
        'Ogrencisi olmayan sinifin siralama sonucu bos listedir.'
        self.assertEqual(standart_sinif().siralama(), [])

    def test_puansiz_ogrenci_siralamada(self):
        'Hic notu olmayan ogrenci ortalama 0.0 ve harf FF ile listelenir.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        self.assertEqual(s.siralama(), [('202301', 'Ayse Kaya', 0.0, 'FF')])


class TestIstatistik(unittest.TestCase):
    def test_istatistik_degerleri(self):
        'istatistik en_yuksek, en_dusuk ve ortalama doner: puanlar 50, 60, 71 icin 71, 50, 60.33.'
        s = standart_sinif()
        for no, p in [('202301', 50), ('202302', 60), ('202303', 71)]:
            s.ogrenci_ekle(Ogrenci(no, 'Ogrenci'))
            s.not_gir(no, 'vize', p)
        self.assertEqual(s.istatistik('vize'), {'en_yuksek': 71, 'en_dusuk': 50, 'ortalama': 60.33})

    def test_girilmemis_puanlar_dahil_edilmez(self):
        'Yalniz girilmis puanlar hesaplanir: 50, 70 ve girilmemis bir ogrenci icin en_dusuk 50, ortalama 60.0.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'A'))
        s.ogrenci_ekle(Ogrenci('202302', 'B'))
        s.ogrenci_ekle(Ogrenci('202303', 'C'))
        s.not_gir('202301', 'vize', 50)
        s.not_gir('202302', 'vize', 70)
        result = s.istatistik('vize')
        self.assertEqual(result['en_dusuk'], 50)
        self.assertEqual(result['ortalama'], 60.0)

    def test_sifir_puan_girilmis_sayilir(self):
        'Girilmis 0 puani sayilir: puanlar 0 ve 100 icin en_dusuk 0, ortalama 50.0.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'A'))
        s.ogrenci_ekle(Ogrenci('202302', 'B'))
        s.not_gir('202301', 'vize', 0)
        s.not_gir('202302', 'vize', 100)
        result = s.istatistik('vize')
        self.assertEqual(result['en_dusuk'], 0)
        self.assertEqual(result['ortalama'], 50.0)

    def test_istatistik_iki_ondalik(self):
        'istatistik ortalamasi iki ondalige yuvarlanir: puanlar 1, 1, 2 icin ortalama 1.33.'
        s = standart_sinif()
        for no, p in [('202301', 1), ('202302', 1), ('202303', 2)]:
            s.ogrenci_ekle(Ogrenci(no, 'Ogrenci'))
            s.not_gir(no, 'vize', p)
        self.assertEqual(s.istatistik('vize')['ortalama'], 1.33)

    def test_istatistik_bilinmeyen_keyerror(self):
        'Olmayan degerlendirme adi icin istatistik KeyError firlatir.'
        with self.assertRaises(KeyError):
            standart_sinif().istatistik('quiz')

    def test_hic_puan_yoksa_valueerror(self):
        'Degerlendirmeye hic puan girilmemisse istatistik ValueError firlatir.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'A'))
        with self.assertRaises(ValueError):
            s.istatistik('vize')


class TestRapor(unittest.TestCase):
    def test_tek_ogrenci_metni(self):
        'Tek ogrenci vize 80 final 92.5 ile metin tam olarak 1. 202301 Ayse Kaya 87.50 BA ve Sınıf ortalaması: 87.50 satirlaridir.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 80)
        s.not_gir('202301', 'final', 92.5)
        self.assertEqual(rapor_metni(s), '1. 202301 Ayse Kaya 87.50 BA' + NL + 'Sınıf ortalaması: 87.50')

    def test_iki_ogrenci_metni(self):
        'Iki ogrenci 87.5 BA ve 50 FD icin metin 1. 202301 Ayse Kaya 87.50 BA, 2. 202302 Veli Demir 50.00 FD ve Sınıf ortalaması: 68.75 satirlaridir.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.ogrenci_ekle(Ogrenci('202302', 'Veli Demir'))
        s.not_gir('202301', 'vize', 80)
        s.not_gir('202301', 'final', 92.5)
        s.not_gir('202302', 'vize', 50)
        s.not_gir('202302', 'final', 50)
        expected = NL.join(['1. 202301 Ayse Kaya 87.50 BA', '2. 202302 Veli Demir 50.00 FD', 'Sınıf ortalaması: 68.75'])
        self.assertEqual(rapor_metni(s), expected)

    def test_sinif_ortalamasi_formati(self):
        'Satirlar siralama sirasiyla yazilir (77 CB, sonra esit 70 CC ler numaraya gore) ve Sınıf ortalaması: 72.33 olur.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.ogrenci_ekle(Ogrenci('202302', 'Veli Demir'))
        s.ogrenci_ekle(Ogrenci('202303', 'Can Yildiz'))
        for no, v, f in [('202301', 70, 70), ('202302', 70, 70), ('202303', 80, 75)]:
            s.not_gir(no, 'vize', v)
            s.not_gir(no, 'final', f)
        expected = NL.join([
            '1. 202303 Can Yildiz 77.00 CB',
            '2. 202301 Ayse Kaya 70.00 CC',
            '3. 202302 Veli Demir 70.00 CC',
            'Sınıf ortalaması: 72.33',
        ])
        self.assertEqual(rapor_metni(s), expected)

    def test_sinif_ortalamasi_ham_ortalamadan(self):
        "Vize agirligi 100 olan Sinif'a puanlar 69.998, 70.007, 70.009 girilir; rapor_metni son satiri tam olarak 'Sınıf ortalaması: 70.00' olmali (ham ortalamalarin ortalamasi)."
        s = Sinif([Degerlendirme('vize', 100)])
        for no, p in [('1', 69.998), ('2', 70.007), ('3', 70.009)]:
            s.ogrenci_ekle(Ogrenci(no, 'Ogrenci'))
            s.not_gir(no, 'vize', p)
        self.assertEqual(rapor_metni(s).split(NL)[-1], 'Sınıf ortalaması: 70.00')

    def test_bos_sinif_metni(self):
        'Ogrencisi olmayan sinif icin rapor_metni tam olarak Sınıfta öğrenci yok. doner.'
        self.assertEqual(rapor_metni(standart_sinif()), 'Sınıfta öğrenci yok.')

    def test_sonda_satir_sonu_yok(self):
        'Rapor metni satir sonu karakteri ile bitmez ve son satir Sınıf ortalaması: 87.50 satiridir.'
        s = standart_sinif()
        s.ogrenci_ekle(Ogrenci('202301', 'Ayse Kaya'))
        s.not_gir('202301', 'vize', 80)
        s.not_gir('202301', 'final', 92.5)
        text = rapor_metni(s)
        self.assertFalse(text.endswith(NL))
        self.assertEqual(text.split(NL)[-1], 'Sınıf ortalaması: 87.50')


if __name__ == '__main__':
    unittest.main()
