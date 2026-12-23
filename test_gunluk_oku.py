import unittest
from gunluk_oku import oku, say
from program_runner import run_program


class OkuTests(unittest.TestCase):
    def test_gecerli_satir_alanlari(self):
        '''Her gecerli satir tarih, saat, seviye ve mesaj alanlarina ayrilir, dosya sirasiyla doner ve bozuk listesi bostur.'''
        kayit, bozuk = oku('2027-03-01 14:05 HATA Disk dolu\n2027-03-01 15:00 BİLGİ Açıldı\n')
        self.assertEqual(kayit, [{'tarih': '2027-03-01', 'saat': '14:05', 'seviye': 'HATA', 'mesaj': 'Disk dolu'}, {'tarih': '2027-03-01', 'saat': '15:00', 'seviye': 'BİLGİ', 'mesaj': 'Açıldı'}])
        self.assertEqual(bozuk, [])

    def test_mesaj_bosluk_icerir(self):
        '''Mesajin icindeki bosluklar korunur: Disk alani az kaldi tek bir mesajdir.'''
        kayit, bozuk = oku('2027-03-01 14:05 UYARI Disk alani az kaldi\n')
        self.assertEqual(kayit[0]['mesaj'], 'Disk alani az kaldi')
        self.assertEqual(bozuk, [])

    def test_uc_seviye_kabul(self):
        '''BİLGİ, UYARI ve HATA seviyelerinin ucu de kabul edilir ve her biri kayit olur.'''
        kayit, bozuk = oku('2027-03-01 10:00 BİLGİ a\n2027-03-01 10:01 UYARI b\n2027-03-01 10:02 HATA c\n')
        self.assertEqual([k['seviye'] for k in kayit], ['BİLGİ', 'UYARI', 'HATA'])
        self.assertEqual(bozuk, [])

    def test_kucuk_harf_seviye_bozuk(self):
        '''Seviye tam yazimla gelmezse satir bozuktur: hata ve Bilgi satirlari bozuk sayilir (satir 1 ve 2).'''
        kayit, bozuk = oku('2027-03-01 10:00 hata a\n2027-03-01 10:01 Bilgi b\n')
        self.assertEqual(kayit, [])
        self.assertEqual(bozuk, [1, 2])

    def test_bilinmeyen_seviye_bozuk(self):
        '''Uc seviye disindaki KRITIK seviyeli satir bozuk sayilir ve kayit olmaz.'''
        kayit, bozuk = oku('2027-03-01 10:00 KRITIK a\n')
        self.assertEqual(kayit, [])
        self.assertEqual(bozuk, [1])

    def test_tarih_bicimi_bozuk(self):
        '''Tarih YYYY-AA-GG bicminde degilse (2027/03/01) satir bozuk sayilir.'''
        kayit, bozuk = oku('2027/03/01 14:05 HATA x\n')
        self.assertEqual(kayit, [])
        self.assertEqual(bozuk, [1])

    def test_gercek_olmayan_tarih_bozuk(self):
        '''2027-02-30 ve 2027-02-29 (2027 artik yil degil) gercek takvim tarihi olmadigi icin satirlar bozuktur.'''
        kayit, bozuk = oku('2027-02-30 10:00 HATA x\n2027-02-29 10:00 HATA y\n')
        self.assertEqual(kayit, [])
        self.assertEqual(bozuk, [1, 2])

    def test_artik_yil_tarihi_gecerli(self):
        '''2028-02-29 gercek bir tarihtir (artik yil) ve satir kayit olarak kabul edilir.'''
        kayit, bozuk = oku('2028-02-29 10:00 HATA x\n')
        self.assertEqual(len(kayit), 1)
        self.assertEqual(kayit[0]['tarih'], '2028-02-29')
        self.assertEqual(bozuk, [])

    def test_saat_siniri_kabul(self):
        '''Saat 00:00 ve 23:59 sinirlarda da gecerlidir ve iki satir da kayit olur.'''
        kayit, bozuk = oku('2027-03-01 00:00 BİLGİ a\n2027-03-01 23:59 BİLGİ b\n')
        self.assertEqual(len(kayit), 2)
        self.assertEqual(bozuk, [])

    def test_saat_siniri_red(self):
        '''Saat 24:00 ve 23:60 gecersizdir; iki satir da bozuk sayilir (satir 1 ve 2).'''
        kayit, bozuk = oku('2027-03-01 24:00 BİLGİ a\n2027-03-01 23:60 BİLGİ b\n')
        self.assertEqual(kayit, [])
        self.assertEqual(bozuk, [1, 2])

    def test_bos_satir_numara_tutar(self):
        '''Tamamen bos satirlar kayit da bozuk da sayilmaz ama satir numarasinda yer tutar: bozuk satir 4 numaralidir.'''
        kayit, bozuk = oku('\n2027-03-01 14:05 BİLGİ a\n\n2027-03-01 bozuk\n')
        self.assertEqual(len(kayit), 1)
        self.assertEqual(bozuk, [4])

    def test_yalniz_bosluk_bozuk(self):
        '''Yalnizca bosluklardan olusan satir bos satir sayilmaz, bozuk satir sayilir (satir 1).'''
        kayit, bozuk = oku('   \n')
        self.assertEqual(kayit, [])
        self.assertEqual(bozuk, [1])

    def test_fazla_bosluk_bozuk(self):
        '''Parcalar arasinda fazla bosluk veya bastaki bosluk olan satirlar bozuktur (satir 1 ve 2).'''
        kayit, bozuk = oku('2027-03-01  14:05 HATA x\n 2027-03-01 14:05 HATA x\n')
        self.assertEqual(kayit, [])
        self.assertEqual(bozuk, [1, 2])

    def test_bos_metin(self):
        '''Bos metin icin kayit listesi ve bozuk listesi ikisi de bostur.'''
        self.assertEqual(oku(''), ([], []))


class SayTests(unittest.TestCase):
    def test_say_sayar(self):
        '''say her seviyenin kac kayit oldugunu BİLGİ, UYARI, HATA anahtarlariyla dondurur.'''
        kayit, _ = oku('2027-03-01 10:00 BİLGİ a\n2027-03-01 10:01 UYARI b\n2027-03-01 10:02 HATA c\n2027-03-01 10:03 HATA d\n')
        self.assertEqual(say(kayit), {'BİLGİ': 1, 'UYARI': 1, 'HATA': 2})

    def test_say_yok_seviye_sifir(self):
        '''Hic gecmeyen seviyelerin sayisi 0 olarak doner.'''
        kayit, _ = oku('2027-03-01 10:00 HATA x\n')
        self.assertEqual(say(kayit), {'BİLGİ': 0, 'UYARI': 0, 'HATA': 1})

    def test_say_bos_liste(self):
        '''Bos kayit listesi icin ucu de 0 olan sozluk doner.'''
        self.assertEqual(say([]), {'BİLGİ': 0, 'UYARI': 0, 'HATA': 0})


class ProgramTests(unittest.TestCase):
    def test_dort_satir_sayilar(self):
        '''Program BİLGİ, UYARI, HATA ve bozuk sayilarini gosterir: 1, 1, 2 ve bozuk 1.'''
        run_program(self, 'gunluk.py', args=['gunluk.txt'], files={'gunluk.txt': '2027-03-01 14:05 HATA Disk dolu\n2027-03-01 15:00 BİLGİ Açıldı\n2027-03-02 09:10 UYARI Bellek az\n2027-03-02 09:11 HATA Ağ kesildi\nbozuk satir\n'}, shows=['BİLGİ: 1', 'UYARI: 1', 'HATA: 2', 'bozuk: 1'])

    def test_gun_filtresi_sayilar(self):
        '''--gun 2027-03-02 ile yalniz o gunun kayitlari sayilir (BİLGİ: 0, UYARI: 1, HATA: 1) ama bozuk sayisi dosyanin tamamindan 1 kalir.'''
        run_program(self, 'gunluk.py', args=['gunluk.txt', '--gun', '2027-03-02'], files={'gunluk.txt': '2027-03-01 14:05 HATA Disk dolu\n2027-03-01 15:00 BİLGİ Açıldı\n2027-03-02 09:10 UYARI Bellek az\n2027-03-02 09:11 HATA Ağ kesildi\nbozuk satir\n'}, shows=['BİLGİ: 0', 'UYARI: 1', 'HATA: 1', 'bozuk: 1'])

    def test_gun_bos_gun_sayilar(self):
        '''--gun ile kaydi olmayan bir gun verilirse sayilar 0 olur, bozuk sayisi yine 1 gosterilir ve program normal biter (cikis kodu 0).'''
        run_program(self, 'gunluk.py', args=['gunluk.txt', '--gun', '2027-03-05'], files={'gunluk.txt': '2027-03-01 14:05 HATA Disk dolu\nbozuk satir\n'}, shows=['BİLGİ: 0', 'UYARI: 0', 'HATA: 0', 'bozuk: 1'])

    def test_gecersiz_takvim_gunu_kabul(self):
        '''--gun 2027-02-30 kalip olarak gecerlidir: program normal biter (cikis kodu 0), kayit saymaz ve BİLGİ: 0 ile HATA: 0 gosterir.'''
        run_program(self, 'gunluk.py', args=['gunluk.txt', '--gun', '2027-02-30'], files={'gunluk.txt': '2027-03-01 14:05 HATA Disk dolu\nbozuk satir\n'}, shows=['BİLGİ: 0', 'HATA: 0', 'bozuk: 1'], hides=['Traceback'])

    def test_hatalar_listesi(self):
        '''--hatalar dort sayi satirindan sonra her HATA kaydini dosya sirasiyla tarih saat mesaj bicminde gosterir; UYARI ve BİLGİ mesajlari gosterilmez.'''
        run_program(self, 'gunluk.py', args=['gunluk.txt', '--hatalar'], files={'gunluk.txt': '2027-03-01 14:05 HATA Disk dolu\n2027-03-01 15:00 BİLGİ Açıldı\n2027-03-02 09:10 UYARI Bellek az\n2027-03-02 09:11 HATA Ağ kesildi\n'}, shows=['2027-03-01 14:05 Disk dolu', '2027-03-02 09:11 Ağ kesildi'], hides=['Bellek az', 'Açıldı'])

    def test_gun_ve_hatalar(self):
        '''--gun ile --hatalar birlikte verilirse yalniz o gunun HATA kayitlari listelenir: 2027-03-02 09:11 Ağ kesildi gorunur, 2027-03-01 kaydi gorunmez.'''
        run_program(self, 'gunluk.py', args=['gunluk.txt', '--gun', '2027-03-02', '--hatalar'], files={'gunluk.txt': '2027-03-01 14:05 HATA Disk dolu\n2027-03-02 09:10 UYARI Bellek az\n2027-03-02 09:11 HATA Ağ kesildi\n'}, shows=['2027-03-02 09:11 Ağ kesildi'], hides=['2027-03-01 14:05 Disk dolu'])

    def test_dosya_yok(self):
        '''Dosya yoksa program dosya bulunamadı: yok.txt yazar, cikis kodu 2 olur ve traceback gorunmez.'''
        run_program(self, 'gunluk.py', args=['yok.txt'], exit_code=2, shows=['dosya bulunamadı: yok.txt'], hides=['Traceback'])

    def test_gecersiz_gun_bicimi(self):
        '''--gun 2027/03/02 (YYYY-AA-GG bicminde degil) icin program anlasilir bir mesaj gosterir (mesajin yazimi serbest), mesaj verilen degeri (2027/03/02) icerir, cikis kodu 2 olur ve traceback gorunmez.'''
        run_program(self, 'gunluk.py', args=['gunluk.txt', '--gun', '2027/03/02'], files={'gunluk.txt': '2027-03-01 14:05 HATA Disk dolu\n'}, exit_code=2, shows=['2027/03/02'], hides=['Traceback'])

    def test_gecersiz_gun_metni(self):
        '''--gun bugun gibi tarih olmayan bir metin icin program anlasilir bir mesaj gosterir, mesaj 'bugun' degerini icerir, cikis kodu 2 olur ve traceback gorunmez.'''
        run_program(self, 'gunluk.py', args=['gunluk.txt', '--gun', 'bugun'], files={'gunluk.txt': '2027-03-01 14:05 HATA Disk dolu\n'}, exit_code=2, shows=['bugun'], hides=['Traceback'])
