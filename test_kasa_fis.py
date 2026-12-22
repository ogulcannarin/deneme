import unittest
from kasa_fis import Fis
from program_runner import run_program


class FisTests(unittest.TestCase):
    def test_yeni_urun_satir_acar(self):
        """Yeni ürün tek satır olur: adet verilmezse 1, tutar birim fiyat; satirlar [(ad, adet, tutar_kurus)] döner."""
        f = Fis()
        f.ekle('Kola', 1000)
        self.assertEqual(f.satirlar(), [('Kola', 1, 1000)])

    def test_ayni_urun_adet_artar(self):
        """Aynı ad (büyük/küçük harf önemsiz) aynı birim fiyatla eklenirse yeni satır açılmaz, adet toplanır: 1+2 adet, tutar 3000."""
        f = Fis()
        f.ekle('Kola', 1000)
        f.ekle('kola', 1000, 2)
        self.assertEqual(f.satirlar(), [('Kola', 3, 3000)])

    def test_ilk_yazim_korunur(self):
        """Ürün adı ilk eklendiği yazımla satirlar içinde görünür; sonraki farklı harfli eklemeler adı değiştirmez."""
        f = Fis()
        f.ekle('Ayran', 500)
        f.ekle('AYRAN', 500)
        self.assertEqual(f.satirlar(), [('Ayran', 2, 1000)])

    def test_ekleme_sirasi(self):
        """satirlar ürünleri ilk eklenme sırasına göre listeler; A-B-A eklemesinde A önce gelir."""
        f = Fis()
        f.ekle('A', 100)
        f.ekle('B', 200)
        f.ekle('a', 100)
        self.assertEqual(f.satirlar(), [('A', 2, 200), ('B', 1, 200)])

    def test_farkli_fiyat_hata(self):
        """Aynı ad (harf önemsiz) farklı birim fiyatla eklenirse ValueError fırlatılır."""
        f = Fis()
        f.ekle('Kola', 1000)
        with self.assertRaises(ValueError):
            f.ekle('KOLA', 1100)

    def test_farkli_fiyat_fis_degismez(self):
        """Farklı fiyatla ekleme hatası fişi değiştirmez: satirlar eski haliyle kalır."""
        f = Fis()
        f.ekle('Kola', 1000)
        with self.assertRaises(ValueError):
            f.ekle('kola', 1100)
        self.assertEqual(f.satirlar(), [('Kola', 1, 1000)])

    def test_bos_ad_hata(self):
        """Boş ad ile ekleme ValueError fırlatır."""
        f = Fis()
        with self.assertRaises(ValueError):
            f.ekle('', 1000)

    def test_fiyat_sifir_hata(self):
        """Birim fiyat 0 ise ValueError fırlatılır."""
        f = Fis()
        with self.assertRaises(ValueError):
            f.ekle('Su', 0)

    def test_fiyat_bir_kurus_kabul(self):
        """Birim fiyat 1 kuruş kabul edilir ve tutar 1 olur."""
        f = Fis()
        f.ekle('Su', 1)
        self.assertEqual(f.satirlar(), [('Su', 1, 1)])

    def test_fiyat_negatif_hata(self):
        """Negatif birim fiyat ValueError fırlatır."""
        f = Fis()
        with self.assertRaises(ValueError):
            f.ekle('Su', -1)

    def test_fiyat_ondalik_hata(self):
        """Birim fiyat tam sayı değilse (12.5) ValueError fırlatılır."""
        f = Fis()
        with self.assertRaises(ValueError):
            f.ekle('Su', 12.5)

    def test_adet_sifir_hata(self):
        """Adet 0 ise ValueError fırlatılır."""
        f = Fis()
        with self.assertRaises(ValueError):
            f.ekle('Su', 100, 0)

    def test_adet_negatif_hata(self):
        """Negatif adet ValueError fırlatır."""
        f = Fis()
        with self.assertRaises(ValueError):
            f.ekle('Su', 100, -2)

    def test_cikar_tamamen(self):
        """cikar ürünün tüm satırını çıkarır; diğer satırlar sırasıyla kalır."""
        f = Fis()
        f.ekle('Kola', 1000, 2)
        f.ekle('Ayran', 500)
        f.cikar('Kola')
        self.assertEqual(f.satirlar(), [('Ayran', 1, 500)])

    def test_cikar_buyuk_kucuk_harf(self):
        """cikar ad harf büyüklüğü farklı yazılsa da satırı çıkarır."""
        f = Fis()
        f.ekle('Kola', 1000, 2)
        f.cikar('kola')
        self.assertEqual(f.satirlar(), [])

    def test_cikar_yok_keyerror(self):
        """Fişte olmayan ürünü cikar ile çıkarmak KeyError fırlatır."""
        f = Fis()
        f.ekle('Kola', 1000)
        with self.assertRaises(KeyError):
            f.cikar('Ayran')

    def test_indirim_sinirlar(self):
        """İndirim 0 ve 100 kabul edilir: %0 toplamı değiştirmez, %100 toplamı 0 yapar."""
        f = Fis()
        f.ekle('Kola', 1000)
        f.indirim(0)
        self.assertEqual(f.toplam(), 1000)
        f.indirim(100)
        self.assertEqual(f.toplam(), 0)

    def test_indirim_101_hata(self):
        """İndirim 101 ise ValueError fırlatılır."""
        f = Fis()
        with self.assertRaises(ValueError):
            f.indirim(101)

    def test_indirim_negatif_hata(self):
        """Negatif indirim (-1) ValueError fırlatır."""
        f = Fis()
        with self.assertRaises(ValueError):
            f.indirim(-1)

    def test_indirim_tam_sayi_degil_hata(self):
        """Tam sayı olmayan indirim (10.5) ValueError fırlatır."""
        f = Fis()
        with self.assertRaises(ValueError):
            f.indirim(10.5)

    def test_indirim_ustune_binmez(self):
        """Yeni indirim eskisinin yerine geçer: önce %50, sonra %10 ise toplam 900 olur."""
        f = Fis()
        f.ekle('Kola', 1000)
        f.indirim(50)
        f.indirim(10)
        self.assertEqual(f.toplam(), 900)

    def test_toplam_asagi_yuvarlama(self):
        """İndirim tutarı aşağı yuvarlanır: 999 kuruşta %10 indirim 99, toplam 900."""
        f = Fis()
        f.ekle('X', 999)
        f.indirim(10)
        self.assertEqual(f.toplam(), 900)

    def test_toplam_indirimsiz(self):
        """İndirimsiz toplam satır tutarlarının toplamıdır: 2 x 1000 = 2000."""
        f = Fis()
        f.ekle('Kola', 1000, 2)
        self.assertEqual(f.toplam(), 2000)

    def test_toplam_karma_indirim(self):
        """Birden çok ürünün toplamına %20 indirim: 750+1999=2749, indirim 549, toplam 2200."""
        f = Fis()
        f.ekle('A', 250, 3)
        f.ekle('B', 1999)
        f.indirim(20)
        self.assertEqual(f.toplam(), 2200)


class ProgramTests(unittest.TestCase):
    def test_ekle_satir_gosterir(self):
        """ekle kola 12.50 sonrası ekranda 'kola x1 = 12.50' satırı görünür."""
        run_program(self, 'kasa.py', stdin='ekle kola 12.50\ncik\n', shows=['kola x1 = 12.50'])

    def test_ekle_virgul_ve_lira(self):
        """Fiyat 12,50 ve 12 (lira) biçiminde kabul edilir: 'cay x1 = 12.50' ve 'su x1 = 12.00' gösterilir."""
        run_program(self, 'kasa.py', stdin='ekle cay 12,50\nekle su 12\ncik\n', shows=['cay x1 = 12.50', 'su x1 = 12.00'])

    def test_ekle_cok_kelimeli_ad(self):
        """Ürün adı birden çok kelime olabilir: 'ekle tost büyük 45.00 2' satırı 'tost büyük x2 = 90.00' gösterir."""
        run_program(self, 'kasa.py', stdin='ekle tost büyük 45.00 2\ncik\n', shows=['tost büyük x2 = 90.00'])

    def test_ekle_son_sayi_adet(self):
        """ekle kola 2 10: son sayı tam sayı ve öncesi geçerli fiyatsa adettir; 'kola x10 = 20.00' gösterilir."""
        run_program(self, 'kasa.py', stdin='ekle kola 2 10\ncik\n', shows=['kola x10 = 20.00'])

    def test_ekle_tek_sayi_fiyat(self):
        """ekle kola 10: tek sayı fiyattır, adet 1; 'kola x1 = 10.00' gösterilir."""
        run_program(self, 'kasa.py', stdin='ekle kola 10\ncik\n', shows=['kola x1 = 10.00'])

    def test_ekle_kurus_bir(self):
        """ekle su 0.01 satırı 'su x1 = 0.01' olarak iki ondalıkla gösterilir."""
        run_program(self, 'kasa.py', stdin='ekle su 0.01\ncik\n', shows=['su x1 = 0.01'])

    def test_ayni_urun_adet_toplanir(self):
        """Aynı ürün (harf önemsiz) aynı fiyatla tekrar eklenince adet toplanır: 'kola x4 = 50.00' gösterilir."""
        run_program(self, 'kasa.py', stdin='ekle kola 12.50\nekle KOLA 12.50 3\ncik\n', shows=['kola x4 = 50.00'])

    def test_fiyat_hatali_hata(self):
        """Fiyat sayı değilse 'hata: ' ile başlayan satır gösterilir ve Traceback görünmez."""
        run_program(self, 'kasa.py', stdin='ekle kola abc\ncik\n', shows=['hata: '], hides=['Traceback'])

    def test_ekle_sifir_fiyat_hata(self):
        """Fiyat 0 ise 'hata: ' satırı gösterilir."""
        run_program(self, 'kasa.py', stdin='ekle kola 0\ncik\n', shows=['hata: '])

    def test_ekle_adet_sifir_hata(self):
        """ekle kola 1 0: adet 0 ise 'hata: ' satırı gösterilir."""
        run_program(self, 'kasa.py', stdin='ekle kola 1 0\ncik\n', shows=['hata: '])

    def test_farkli_fiyat_hata_programi(self):
        """Aynı ürün farklı fiyatla eklenirse 'hata: ' gösterilir ve fiş eski haliyle kalır (toplam: 12.50)."""
        run_program(self, 'kasa.py', stdin='ekle kola 12.50\nekle kola 13.00\nfis\ncik\n', shows=['hata: ', 'toplam: 12.50'])

    def test_cikar_gosterir(self):
        """cikar kola fişteki ürünü çıkarır ve 'çıkarıldı: kola' gösterir."""
        run_program(self, 'kasa.py', stdin='ekle kola 12.50\ncikar kola\ncik\n', shows=['çıkarıldı: kola'])

    def test_cikar_buyuk_kucuk_harf_programi(self):
        """cikar harf büyüklüğünden bağımsız çalışır ve fişteki yazımla 'çıkarıldı: Kola' gösterir."""
        run_program(self, 'kasa.py', stdin='ekle Kola 12.50\ncikar kola\ncik\n', shows=['çıkarıldı: Kola'])

    def test_cikar_cok_kelime(self):
        """Birden çok kelimeli ad çıkarılır: 'çıkarıldı: tost büyük' gösterilir."""
        run_program(self, 'kasa.py', stdin='ekle tost büyük 45.00\ncikar tost büyük\ncik\n', shows=['çıkarıldı: tost büyük'])

    def test_cikar_yok_hata(self):
        """Fişte olmayan ürünü cikar 'hata: ürün fişte yok' gösterir."""
        run_program(self, 'kasa.py', stdin='cikar yok\ncik\n', shows=['hata: ürün fişte yok'])

    def test_indirim_gosterir(self):
        """indirim 10 'indirim: %10' gösterir."""
        run_program(self, 'kasa.py', stdin='indirim 10\ncik\n', shows=['indirim: %10'])

    def test_indirim_101_hata_programi(self):
        """indirim 101 'hata: ' ile başlayan satır gösterir ve Traceback görünmez."""
        run_program(self, 'kasa.py', stdin='indirim 101\ncik\n', shows=['hata: '], hides=['Traceback'])

    def test_fis_listesi_indirimli(self):
        """fis her ürünü 'ad xadet = tutar' olarak, sonra 'indirim: -3.00' ve 'toplam: 27.00' satırlarını gösterir."""
        run_program(self, 'kasa.py', stdin='ekle kola 12.50 2\nekle çay 5\nindirim 10\nfis\ncik\n', shows=['kola x2 = 25.00', 'çay x1 = 5.00', 'indirim: -3.00', 'toplam: 27.00'])

    def test_fis_indirimsiz(self):
        """İndirim yoksa fis 'indirim:' satırı göstermez ve 'toplam: 12.50' yazar."""
        run_program(self, 'kasa.py', stdin='ekle kola 12.50\nfis\ncik\n', shows=['toplam: 12.50'], hides=['indirim:'])

    def test_bos_fis(self):
        """Fiş boşken fis yalnız 'Fiş boş.' gösterir."""
        run_program(self, 'kasa.py', stdin='fis\ncik\n', shows=['Fiş boş.'])

    def test_ode_yetersiz(self):
        """Verilen tutar toplamdan azsa 'hata: yetersiz tutar' gösterilir ve fiş değişmez (toplam: 12.50)."""
        run_program(self, 'kasa.py', stdin='ekle kola 12.50\node 10\nfis\ncik\n', shows=['hata: yetersiz tutar', 'toplam: 12.50'])

    def test_ode_para_ustu_yeni_fis(self):
        """ode 12.50, toplam 10.00 iken 'para üstü: 2.50' (verilen eksi toplam) gösterir ve yeni boş fiş başlatır."""
        run_program(self, 'kasa.py', stdin='ekle kola 10\node 12.50\nfis\ncik\n', shows=['para üstü: 2.50', 'Fiş boş.'], hides=['toplam:'])

    def test_ode_tam_tutar(self):
        """Verilen tutar toplamla eşitse kabul edilir: 'para üstü: 0.00' gösterilir ve yeni fiş boş olur."""
        run_program(self, 'kasa.py', stdin='ekle kola 12.50\node 12.50\nfis\ncik\n', shows=['para üstü: 0.00', 'Fiş boş.'])

    def test_yeni_fis_indirimsiz(self):
        """Ödemeden sonra başlayan yeni fişte önceki indirim yoktur: fis 'indirim:' satırı göstermez."""
        run_program(self, 'kasa.py', stdin='ekle kola 10\nindirim 10\node 9.00\nekle su 2\nfis\ncik\n', shows=['toplam: 2.00'], hides=['indirim: -'])

    def test_ode_bicimleri(self):
        """ode tutarı 12,50 ve 12 (lira) biçiminde kabul edilir: 'para üstü: 0.50' ve 'para üstü: 0.00' gösterilir."""
        run_program(self, 'kasa.py', stdin='ekle kola 12\node 12,50\nekle su 3\node 3.00\ncik\n', shows=['para üstü: 0.50', 'para üstü: 0.00'])

    def test_ode_bos_fis(self):
        """Fiş boşken ode 5 'hata: fiş boş' gösterir."""
        run_program(self, 'kasa.py', stdin='ode 5\ncik\n', shows=['hata: fiş boş'])

    def test_ode_bos_fis_sifir(self):
        """Fiş boşken ode 0 önce boş fiş kontrolüyle 'hata: fiş boş' gösterir."""
        run_program(self, 'kasa.py', stdin='ode 0\ncik\n', shows=['hata: fiş boş'])

    def test_ode_sifir_hata(self):
        """ode 0 (dolu fişte) 'hata: ' satırı gösterir ve fiş değişmez (toplam: 12.50)."""
        run_program(self, 'kasa.py', stdin='ekle kola 12.50\node 0\nfis\ncik\n', shows=['hata: ', 'toplam: 12.50'])

    def test_ode_negatif_hata(self):
        """ode -5 'hata: ' satırı gösterir ve fiş değişmez."""
        run_program(self, 'kasa.py', stdin='ekle kola 12.50\node -5\nfis\ncik\n', shows=['hata: ', 'kola x1 = 12.50'])

    def test_bilinmeyen_komut(self):
        """Bilinmeyen komut 'hata: ' ile başlayan satır gösterir, Traceback görünmez ve program devam eder."""
        run_program(self, 'kasa.py', stdin='dans\nekle su 2\ncik\n', shows=['hata: ', 'su x1 = 2.00'], hides=['Traceback'])

    def test_hata_sonrasi_devam(self):
        """Eksik argümanlı ekle hatasından sonra program devam eder ve sonraki ekle çalışır."""
        run_program(self, 'kasa.py', stdin='ekle kola 1\nekle\nekle su 2\ncik\n', shows=['hata: ', 'su x1 = 2.00'])

    def test_bos_satir_atlanir(self):
        """Boş satırlar çıktı üretmeden atlanır; sonraki ekle 'kola x1 = 1.00' gösterir."""
        run_program(self, 'kasa.py', stdin='\n   \nekle kola 1\n\ncik\n', shows=['kola x1 = 1.00'], hides=['hata: '])

    def test_cik_kapatir(self):
        """cik programı kapatır: sonrasındaki ekle satırı işlenmez ve 'su x1' gösterilmez."""
        run_program(self, 'kasa.py', stdin='ekle kola 1\ncik\nekle su 2\n', shows=['kola x1 = 1.00'], hides=['su x1'])

    def test_girdi_biter(self):
        """Girdi cik olmadan biterse program kapanır ve ekle satırı gösterilmiş olur."""
        run_program(self, 'kasa.py', stdin='ekle kola 3\n', shows=['kola x1 = 3.00'])


if __name__ == '__main__':
    unittest.main()
