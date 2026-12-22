import unittest
from kosu_hesap import sure_saniye, sure_yazi, tempo, ozet
from program_runner import run_program


class SureSaniyeTests(unittest.TestCase):
    def test_dakika_saniye_bicimi(self):
        'dd:ss biçimindeki süre saniyeye çevrilir: 28:30 verir 1710.'
        self.assertEqual(sure_saniye('28:30'), 1710)

    def test_saat_dakika_saniye_bicimi(self):
        'h:dd:ss biçimindeki süre saniyeye çevrilir: 1:05:00 verir 3900.'
        self.assertEqual(sure_saniye('1:05:00'), 3900)

    def test_bir_saniye_kabul(self):
        'Süre 1 saniye olduğunda 0:01 kabul edilir ve 1 döner.'
        self.assertEqual(sure_saniye('0:01'), 1)

    def test_dakika_ve_saniye_59_kabul(self):
        'Dakika ve saniye alanı 59 olduğunda 59:59 kabul edilir ve 3599 döner.'
        self.assertEqual(sure_saniye('59:59'), 3599)

    def test_saat_dakika_saniye_59_kabul(self):
        'h:dd:ss biçiminde dakika ve saniye 59 iken 1:59:59 kabul edilir ve 7199 döner.'
        self.assertEqual(sure_saniye('1:59:59'), 7199)

    def test_dakika_60_hata(self):
        'dd:ss biçiminde dakika 60 ise ValueError fırlatılır.'
        with self.assertRaises(ValueError):
            sure_saniye('60:00')

    def test_saniye_60_hata(self):
        'Saniye alanı 60 ise ValueError fırlatılır: 05:60 ve 1:05:60 için.'
        with self.assertRaises(ValueError):
            sure_saniye('05:60')
        with self.assertRaises(ValueError):
            sure_saniye('1:05:60')

    def test_saat_bicimde_dakika_60_hata(self):
        'h:dd:ss biçiminde dakika 60 ise ValueError fırlatılır: 1:60:00.'
        with self.assertRaises(ValueError):
            sure_saniye('1:60:00')

    def test_sure_sifir_hata(self):
        'Süre 0 ise ValueError fırlatılır: 0:00 ve 0:00:00 için.'
        with self.assertRaises(ValueError):
            sure_saniye('0:00')
        with self.assertRaises(ValueError):
            sure_saniye('0:00:00')

    def test_bozuk_bicim_hata(self):
        'Biçimi bozuk metinler (harf, tek alan, fazla alan, boş) ValueError fırlatır.'
        for metin in ['abc', '28', '28:30:10:00', '', '28:xx']:
            with self.assertRaises(ValueError):
                sure_saniye(metin)


class SureYaziTests(unittest.TestCase):
    def test_bir_saatten_kisa_d_ss(self):
        'Bir saatten kısa süre d:ss yazılır: 1710 için 28:30, 307 için 5:07.'
        self.assertEqual(sure_yazi(1710), '28:30')
        self.assertEqual(sure_yazi(307), '5:07')

    def test_bir_saat_ve_uzeri_h_dd_ss(self):
        'Bir saat ve daha uzun süre h:dd:ss yazılır: 3900 için 1:05:00.'
        self.assertEqual(sure_yazi(3900), '1:05:00')

    def test_bir_saat_siniri_3599_3600(self):
        'Sınırda 3599 saniye 59:59, 3600 saniye 1:00:00 olarak yazılır.'
        self.assertEqual(sure_yazi(3599), '59:59')
        self.assertEqual(sure_yazi(3600), '1:00:00')


class TempoTests(unittest.TestCase):
    def test_tempo_ornek_5_2_km(self):
        'Tempo 5.2 km ve 1710 saniye için 5:28 verir.'
        self.assertEqual(tempo(5.2, 1710), '5:28')

    def test_tempo_kesir_asagi_atilir(self):
        'Saniyenin küsuratı aşağı atılır: 4 km ve 1000 saniye için 4:10, 3 km ve 1000 saniye için 5:33.'
        self.assertEqual(tempo(4, 1000), '4:10')
        self.assertEqual(tempo(3, 1000), '5:33')

    def test_tempo_tam_bolunen(self):
        'Tam bölünen tempo kesir içermeden yazılır: 10 km ve 3000 saniye için 5:00.'
        self.assertEqual(tempo(10, 3000), '5:00')
        self.assertEqual(tempo(10, 3001), '5:00')


class OzetTests(unittest.TestCase):
    def test_ozet_bos_liste(self):
        'Boş listede adet 0, toplam_km 0, toplam_saniye 0 ve ortalama_tempo None döner, hata fırlatmaz.'
        o = ozet([])
        self.assertEqual(o['adet'], 0)
        self.assertEqual(o['toplam_km'], 0)
        self.assertEqual(o['toplam_saniye'], 0)
        self.assertIsNone(o['ortalama_tempo'])

    def test_ozet_toplamlar_ve_ortalama(self):
        'İki koşuda adet 2, toplam_km 10, toplam_saniye 3300 ve ortalama_tempo 5:30 döner.'
        kosular = [
            {'tarih': '2026-12-01', 'km': 5.2, 'saniye': 1710},
            {'tarih': '2026-12-02', 'km': 4.8, 'saniye': 1590},
        ]
        o = ozet(kosular)
        self.assertEqual(o['adet'], 2)
        self.assertAlmostEqual(o['toplam_km'], 10.0)
        self.assertEqual(o['toplam_saniye'], 3300)
        self.assertEqual(o['ortalama_tempo'], '5:30')

    def test_ozet_tek_kosu(self):
        'Tek koşuda ortalama_tempo o koşunun tempo değeridir: 5.2 km 1710 saniye için 5:28.'
        o = ozet([{'tarih': '2026-12-01', 'km': 5.2, 'saniye': 1710}])
        self.assertEqual(o['adet'], 1)
        self.assertEqual(o['ortalama_tempo'], '5:28')

    def test_ozet_anahtarlar(self):
        'ozet sonucu adet, toplam_km, toplam_saniye ve ortalama_tempo anahtarlarını içerir.'
        o = ozet([{'tarih': '2026-12-01', 'km': 5, 'saniye': 1500}])
        for anahtar in ['adet', 'toplam_km', 'toplam_saniye', 'ortalama_tempo']:
            self.assertIn(anahtar, o)


class ProgramTests(unittest.TestCase):
    def test_ekle_cikti_ornegi(self):
        'ekle komutu kaydı ekler ve Koşu eklendi satırını gösterir: 2026-12-01 5.20 km 28:30 (tempo 5:28 /km).'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5.20', '28:30'], shows=['Koşu eklendi: 2026-12-01 5.20 km 28:30 (tempo 5:28 /km)'], creates={'kosu.json': ['2026-12-01']})

    def test_ekle_virgullu_mesafe(self):
        'Mesafe virgüllü yazılabilir: 5,20 girilince çıktı 5.20 km gösterir.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5,20', '28:30'], shows=['Koşu eklendi: 2026-12-01 5.20 km 28:30 (tempo 5:28 /km)'])

    def test_ekle_en_kucuk_mesafe_0_01(self):
        'En küçük kabul edilen mesafe 0.01 km olarak eklenir ve 0.01 km gösterilir, tempo 50:00 olur.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '0.01', '0:30'], shows=['Koşu eklendi: 2026-12-01 0.01 km 0:30 (tempo 50:00 /km)'])

    def test_ekle_mesafe_0_reddedilir(self):
        'Mesafe 0 ise geçersiz mesafe mesajı çıkar, program 2 ile biter.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '0', '28:30'], shows=['geçersiz mesafe'], exit_code=2)

    def test_ekle_iki_ondalik_siniri(self):
        'Üç ondalıklı mesafe (5.123) geçersiz mesafe sayılır ve 2 ile biter; iki ondalık kabul edilir.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5.123', '28:30'], shows=['geçersiz mesafe'], exit_code=2)
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5.12', '28:30'], shows=['Koşu eklendi: 2026-12-01 5.12 km 28:30'])

    def test_gecersiz_giris_kaydetmez(self):
        'Geçersiz mesafeyle ekle 2 ile biter ve sonraki liste Kayıtlı koşu yok. gösterir.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', 'abc', '28:30'], shows=['geçersiz mesafe'], exit_code=2)
        run_program(self, 'kosu.py', args=['liste'], shows=['Kayıtlı koşu yok.'])

    def test_gecersiz_tarih_yanlis_gun(self):
        'Gerçek olmayan gün (2026-02-30) geçersiz tarih mesajı verir ve 2 ile biter.'
        run_program(self, 'kosu.py', args=['ekle', '2026-02-30', '5', '28:30'], shows=['geçersiz tarih'], exit_code=2)

    def test_gecersiz_tarih_bicim(self):
        'Tarih YYYY-MM-DD biçiminde değilse (01.12.2026) geçersiz tarih mesajı verir ve 2 ile biter.'
        run_program(self, 'kosu.py', args=['ekle', '01.12.2026', '5', '28:30'], shows=['geçersiz tarih'], exit_code=2)

    def test_gecersiz_sure(self):
        'Geçersiz süre (28:60) geçersiz süre mesajı verir ve 2 ile biter.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5', '28:60'], shows=['geçersiz süre'], exit_code=2)

    def test_gecersiz_giris_traceback_yok(self):
        'Geçersiz sürede ekran Traceback göstermez ve program 2 ile biter.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5', 'abc'], hides=['Traceback'], exit_code=2)

    def test_kosu_dosyasi_olusur(self):
        'ekle komutu çalışma klasöründe kosu.json dosyası oluşturup kaydı içine yazar.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5.20', '28:30'], creates={'kosu.json': ['2026-12-01']})

    def test_kayitlar_kapanip_acilinca_kalir(self):
        'Program kapanıp yeniden açıldıktan sonra liste daha önce eklenen koşuyu gösterir.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5.20', '28:30'], shows=['Koşu eklendi'])
        run_program(self, 'kosu.py', args=['liste'], shows=['2026-12-01 | 5.20 km | 28:30 | 5:28 /km'])

    def test_liste_siralama_ve_iki_ondalik(self):
        'Liste her koşuyu bir satırda tarih | km | süre | tempo biçiminde gösterir; 10 km 10.00 km yazılır.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-03', '10', '50:00'], shows=['Koşu eklendi: 2026-12-03 10.00 km 50:00 (tempo 5:00 /km)'])
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5.20', '28:30'], shows=['Koşu eklendi'])
        run_program(self, 'kosu.py', args=['liste'], shows=['2026-12-01 | 5.20 km | 28:30 | 5:28 /km', '2026-12-03 | 10.00 km | 50:00 | 5:00 /km'])

    def test_ozet_toplam_ve_ortalama(self):
        'ozet Toplam ve Ortalama tempo satırlarını gösterir: 2 koşu, 15.20 km, 1:18:30, ortalama 5:09 /km.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-03', '10', '50:00'], shows=['Koşu eklendi'])
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5.20', '28:30'], shows=['Koşu eklendi'])
        run_program(self, 'kosu.py', args=['ozet'], shows=['Toplam: 2 koşu, 15.20 km, 1:18:30', 'Ortalama tempo: 5:09 /km'])

    def test_ozet_bos_kayit(self):
        'Hiç koşu yokken ozet Kayıtlı koşu yok. yazar ve 0 ile biter.'
        run_program(self, 'kosu.py', args=['ozet'], shows=['Kayıtlı koşu yok.'], exit_code=0)

    def test_liste_bos_kayit(self):
        'Hiç koşu yokken liste Kayıtlı koşu yok. yazar.'
        run_program(self, 'kosu.py', args=['liste'], shows=['Kayıtlı koşu yok.'])

    def test_rekor_en_hizli_ve_en_uzun(self):
        'rekor en hızlı koşuyu (tempo 5:00, 2026-12-03) ve en uzun koşuyu (10.00 km) gösterir.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5.20', '28:30'], shows=['Koşu eklendi'])
        run_program(self, 'kosu.py', args=['ekle', '2026-12-03', '10', '50:00'], shows=['Koşu eklendi'])
        run_program(self, 'kosu.py', args=['rekor'], shows=['En hızlı: 2026-12-03 5:00 /km', 'En uzun: 2026-12-03 10.00 km'])

    def test_rekor_esitlikte_eski_tarih(self):
        'Tempo eşitliğinde tarihi önce olan koşu En hızlı olarak gösterilir: 2026-12-02 5:00 /km.'
        run_program(self, 'kosu.py', args=['ekle', '2026-12-05', '10', '50:00'], shows=['Koşu eklendi'])
        run_program(self, 'kosu.py', args=['ekle', '2026-12-02', '5', '25:00'], shows=['Koşu eklendi'])
        run_program(self, 'kosu.py', args=['rekor'], shows=['En hızlı: 2026-12-02 5:00 /km'])

    def test_ozet_ay_filtresi(self):
        'ozet --ay yalnız o ayın koşularını sayar: 2026-12 için 5.20 km, 2026-11 için 5.00 km.'
        run_program(self, 'kosu.py', args=['ekle', '2026-11-20', '5', '25:00'], shows=['Koşu eklendi'])
        run_program(self, 'kosu.py', args=['ekle', '2026-12-01', '5.20', '28:30'], shows=['Koşu eklendi'])
        run_program(self, 'kosu.py', args=['ozet', '--ay', '2026-12'], shows=['Toplam: 1 koşu, 5.20 km, 28:30'])
        run_program(self, 'kosu.py', args=['ozet', '--ay', '2026-11'], shows=['Toplam: 1 koşu, 5.00 km, 25:00'])

    def test_ozet_ay_bos_ay(self):
        'Seçilen ayda koşu yoksa ozet Kayıtlı koşu yok. yazar.'
        run_program(self, 'kosu.py', args=['ekle', '2026-11-20', '5', '25:00'], shows=['Koşu eklendi'])
        run_program(self, 'kosu.py', args=['ozet', '--ay', '2026-10'], shows=['Kayıtlı koşu yok.'])

    def test_ozet_gecersiz_ay(self):
        'Geçersiz --ay değeri (2026-13) ile ozet 2 ile biter ve Traceback göstermez.'
        run_program(self, 'kosu.py', args=['ozet', '--ay', '2026-13'], hides=['Traceback'], exit_code=2)

    def test_liste_ay_gecersiz(self):
        'liste komutunda --ay geçersiz bir argümandır ve program 2 ile biter.'
        run_program(self, 'kosu.py', args=['liste', '--ay', '2026-12'], exit_code=2)

    def test_rekor_ay_gecersiz(self):
        'rekor komutunda --ay geçersiz bir argümandır ve program 2 ile biter.'
        run_program(self, 'kosu.py', args=['rekor', '--ay', '2026-12'], exit_code=2)

    def test_bilinmeyen_komut(self):
        'Bilinmeyen komut (sil) program 2 ile biter ve Traceback göstermez.'
        run_program(self, 'kosu.py', args=['sil'], hides=['Traceback'], exit_code=2)
