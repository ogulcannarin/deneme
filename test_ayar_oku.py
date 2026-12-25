import unittest
from ayar_oku import oku, HataliSatir, karsilastir
from program_runner import run_program


class OkuTests(unittest.TestCase):
    def test_ad_ve_deger_sozlugu(self):
        '''oku her ad = değer satırını {ad: değer} sözlüğüne koyar.'''
        self.assertEqual(oku('a = 1\nb = metin'), {'a': '1', 'b': 'metin'})

    def test_bosluk_atilir(self):
        '''Ad ve değerin baştaki ve sondaki boşlukları atılır.'''
        self.assertEqual(oku('   ad   =   deger  '), {'ad': 'deger'})

    def test_bos_deger(self):
        '''Değer boş olabilir: ad = ve ad= değeri boş metin ("") yapar.'''
        self.assertEqual(oku('ad =\nbir='), {'ad': '', 'bir': ''})

    def test_deger_icinde_esittir(self):
        '''Değer ilk = den sonraki her metindir; içinde = geçebilir.'''
        self.assertEqual(oku('url = a=b=c'), {'url': 'a=b=c'})

    def test_deger_icinde_diyez(self):
        '''Satır ortasındaki # yorum değildir, değerin parçasıdır.'''
        self.assertEqual(oku('a = x # y'), {'a': 'x # y'})

    def test_bos_satirlar_atlanir(self):
        '''Boş satırlar atlanır ve sonuçta yer almaz.'''
        self.assertEqual(oku('\na = 1\n\n\nb = 2\n'), {'a': '1', 'b': '2'})

    def test_yorum_satirlari_atlanir(self):
        '''# ile başlayan satırlar, baştaki boşluklardan sonra da olsa, atlanır.'''
        self.assertEqual(oku('# not\n   # girintili\na = 1'), {'a': '1'})

    def test_yalniz_bosluk_satiri_bos_sayilir(self):
        '''Yalnız boşluk ve sekmeden oluşan satır boş satır sayılır, hata vermez.'''
        self.assertEqual(oku('a = 1\n \t \nb = 2'), {'a': '1', 'b': '2'})

    def test_buyuk_kucuk_harf_ayri(self):
        '''Ad büyük/küçük harfe duyarlıdır: Port ve port ayrı iki ayardır.'''
        self.assertEqual(oku('Port = 1\nport = 2'), {'Port': '1', 'port': '2'})

    def test_esittir_yoksa_hatali_satir(self):
        '''= içermeyen satır HataliSatir verir ve satir değeri 2 olur.'''
        with self.assertRaises(HataliSatir) as cm:
            oku('a = 1\nxyz')
        self.assertEqual(cm.exception.satir, 2)

    def test_bos_ad_hatali_satir(self):
        '''Adı boş olan satır (= 5) HataliSatir verir; satir değeri 1 olur.'''
        with self.assertRaises(HataliSatir) as cm:
            oku('= 5')
        self.assertEqual(cm.exception.satir, 1)

    def test_tekrarlanan_ad_hatali_satir(self):
        '''Aynı adın ikinci geçişi HataliSatir verir; satir ikinci geçişin numarasıdır (3).'''
        with self.assertRaises(HataliSatir) as cm:
            oku('a=1\nb=2\na=3')
        self.assertEqual(cm.exception.satir, 3)

    def test_tekrarlanan_ad_bosluklar_atilarak_karsilastirilir(self):
        '''Ad boşluklar atıldıktan sonra karşılaştırılır: a ve  a  aynı addır, satir 2 olur.'''
        with self.assertRaises(HataliSatir) as cm:
            oku('a = 1\n  a  = 2')
        self.assertEqual(cm.exception.satir, 2)

    def test_satir_numarasi_atlananlari_sayar(self):
        '''Atlanan boş ve yorum satırları numaralandırmada sayılır: hatalı satır 4 olur.'''
        with self.assertRaises(HataliSatir) as cm:
            oku('# c\n\na=1\nxyz')
        self.assertEqual(cm.exception.satir, 4)

    def test_ilk_hatali_satir_bildirilir(self):
        '''Birden fazla hatalı satır varsa ilk hatalı satırın numarası (1) bildirilir.'''
        with self.assertRaises(HataliSatir) as cm:
            oku('a\nb')
        self.assertEqual(cm.exception.satir, 1)

    def test_hatali_satir_valueerror_turundendir(self):
        '''HataliSatir sınıfı ValueError dan türemiştir.'''
        self.assertTrue(issubclass(HataliSatir, ValueError))

    def test_bos_metin_bos_sozluk(self):
        '''Boş metin boş sözlük döndürür.'''
        self.assertEqual(oku(''), {})


class KarsilastirTests(unittest.TestCase):
    def test_eklenen_silinen_degisen(self):
        '''Yalnız yenide olan ad eklenen, yalnız eskide olan silinen, değeri değişen ad degisen listesine girer.'''
        eski = {'a': '1', 'b': '2', 'c': '3'}
        yeni = {'b': '2', 'c': '9', 'd': '4'}
        self.assertEqual(karsilastir(eski, yeni), {'eklenen': ['d'], 'silinen': ['a'], 'degisen': ['c']})

    def test_ayni_deger_raporlanmaz(self):
        '''Her iki dosyada aynı değere sahip ayar hiçbir listede yer almaz.'''
        s = {'a': '1', 'b': 'x'}
        self.assertEqual(karsilastir(s, dict(s)), {'eklenen': [], 'silinen': [], 'degisen': []})

    def test_listeler_alfabetik(self):
        '''eklenen listesi Python un olağan metin sıralamasıyla sıralanır: A, Z, a, b.'''
        yeni = {'b': '1', 'a': '1', 'Z': '1', 'A': '1'}
        self.assertEqual(karsilastir({}, yeni)['eklenen'], ['A', 'Z', 'a', 'b'])

    def test_degisen_listesi_sirali(self):
        '''degisen listesi de alfabetik sıralanır: m, x, y.'''
        eski = {'y': '1', 'x': '1', 'm': '1'}
        yeni = {'y': '2', 'x': '2', 'm': '2'}
        self.assertEqual(karsilastir(eski, yeni)['degisen'], ['m', 'x', 'y'])

    def test_bos_sozlukler(self):
        '''Iki boş sözlük için üç liste de boştur.'''
        self.assertEqual(karsilastir({}, {}), {'eklenen': [], 'silinen': [], 'degisen': []})

    def test_buyuk_kucuk_harf_farki(self):
        '''Port eskide, port yenideyse Port silinen, port eklenen sayılır.'''
        r = karsilastir({'Port': '1'}, {'port': '1'})
        self.assertEqual(r['silinen'], ['Port'])
        self.assertEqual(r['eklenen'], ['port'])

    def test_bos_eski_deger_degisen_sayilir(self):
        '''Eski değeri boş, yenisi dolu olan ayar degisen listesindedir.'''
        self.assertEqual(karsilastir({'a': ''}, {'a': 'x'})['degisen'], ['a'])

    def test_sonuc_uc_anahtar(self):
        '''karsilastir sonucunun anahtarları tam olarak eklenen, silinen ve degisen dir.'''
        self.assertEqual(set(karsilastir({}, {}).keys()), {'eklenen', 'silinen', 'degisen'})


class ProgramTests(unittest.TestCase):
    def test_program_fark_listesi(self):
        '''Program farkları + ad = değer, - ad = değer ve ~ ad: eski -> yeni satırlarıyla gösterir, çıkış kodu 0.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt'], files={'eski.txt': 'a = 1\nb = 2\nc = 3\n', 'yeni.txt': 'a = 1\nb = 5\nd = 4\n'}, shows=['- c = 3', '~ b: 2 -> 5', '+ d = 4'], hides=['a = 1'], exit_code=0)

    def test_program_ozet_sayilar(self):
        '''--ozet ile yalnız eklenen: 1, silinen: 1, değişen: 1 satırı gösterilir, ayrıntılar gösterilmez.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt', '--ozet'], files={'eski.txt': 'a = 1\nb = 2\nc = 3\n', 'yeni.txt': 'a = 1\nb = 5\nd = 4\n'}, shows=['eklenen: 1, silinen: 1, değişen: 1'], hides=['+ d = 4', '- c = 3', '~ b'], exit_code=0)

    def test_program_eklenen_sayisi_ozet(self):
        '''--ozet ile iki eklenen ayar eklenen: 2, silinen: 0, değişen: 0 olarak gösterilir.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt', '--ozet'], files={'eski.txt': '', 'yeni.txt': 'a = 1\nb = 2\n'}, shows=['eklenen: 2, silinen: 0, değişen: 0'], exit_code=0)

    def test_program_fark_yok(self):
        '''Fark yoksa program fark yok yazar ve çıkış kodu 0 olur.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt'], files={'eski.txt': 'a = 1\n', 'yeni.txt': 'a = 1\n'}, shows=['fark yok'], hides=['eklenen'], exit_code=0)

    def test_program_ozet_ile_fark_yok(self):
        '''Fark yokken --ozet verilse de program fark yok yazar, sayı satırı yazmaz.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt', '--ozet'], files={'eski.txt': 'a = 1\n', 'yeni.txt': 'a = 1\n'}, shows=['fark yok'], hides=['eklenen'], exit_code=0)

    def test_program_eksik_ilk_dosya(self):
        '''Eski dosya yoksa dosya bulunamadı: yok.txt yazılır, Traceback görünmez, çıkış kodu 2 olur.'''
        run_program(self, 'ayar_fark.py', args=['yok.txt', 'yeni.txt'], files={'yeni.txt': 'a = 1\n'}, shows=['dosya bulunamadı: yok.txt'], hides=['Traceback'], exit_code=2)

    def test_program_eksik_ikinci_dosya(self):
        '''Yeni dosya yoksa dosya bulunamadı: yok.txt yazılır ve çıkış kodu 2 olur.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yok.txt'], files={'eski.txt': 'a = 1\n'}, shows=['dosya bulunamadı: yok.txt'], hides=['Traceback'], exit_code=2)

    def test_program_iki_dosya_da_eksik(self):
        '''İki dosya da yoksa yalnız eski dosya için dosya bulunamadı: e1.txt yazılır, e2.txt yazılmaz, çıkış kodu 2.'''
        run_program(self, 'ayar_fark.py', args=['e1.txt', 'e2.txt'], shows=['dosya bulunamadı: e1.txt'], hides=['e2.txt', 'Traceback'], exit_code=2)

    def test_program_yeni_dosyada_hatali_satir(self):
        '''Yeni dosyadaki hatalı satır yeni.txt: hatalı satır 2 olarak yazılır, çıkış kodu 2, Traceback yok.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt'], files={'eski.txt': 'a = 1\n', 'yeni.txt': 'a = 1\nxyz\n'}, shows=['yeni.txt: hatalı satır 2'], hides=['Traceback'], exit_code=2)

    def test_program_eski_dosyada_hatali_satir(self):
        '''Eski dosyadaki tekrarlanan ad eski.txt: hatalı satır 3 olarak yazılır, çıkış kodu 2.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt'], files={'eski.txt': 'a = 1\n\na = 2\n', 'yeni.txt': 'a = 1\n'}, shows=['eski.txt: hatalı satır 3'], hides=['yeni.txt', 'Traceback'], exit_code=2)

    def test_program_iki_dosyada_hatali_satir(self):
        '''İki dosyada da hata varsa yalnız eski.txt: hatalı satır 1 yazılır, yeni.txt hatası yazılmaz, çıkış kodu 2.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt'], files={'eski.txt': 'x\n', 'yeni.txt': 'y\n'}, shows=['eski.txt: hatalı satır 1'], hides=['yeni.txt'], exit_code=2)

    def test_program_cok_kelimeli_ad_ve_deger(self):
        '''Birden çok kelimeli ad ve değer tam olarak gösterilir: + site adı = Benim Sitem.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt'], files={'eski.txt': '', 'yeni.txt': 'site adı = Benim Sitem\n'}, shows=['+ site adı = Benim Sitem'], exit_code=0)

    def test_program_deger_icinde_esittir(self):
        '''Değerin içindeki = işareti korunur: + url = a=b.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt'], files={'eski.txt': '', 'yeni.txt': 'url = a=b\n'}, shows=['+ url = a=b'], exit_code=0)

    def test_program_yorum_ve_bos_satirlar_atlanir(self):
        '''Yorum ve boş satırlar fark listesine girmez: yalnız + x = 1 gösterilir.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt'], files={'eski.txt': '# not\n\n', 'yeni.txt': '# baska\n   \nx = 1\n'}, shows=['+ x = 1'], hides=['# not', '# baska'], exit_code=0)

    def test_program_buyuk_kucuk_harf_farki(self):
        '''Port ve port farklı ayarlardır: - Port = 1 ve + port = 1 ayrı satırlar olarak gösterilir.'''
        run_program(self, 'ayar_fark.py', args=['eski.txt', 'yeni.txt'], files={'eski.txt': 'Port = 1\n', 'yeni.txt': 'port = 1\n'}, shows=['- Port = 1', '+ port = 1'], exit_code=0)
