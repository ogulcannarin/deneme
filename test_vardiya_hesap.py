import unittest
from vardiya_hesap import sure, yaz, fazla_mesai
import vardiya
from program_runner import run_program


class HesapTests(unittest.TestCase):
    def test_sure_gunduz_vardiyasi(self):
        '09:00-17:00 arasi 480 dakika sayilir.'
        self.assertEqual(sure('09:00', '17:00'), 480)

    def test_sure_gece_yarisini_gecer(self):
        'Bitis baslangictan kucukse gece yarisi gecilir: sure 22:00-06:00 icin 480 dakikadir.'
        self.assertEqual(sure('22:00', '06:00'), 480)

    def test_sure_mola_dusulur(self):
        'Mola dakika olarak sureden dusulur: sure 08:00-12:00, mola 30 icin 210 dakikadir.'
        self.assertEqual(sure('08:00', '12:00', 30), 210)

    def test_sure_mola_varsayilan_sifir(self):
        'Mola verilmezse 0 kabul edilir: sure 09:00-10:00 icin 60 dakikadir.'
        self.assertEqual(sure('09:00', '10:00'), 60)

    def test_sure_mola_sure_eksigi_kabul(self):
        'Mola sureden bir dakika kisa ise kabul edilir: sure 09:00-10:00, mola 59 icin 1 dakikadir.'
        self.assertEqual(sure('09:00', '10:00', 59), 1)

    def test_sure_ayni_saat_hata(self):
        'Baslangic ile bitis ayni ise ValueError verilir.'
        with self.assertRaises(ValueError):
            sure('09:00', '09:00')

    def test_sure_gecersiz_saat_hata(self):
        'Saat gecersizse (25:00, 10:60, abc) ValueError verilir.'
        with self.assertRaises(ValueError):
            sure('25:00', '10:00')
        with self.assertRaises(ValueError):
            sure('09:00', '10:60')
        with self.assertRaises(ValueError):
            sure('abc', '10:00')

    def test_sure_negatif_mola_hata(self):
        'Mola negatifse ValueError verilir.'
        with self.assertRaises(ValueError):
            sure('09:00', '17:00', -1)

    def test_sure_mola_sureye_esit_hata(self):
        'Mola sureye esitse (09:00-10:00, mola 60) ValueError verilir.'
        with self.assertRaises(ValueError):
            sure('09:00', '10:00', 60)

    def test_yaz_bicimi(self):
        'yaz dakikayi S s DD d bicimine cevirir: 425 -> 7s 05d, 0 -> 0s 00d, 60 -> 1s 00d.'
        self.assertEqual(yaz(425), '7s 05d')
        self.assertEqual(yaz(0), '0s 00d')
        self.assertEqual(yaz(60), '1s 00d')

    def test_fazla_mesai_esigi(self):
        'fazla_mesai 480 dakikayi asan kismi verir; asmiyorsa 0: 479->0, 480->0, 481->1, 600->120.'
        self.assertEqual(fazla_mesai(479), 0)
        self.assertEqual(fazla_mesai(480), 0)
        self.assertEqual(fazla_mesai(481), 1)
        self.assertEqual(fazla_mesai(600), 120)


class ProgramTests(unittest.TestCase):
    def test_ekle_kaydeder_ve_sure_yazar(self):
        'ekle mola verilmeden kaydeder ve 1. 2024-03-05 8s 00d satirini yazar.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00'], shows=['1. 2024-03-05 8s 00d'])

    def test_mola_suredan_duser(self):
        'ekle --mola 30 ile 09:00-17:00 icin 1. 2024-03-05 7s 30d satirini yazar.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00', '--mola', '30'], shows=['1. 2024-03-05 7s 30d'])

    def test_mola_sinir_degeri(self):
        'ekle 09:00-10:00 --mola 59 ile 1. 2024-03-05 0s 01d satirini yazar.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '10:00', '--mola', '59'], shows=['1. 2024-03-05 0s 01d'])

    def test_numara_bir_artar(self):
        'Ikinci kayit 2. numarayi alir: 2. 2024-03-06 3s 00d satiri yazilir.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00'], shows=['1. 2024-03-05 8s 00d'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-06', '09:00', '12:00'], shows=['2. 2024-03-06 3s 00d'])

    def test_ayni_vardiya_zaten_var(self):
        'Ayni tarih ve baslangic saatli ikinci ekle cikis kodu 2 ile bu vardiya zaten var yazar ve kayit eklemez.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00'], shows=['1. 2024-03-05 8s 00d'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00'], exit_code=2, shows=['bu vardiya zaten var'])
        run_program(self, 'vardiya.py', args=['liste'], shows=['1. 2024-03-05 09:00-17:00'], hides=['2. 2024-03-05'])

    def test_gece_vardiyasi_baslangic_gununde(self):
        'ekle 22:00-06:00 kaydi 2024-03-05 gunune yazar: liste 1. 2024-03-05 22:00-06:00 8s 00d satirini gosterir.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '22:00', '06:00'], shows=['1. 2024-03-05 8s 00d'])
        run_program(self, 'vardiya.py', args=['liste'], shows=['1. 2024-03-05 22:00-06:00 8s 00d'], hides=['2024-03-06'])

    def test_liste_tarih_sonra_baslangic_sirali(self):
        'liste kayitlari once tarihe, sonra baslangic saatine gore siralar.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-06', '09:00', '17:00'], shows=['1. 2024-03-06 8s 00d'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '13:00', '17:00'], shows=['2. 2024-03-05 4s 00d'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '12:00'], shows=['3. 2024-03-05 3s 00d'])
        run_program(self, 'vardiya.py', args=['liste'], shows=['3. 2024-03-05 09:00-12:00 3s 00d\n2. 2024-03-05 13:00-17:00 4s 00d\n1. 2024-03-06 09:00-17:00 8s 00d'])

    def test_liste_fazla_mesai_eki(self):
        'Fazla mesai varsa liste satirinin sonuna (+2s 00d) eklenir; fazla mesai yoksa ek yazilmaz.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '08:00', '18:00'], shows=['1. 2024-03-05 10s 00d'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-06', '09:00', '17:00'], shows=['2. 2024-03-06 8s 00d'])
        run_program(self, 'vardiya.py', args=['liste'], shows=['1. 2024-03-05 08:00-18:00 10s 00d (+2s 00d)', '2. 2024-03-06 09:00-17:00 8s 00d'], hides=['2. 2024-03-06 09:00-17:00 8s 00d (+'])

    def test_liste_ay_filtresi(self):
        'liste --ay 2024-04 yalniz nisan kayitlarini yazar.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00'], shows=['1. 2024-03-05 8s 00d'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-04-02', '09:00', '12:00'], shows=['2. 2024-04-02 3s 00d'])
        run_program(self, 'vardiya.py', args=['liste', '--ay', '2024-04'], shows=['2. 2024-04-02 09:00-12:00 3s 00d'], hides=['2024-03-05'])

    def test_liste_kayit_yok(self):
        'Kayit yokken liste Kayit yok. yazar; ay filtresinde kayit olmayan ay da Kayit yok. yazar.'
        run_program(self, 'vardiya.py', args=['liste'], shows=['Kayıt yok.'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00'], shows=['1. 2024-03-05 8s 00d'])
        run_program(self, 'vardiya.py', args=['liste', '--ay', '2024-05'], shows=['Kayıt yok.'], hides=['2024-03-05'])

    def test_ozet_uc_satir_toplamlar(self):
        'ozet 2024-03 vardiya sayisini, molalar dusulmus toplami ve fazla mesai toplamini yazar; diger aylar sayilmaz.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '08:00', '18:00'], shows=['1. 2024-03-05 10s 00d'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-06', '09:00', '17:00', '--mola', '30'], shows=['2. 2024-03-06 7s 30d'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-04-02', '09:00', '10:00'], shows=['3. 2024-04-02 1s 00d'])
        run_program(self, 'vardiya.py', args=['ozet', '2024-03'], shows=['vardiya: 2', 'toplam: 17s 30d', 'fazla mesai: 2s 00d'])

    def test_ozet_fazla_mesai_kayit_bazli(self):
        'ozet fazla mesai toplami her vardiyanin fazla mesaisinin toplamidir: 120 + 30 = 2s 30d.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '08:00', '18:00'], shows=['1. 2024-03-05 10s 00d'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-06', '08:00', '16:30'], shows=['2. 2024-03-06 8s 30d'])
        run_program(self, 'vardiya.py', args=['ozet', '2024-03'], shows=['vardiya: 2', 'toplam: 18s 30d', 'fazla mesai: 2s 30d'])

    def test_ozet_bos_ay_sifir(self):
        'Kaydi olmayan ay icin ozet uc satirini sifirla yazar: vardiya: 0, toplam: 0s 00d, fazla mesai: 0s 00d.'
        run_program(self, 'vardiya.py', args=['ozet', '2024-05'], shows=['vardiya: 0', 'toplam: 0s 00d', 'fazla mesai: 0s 00d'])

    def test_sil_kaydi_kaldirir(self):
        'sil 1 silindi: 1 yazar ve silinen kayit sonraki liste ciktisinda yer almaz.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00'], shows=['1. 2024-03-05 8s 00d'])
        run_program(self, 'vardiya.py', args=['sil', '1'], shows=['silindi: 1'])
        run_program(self, 'vardiya.py', args=['liste'], shows=['Kayıt yok.'])

    def test_sil_olmayan_numara_hata(self):
        'sil ile olmayan numara kayit bulunamadi yazar ve cikis kodu 2 olur.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00'], shows=['1. 2024-03-05 8s 00d'])
        run_program(self, 'vardiya.py', args=['sil', '7'], exit_code=2, shows=['kayıt bulunamadı'])

    def test_sil_sayi_olmayan_hata(self):
        'sil abc kayit bulunamadi yazar ve cikis kodu 2 olur.'
        run_program(self, 'vardiya.py', args=['sil', 'abc'], exit_code=2, shows=['kayıt bulunamadı'])

    def test_silinen_numara_yeniden_kullanilmaz(self):
        'Silinen 1 numarasi yeniden verilmez: sonraki kayit 2. numarayi alir.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00'], shows=['1. 2024-03-05 8s 00d'])
        run_program(self, 'vardiya.py', args=['sil', '1'], shows=['silindi: 1'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '13:00', '17:00'], shows=['2. 2024-03-05 4s 00d'])

    def test_kayitlar_yeniden_baslatmada_kalir(self):
        'Kayit bir calistirmada eklenir, sonraki calistirmada liste ile hala gorunur.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00'], shows=['1. 2024-03-05 8s 00d'])
        run_program(self, 'vardiya.py', args=['liste'], shows=['1. 2024-03-05 09:00-17:00 8s 00d'])

    def test_takvimde_olmayan_tarih_reddedilir(self):
        'ekle 2024-02-30 cikis kodu 2 ile reddedilir, traceback gorunmez ve hicbir kayit yazilmaz.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-02-30', '09:00', '17:00'], exit_code=2, hides=['Traceback'])
        run_program(self, 'vardiya.py', args=['liste'], shows=['Kayıt yok.'])

    def test_gecersiz_tarih_bicimi_reddedilir(self):
        'ekle 2024/03/05 cikis kodu 2 ile reddedilir ve kayit yazilmaz.'
        run_program(self, 'vardiya.py', args=['ekle', '2024/03/05', '09:00', '17:00'], exit_code=2, hides=['Traceback'])
        run_program(self, 'vardiya.py', args=['liste'], shows=['Kayıt yok.'])

    def test_gecersiz_saat_kaydetmez(self):
        'ekle 25:00 saati cikis kodu 2 ile reddedilir, traceback gorunmez ve kayit yazilmaz.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '25:00', '17:00'], exit_code=2, hides=['Traceback'])
        run_program(self, 'vardiya.py', args=['liste'], shows=['Kayıt yok.'])

    def test_ayni_baslangic_bitis_reddedilir(self):
        'ekle baslangic ile bitis ayni ise cikis kodu 2 ile reddedilir ve kayit yazilmaz.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '09:00'], exit_code=2, hides=['Traceback'])
        run_program(self, 'vardiya.py', args=['liste'], shows=['Kayıt yok.'])

    def test_gecersiz_mola_kaydetmez(self):
        'Negatif mola ve sureye esit mola cikis kodu 2 ile reddedilir; hicbir kayit yazilmaz.'
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00', '--mola', '-5'], exit_code=2, hides=['Traceback'])
        run_program(self, 'vardiya.py', args=['ekle', '2024-03-05', '09:00', '17:00', '--mola', '480'], exit_code=2, hides=['Traceback'])
        run_program(self, 'vardiya.py', args=['liste'], shows=['Kayıt yok.'])

    def test_gecersiz_ay_hata(self):
        'Gecersiz ay (2024-13) ozet ve liste --ay icin cikis kodu 2 ile reddedilir, traceback gorunmez.'
        run_program(self, 'vardiya.py', args=['ozet', '2024-13'], exit_code=2, hides=['Traceback'])
        run_program(self, 'vardiya.py', args=['liste', '--ay', '2024-13'], exit_code=2, hides=['Traceback'])
