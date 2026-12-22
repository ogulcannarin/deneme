import unittest
import uuid
from randevu_db import Takvim, CakismaHatasi
from program_runner import run_program

GUN = '2026-12-24'
GUN2 = '2026-12-25'


def _yeni():
    return Takvim('/tmp/randevu_' + uuid.uuid4().hex + '.db')


class TakvimTests(unittest.TestCase):
    def test_tablo_olusur(self):
        'Yeni dosyada Takvim tablo oluşturur ve ilk ekle 1 numarasını döndürür.'
        t = _yeni()
        self.assertEqual(t.ekle(GUN, '14:00', 60, 'Diş hekimi'), 1)

    def test_silinen_numara_yeniden_kullanilmaz(self):
        'Silinen randevunun numarası tekrar kullanılmaz; sonraki ekle 3 döndürür.'
        t = _yeni()
        self.assertEqual(t.ekle(GUN, '09:00', 30, 'A'), 1)
        self.assertEqual(t.ekle(GUN, '10:00', 30, 'B'), 2)
        t.sil(2)
        self.assertEqual(t.ekle(GUN, '11:00', 30, 'C'), 3)

    def test_bul_sozlugu(self):
        'bul(no) id, tarih, saat, bitis, sure, baslik anahtarlarıyla sözlük döndürür; saat ve bitis SS:DD metnidir.'
        t = _yeni()
        t.ekle(GUN, '14:00', 60, 'Diş hekimi')
        self.assertEqual(t.bul(1), {'id': 1, 'tarih': GUN, 'saat': '14:00', 'bitis': '15:00', 'sure': 60, 'baslik': 'Diş hekimi'})

    def test_bul_olmayan_keyerror(self):
        'bul olmayan numara için KeyError verir.'
        t = _yeni()
        with self.assertRaises(KeyError):
            t.bul(5)

    def test_gun_sirali(self):
        'gun(tarih) yalnız o günün randevularını başlangıç saatine göre sıralı döndürür (ids 2,3,1).'
        t = _yeni()
        t.ekle(GUN, '16:00', 30, 'C')
        t.ekle(GUN, '09:00', 30, 'A')
        t.ekle(GUN, '13:00', 60, 'B')
        t.ekle(GUN2, '10:00', 30, 'D')
        self.assertEqual([r['id'] for r in t.gun(GUN)], [2, 3, 1])

    def test_gun_bos_liste(self):
        'Randevusu olmayan gün için gun boş liste döndürür.'
        t = _yeni()
        self.assertEqual(t.gun(GUN), [])

    def test_tarih_gecersiz(self):
        'ekle geçersiz tarihte (gerçek olmayan gün, yanlış biçim) ValueError verir.'
        t = _yeni()
        for tarih in ['2026-02-30', '2026-13-01', '2026-02-29', '26-12-24', '2026/12/24']:
            with self.assertRaises(ValueError):
                t.ekle(tarih, '10:00', 30, 'X')

    def test_tarih_gercek_gun(self):
        'Şubat 29 gerçek bir gün olduğu yıllarda (2028) ekle tarafından kabul edilir.'
        t = _yeni()
        self.assertEqual(t.ekle('2028-02-29', '10:00', 30, 'X'), 1)

    def test_saat_gecersiz(self):
        'ekle SS:DD dışındaki saatlerde (24:00, 14:60, tek haneli, kısa) ValueError verir.'
        t = _yeni()
        for saat in ['24:00', '9:00', '14:60', '14:5', '1400', '-1:00']:
            with self.assertRaises(ValueError):
                t.ekle(GUN, saat, 30, 'X')

    def test_saat_sinir_kabul(self):
        'Saat 00:00 kabul edilir (bitis 00:05); 23:00 de kabul edilir.'
        t = _yeni()
        self.assertEqual(t.ekle(GUN, '00:00', 5, 'A'), 1)
        self.assertEqual(t.bul(1)['bitis'], '00:05')
        self.assertEqual(t.ekle(GUN, '23:00', 30, 'B'), 2)

    def test_sure_sinir(self):
        'Süre 5 ve 480 dakika kabul edilir; 4, 481, 0, -5 ve 30.5 ValueError verir.'
        t = _yeni()
        self.assertEqual(t.ekle(GUN, '08:00', 5, 'A'), 1)
        self.assertEqual(t.ekle(GUN2, '08:00', 480, 'B'), 2)
        self.assertEqual(t.bul(2)['bitis'], '16:00')
        for sure in [4, 481, 0, -5, 30.5]:
            with self.assertRaises(ValueError):
                t.ekle('2026-12-26', '08:00', sure, 'X')

    def test_gece_yarisi_gecemez(self):
        'Başlangıç + süre aynı gün içinde bitmezse (23:00 + 61 dk, 22:00 + 121 dk) ValueError verir.'
        t = _yeni()
        with self.assertRaises(ValueError):
            t.ekle(GUN, '23:00', 61, 'X')
        with self.assertRaises(ValueError):
            t.ekle(GUN, '22:00', 121, 'X')

    def test_baslik_bos(self):
        'Boş veya yalnız boşluklardan oluşan başlık ekle tarafından ValueError ile reddedilir.'
        t = _yeni()
        for baslik in ['', '   ']:
            with self.assertRaises(ValueError):
                t.ekle(GUN, '10:00', 30, baslik)

    def test_cakisma_hatasi_tip(self):
        'CakismaHatasi, ValueError sınıfından türer ve çakışan ekle bu hatayı verir.'
        self.assertTrue(issubclass(CakismaHatasi, ValueError))
        t = _yeni()
        t.ekle(GUN, '14:00', 60, 'Diş hekimi')
        with self.assertRaises(CakismaHatasi):
            t.ekle(GUN, '14:30', 30, 'B')

    def test_cakisma_randevu_ozelligi(self):
        'CakismaHatasi çakışılan randevunun sözlüğünü randevu özelliğinde taşır (id 1, baslik Diş hekimi).'
        t = _yeni()
        t.ekle(GUN, '14:00', 60, 'Diş hekimi')
        with self.assertRaises(CakismaHatasi) as cm:
            t.ekle(GUN, '14:30', 30, 'B')
        self.assertEqual(cm.exception.randevu['id'], 1)
        self.assertEqual(cm.exception.randevu['baslik'], 'Diş hekimi')

    def test_cakisma_kesisme_turleri(self):
        'Aynı günde kesişen her türlü aralık (kısmi, içinde, kapsayan, aynı başlangıç) CakismaHatasi verir.'
        t = _yeni()
        t.ekle(GUN, '14:00', 60, 'Diş hekimi')
        for saat, sure in [('13:30', 60), ('14:30', 30), ('13:00', 180), ('14:59', 5), ('14:00', 60)]:
            with self.assertRaises(CakismaHatasi):
                t.ekle(GUN, saat, sure, 'X')

    def test_uc_uca_cakismaz(self):
        'Uç uca gelen randevular çakışmaz: 13:30-14:00 ile 14:00-15:00 ve 12:30-13:30 kabul edilir.'
        t = _yeni()
        self.assertEqual(t.ekle(GUN, '13:30', 30, 'A'), 1)
        self.assertEqual(t.ekle(GUN, '14:00', 60, 'B'), 2)
        self.assertEqual(t.ekle(GUN, '12:30', 60, 'C'), 3)

    def test_farkli_gun_cakismaz(self):
        'Aynı saatteki randevu farklı bir günde çakışma sayılmaz.'
        t = _yeni()
        t.ekle(GUN, '14:00', 60, 'A')
        self.assertEqual(t.ekle(GUN2, '14:00', 60, 'B'), 2)

    def test_cakisma_kayit_yok(self):
        'Çakışan ekle hiçbir kayıt eklemez; gun yalnız ilk randevuyu (id 1) döndürür.'
        t = _yeni()
        t.ekle(GUN, '14:00', 60, 'A')
        with self.assertRaises(CakismaHatasi):
            t.ekle(GUN, '14:30', 30, 'B')
        self.assertEqual([r['id'] for r in t.gun(GUN)], [1])

    def test_ertele_yeni_zaman(self):
        'ertele yeni tarih ve saate taşır, süre aynı kalır: bul 2026-12-25 10:00-11:00 sonucunu verir.'
        t = _yeni()
        t.ekle(GUN, '14:00', 60, 'Diş hekimi')
        t.ertele(1, GUN2, '10:00')
        self.assertEqual(t.bul(1), {'id': 1, 'tarih': GUN2, 'saat': '10:00', 'bitis': '11:00', 'sure': 60, 'baslik': 'Diş hekimi'})

    def test_ertele_kendisiyle_cakismaz(self):
        'Randevu kendi eski zamanıyla çakışmış sayılmaz: 14:00-15:00 randevusu 14:30-15:30 olarak ertelenebilir.'
        t = _yeni()
        t.ekle(GUN, '14:00', 60, 'A')
        t.ertele(1, GUN, '14:30')
        self.assertEqual(t.bul(1)['saat'], '14:30')
        self.assertEqual(t.bul(1)['bitis'], '15:30')

    def test_ertele_cakisma_yerinde(self):
        'ertele başka randevuyla çakışırsa CakismaHatasi verir ve randevu eski tarih ve saatinde kalır.'
        t = _yeni()
        t.ekle(GUN, '09:00', 60, 'A')
        t.ekle(GUN, '11:00', 60, 'B')
        with self.assertRaises(CakismaHatasi):
            t.ertele(1, GUN, '10:30')
        self.assertEqual(t.bul(1)['tarih'], GUN)
        self.assertEqual(t.bul(1)['saat'], '09:00')

    def test_ertele_olmayan_keyerror(self):
        'ertele olmayan numara için KeyError verir.'
        t = _yeni()
        with self.assertRaises(KeyError):
            t.ertele(9, GUN, '10:00')

    def test_ertele_gecersiz_saat(self):
        'ertele geçersiz saatte ValueError verir ve randevu değişmez.'
        t = _yeni()
        t.ekle(GUN, '10:00', 30, 'A')
        with self.assertRaises(ValueError):
            t.ertele(1, GUN2, '25:00')
        self.assertEqual(t.bul(1)['tarih'], GUN)
        self.assertEqual(t.bul(1)['saat'], '10:00')

    def test_sil(self):
        'sil randevuyu siler: bul KeyError verir ve gun boş liste döndürür.'
        t = _yeni()
        t.ekle(GUN, '14:00', 60, 'A')
        t.sil(1)
        with self.assertRaises(KeyError):
            t.bul(1)
        self.assertEqual(t.gun(GUN), [])

    def test_sil_olmayan_keyerror(self):
        'sil olmayan numara için KeyError verir.'
        t = _yeni()
        with self.assertRaises(KeyError):
            t.sil(3)

    def test_bos_tum_gun(self):
        'Randevusuz günde bos_araliklar varsayılan 09:00-18:00 aralığının tamamını [("09:00","18:00")] olarak döndürür.'
        t = _yeni()
        self.assertEqual(t.bos_araliklar(GUN), [('09:00', '18:00')])

    def test_bos_araliklar_ortada(self):
        'Randevular arasındaki boş aralıklar sıralı döner: 10:00-11:00 ve 14:00-15:00 randevularına göre üç aralık.'
        t = _yeni()
        t.ekle(GUN, '10:00', 60, 'A')
        t.ekle(GUN, '14:00', 60, 'B')
        self.assertEqual(t.bos_araliklar(GUN), [('09:00', '10:00'), ('11:00', '14:00'), ('15:00', '18:00')])

    def test_bos_uc_uca_randevu(self):
        'Uç uca randevular arasında boşluk oluşturmaz: 09:00-10:00 ve 10:00-11:00 sonrası aralık 11:00-18:00.'
        t = _yeni()
        t.ekle(GUN, '09:00', 60, 'A')
        t.ekle(GUN, '10:00', 60, 'B')
        self.assertEqual(t.bos_araliklar(GUN), [('11:00', '18:00')])

    def test_bos_ozel_aralik(self):
        'bos_araliklar bas ve bit argümanlarına göre aralığı sınırlar: 10:00-12:00 arasında 11:00-11:30 randevusu.'
        t = _yeni()
        t.ekle(GUN, '11:00', 30, 'A')
        self.assertEqual(t.bos_araliklar(GUN, '10:00', '12:00'), [('10:00', '11:00'), ('11:30', '12:00')])

    def test_bos_tam_dolu(self):
        'Mesai saatleri tamamen randevuyla doluysa bos_araliklar boş liste döndürür.'
        t = _yeni()
        t.ekle(GUN, '09:00', 480, 'A')
        t.ekle(GUN, '17:00', 60, 'B')
        self.assertEqual(t.bos_araliklar(GUN), [])

    def test_bos_mesai_disi_tasan(self):
        'Mesai dışına taşan randevu boş aralığı keser: 17:00-19:00 randevusu 17:00 ile biter, 08:00-09:00 randevusu 09:00 ile biter.'
        t = _yeni()
        t.ekle(GUN, '17:00', 120, 'A')
        t.ekle(GUN, '08:00', 60, 'B')
        self.assertEqual(t.bos_araliklar(GUN), [('09:00', '17:00')])

    def test_bos_mesai_disi_baslangic(self):
        'Mesai öncesinden başlayıp 09:30 biten randevu sonrası boşluk 09:30-18:00 olur.'
        t = _yeni()
        t.ekle(GUN, '08:00', 90, 'A')
        self.assertEqual(t.bos_araliklar(GUN), [('09:30', '18:00')])

    def test_bos_gecersiz_tarih(self):
        'bos_araliklar gerçek olmayan tarihte ValueError verir.'
        t = _yeni()
        with self.assertRaises(ValueError):
            t.bos_araliklar('2026-02-30')

    def test_kapat_veriyi_korur(self):
        'kapat sonrası aynı dosyayla açılan yeni Takvim önceki randevuyu (baslik Diş hekimi) bulur.'
        path = '/tmp/randevu_' + uuid.uuid4().hex + '.db'
        t = Takvim(path)
        t.ekle(GUN, '14:00', 60, 'Diş hekimi')
        t.kapat()
        self.assertEqual(Takvim(path).bul(1)['baslik'], 'Diş hekimi')


class ProgramTests(unittest.TestCase):
    def test_ekle_satir(self):
        'ekle komutu Randevu #1: 2026-12-24 14:00-15:00 Diş hekimi satırını gösterir ve 0 ile biter.'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '14:00', '60', 'Diş', 'hekimi'], shows=['Randevu #1: 2026-12-24 14:00-15:00 Diş hekimi'])

    def test_kalici_veri(self):
        'Randevular program kapanıp açıldıktan sonra durur: gun 2026-12-24 #1 ve #2 satırlarını ayrı başlatmadan sonra gösterir.'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '14:00', '60', 'Diş', 'hekimi'], shows=['Randevu #1: 2026-12-24 14:00-15:00 Diş hekimi'])
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '16:00', '30', 'Kan', 'tahlili'], shows=['Randevu #2: 2026-12-24 16:00-16:30 Kan tahlili'])
        run_program(self, 'randevu.py', args=['gun', '2026-12-24'], shows=['#1 14:00-15:00 Diş hekimi', '#2 16:00-16:30 Kan tahlili'])

    def test_gun_bos_program(self):
        'gun komutu randevusu olmayan gün için Bu gün randevu yok. satırını gösterir.'
        run_program(self, 'randevu.py', args=['gun', '2026-12-25'], shows=['Bu gün randevu yok.'])

    def test_ertele_satir(self):
        'ertele komutu Randevu #1 ertelendi: 2026-12-25 10:00-11:00 gösterir ve sonra gun 2026-12-25 satırı görünür.'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '14:00', '60', 'Diş', 'hekimi'], shows=['Randevu #1:'])
        run_program(self, 'randevu.py', args=['ertele', '1', '2026-12-25', '10:00'], shows=['Randevu #1 ertelendi: 2026-12-25 10:00-11:00'])
        run_program(self, 'randevu.py', args=['gun', '2026-12-25'], shows=['#1 10:00-11:00 Diş hekimi'])

    def test_sil_satir(self):
        'sil komutu Randevu #1 silindi satırını gösterir; sonra gun Bu gün randevu yok. gösterir.'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '14:00', '60', 'Diş', 'hekimi'], shows=['Randevu #1:'])
        run_program(self, 'randevu.py', args=['sil', '1'], shows=['Randevu #1 silindi'])
        run_program(self, 'randevu.py', args=['gun', '2026-12-24'], shows=['Bu gün randevu yok.'])

    def test_bos_satirlar(self):
        'bos komutu 09:00-10:00 ve 11:00-18:00 satırlarını gösterir (10:00-11:00 randevusu varken).'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '10:00', '60', 'Toplantı'], shows=['Randevu #1:'])
        run_program(self, 'randevu.py', args=['bos', '2026-12-24'], shows=['09:00-10:00', '11:00-18:00'])

    def test_bos_dolu_gun(self):
        'bos komutu boş aralık yoksa Boş zaman yok. gösterir (09:00-17:00 ve 17:00-18:00 randevuları varken).'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '09:00', '480', 'Uzun'], shows=['Randevu #1:'])
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '17:00', '60', 'Kapanış'], shows=['Randevu #2:'])
        run_program(self, 'randevu.py', args=['bos', '2026-12-24'], shows=['Boş zaman yok.'])

    def test_cakisma_mesaji(self):
        'Çakışmada çıkış kodu 2, mesaj çakışma: #1 14:00-15:00 Diş hekimi ve hiçbir kayıt değişmez (gun yalnız #1 gösterir).'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '14:00', '60', 'Diş', 'hekimi'], shows=['Randevu #1:'])
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '14:30', '30', 'Başka'], exit_code=2, shows=['çakışma: #1 14:00-15:00 Diş hekimi'], hides=['Traceback'])
        run_program(self, 'randevu.py', args=['gun', '2026-12-24'], shows=['#1 14:00-15:00 Diş hekimi'], hides=['#2'])

    def test_ertele_cakisma(self):
        'ertele çakışırsa çıkış kodu 2 ve çakışma: #2 11:00-12:00 Kahve mesajı; randevu 1 yerinde kalır (gun 09:00-10:00 gösterir).'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '09:00', '60', 'Ilk'], shows=['Randevu #1:'])
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '11:00', '60', 'Kahve'], shows=['Randevu #2:'])
        run_program(self, 'randevu.py', args=['ertele', '1', '2026-12-24', '10:30'], exit_code=2, shows=['çakışma: #2 11:00-12:00 Kahve'], hides=['Traceback'])
        run_program(self, 'randevu.py', args=['gun', '2026-12-24'], shows=['#1 09:00-10:00 Ilk'])

    def test_gecersiz_tarih(self):
        'Geçersiz tarihte ekle çıkış kodu 2, mesaj geçersiz tarih verir ve kayıt eklenmez (gun Bu gün randevu yok. gösterir).'
        run_program(self, 'randevu.py', args=['ekle', '2026-02-30', '14:00', '60', 'Diş', 'hekimi'], exit_code=2, shows=['geçersiz tarih'], hides=['Traceback', 'Randevu #'])
        run_program(self, 'randevu.py', args=['gun', '2026-12-24'], shows=['Bu gün randevu yok.'])

    def test_gecersiz_saat(self):
        'Geçersiz saatte ekle çıkış kodu 2 ve geçersiz saat mesajı verir, traceback göstermez.'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '24:00', '60', 'Diş', 'hekimi'], exit_code=2, shows=['geçersiz saat'], hides=['Traceback'])

    def test_gecersiz_sure(self):
        'Süre 481 veya sayı olmayan abc olduğunda çıkış kodu 2 ve geçersiz süre mesajı verir.'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '14:00', '481', 'Diş', 'hekimi'], exit_code=2, shows=['geçersiz süre'], hides=['Traceback'])
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '14:00', 'abc', 'Diş', 'hekimi'], exit_code=2, shows=['geçersiz süre'], hides=['Traceback'])

    def test_olmayan_numara(self):
        'Olmayan ya da sayı olmayan numarada sil ve ertele çıkış kodu 2 ve randevu bulunamadı: <no> mesajı verir.'
        run_program(self, 'randevu.py', args=['sil', '7'], exit_code=2, shows=['randevu bulunamadı: 7'], hides=['Traceback'])
        run_program(self, 'randevu.py', args=['sil', 'abc'], exit_code=2, shows=['randevu bulunamadı: abc'], hides=['Traceback'])
        run_program(self, 'randevu.py', args=['ertele', '7', '2026-12-25', '10:00'], exit_code=2, shows=['randevu bulunamadı: 7'], hides=['Traceback'])

    def test_bilinmeyen_komut(self):
        'Bilinmeyen komut listele çıkış kodu 2 ile biter.'
        run_program(self, 'randevu.py', args=['listele'], exit_code=2)

    def test_cok_kelimeli_baslik(self):
        'Başlığın tüm kelimeleri birlikte tek başlık olur: Diş hekimi Ahmet Bey hem ekle hem gun satırında görünür.'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '14:00', '60', 'Diş', 'hekimi', 'Ahmet', 'Bey'], shows=['Randevu #1: 2026-12-24 14:00-15:00 Diş hekimi Ahmet Bey'])
        run_program(self, 'randevu.py', args=['gun', '2026-12-24'], shows=['#1 14:00-15:00 Diş hekimi Ahmet Bey'])

    def test_eksik_arguman(self):
        'Eksik argümanla çağrılan komut ve hiç komut yokken çıkış kodu 2 ile biter.'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24'], exit_code=2, hides=['Traceback'])
        run_program(self, 'randevu.py', args=[], exit_code=2, hides=['Traceback'])

    def test_bos_baslik(self):
        'Yalnız boşluktan oluşan başlıkla ekle çıkış kodu 2 ile biter, kayıt yapılmaz ve traceback gösterilmez.'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '14:00', '60', ' '], exit_code=2, hides=['Traceback', 'Randevu #'])

    def test_gun_gecersiz_tarih(self):
        'gun komutunda geçersiz tarih çıkış kodu 2 ve geçersiz tarih mesajı verir.'
        run_program(self, 'randevu.py', args=['gun', '2026-02-30'], exit_code=2, shows=['geçersiz tarih'], hides=['Traceback'])

    def test_bos_gecersiz_tarih(self):
        'bos komutunda geçersiz tarih çıkış kodu 2 ve geçersiz tarih mesajı verir.'
        run_program(self, 'randevu.py', args=['bos', '2026-13-01'], exit_code=2, shows=['geçersiz tarih'], hides=['Traceback'])

    def test_uc_uca_program(self):
        'Uç uca randevular program tarafından kabul edilir: 13:30-14:00 ardından 14:00-15:00 Randevu #2 olarak eklenir.'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '13:30', '30', 'Ilk'], shows=['Randevu #1: 2026-12-24 13:30-14:00 Ilk'])
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '14:00', '60', 'Ikinci'], shows=['Randevu #2: 2026-12-24 14:00-15:00 Ikinci'])

    def test_sure_sinirlari_program(self):
        'Süre 480 ve 5 kabul edilir (08:00-16:00 ve 08:00-08:05); süre 4 çıkış kodu 2 ve geçersiz süre mesajı verir.'
        run_program(self, 'randevu.py', args=['ekle', '2026-12-24', '08:00', '480', 'Uzun'], shows=['Randevu #1: 2026-12-24 08:00-16:00 Uzun'])
        run_program(self, 'randevu.py', args=['ekle', '2026-12-25', '08:00', '5', 'Kisa'], shows=['Randevu #2: 2026-12-25 08:00-08:05 Kisa'])
        run_program(self, 'randevu.py', args=['ekle', '2026-12-26', '08:00', '4', 'X'], exit_code=2, shows=['geçersiz süre'])


if __name__ == '__main__':
    unittest.main()
