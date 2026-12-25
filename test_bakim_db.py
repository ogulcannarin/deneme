import unittest
import uuid
from bakim_db import BakimDB
from program_runner import run_program


def yeni_yol():
    return '/tmp/bakim_' + uuid.uuid4().hex + '.db'


class BakimDBTest(unittest.TestCase):

    def setUp(self):
        self.db = BakimDB(yeni_yol())

    def test_tablolar_olusur(self):
        '''Yeni veritabanı dosyasında BakimDB durum(0) için boş liste verir; tablolar otomatik oluşturulur.'''
        self.assertEqual(self.db.durum(0), [])

    def test_ekle_durum_yapilmamis(self):
        '''ekle(Yağ, 10000) sonrası durum(0) tek kayıt verir: son None, sonraki 10000, kalan 10000.'''
        self.db.ekle('Yağ', 10000)
        self.assertEqual(self.db.durum(0), [{'ad': 'Yağ', 'son': None, 'sonraki': 10000, 'kalan': 10000}])

    def test_ekle_aralik_bir_kabul(self):
        '''aralik 1 kabul edilir ve durum(0) içinde kalan 1 olarak görünür.'''
        self.db.ekle('Yağ', 1)
        self.assertEqual(self.db.durum(0)[0]['kalan'], 1)

    def test_ekle_aralik_sifir_hata(self):
        '''aralik 0 ise ekle ValueError verir.'''
        with self.assertRaises(ValueError):
            self.db.ekle('Yağ', 0)

    def test_ekle_aralik_negatif_hata(self):
        '''aralik -5 ise ekle ValueError verir.'''
        with self.assertRaises(ValueError):
            self.db.ekle('Yağ', -5)

    def test_ekle_aralik_ondalik_hata(self):
        '''aralik 2.5 (tam sayı değil) ise ekle ValueError verir.'''
        with self.assertRaises(ValueError):
            self.db.ekle('Yağ', 2.5)

    def test_ekle_bos_ad_hata(self):
        '''Boş metin ad ile ekle ValueError verir.'''
        with self.assertRaises(ValueError):
            self.db.ekle('', 1000)

    def test_ekle_ayni_ad_hata(self):
        '''Aynı adlı ikinci bakım eklenirse ValueError verilir.'''
        self.db.ekle('Yağ', 1000)
        with self.assertRaises(ValueError):
            self.db.ekle('Yağ', 2000)

    def test_ad_harf_duyarli(self):
        '''Ad büyük-küçük harfe duyarlı karşılaştırılır: Yağ ve yağ iki ayrı bakım olarak eklenebilir.'''
        self.db.ekle('Yağ', 1000)
        self.db.ekle('yağ', 2000)
        self.assertEqual(len(self.db.durum(0)), 2)

    def test_yapildi_son_ve_sonraki(self):
        '''yapildi(Yağ, 8000) sonrası durum(9000): son 8000, sonraki 18000, kalan 9000.'''
        self.db.ekle('Yağ', 10000)
        self.db.yapildi('Yağ', 8000)
        self.assertEqual(self.db.durum(9000), [{'ad': 'Yağ', 'son': 8000, 'sonraki': 18000, 'kalan': 9000}])

    def test_yapildi_bilinmeyen_keyerror(self):
        '''Kayıtlı olmayan bakım için yapildi KeyError verir.'''
        with self.assertRaises(KeyError):
            self.db.yapildi('Yok', 100)

    def test_yapildi_eski_km_hata(self):
        '''yapildi, son kayıttan küçük km ile ValueError verir.'''
        self.db.ekle('Yağ', 10000)
        self.db.yapildi('Yağ', 8000)
        with self.assertRaises(ValueError):
            self.db.yapildi('Yağ', 7999)

    def test_yapildi_ayni_km_kabul(self):
        '''Son kayıtla aynı km kabul edilir; gecmis iki kaydı da verir.'''
        self.db.ekle('Yağ', 10000)
        self.db.yapildi('Yağ', 8000)
        self.db.yapildi('Yağ', 8000)
        self.assertEqual(self.db.gecmis('Yağ'), [8000, 8000])

    def test_yapildi_km_sifir_kabul(self):
        '''km 0 kabul edilir ve gecmis içinde [0] olarak görünür.'''
        self.db.ekle('Yağ', 10000)
        self.db.yapildi('Yağ', 0)
        self.assertEqual(self.db.gecmis('Yağ'), [0])

    def test_yapildi_negatif_km_hata(self):
        '''yapildi için km -1 ise ValueError verilir.'''
        self.db.ekle('Yağ', 10000)
        with self.assertRaises(ValueError):
            self.db.yapildi('Yağ', -1)

    def test_yapildi_ondalik_km_hata(self):
        '''yapildi için km 1.5 (tam sayı değil) ise ValueError verilir.'''
        self.db.ekle('Yağ', 10000)
        with self.assertRaises(ValueError):
            self.db.yapildi('Yağ', 1.5)

    def test_durum_kalan_sifir(self):
        '''Araç km'si sonraki kilometreye eşitken kalan tam 0 olur.'''
        self.db.ekle('Yağ', 10000)
        self.assertEqual(self.db.durum(10000)[0]['kalan'], 0)

    def test_durum_gecikme_negatif(self):
        '''Araç 10500 km'de iken 10000 aralıklı bakımın kalanı -500 olur.'''
        self.db.ekle('Yağ', 10000)
        self.assertEqual(self.db.durum(10500)[0]['kalan'], -500)

    def test_durum_kalana_gore_sirala(self):
        '''durum listesi kalan değerine göre küçükten büyüğe sıralanır.'''
        self.db.ekle('A', 1000)
        self.db.ekle('B', 500)
        self.assertEqual([x['ad'] for x in self.db.durum(0)], ['B', 'A'])

    def test_durum_esitlikte_ada_gore(self):
        '''Kalanları eşit bakımlar ada göre alfabetik sıralanır: Balata önce, Yağ sonra.'''
        self.db.ekle('Yağ', 500)
        self.db.ekle('Balata', 500)
        self.assertEqual([x['ad'] for x in self.db.durum(0)], ['Balata', 'Yağ'])

    def test_durum_bos_liste(self):
        '''Hiç bakım yokken durum boş liste verir.'''
        self.assertEqual(self.db.durum(0), [])

    def test_durum_negatif_km_hata(self):
        '''durum için km -1 ise ValueError verilir.'''
        with self.assertRaises(ValueError):
            self.db.durum(-1)

    def test_durum_ondalik_km_hata(self):
        '''durum için km 1.5 (tam sayı değil) ise ValueError verilir.'''
        with self.assertRaises(ValueError):
            self.db.durum(1.5)

    def test_durum_son_sonraki_coklu(self):
        '''Yapılmamış ve yapılmış iki bakım birlikte doğru son, sonraki ve kalan değerlerini verir.'''
        self.db.ekle('Yağ', 10000)
        self.db.yapildi('Yağ', 8000)
        self.db.ekle('Filtre', 5000)
        self.assertEqual(self.db.durum(9000), [{'ad': 'Filtre', 'son': None, 'sonraki': 5000, 'kalan': -4000}, {'ad': 'Yağ', 'son': 8000, 'sonraki': 18000, 'kalan': 9000}])

    def test_gecmis_eskiden_yeniye(self):
        '''gecmis, kayıtlı km değerlerini eskiden yeniye sırayla verir.'''
        self.db.ekle('Yağ', 1000)
        self.db.yapildi('Yağ', 1000)
        self.db.yapildi('Yağ', 3000)
        self.db.yapildi('Yağ', 5000)
        self.assertEqual(self.db.gecmis('Yağ'), [1000, 3000, 5000])

    def test_gecmis_kayit_yok(self):
        '''Hiç kaydı olmayan bakım için gecmis boş liste verir.'''
        self.db.ekle('Yağ', 1000)
        self.assertEqual(self.db.gecmis('Yağ'), [])

    def test_gecmis_bilinmeyen_keyerror(self):
        '''Kayıtlı olmayan bakım için gecmis KeyError verir.'''
        with self.assertRaises(KeyError):
            self.db.gecmis('Yok')


class BakimProgramTest(unittest.TestCase):

    def test_program_ekle_eklendi(self):
        '''ekle Yağ 10000 komutu standart çıktıda 'eklendi: Yağ' yazar ve program 0 ile biter.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '10000'], shows=['eklendi: Yağ'])

    def test_program_cok_kelimeli_ad(self):
        '''Tırnak içinde iki kelimelik ad 'Yağ değişimi' olarak kabul edilir; durum 0 satırında 'Yağ değişimi: 10000 km kaldı' yazar.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ değişimi', '10000'], shows=['eklendi: Yağ değişimi'])
        run_program(self, 'bakim.py', args=['durum', '0'], shows=['Yağ değişimi: 10000 km kaldı'])

    def test_program_yapildi_kaydedildi(self):
        '''yapildi Yağ 8000 komutu 'kaydedildi: Yağ 8000' yazar.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '10000'], shows=['eklendi: Yağ'])
        run_program(self, 'bakim.py', args=['yapildi', 'Yağ', '8000'], shows=['kaydedildi: Yağ 8000'])

    def test_program_bilinmeyen_bakim(self):
        '''Kayıtlı olmayan bakım için yapildi ve gecmis 'bakım bulunamadı: Yoq' yazar ve çıkış kodu 2 olur.'''
        run_program(self, 'bakim.py', args=['yapildi', 'Yoq', '100'], shows=['bakım bulunamadı: Yoq'], exit_code=2)
        run_program(self, 'bakim.py', args=['gecmis', 'Yoq'], shows=['bakım bulunamadı: Yoq'], exit_code=2)

    def test_program_kayit_kalici(self):
        '''Bakımlar ve kayıtlar çalışma klasöründeki bakim.db dosyasında tutulur; program kapandıktan sonra yeni başlatmada da durum 9000 için 'Yağ: 9000 km kaldı' yazar.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '10000'], shows=['eklendi: Yağ'])
        run_program(self, 'bakim.py', args=['yapildi', 'Yağ', '8000'], shows=['kaydedildi: Yağ 8000'])
        run_program(self, 'bakim.py', args=['durum', '9000'], shows=['Yağ: 9000 km kaldı'])

    def test_program_durum_simdi(self):
        '''Kalan tam 0 olduğunda durum 'Yağ: şimdi' yazar.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '1000'], shows=['eklendi: Yağ'])
        run_program(self, 'bakim.py', args=['durum', '1000'], shows=['Yağ: şimdi'])

    def test_program_durum_kalan(self):
        '''Kalan 0'dan büyükken durum 'Yağ: 10000 km kaldı' yazar.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '10000'], shows=['eklendi: Yağ'])
        run_program(self, 'bakim.py', args=['durum', '0'], shows=['Yağ: 10000 km kaldı'])

    def test_program_durum_gecikme(self):
        '''Bakım gecikmişken durum 700 km'de 500 aralıklı Filtre için 'Filtre: 200 km gecikti' yazar.'''
        run_program(self, 'bakim.py', args=['ekle', 'Filtre', '500'], shows=['eklendi: Filtre'])
        run_program(self, 'bakim.py', args=['durum', '700'], shows=['Filtre: 200 km gecikti'])

    def test_program_bakim_yok(self):
        '''Hiç bakım yokken durum 'bakım yok' yazar.'''
        run_program(self, 'bakim.py', args=['durum', '0'], shows=['bakım yok'])

    def test_program_gecmis_kayitlar(self):
        '''gecmis Yağ, kayıtlı 1000 ve 3000 km değerlerini satır satır yazar.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '10000'], shows=['eklendi: Yağ'])
        run_program(self, 'bakim.py', args=['yapildi', 'Yağ', '1000'], shows=['kaydedildi: Yağ 1000'])
        run_program(self, 'bakim.py', args=['yapildi', 'Yağ', '3000'], shows=['kaydedildi: Yağ 3000'])
        run_program(self, 'bakim.py', args=['gecmis', 'Yağ'], shows=['1000', '3000'])

    def test_program_gecmis_kayit_yok(self):
        '''Hiç kaydı olmayan bakım için gecmis 'kayıt yok' yazar.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '10000'], shows=['eklendi: Yağ'])
        run_program(self, 'bakim.py', args=['gecmis', 'Yağ'], shows=['kayıt yok'])

    def test_program_tekrar_ad_hata(self):
        '''Aynı adlı bakım ikinci kez eklenirse program çıkış kodu 2 ile biter ve traceback göstermez.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '1000'], shows=['eklendi: Yağ'])
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '2000'], exit_code=2, hides=['Traceback'])

    def test_program_gecersiz_aralik(self):
        '''aralik 0 ile ekle çıkış kodu 2 ile biter ve traceback göstermez.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '0'], exit_code=2, hides=['Traceback'])

    def test_program_gecersiz_km(self):
        '''Negatif km ile yapildi çıkış kodu 2 ile biter ve traceback göstermez.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '1000'], shows=['eklendi: Yağ'])
        run_program(self, 'bakim.py', args=['yapildi', 'Yağ', '-5'], exit_code=2, hides=['Traceback'])

    def test_program_eski_km_hata(self):
        '''Son kayıttan küçük km ile yapildi çıkış kodu 2 ile biter ve traceback göstermez.'''
        run_program(self, 'bakim.py', args=['ekle', 'Yağ', '1000'], shows=['eklendi: Yağ'])
        run_program(self, 'bakim.py', args=['yapildi', 'Yağ', '500'], shows=['kaydedildi: Yağ 500'])
        run_program(self, 'bakim.py', args=['yapildi', 'Yağ', '300'], exit_code=2, hides=['Traceback'])
