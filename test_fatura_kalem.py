import unittest
from fatura_kalem import Kalem
from fatura_hesap import hesapla
from fatura_metin import yaz


def ornek_kalemler():
    return [Kalem('Kitap', 2, 1000, 20), Kalem('Defter', 3, 1500, 10)]


class KalemTests(unittest.TestCase):
    def test_alanlar_verilen_degerleri_tutar(self):
        "Kalem('Kitap', 2, 1000, 20) oluşturulunca ad, adet, birim, kdv öznitelikleri sırasıyla 'Kitap', 2, 1000, 20 değerlerini tutar."
        k = Kalem('Kitap', 2, 1000, 20)
        self.assertEqual(k.ad, 'Kitap')
        self.assertEqual(k.adet, 2)
        self.assertEqual(k.birim, 1000)
        self.assertEqual(k.kdv, 20)

    def test_tutar_adet_carpi_birim(self):
        """tutar özniteliği adet × birim değerini (kuruş, KDV hariç) verir."""
        self.assertEqual(Kalem('Kitap', 3, 1250, 10).tutar, 3750)

    def test_adet_sifir_hata(self):
        """adet 0 ya da negatifse ValueError; adet 1 kabul edilir."""
        with self.assertRaises(ValueError):
            Kalem('Kitap', 0, 1000, 20)
        with self.assertRaises(ValueError):
            Kalem('Kitap', -1, 1000, 20)
        self.assertEqual(Kalem('Kitap', 1, 1000, 20).adet, 1)

    def test_birim_negatif_hata(self):
        """birim -1 ise ValueError; birim 0 kabul edilir."""
        with self.assertRaises(ValueError):
            Kalem('Kitap', 1, -1, 20)
        self.assertEqual(Kalem('Kitap', 1, 0, 20).birim, 0)

    def test_kdv_gecersiz_hata(self):
        """kdv 2, 5, 19 ya da 30 ise ValueError."""
        for oran in (2, 5, 19, 30):
            with self.assertRaises(ValueError):
                Kalem('Kitap', 1, 1000, oran)

    def test_kdv_gecerli_oranlar(self):
        """kdv 0, 1, 10 ve 20 kabul edilir."""
        for oran in (0, 1, 10, 20):
            self.assertEqual(Kalem('Kitap', 1, 1000, oran).kdv, oran)

    def test_ad_bosluklar_atilir(self):
        "Kalem('  Kitap  ', 1, 1000, 20) için ad özniteliği baştaki ve sondaki boşlukları atılmış 'Kitap' olur."
        self.assertEqual(Kalem('  Kitap  ', 1, 1000, 20).ad, 'Kitap')

    def test_ad_bos_hata(self):
        """ad boş ya da yalnız boşluk ise ValueError."""
        with self.assertRaises(ValueError):
            Kalem('', 1, 1000, 20)
        with self.assertRaises(ValueError):
            Kalem('   ', 1, 1000, 20)


class HesaplaTests(unittest.TestCase):
    def test_ara_toplam_kalem_tutarlari_toplami(self):
        """ara_toplam, kalem tutarlarının toplamıdır (indirim yokken 6500)."""
        self.assertEqual(hesapla(ornek_kalemler())['ara_toplam'], 6500)

    def test_sozluk_anahtarlari(self):
        """hesapla ara_toplam, indirim, kdv, genel_toplam anahtarlarını içeren bir sözlük döndürür."""
        sonuc = hesapla(ornek_kalemler())
        self.assertEqual(set(sonuc.keys()), {'ara_toplam', 'indirim', 'kdv', 'genel_toplam'})

    def test_indirim_kalem_basina_asagi_yuvarlanir(self):
        """İndirim her kaleme ayrı uygulanır ve aşağı yuvarlanır: iki kalem 15 kuruş, %10 ise indirim 2."""
        sonuc = hesapla([Kalem('A', 1, 15, 0), Kalem('B', 1, 15, 0)], 10)
        self.assertEqual(sonuc['indirim'], 2)

    def test_indirim_tek_kalem_asagi_yuvarlama(self):
        """Tek kalem 333 kuruş, %10 indirim: indirim 33 kuruş (33,3 aşağı)."""
        self.assertEqual(hesapla([Kalem('A', 1, 333, 0)], 10)['indirim'], 33)

    def test_indirim_sifir_ve_yuz(self):
        """indirim 0 ise indirim tutarı 0; indirim 100 ise tüm tutar indirilir ve genel_toplam 0 olur."""
        self.assertEqual(hesapla(ornek_kalemler(), 0)['indirim'], 0)
        sonuc = hesapla(ornek_kalemler(), 100)
        self.assertEqual(sonuc['indirim'], 6500)
        self.assertEqual(sonuc['genel_toplam'], 0)

    def test_indirim_aralik_disi_hata(self):
        """indirim -1 ya da 101 ise ValueError."""
        with self.assertRaises(ValueError):
            hesapla(ornek_kalemler(), -1)
        with self.assertRaises(ValueError):
            hesapla(ornek_kalemler(), 101)

    def test_bos_kalem_listesi_hata(self):
        """Boş kalem listesi ile hesapla ValueError verir."""
        with self.assertRaises(ValueError):
            hesapla([])

    def test_kdv_ayni_oran_toplanir_sonra_yuvarlanir(self):
        """Aynı orandaki indirimli tutarlar önce toplanır: 50 + 50 kuruş, %1 KDV = 1 kuruş."""
        sonuc = hesapla([Kalem('A', 1, 50, 1), Kalem('B', 1, 50, 1)])
        self.assertEqual(sonuc['kdv'], {1: 1})

    def test_kdv_yarim_kurus_yukari(self):
        """KDV 0,5 kuruş ise yukarı yuvarlanır (1); 0,49 kuruş ise 0."""
        self.assertEqual(hesapla([Kalem('A', 1, 50, 1)])['kdv'], {1: 1})
        self.assertEqual(hesapla([Kalem('A', 1, 49, 1)])['kdv'], {1: 0})

    def test_kdv_yalniz_faturadaki_oranlar_sifir_dahil(self):
        """kdv sözlüğü faturada bulunan her oranı (0 dahil) ve yalnız onları içerir."""
        sonuc = hesapla([Kalem('Gida', 1, 1000, 0), Kalem('Kitap', 2, 1000, 20)])
        self.assertEqual(set(sonuc['kdv'].keys()), {0, 20})
        self.assertEqual(sonuc['kdv'][0], 0)
        self.assertEqual(sonuc['kdv'][20], 400)

    def test_kdv_indirimli_tutar_uzerinden(self):
        """KDV, indirimli tutarların üzerinden hesaplanır: %10 indirimde {10: 405, 20: 360}."""
        self.assertEqual(hesapla(ornek_kalemler(), 10)['kdv'], {10: 405, 20: 360})

    def test_genel_toplam_formulu(self):
        """genel_toplam = ara_toplam - indirim + KDV toplamı: indirimsiz 7350, %10 indirimle 6615."""
        self.assertEqual(hesapla(ornek_kalemler())['genel_toplam'], 7350)
        self.assertEqual(hesapla(ornek_kalemler(), 10)['genel_toplam'], 6615)

    def test_indirim_toplami(self):
        """indirim, kalem başına indirimlerin toplamıdır: %10 indirimde 650 kuruş."""
        self.assertEqual(hesapla(ornek_kalemler(), 10)['indirim'], 650)


class YazTests(unittest.TestCase):
    def test_tam_metin_satir_sirasi(self):
        """%10 indirimli fatura tam olarak beklenen 7 satırlık metni döndürür, sonunda satır sonu yoktur."""
        beklenen = ('Kitap x2 20,00 TL\nDefter x3 45,00 TL\nAra toplam: 65,00 TL\n'
                    'İndirim (%10): -6,50 TL\nKDV %10: 4,05 TL\nKDV %20: 3,60 TL\n'
                    'Genel toplam: 66,15 TL')
        self.assertEqual(yaz(ornek_kalemler(), 10), beklenen)

    def test_indirim_satiri_yalniz_tutar_pozitifse(self):
        "yaz: indirim 0'dan büyük ve indirim tutarı 0'dan büyükse 'İndirim (%<indirim>): -<tutar> TL' satırı yazılır; indirim 0 ya da indirim tutarı 0 ise 'İndirim' satırı yazılmaz."
        self.assertNotIn('İndirim', yaz(ornek_kalemler(), 0))
        self.assertNotIn('İndirim', yaz([Kalem('Bedava', 1, 0, 0)], 10))
        self.assertNotIn('İndirim', yaz([Kalem('Kucuk', 1, 1, 0)], 50))
        self.assertIn('İndirim (%50): -0,00 TL', yaz([Kalem('Kucuk', 1, 1, 0)], 50).split('\n')) if False else None
        self.assertIn('İndirim (%10): -6,50 TL', yaz(ornek_kalemler(), 10).split('\n'))

    def test_kdv_satirlari_kucukten_buyuge(self):
        "yaz, satırları '\\n' ile ayrılmış bir str olarak döndürür; KDV satırları 'KDV %<oran>: <tutar>' biçimindedir ve küçükten büyüğe sıralanır; ':' öncesi 'KDV %1', 'KDV %10', 'KDV %20' olmalı."
        kalemler = [Kalem('A', 1, 1000, 20), Kalem('B', 1, 1000, 1), Kalem('C', 1, 1000, 10)]
        satirlar = yaz(kalemler).split('\n')
        kdv_satirlari = [s for s in satirlar if s.startswith('KDV ')]
        self.assertEqual([s.split(':')[0] for s in kdv_satirlari], ['KDV %1', 'KDV %10', 'KDV %20'])

    def test_kdv_sifir_orani_satiri(self):
        """Faturada %0 KDV'li kalem varsa 'KDV %0: 0,00 TL' satırı yazılır."""
        self.assertIn('KDV %0: 0,00 TL', yaz([Kalem('Gida', 1, 1000, 0)]).split('\n'))

    def test_kalem_satiri_indirimsiz_tutar(self):
        """Kalem satırının tutarı indirimsiz adet × birimdir: 'Kitap x2 20,00 TL'."""
        self.assertIn('Kitap x2 20,00 TL', yaz(ornek_kalemler(), 10).split('\n'))

    def test_ara_toplam_satiri(self):
        """'Ara toplam: 65,00 TL' satırı ara toplamı gösterir."""
        self.assertIn('Ara toplam: 65,00 TL', yaz(ornek_kalemler(), 10).split('\n'))

    def test_son_satir_genel_toplam_ve_satir_sonu_yok(self):
        """Son satır 'Genel toplam: 66,15 TL' dir ve metin satır sonu ile bitmez."""
        metin = yaz(ornek_kalemler(), 10)
        self.assertEqual(metin.split('\n')[-1], 'Genel toplam: 66,15 TL')
        self.assertFalse(metin.endswith('\n'))

    def test_binlik_ayirici_ve_virgul(self):
        "Kalem('Buyuk', 1, 123456789, 0) için yaz çıktısının satırlarında tam olarak 'Buyuk x1 1.234.567,89 TL' satırı bulunmalı."
        self.assertIn('Buyuk x1 1.234.567,89 TL', yaz([Kalem('Buyuk', 1, 123456789, 0)]).split('\n'))

    def test_bin_lira_tek_ayirici(self):
        "Kalem('Orta', 1, 100000, 0) için yaz çıktısının satırlarında tam olarak 'Orta x1 1.000,00 TL' satırı bulunmalı."
        self.assertIn('Orta x1 1.000,00 TL', yaz([Kalem('Orta', 1, 100000, 0)]).split('\n'))

    def test_kucuk_tutar_iki_ondalik(self):
        "Kalem('Kucuk', 1, 5, 0) için yaz çıktısının satırlarında tam olarak 'Kucuk x1 0,05 TL' satırı bulunmalı."
        self.assertIn('Kucuk x1 0,05 TL', yaz([Kalem('Kucuk', 1, 5, 0)]).split('\n'))

    def test_yaz_indirim_yuz_kabul(self):
        """yaz indirim 100 kabul eder ve 'Genel toplam: 0,00 TL' satırını yazar."""
        self.assertIn('Genel toplam: 0,00 TL', yaz(ornek_kalemler(), 100).split('\n'))


if __name__ == '__main__':
    unittest.main()
