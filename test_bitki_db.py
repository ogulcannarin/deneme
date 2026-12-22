import unittest
import uuid

from bitki_db import BitkiDB
import bitki_db
from program_runner import run_program


def _yol():
    return '/tmp/bitki_' + uuid.uuid4().hex + '.db'


class BitkiDbTests(unittest.TestCase):

    def setUp(self):
        self.db = BitkiDB(_yol())

    def test_olusturma_tablo(self):
        'BitkiDB(yol) yeni bir yolda hata vermeden kurulur ve durum() boş liste döndürür.'
        yol = _yol()
        db = BitkiDB(yol)
        self.assertEqual(db.durum(), [])

    def test_veri_sqlite_dosyasinda(self):
        "ekle('Kaktus', 3, '2024-01-10') ile eklenen bitki, aynı yolla yeni açılan BitkiDB'nin durum() listesinde (ad, tarih) çifti olarak görünmeli."
        yol = _yol()
        db = BitkiDB(yol)
        db.ekle('Kaktus', 3, '2024-01-10')
        yeni = BitkiDB(yol)
        self.assertEqual(yeni.durum(), [('Kaktus', '2024-01-13')])

    def test_bos_veritabani_durum_bos(self):
        'Yeni oluşturulan BitkiDB için durum() boş liste döndürür.'
        self.assertEqual(self.db.durum(), [])

    def test_ekle_sonraki_tarih(self):
        'ekle(Kaktus, 3, 2024-01-10) sonrası durum() tam olarak [(Kaktus, 2024-01-13)] döndürür.'
        self.db.ekle('Kaktus', 3, '2024-01-10')
        self.assertEqual(self.db.durum(), [('Kaktus', '2024-01-13')])

    def test_aralik_siniri_kabul(self):
        "ekle('Bir', 1, '2024-01-10') ve ekle('Yuz', 365, '2024-01-10') kabul edilmeli; durum() (ad, tarih) çiftleri verip ad değerleri 'Bir' ve 'Yuz' olmalı."
        self.db.ekle('Bir', 1, '2024-01-10')
        self.db.ekle('Yuz', 365, '2024-01-10')
        sonuc = dict(self.db.durum())
        self.assertEqual(sonuc['Bir'], '2024-01-11')
        self.assertEqual(sonuc['Yuz'], '2025-01-09')

    def test_aralik_disi_hata(self):
        "ekle('Kaktus', aralik, '2024-01-10'), aralik 0, 366 veya -1 iken ValueError vermeli; bitki eklenmemeli ve durum() boş liste dönmeli."
        for aralik in (0, 366, -1):
            with self.assertRaises(ValueError):
                self.db.ekle('Kaktus', aralik, '2024-01-10')
        self.assertEqual(self.db.durum(), [])

    def test_aralik_tam_sayi_degil_hata(self):
        "ekle('Kaktus', aralik, '2024-01-10'), aralik 2.5 veya '3' (metin) iken ValueError vermeli; bitki eklenmemeli ve durum() boş liste dönmeli."
        with self.assertRaises(ValueError):
            self.db.ekle('Kaktus', 2.5, '2024-01-10')
        with self.assertRaises(ValueError):
            self.db.ekle('Kaktus', '3', '2024-01-10')
        self.assertEqual(self.db.durum(), [])

    def test_bos_ad_hata(self):
        "ekle('', 3, '2024-01-10') boş ad ile ValueError vermeli; kayıt oluşmamalı ve durum() boş liste dönmeli."
        with self.assertRaises(ValueError):
            self.db.ekle('', 3, '2024-01-10')
        self.assertEqual(self.db.durum(), [])

    def test_ayni_ad_hata_buyuk_kucuk(self):
        "ekle('Aloe Vera', 3, '2024-01-10') sonrası ekle('ALOE VERA', 5, '2024-01-01') ValueError vermeli; durum() ilk bitkiyi 'Aloe Vera' adıyla (ad, tarih) çifti olarak göstermeli."
        self.db.ekle('Aloe Vera', 3, '2024-01-10')
        with self.assertRaises(ValueError):
            self.db.ekle('ALOE VERA', 5, '2024-01-01')
        self.assertEqual(self.db.durum(), [('Aloe Vera', '2024-01-13')])

    def test_gecersiz_tarih_ekle_hata(self):
        'Geçersiz tarih (2024-02-30, 2024/01/01, 10-01-2024, 2024-1-5, abc) ekle için ValueError verir.'
        for tarih in ('2024-02-30', '2024/01/01', '10-01-2024', '2024-1-5', 'abc'):
            with self.assertRaises(ValueError):
                self.db.ekle('Kaktus', 3, tarih)
        self.assertEqual(self.db.durum(), [])

    def test_artik_yil_tarihi(self):
        "ekle('Kaktus', 1, '2024-02-29') kabul edilmeli, durum() (ad, tarih) çifti vermeli; ekle('Baska', 1, '2023-02-29') ValueError vermeli."
        self.db.ekle('Kaktus', 1, '2024-02-29')
        self.assertEqual(self.db.durum(), [('Kaktus', '2024-03-01')])
        with self.assertRaises(ValueError):
            self.db.ekle('Baska', 1, '2023-02-29')

    def test_sula_sonraki_tarih(self):
        "ekle('Kaktus', 3, '2024-01-10') sonrası sula('Kaktus', '2024-01-20') hata vermeden kabul edilmeli; durum() (ad, sonraki_tarih) çiftini döndürmeli."
        self.db.ekle('Kaktus', 3, '2024-01-10')
        self.db.sula('Kaktus', '2024-01-20')
        self.assertEqual(self.db.durum(), [('Kaktus', '2024-01-23')])

    def test_sula_ayni_gun_kabul(self):
        "ekle('Kaktus', 3, '2024-01-10') sonrası sula('Kaktus', '2024-01-10') hata vermeden kabul edilmeli; durum() (ad, sonraki_tarih) çifti dönmeli."
        self.db.ekle('Kaktus', 3, '2024-01-10')
        self.db.sula('Kaktus', '2024-01-10')
        self.assertEqual(self.db.durum(), [('Kaktus', '2024-01-13')])

    def test_sula_onceki_tarih_hata(self):
        "ekle('Kaktus', 3, '2024-01-10'), sula('Kaktus', '2024-01-20') sonrası sula('Kaktus', '2024-01-15') ValueError vermeli; gecmis('Kaktus') tarih metinlerinin listesi olmalı."
        self.db.ekle('Kaktus', 3, '2024-01-10')
        self.db.sula('Kaktus', '2024-01-20')
        with self.assertRaises(ValueError):
            self.db.sula('Kaktus', '2024-01-15')
        self.assertEqual(self.db.durum(), [('Kaktus', '2024-01-23')])
        self.assertEqual(self.db.gecmis('Kaktus'), ['2024-01-10', '2024-01-20'])

    def test_sula_eklenme_oncesi_hata(self):
        "ekle('Kaktus', 3, '2024-01-10') sonrası sula('Kaktus', '2024-01-09') ValueError vermeli; gecmis('Kaktus') tarih metinlerinin listesi olarak ['2024-01-10'] dönmeli."
        self.db.ekle('Kaktus', 3, '2024-01-10')
        with self.assertRaises(ValueError):
            self.db.sula('Kaktus', '2024-01-09')
        self.assertEqual(self.db.gecmis('Kaktus'), ['2024-01-10'])

    def test_sula_gecersiz_tarih_hata(self):
        "ekle('Kaktus', 3, '2024-01-10') sonrası sula('Kaktus', '2024-13-01') geçersiz takvim tarihi nedeniyle ValueError vermeli; kayıt değişmemeli."
        self.db.ekle('Kaktus', 3, '2024-01-10')
        with self.assertRaises(ValueError):
            self.db.sula('Kaktus', '2024-13-01')
        self.assertEqual(self.db.durum(), [('Kaktus', '2024-01-13')])

    def test_sula_olmayan_bitki_keyerror(self):
        'Olmayan bitki için sula KeyError verir.'
        with self.assertRaises(KeyError):
            self.db.sula('Yok', '2024-01-20')

    def test_sula_olmayan_bitki_gecersiz_tarih(self):
        'Olmayan bitki ve geçersiz tarih birlikteyse sula önce bitkiyi kontrol eder ve KeyError verir.'
        with self.assertRaises(KeyError):
            self.db.sula('Yok', 'gecersiz')

    def test_buyuk_kucuk_harf_arama(self):
        'Bitki adı büyük/küçük harf farkıyla aranır; durum eklenirken yazılan ad döner.'
        self.db.ekle('Aloe Vera', 3, '2024-01-10')
        self.db.sula('ALOE VERA', '2024-01-20')
        self.assertEqual(self.db.gecmis('aloe vera'), ['2024-01-10', '2024-01-20'])
        self.assertEqual(self.db.durum(), [('Aloe Vera', '2024-01-23')])

    def test_durum_sirali(self):
        'durum sonraki tarihe göre sıralanır: (A, 2024-01-12), (B, 2024-01-15), (C, 2024-01-20).'
        self.db.ekle('C', 10, '2024-01-10')
        self.db.ekle('A', 2, '2024-01-10')
        self.db.ekle('B', 5, '2024-01-10')
        self.assertEqual(self.db.durum(), [('A', '2024-01-12'), ('B', '2024-01-15'), ('C', '2024-01-20')])

    def test_gecmis_eskiden_yeniye(self):
        'gecmis eklenme tarihini de içerir ve tarihleri eskiden yeniye listeler.'
        self.db.ekle('Kaktus', 3, '2024-01-10')
        self.db.sula('Kaktus', '2024-01-20')
        self.db.sula('Kaktus', '2024-02-01')
        self.assertEqual(self.db.gecmis('Kaktus'), ['2024-01-10', '2024-01-20', '2024-02-01'])

    def test_gecmis_olmayan_keyerror(self):
        'Olmayan bitki için gecmis KeyError verir.'
        with self.assertRaises(KeyError):
            self.db.gecmis('Yok')

    def test_sil_gecmisi_de_siler(self):
        'sil bitkiyi ve geçmişini siler; aynı adla yeniden eklenen bitkinin geçmişi yalnız yeni tarihi içerir.'
        self.db.ekle('Kaktus', 3, '2024-01-10')
        self.db.sula('Kaktus', '2024-01-20')
        self.db.sil('Kaktus')
        self.assertEqual(self.db.durum(), [])
        self.db.ekle('Kaktus', 3, '2024-03-01')
        self.assertEqual(self.db.gecmis('Kaktus'), ['2024-03-01'])

    def test_sil_olmayan_keyerror(self):
        'Olmayan bitki için sil KeyError verir.'
        with self.assertRaises(KeyError):
            self.db.sil('Yok')

    def test_sil_diger_bitkileri_korur(self):
        'sil yalnız verilen bitkiyi kaldırır; diğer bitki durum listesinde kalır.'
        self.db.ekle('A', 3, '2024-01-10')
        self.db.ekle('B', 5, '2024-01-10')
        self.db.sil('A')
        self.assertEqual(self.db.durum(), [('B', '2024-01-15')])

    def test_sil_buyuk_kucuk_harf(self):
        'sil bitki adını büyük/küçük harf farkıyla bulur ve siler.'
        self.db.ekle('Aloe Vera', 3, '2024-01-10')
        self.db.sil('ALOE VERA')
        self.assertEqual(self.db.durum(), [])


class BitkiProgramTests(unittest.TestCase):

    def test_ekle_eklendi_yazar(self):
        'ekle Aloe Vera 3 2024-01-10 komutu eklendi: Aloe Vera yazar ve çıkış kodu 0 olur.'
        run_program(self, 'bitki.py', args=['ekle', 'Aloe Vera', '3', '2024-01-10'], shows=['eklendi: Aloe Vera'])

    def test_sula_sonraki_tarihi_yazar(self):
        'sula Kaktus 2024-01-20 satırı sulandı: Kaktus, sonraki: 2024-01-23 yazar.'
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus', '3', '2024-01-10'])
        run_program(self, 'bitki.py', args=['sula', 'Kaktus', '2024-01-20'], shows=['sulandı: Kaktus, sonraki: 2024-01-23'])

    def test_durum_gecikti_ve_sonra(self):
        'durum 2024-01-15 için Aloe Vera: 2 gün gecikti ve Kaktus: 5 gün sonra satırlarını yazar.'
        run_program(self, 'bitki.py', args=['ekle', 'Aloe Vera', '3', '2024-01-10'])
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus', '10', '2024-01-10'])
        run_program(self, 'bitki.py', args=['durum', '2024-01-15'], shows=['Aloe Vera: 2 gün gecikti', 'Kaktus: 5 gün sonra'])

    def test_durum_bugun_satiri(self):
        'durum 2024-01-15 için sonraki tarihi bugün olan Kaktus satırı Kaktus: bugün yazar.'
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus', '5', '2024-01-10'])
        run_program(self, 'bitki.py', args=['durum', '2024-01-15'], shows=['Kaktus: bugün'])

    def test_durum_bitki_yok(self):
        'Hiç bitki yokken durum 2024-01-15 Bitki yok. yazar.'
        run_program(self, 'bitki.py', args=['durum', '2024-01-15'], shows=['Bitki yok.'])

    def test_gecmis_her_tarih_satirda(self):
        'gecmis Kaktus eklenme tarihini ve sulama tarihlerini 2024-01-10 ve 2024-01-20 olarak yazar.'
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus', '3', '2024-01-10'])
        run_program(self, 'bitki.py', args=['sula', 'Kaktus', '2024-01-20'])
        run_program(self, 'bitki.py', args=['gecmis', 'Kaktus'], shows=['2024-01-10', '2024-01-20'])

    def test_sil_siler_ve_durum_bos(self):
        'sil Kaktus silindi: Kaktus yazar ve sonrasında durum 2024-01-15 Bitki yok. yazar.'
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus', '3', '2024-01-10'])
        run_program(self, 'bitki.py', args=['sil', 'Kaktus'], shows=['silindi: Kaktus'])
        run_program(self, 'bitki.py', args=['durum', '2024-01-15'], shows=['Bitki yok.'])

    def test_veri_yeniden_baslatmada_kalir(self):
        'Program kapatılıp yeniden başlatıldığında Aloe Vera kaydı durum 2024-01-15 çıktısında Aloe Vera: 2 gün gecikti olarak kalır.'
        run_program(self, 'bitki.py', args=['ekle', 'Aloe Vera', '3', '2024-01-10'])
        run_program(self, 'bitki.py', args=['durum', '2024-01-15'], shows=['Aloe Vera: 2 gün gecikti'])

    def test_olmayan_bitki_mesaji(self):
        'Olmayan bitki için sula, gecmis ve sil bitki bulunamadı yazar ve çıkış kodu 2 olur, Traceback görünmez.'
        run_program(self, 'bitki.py', args=['sula', 'Yok', '2024-01-20'], exit_code=2, shows=['bitki bulunamadı'], hides=['Traceback'])
        run_program(self, 'bitki.py', args=['gecmis', 'Yok'], exit_code=2, shows=['bitki bulunamadı'], hides=['Traceback'])
        run_program(self, 'bitki.py', args=['sil', 'Yok'], exit_code=2, shows=['bitki bulunamadı'], hides=['Traceback'])

    def test_gecersiz_aralik_cikis_2(self):
        'Aralık 0, 366 ve abc olan ekle komutları çıkış kodu 2 ile biter ve Traceback görünmez.'
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus', '0', '2024-01-10'], exit_code=2, hides=['Traceback'])
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus', '366', '2024-01-10'], exit_code=2, hides=['Traceback'])
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus', 'abc', '2024-01-10'], exit_code=2, hides=['Traceback'])

    def test_gecersiz_tarih_cikis_2(self):
        'Geçersiz tarihli ekle (2024-02-30) ve durum (2024-13-01) komutları çıkış kodu 2 ile biter, Traceback görünmez.'
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus', '3', '2024-02-30'], exit_code=2, hides=['Traceback'])
        run_program(self, 'bitki.py', args=['durum', '2024-13-01'], exit_code=2, hides=['Traceback'])

    def test_eksik_komut_cikis_2(self):
        'Komut verilmezse ve ekle için eksik argüman varsa çıkış kodu 2 olur, Traceback görünmez.'
        run_program(self, 'bitki.py', args=[], exit_code=2, hides=['Traceback'])
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus'], exit_code=2, hides=['Traceback'])

    def test_ayni_ad_cikis_2_kayit_degismez(self):
        'Aynı adla (Kaktus, kaktus) ikinci ekle çıkış kodu 2 ile biter; durum 2024-01-15 ilk kaydı Kaktus: 2 gün gecikti olarak gösterir.'
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus', '3', '2024-01-10'])
        run_program(self, 'bitki.py', args=['ekle', 'kaktus', '5', '2024-01-10'], exit_code=2, hides=['Traceback'])
        run_program(self, 'bitki.py', args=['durum', '2024-01-15'], shows=['Kaktus: 2 gün gecikti'])

    def test_geriye_sulama_reddedilir(self):
        'Son sulamadan önceki tarihli sula çıkış kodu 2 ile biter; gecmis Kaktus yalnız 2024-01-10 ve 2024-01-20 tarihlerini gösterir, 2024-01-05 yok.'
        run_program(self, 'bitki.py', args=['ekle', 'Kaktus', '3', '2024-01-10'])
        run_program(self, 'bitki.py', args=['sula', 'Kaktus', '2024-01-20'])
        run_program(self, 'bitki.py', args=['sula', 'Kaktus', '2024-01-05'], exit_code=2, hides=['Traceback'])
        run_program(self, 'bitki.py', args=['gecmis', 'Kaktus'], shows=['2024-01-10', '2024-01-20'], hides=['2024-01-05'])

    def test_cok_kelimeli_ad_sulama(self):
        'Birden çok kelimeli ad Aloe Vera ile sula sulandı: Aloe Vera, sonraki: 2024-01-23 yazar.'
        run_program(self, 'bitki.py', args=['ekle', 'Aloe Vera', '3', '2024-01-10'])
        run_program(self, 'bitki.py', args=['sula', 'Aloe Vera', '2024-01-20'], shows=['sulandı: Aloe Vera, sonraki: 2024-01-23'])
