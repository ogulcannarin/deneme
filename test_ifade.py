import unittest
from ifade import hesapla, bicimle
from program_runner import run_program


class HesaplaTests(unittest.TestCase):
    def test_carpma_oncelikli(self):
        'Istenen: 2 + 3 * 4 ifadesi 14 verir; çarpma toplamadan önce yapılır.'
        self.assertEqual(hesapla('2 + 3 * 4', {}), 14)

    def test_tam_sayi_bicimi_hesap(self):
        'Istenen: 123 sayısı tek başına 123 olarak hesaplanır.'
        self.assertEqual(hesapla('123', {}), 123)

    def test_soldan_saga_cikarma(self):
        'Istenen: 8 - 3 - 2 ifadesi 3 verir; aynı öncelikli işlemler soldan sağa yapılır.'
        self.assertEqual(hesapla('8 - 3 - 2', {}), 3)

    def test_soldan_saga_bolme(self):
        'Istenen: 8 / 4 / 2 ifadesi 1 verir; bölme soldan sağa yapılır.'
        self.assertEqual(hesapla('8 / 4 / 2', {}), 1)

    def test_parantez(self):
        'Istenen: (1 + 2) * 3 ifadesi 9 verir; parantez önceliği değiştirir.'
        self.assertEqual(hesapla('(1 + 2) * 3', {}), 9)

    def test_carpma_once_cikarma(self):
        'Istenen: 2 - 3 * 4 ifadesi -10 verir.'
        self.assertEqual(hesapla('2 - 3 * 4', {}), -10)

    def test_ondalik_sayi(self):
        'Istenen: 4.5 * 2 ifadesi 9 ve 1.5 + 1.5 ifadesi 3 değerini verir.'
        self.assertEqual(hesapla('4.5 * 2', {}), 9)
        self.assertEqual(hesapla('1.5 + 1.5', {}), 3)

    def test_bas_eksi_degisken(self):
        'Istenen: x = 5 iken -x ifadesi -5 verir; başta eksi işareti çalışır.'
        self.assertEqual(hesapla('-x', {'x': 5}), -5)

    def test_carpandan_sonra_eksi(self):
        'Istenen: 2 * -3 ifadesi -6 verir.'
        self.assertEqual(hesapla('2 * -3', {}), -6)

    def test_eksi_parantez(self):
        'Istenen: -(2 + 3) ifadesi -5 verir.'
        self.assertEqual(hesapla('-(2 + 3)', {}), -5)

    def test_degisken_degeri(self):
        'Istenen: a_1 + _b * 2 ifadesi, a_1=1 ve _b=3 iken 7 verir; değişken adları _ ile başlayabilir ve rakam içerebilir.'
        self.assertEqual(hesapla('a_1 + _b * 2', {'a_1': 1, '_b': 3}), 7)

    def test_tanimsiz_degisken(self):
        'Istenen: tanımsız y değişkeni KeyError verir ve hata nesnesinin ilk öğesi y adıdır.'
        with self.assertRaises(KeyError) as cm:
            hesapla('y + 1', {'x': 1})
        self.assertEqual(cm.exception.args[0], 'y')

    def test_bos_metin(self):
        'Istenen: boş metin ValueError verir.'
        with self.assertRaises(ValueError):
            hesapla('', {})

    def test_eksik_parantez(self):
        'Istenen: eksik kapanış parantezi içeren (1 + 2 ifadesi ValueError verir.'
        with self.assertRaises(ValueError):
            hesapla('(1 + 2', {})

    def test_eksik_islem_sonu(self):
        'Istenen: 2 + ifadesi ValueError verir.'
        with self.assertRaises(ValueError):
            hesapla('2 +', {})

    def test_taninmayan_karakter(self):
        'Istenen: tanınmayan karakter içeren 2 $ 3 ifadesi ValueError verir.'
        with self.assertRaises(ValueError):
            hesapla('2 $ 3', {})

    def test_sifira_bolme(self):
        'Istenen: sıfıra bölme (1 / 0 ve 5 / (2 - 2)) ZeroDivisionError verir.'
        with self.assertRaises(ZeroDivisionError):
            hesapla('1 / 0', {})
        with self.assertRaises(ZeroDivisionError):
            hesapla('5 / (2 - 2)', {})


class BicimleTests(unittest.TestCase):
    def test_tam_sayi_gosterimi(self):
        'Istenen: bicimle(14.0) sondaki sıfırı ve noktayı atarak "14" döndürür.'
        self.assertEqual(bicimle(14.0), '14')

    def test_ondalik_basamak(self):
        'Istenen: bicimle(2.5) "2.5" döndürür.'
        self.assertEqual(bicimle(2.5), '2.5')

    def test_varsayilan_iki_hane(self):
        'Istenen: ondalik verilmezse 2 hane kullanılır; bicimle(1/3) "0.33" döndürür.'
        self.assertEqual(bicimle(1 / 3), '0.33')

    def test_dort_hane(self):
        'Istenen: bicimle(1/3, ondalik=4) "0.3333" döndürür.'
        self.assertEqual(bicimle(1 / 3, ondalik=4), '0.3333')

    def test_on_hane(self):
        'Istenen: ondalik=10 sınırında bicimle(1/3, 10) "0.3333333333" döndürür.'
        self.assertEqual(bicimle(1 / 3, 10), '0.3333333333')

    def test_sifir_hane(self):
        'Istenen: ondalik=0 sınırında bicimle(2.5, 0) yarıyı yukarı yuvarlayıp "3" döndürür.'
        self.assertEqual(bicimle(2.5, 0), '3')

    def test_yuvarlama_yukari(self):
        'Istenen: tam ortadaki 0.125 değeri ondalik=2 ile "0.13" olur (sıfırdan uzaklaşarak yuvarlama).'
        self.assertEqual(bicimle(0.125), '0.13')

    def test_yuvarlama_eksi_uzak(self):
        'Istenen: tam ortadaki -0.125 değeri ondalik=2 ile "-0.13" olur.'
        self.assertEqual(bicimle(-0.125), '-0.13')

    def test_eksi_sifir(self):
        'Istenen: eksi sıfır (-0.0) "0" olarak yazılır.'
        self.assertEqual(bicimle(-0.0), '0')

    def test_yuvarlamayla_eksi_sifir(self):
        'Istenen: -0.001 ondalik=2 ile yuvarlanınca eksi sıfır olur ve "0" yazılır.'
        self.assertEqual(bicimle(-0.001), '0')

    def test_tam_sayi_girdisi(self):
        'Istenen: tam sayı 5 girdisi "5" olarak yazılır.'
        self.assertEqual(bicimle(5), '5')

    def test_sondaki_sifirlar(self):
        'Istenen: 1.10 değeri varsayılan ayarla "1.1" olarak yazılır; sondaki sıfır atılır.'
        self.assertEqual(bicimle(1.10), '1.1')

    def test_negatif_ondalik(self):
        'Istenen: -2.5 değeri "-2.5" olarak yazılır.'
        self.assertEqual(bicimle(-2.5), '-2.5')


class ProgramTests(unittest.TestCase):
    def test_atama_gosterir(self):
        'Istenen: satır "a = 2 + 3" girildiğinde "a = 5" gösterilir.'
        run_program(self, 'hesap.py', stdin='a = 2 + 3\n', shows=['a = 5'])

    def test_yalniz_ifade(self):
        'Istenen: yalnız ifade satırı "2 * 3" için sonucu "6" olarak gösterir.'
        run_program(self, 'hesap.py', stdin='2 * 3\ncik\n', shows=['6'])

    def test_liste_sirali(self):
        'Istenen: liste satırı değişkenleri ada göre sıralı "a = 1" ve "b = 2" satırlarıyla gösterir.'
        run_program(self, 'hesap.py', stdin='b = 2\na = 1\nliste\n', shows=['a = 1\nb = 2'])

    def test_liste_bos(self):
        'Istenen: değişken yokken liste satırı "Değişken yok." gösterir.'
        run_program(self, 'hesap.py', stdin='liste\n', shows=['Değişken yok.'])

    def test_sil(self):
        'Istenen: sil x satırı x değişkenini siler, "x silindi" gösterir ve sonra liste boş olur.'
        run_program(self, 'hesap.py', stdin='x = 4\nsil x\nliste\n', shows=['x silindi', 'Değişken yok.'])

    def test_tanimsiz_satir(self):
        'Istenen: tanımsız y kullanan satır "hata: tanımsız değişken: y" gösterir ve program sonraki satıra geçer (2 + 2 sonucu 4).'
        run_program(self, 'hesap.py', stdin='y + 1\n2 + 2\n', shows=['hata: tanımsız değişken: y', '4'])

    def test_sil_tanimsiz(self):
        'Istenen: var olmayan değişkeni silme "hata: tanımsız değişken: yok" gösterir.'
        run_program(self, 'hesap.py', stdin='sil yok\n', shows=['hata: tanımsız değişken: yok'])

    def test_sifira_bolme_satiri(self):
        'Istenen: sıfıra bölme satırı "hata: sıfıra bölme" gösterir.'
        run_program(self, 'hesap.py', stdin='1 / 0\n', shows=['hata: sıfıra bölme'])

    def test_gecersiz_satir(self):
        'Istenen: bozuk ifade satırı "2 +" "hata: geçersiz ifade" gösterir.'
        run_program(self, 'hesap.py', stdin='2 +\n', shows=['hata: geçersiz ifade'])

    def test_hatali_satir_degistirmez(self):
        'Istenen: hatalı satır hiçbir değişkeni değiştirmez; b = a + 1 / 0 satırı b değişkenini oluşturmaz.'
        run_program(self, 'hesap.py', stdin='a = 3\nb = a + 1 / 0\nliste\n', shows=['hata: sıfıra bölme', 'a = 3'], hides=['b = '])

    def test_kalici_kayit(self):
        'Istenen: x = 7 değişkeni program kapandıktan sonra yeniden açılınca liste satırında "x = 7" olarak görünür.'
        run_program(self, 'hesap.py', stdin='x = 7\n')
        run_program(self, 'hesap.py', stdin='liste\n', shows=['x = 7'])

    def test_silme_kalici(self):
        'Istenen: silinen değişken a yeniden açılan programda da yoktur; b ise durur.'
        run_program(self, 'hesap.py', stdin='a = 1\nb = 2\n')
        run_program(self, 'hesap.py', stdin='sil a\n', shows=['a silindi'])
        run_program(self, 'hesap.py', stdin='liste\n', shows=['b = 2'], hides=['a = 1'])

    def test_dosya_olusur(self):
        'Istenen: değişken eklenince bulunulan klasörde degiskenler.json dosyası oluşur ve a anahtarını içerir.'
        run_program(self, 'hesap.py', stdin='a = 1\n', creates={'degiskenler.json': ['"a"']})

    def test_ondalik_dort(self):
        'Istenen: --ondalik 4 ile 1 / 3 "0.3333" olarak gösterilir.'
        run_program(self, 'hesap.py', args=['--ondalik', '4'], stdin='1 / 3\n', shows=['0.3333'])

    def test_varsayilan_iki_hane_programi(self):
        'Istenen: --ondalik verilmezse 1 / 3 "0.33" olarak gösterilir.'
        run_program(self, 'hesap.py', stdin='1 / 3\n', shows=['0.33'])

    def test_ondalik_sifir(self):
        'Istenen: --ondalik 0 ile 7 / 2 yuvarlanarak "4" olarak gösterilir.'
        run_program(self, 'hesap.py', args=['--ondalik', '0'], stdin='7 / 2\n', shows=['4'])

    def test_ondalik_on(self):
        'Istenen: --ondalik 10 sınırı kabul edilir; 1 / 3 "0.3333333333" olarak gösterilir.'
        run_program(self, 'hesap.py', args=['--ondalik', '10'], stdin='1 / 3\n', shows=['0.3333333333'])

    def test_saklanan_yuvarlanmaz(self):
        'Istenen: --ondalik 1 iken x = 1 / 3 "x = 0.3" gösterir; saklanan değer yuvarlanmadığı için x * 1000 "333.3" gösterir ve "333300" göstermez.'
        run_program(self, 'hesap.py', args=['--ondalik', '1'], stdin='x = 1 / 3\nx * 1000\n', shows=['x = 0.3', '333.3'], hides=['333300'])

    def test_ondalik_on_bir(self):
        'Istenen: --ondalik 11 geçersizdir; program çıkış kodu 2 ile biter ve Traceback göstermez.'
        run_program(self, 'hesap.py', args=['--ondalik', '11'], exit_code=2, hides=['Traceback'])

    def test_ondalik_gecersiz_metin(self):
        'Istenen: --ondalik abc tam sayı değildir; program çıkış kodu 2 ile biter ve Traceback göstermez.'
        run_program(self, 'hesap.py', args=['--ondalik', 'abc'], exit_code=2, hides=['Traceback'])

    def test_bozuk_kayit(self):
        'Istenen: bozuk degiskenler.json dosyası için mesajda "kayıt dosyası okunamadı" yazar, Traceback göstermez ve çıkış kodu 2 olur.'
        run_program(self, 'hesap.py', files={'degiskenler.json': '{bozuk'}, exit_code=2, shows=['kayıt dosyası okunamadı'], hides=['Traceback'])

    def test_bos_satir_atlanir(self):
        'Istenen: iki boş satırdan sonra 2 + 2 girildiğinde boş satırlar atlanır, 4 gösterilir ve çıkış kodu 0 olur.'
        run_program(self, 'hesap.py', stdin='\n\n2 + 2\n', shows=['4'], exit_code=0)

    def test_cik_bitirir(self):
        'Istenen: cik satırı programı normal (0 kodu ile) bitirir; cik sonrası satır işlenmez ve x = 9 gösterilmez.'
        run_program(self, 'hesap.py', stdin='2 + 2\ncik\nx = 9\n', shows=['4'], hides=['x = 9'], exit_code=0)

    def test_girdi_biter(self):
        'Istenen: girdi cik olmadan bitince program 0 koduyla normal biter ve 2 + 2 sonucu 4 gösterilir.'
        run_program(self, 'hesap.py', stdin='2 + 2\n', shows=['4'], exit_code=0)
