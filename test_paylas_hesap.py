import unittest
from paylas_hesap import kurus, paylari_bol, bakiyeler, odemeler
from program_runner import run_program


class HesapTests(unittest.TestCase):
    def test_kurus_tam_sayi(self):
        '''kurus('120') 12000 kuruş döndürür.'''
        self.assertEqual(kurus('120'), 12000)

    def test_kurus_ondalik_nokta(self):
        '''kurus('12.5') 1250 kuruş döndürür.'''
        self.assertEqual(kurus('12.5'), 1250)

    def test_kurus_ondalik_virgul(self):
        '''kurus('12,50') 1250 kuruş döndürür; virgül nokta gibi ondalık ayırıcıdır.'''
        self.assertEqual(kurus('12,50'), 1250)

    def test_kurus_iki_hane_siniri(self):
        '''kurus('12.34') 1234 ve kurus('0.01') 1 döndürür; iki ondalık hane ve en küçük tutar kabul edilir.'''
        self.assertEqual(kurus('12.34'), 1234)
        self.assertEqual(kurus('0.01'), 1)

    def test_kurus_uc_ondalik_hata(self):
        '''kurus('1.234') ve kurus('1,2345') ValueError verir (ikiden fazla ondalık hane).'''
        with self.assertRaises(ValueError):
            kurus('1.234')
        with self.assertRaises(ValueError):
            kurus('1,2345')

    def test_kurus_sayi_olmayan_hata(self):
        '''kurus('abc') ve kurus('') ValueError verir (sayı olmayan metin).'''
        with self.assertRaises(ValueError):
            kurus('abc')
        with self.assertRaises(ValueError):
            kurus('')

    def test_kurus_sifir_hata(self):
        '''kurus('0') ve kurus('0,00') ValueError verir (sıfır tutar).'''
        with self.assertRaises(ValueError):
            kurus('0')
        with self.assertRaises(ValueError):
            kurus('0,00')

    def test_kurus_eksi_hata(self):
        '''kurus('-5') ValueError verir (eksi tutar).'''
        with self.assertRaises(ValueError):
            kurus('-5')

    def test_paylari_bol_artik(self):
        '''paylari_bol(10000, ['A','B','C']) ilk kişiye 3334, diğerlerine 3333 verir.'''
        self.assertEqual(paylari_bol(10000, ['A', 'B', 'C']), {'A': 3334, 'B': 3333, 'C': 3333})

    def test_paylari_bol_dagitim_sirasi(self):
        '''paylari_bol(10, ['A','B','C','D']) artıkları sıraya göre ilk iki kişiye verir: 3,3,2,2 ve toplam 10.'''
        pay = paylari_bol(10, ['A', 'B', 'C', 'D'])
        self.assertEqual(pay, {'A': 3, 'B': 3, 'C': 2, 'D': 2})
        self.assertEqual(sum(pay.values()), 10)

    def test_paylari_bol_tek_kisi(self):
        '''paylari_bol(500, ['Ali']) {'Ali': 500} döndürür.'''
        self.assertEqual(paylari_bol(500, ['Ali']), {'Ali': 500})

    def test_bakiyeler_ornek(self):
        '''12000 kuruşluk harcama, Ali ödeyen, paylar Ali-Veli-Ayse: Ali 8000, Veli -4000, Ayse -4000.'''
        h = [{'odeyen': 'Ali', 'tutar': 12000, 'kisiler': ['Ali', 'Veli', 'Ayse']}]
        self.assertEqual(bakiyeler(h), {'Ali': 8000, 'Veli': -4000, 'Ayse': -4000})

    def test_bakiyeler_odeyen_bolusmede_degil(self):
        '''Ödeyen Ali paylaşanlarda değilken de sonuçta yer alır: Ali 9000, Veli -4500, Ayse -4500.'''
        h = [{'odeyen': 'Ali', 'tutar': 9000, 'kisiler': ['Veli', 'Ayse']}]
        self.assertEqual(bakiyeler(h), {'Ali': 9000, 'Veli': -4500, 'Ayse': -4500})

    def test_bakiyeler_birikim(self):
        '''İki harcama birleşir: Ali 6500, Veli -2500, Ayse -4000.'''
        h = [{'odeyen': 'Ali', 'tutar': 12000, 'kisiler': ['Ali', 'Veli', 'Ayse']},
             {'odeyen': 'Veli', 'tutar': 3000, 'kisiler': ['Ali', 'Veli']}]
        self.assertEqual(bakiyeler(h), {'Ali': 6500, 'Veli': -2500, 'Ayse': -4000})

    def test_odemeler_ornek(self):
        '''Bakiye {A:500,B:-300,C:-200} için [(B,A,300),(C,A,200)] döner.'''
        self.assertEqual(odemeler({'A': 500, 'B': -300, 'C': -200}),
                         [('B', 'A', 300), ('C', 'A', 200)])

    def test_odemeler_esitlik_alacakli(self):
        '''Alacaklılar eşitse adı önce gelen önce öder: [(Can,Ali,100),(Can,Veli,100)].'''
        self.assertEqual(odemeler({'Ali': 100, 'Veli': 100, 'Can': -200}),
                         [('Can', 'Ali', 100), ('Can', 'Veli', 100)])

    def test_odemeler_esitlik_borclu(self):
        '''Borçlular eşitse adı önce gelen önce öder: [(Ali,Veli,100),(Ayse,Veli,100)].'''
        self.assertEqual(odemeler({'Ayse': -100, 'Ali': -100, 'Veli': 200}),
                         [('Ali', 'Veli', 100), ('Ayse', 'Veli', 100)])

    def test_odemeler_herkes_sifir(self):
        '''Bakiyeler hepsi sıfırsa odemeler boş liste döndürür.'''
        self.assertEqual(odemeler({'A': 0, 'B': 0}), [])


class ProgramTests(unittest.TestCase):
    def test_ekle_yeni_harcama_yazar(self):
        '''ekle Ali 120 'Ali,Veli,Ayse' 'Harcama #1 eklendi: Ali 120.00 TL' yazar.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '120', 'Ali,Veli,Ayse'], shows=['Harcama #1 eklendi: Ali 120.00 TL'])

    def test_ekle_virgullu_tutar(self):
        '''ekle Ali '12,5' yazar: 'Harcama #1 eklendi: Ali 12.50 TL'.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '12,5', 'Ali,Veli'], shows=['Harcama #1 eklendi: Ali 12.50 TL'])

    def test_cok_kelimeli_ad_ve_bosluk(self):
        '''Çok kelimeli ad ve virgül çevresindeki boşluklar atılır: liste '#1 Ali Can 30.00 TL: Ali Can, Veli Ak' yazar.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali Can', '30', 'Ali Can , Veli Ak'], shows=['Harcama #1 eklendi: Ali Can 30.00 TL'])
        run_program(self, 'paylas.py', args=['liste'], shows=['#1 Ali Can 30.00 TL: Ali Can, Veli Ak'])

    def test_liste_satiri(self):
        '''liste her harcama için '#1 Ali 10.00 TL: Ali, Veli' satırı yazar.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '10', 'Ali,Veli'])
        run_program(self, 'paylas.py', args=['liste'], shows=['#1 Ali 10.00 TL: Ali, Veli'])

    def test_liste_bos(self):
        '''Hiç harcama yokken liste 'Henüz harcama yok.' yazar.'''
        run_program(self, 'paylas.py', args=['liste'], shows=['Henüz harcama yok.'])

    def test_bakiye_arti_eksi(self):
        '''Ali 120 harcar üç kişiye: bakiye 'Ali: +80.00', 'Veli: -40.00', 'Ayse: -40.00' yazar.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '120', 'Ali,Veli,Ayse'])
        run_program(self, 'paylas.py', args=['bakiye'], shows=['Ali: +80.00', 'Veli: -40.00', 'Ayse: -40.00'])

    def test_bakiye_sifir(self):
        '''Karşılıklı eşit harcamalarda bakiye 'Ali: 0.00' ve 'Veli: 0.00' yazar.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '10', 'Ali,Veli'])
        run_program(self, 'paylas.py', args=['ekle', 'Veli', '10', 'Ali,Veli'])
        run_program(self, 'paylas.py', args=['bakiye'], shows=['Ali: 0.00', 'Veli: 0.00'])

    def test_bakiye_ad_sirasi(self):
        '''Bakiye satırları karakter kodu sırasıyla yazılır: 'Zeynep: -5.00' satırı 'ayse: +5.00' satırından önce gelir.'''
        run_program(self, 'paylas.py', args=['ekle', 'ayse', '10', 'ayse,Zeynep'])
        run_program(self, 'paylas.py', args=['bakiye'], shows=['Zeynep: -5.00\nayse: +5.00'])

    def test_odeme_satirlari(self):
        '''odeme 'Ayse -> Ali: 40.00' ve 'Veli -> Ali: 40.00' satırlarını yazar.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '120', 'Ali,Veli,Ayse'])
        run_program(self, 'paylas.py', args=['odeme'], shows=['Ayse -> Ali: 40.00', 'Veli -> Ali: 40.00'])

    def test_odeme_herkes_odesti(self):
        '''Herkes ödeşmişse odeme 'Herkes ödeşti.' yazar.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '10', 'Ali,Veli'])
        run_program(self, 'paylas.py', args=['ekle', 'Veli', '10', 'Ali,Veli'])
        run_program(self, 'paylas.py', args=['odeme'], shows=['Herkes ödeşti.'])

    def test_sil_yazar(self):
        '''sil 1 'Harcama #1 silindi' yazar.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '10', 'Ali,Veli'])
        run_program(self, 'paylas.py', args=['sil', '1'], shows=['Harcama #1 silindi'])

    def test_sil_sonra_liste_bos(self):
        '''Tek harcama silinince liste 'Henüz harcama yok.' yazar.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '10', 'Ali,Veli'])
        run_program(self, 'paylas.py', args=['sil', '1'])
        run_program(self, 'paylas.py', args=['liste'], shows=['Henüz harcama yok.'])

    def test_numara_tekrar_kullanilmaz(self):
        '''Silinen #1 numarası tekrar kullanılmaz; sonraki ekleme 'Harcama #2 eklendi: Veli 10.00 TL' yazar.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '10', 'Ali,Veli'])
        run_program(self, 'paylas.py', args=['sil', '1'])
        run_program(self, 'paylas.py', args=['ekle', 'Veli', '10', 'Ali,Veli'], shows=['Harcama #2 eklendi: Veli 10.00 TL'])

    def test_kayit_yeniden_acilinca(self):
        '''Harcama program kapanıp açıldıktan sonra liste ve bakiyede durur.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '10', 'Ali,Veli'])
        run_program(self, 'paylas.py', args=['liste'], shows=['#1 Ali 10.00 TL: Ali, Veli'])
        run_program(self, 'paylas.py', args=['bakiye'], shows=['Ali: +5.00'])

    def test_gecersiz_tutar_hata(self):
        '''ekle ile 'abc' veya '0' tutarı 'geçersiz tutar' yazar, çıkış kodu 2, traceback yok ve kayıt yapılmaz.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', 'abc', 'Ali,Veli'], exit_code=2, shows=['geçersiz tutar'], hides=['Traceback'])
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '0', 'Ali,Veli'], exit_code=2, shows=['geçersiz tutar'], hides=['Traceback'])
        run_program(self, 'paylas.py', args=['liste'], shows=['Henüz harcama yok.'])

    def test_olmayan_numara_hata(self):
        '''sil 5 'harcama bulunamadı' yazar, çıkış kodu 2, traceback yok ve mevcut harcama silinmez.'''
        run_program(self, 'paylas.py', args=['ekle', 'Ali', '10', 'Ali,Veli'])
        run_program(self, 'paylas.py', args=['sil', '5'], exit_code=2, shows=['harcama bulunamadı'], hides=['Traceback'])
        run_program(self, 'paylas.py', args=['liste'], shows=['#1 Ali 10.00 TL: Ali, Veli'])

    def test_bilinmeyen_komut(self):
        '''Bilinmeyen komut çıkış kodu 2 ile biter ve traceback göstermez.'''
        run_program(self, 'paylas.py', args=['foo'], exit_code=2, hides=['Traceback'])
