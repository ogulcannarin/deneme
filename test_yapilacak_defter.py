import unittest
from yapilacak_defter import Defter
from program_runner import run_program


class DefterTests(unittest.TestCase):
    def test_numara_1den_baslar(self):
        "Defter().ekle('süt al') 1, sonraki ekle('ekmek') 2 döndürmeli; numaralar 1'den başlayıp birer artmalı (ekle metni tek argüman olarak alır)."
        d = Defter()
        self.assertEqual(d.ekle('süt al'), 1)
        self.assertEqual(d.ekle('ekmek'), 2)

    def test_ekle_dis_bosluk_kirpilir_ic_bosluk_korunur(self):
        "ekle('  süt   al  ') metnin baş ve sondaki boşluklarını kırpmalı, aradaki çoklu boşlukları koruyarak isler() [(1, 'süt   al', False)] vermeli."
        d = Defter()
        d.ekle('  süt   al  ')
        self.assertEqual(d.isler(), [(1, 'süt   al', False)])

    def test_ekle_bos_metin_valueerror(self):
        '''ekle boş veya yalnız boşluklardan oluşan metin için ValueError verir.'''
        d = Defter()
        self.assertRaises(ValueError, d.ekle, '')
        self.assertRaises(ValueError, d.ekle, '   ')
        self.assertEqual(d.isler(), [])

    def test_isler_bossa_bos_liste(self):
        '''Yeni bir Defter için isler boş liste döndürür.'''
        self.assertEqual(Defter().isler(), [])

    def test_isler_numara_sirasiyla_doner(self):
        '''isler işleri numara sırasıyla (no, metin, bitti_mi) üçlüleri olarak döndürür; silinen iş listede yoktur.'''
        d = Defter()
        d.ekle('a')
        d.ekle('b')
        d.ekle('c')
        d.sil(2)
        self.assertEqual(d.isler(), [(1, 'a', False), (3, 'c', False)])

    def test_silinen_numara_tekrar_kullanilmaz(self):
        '''Silinen işin numarası bir daha kullanılmaz; sonraki ekle bir sonraki yeni numarayı verir.'''
        d = Defter()
        d.ekle('a')
        d.sil(1)
        self.assertEqual(d.ekle('b'), 2)

    def test_bitir_isaretler(self):
        '''bitir işi bitmiş olarak işaretler; isler bitti_mi için True döndürür.'''
        d = Defter()
        d.ekle('a')
        d.bitir(1)
        self.assertEqual(d.isler(), [(1, 'a', True)])

    def test_bitir_olmayan_keyerror(self):
        '''Olmayan numara için bitir KeyError verir.'''
        d = Defter()
        self.assertRaises(KeyError, d.bitir, 5)

    def test_bitir_zaten_bitmis_valueerror(self):
        '''Zaten bitmiş bir iş için bitir ValueError verir ve iş durumu değişmez.'''
        d = Defter()
        d.ekle('a')
        d.bitir(1)
        self.assertRaises(ValueError, d.bitir, 1)
        self.assertEqual(d.isler(), [(1, 'a', True)])

    def test_sil_siler(self):
        '''sil işi listeden kaldırır.'''
        d = Defter()
        d.ekle('a')
        d.sil(1)
        self.assertEqual(d.isler(), [])

    def test_sil_olmayan_keyerror(self):
        '''Olmayan numara için sil KeyError verir.'''
        d = Defter()
        self.assertRaises(KeyError, d.sil, 3)

    def test_geri_bossa_valueerror(self):
        '''Geri alınacak işlem yokken geri ValueError verir.'''
        self.assertRaises(ValueError, Defter().geri)

    def test_geri_ekleme_isi_kaldirir(self):
        '''geri, en son başarılı ekle işlemini geri alır ve eklenen işi kaldırır.'''
        d = Defter()
        d.ekle('a')
        d.geri()
        self.assertEqual(d.isler(), [])

    def test_geri_ekleme_numara_tekrar_kullanilmaz(self):
        '''Geri alınan bir eklemenin numarası bir daha kullanılmaz.'''
        d = Defter()
        d.ekle('a')
        d.geri()
        self.assertEqual(d.ekle('b'), 2)

    def test_geri_bitirmeyi_acar(self):
        '''geri, bitir işlemini geri alır; iş yeniden açık olur.'''
        d = Defter()
        d.ekle('a')
        d.bitir(1)
        d.geri()
        self.assertEqual(d.isler(), [(1, 'a', False)])

    def test_geri_silmeyi_geri_getirir(self):
        '''geri, sil işlemini geri alır; iş aynı numarayla ve önceki durumuyla geri gelir.'''
        d = Defter()
        d.ekle('a')
        d.ekle('b')
        d.bitir(2)
        d.sil(2)
        d.geri()
        self.assertEqual(d.isler(), [(1, 'a', False), (2, 'b', True)])

    def test_geri_art_arda_eski_islemleri_geri_alir(self):
        '''Art arda geri çağrıları daha eski işlemleri sırayla geri alır; geçmiş bitince ValueError verir.'''
        d = Defter()
        d.ekle('a')
        d.ekle('b')
        d.bitir(1)
        d.geri()
        self.assertEqual(d.isler(), [(1, 'a', False), (2, 'b', False)])
        d.geri()
        self.assertEqual(d.isler(), [(1, 'a', False)])
        d.geri()
        self.assertEqual(d.isler(), [])
        self.assertRaises(ValueError, d.geri)

    def test_kurucu_kayitli_isleri_yukler(self):
        '''Defter(isler=..., sonraki_no=4) verilen işleri ve durumlarını yükler; ekle numaralamaya 4'ten devam eder.'''
        d = Defter(isler=[(1, 'a', False), (3, 'c', True)], sonraki_no=4)
        self.assertEqual(d.isler(), [(1, 'a', False), (3, 'c', True)])
        self.assertEqual(d.ekle('d'), 4)

    def test_sonraki_no_bir_sonraki_numaradir(self):
        '''sonraki_no, ekle'nin vereceği bir sonraki numarayı verir; Defter() için 1'dir.'''
        d = Defter()
        self.assertEqual(d.sonraki_no, 1)
        d.ekle('a')
        self.assertEqual(d.sonraki_no, 2)


class YapilacakProgramTests(unittest.TestCase):
    def test_cik_ile_normal_kapanir(self):
        '''cik yazılınca program 0 koduyla kapanır ve liste boş işleri 'İş yok.' yazar.'''
        run_program(self, 'yapilacak.py', stdin='liste\ncik\n', shows=['İş yok.'])

    def test_girdi_bitince_kapanir(self):
        '''Girdi cik olmadan bitince program normal biçimde (0 koduyla) kapanır ve ekle çıktısını gösterir.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\n', shows=['1. eklendi'])

    def test_ekle_birden_cok_kelime(self):
        '''ekle birden çok kelimeli metni tek iş olarak ekler; liste '[ ] 1. süt al' yazar.'''
        run_program(self, 'yapilacak.py', stdin='ekle süt al\nekle ekmek\nliste\ncik\n', shows=['1. eklendi', '2. eklendi', '[ ] 1. süt al', '[ ] 2. ekmek'])

    def test_bitir_isaretler_program(self):
        '''bitir <no> '1. bitti' yazar ve liste işi '[x] 1. a' olarak gösterir.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\nbitir 1\nliste\ncik\n', shows=['1. bitti', '[x] 1. a'])

    def test_bitir_zaten_bitmis_hata(self):
        '''Zaten bitmiş bir işi bitir komutu 'hata: iş zaten bitmiş' yazar.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\nbitir 1\nbitir 1\ncik\n', shows=['hata: iş zaten bitmiş'])

    def test_sil_program(self):
        '''sil <no> '1. silindi' yazar ve silinen iş listede görünmez.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\nekle b\nsil 1\nliste\ncik\n', shows=['1. silindi', '[ ] 2. b'], hides=['[ ] 1. a'])

    def test_liste_bossa_is_yok(self):
        '''Hiç iş yokken liste 'İş yok.' yazar.'''
        run_program(self, 'yapilacak.py', stdin='liste\ncik\n', shows=['İş yok.'])

    def test_geri_son_islemi_alir(self):
        '''geri son eklemeyi geri alır, 'geri alındı' yazar ve eklenen iş listede yoktur.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\nekle b\ngeri\nliste\ncik\n', shows=['geri alındı', '[ ] 1. a'], hides=['[ ] 2. b'])

    def test_geri_art_arda_program(self):
        '''Art arda geri, bitir ve ekleme işlemlerini sırayla geri alır; sonunda liste 'İş yok.' yazar.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\nbitir 1\ngeri\ngeri\nliste\ncik\n', shows=['İş yok.'], hides=['[ ] 1. a'])

    def test_geri_bitirmeyi_acar_program(self):
        '''geri bitir işlemini geri alır; liste işi yeniden '[ ] 1. a' olarak gösterir.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\nbitir 1\ngeri\nliste\ncik\n', shows=['[ ] 1. a'])

    def test_geri_silmeyi_geri_getirir_program(self):
        '''geri sil işlemini geri alır; silinen iş aynı numarayla '[ ] 1. a' olarak geri gelir.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\nekle b\nsil 1\ngeri\nliste\ncik\n', shows=['[ ] 1. a', '[ ] 2. b'])

    def test_geri_bos_hata(self):
        '''Geri alınacak işlem yokken geri 'hata: geri alınacak işlem yok' yazar.'''
        run_program(self, 'yapilacak.py', stdin='geri\ncik\n', shows=['hata: geri alınacak işlem yok'])

    def test_geri_eklemede_numara_tekrar_kullanilmaz_program(self):
        '''Geri alınan eklemenin numarası tekrar kullanılmaz; sonraki ekleme '2. eklendi' yazar.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\ngeri\nekle b\nliste\ncik\n', shows=['2. eklendi', '[ ] 2. b'], hides=['[ ] 1. b'])

    def test_silinen_numara_tekrar_kullanilmaz_program(self):
        '''Silinen işin numarası tekrar kullanılmaz; sonraki ekleme '2. eklendi' yazar.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\nsil 1\nekle b\ncik\n', shows=['2. eklendi'])

    def test_olmayan_numara_hata(self):
        '''Olmayan numarayla bitir veya sil 'hata: iş bulunamadı' yazar.'''
        run_program(self, 'yapilacak.py', stdin='bitir 9\nsil 9\ncik\n', shows=['hata: iş bulunamadı'])

    def test_metin_gerekli_hata(self):
        '''Metinsiz ekle 'hata: metin gerekli' yazar.'''
        run_program(self, 'yapilacak.py', stdin='ekle\ncik\n', shows=['hata: metin gerekli'])

    def test_numara_gerekli_hata(self):
        '''Eksik veya sayı olmayan numarayla bitir/sil 'hata: numara gerekli' yazar.'''
        run_program(self, 'yapilacak.py', stdin='bitir\nsil abc\ncik\n', shows=['hata: numara gerekli'])

    def test_bilinmeyen_komut_hata(self):
        '''Tanınmayan komut 'hata: bilinmeyen komut' yazar.'''
        run_program(self, 'yapilacak.py', stdin='yap x\ncik\n', shows=['hata: bilinmeyen komut'])

    def test_hata_sonra_devam(self):
        '''Hatadan sonra program kapanmaz; sonraki satırları işler ve '[ ] 1. a' gösterir.'''
        run_program(self, 'yapilacak.py', stdin='yap\nbitir 9\nekle a\nliste\ncik\n', shows=['1. eklendi', '[ ] 1. a'])

    def test_bos_satirlar_atlanir(self):
        '''Boş satırlar çıktı üretmeden atlanır; ekle sonucu '1. eklendi' yazılır ve hata yazılmaz.'''
        run_program(self, 'yapilacak.py', stdin='\n\nekle a\n\ncik\n', shows=['1. eklendi'], hides=['hata'])

    def test_liste_yeniden_acilista_korunur(self):
        '''Program kapanıp yeniden açılınca işler ve bitmiş durumları korunur: '[x] 1. süt al' ve '[ ] 2. ekmek'.'''
        run_program(self, 'yapilacak.py', stdin='ekle süt al\nekle ekmek\nbitir 1\ncik\n')
        run_program(self, 'yapilacak.py', stdin='liste\ncik\n', shows=['[x] 1. süt al', '[ ] 2. ekmek'])

    def test_numara_yeniden_acilista_devam_eder(self):
        '''Yeniden açılıştan sonra numaralama devam eder: silinen 2 kullanılmaz, yeni iş '3. eklendi' olur.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\nekle b\nsil 2\ncik\n')
        run_program(self, 'yapilacak.py', stdin='ekle c\nliste\ncik\n', shows=['3. eklendi', '[ ] 1. a', '[ ] 3. c'])

    def test_geri_gecmisi_yeniden_acilista_bos(self):
        '''Geri alma geçmişi yeni açılışta boştur: geri 'hata: geri alınacak işlem yok' yazar, iş kalır.'''
        run_program(self, 'yapilacak.py', stdin='ekle a\ncik\n')
        run_program(self, 'yapilacak.py', stdin='geri\nliste\ncik\n', shows=['hata: geri alınacak işlem yok', '[ ] 1. a'])

    def test_isler_json_yazilir(self):
        '''Eklenen işler çalışma klasöründeki isler.json dosyasına yazılır ve dosyada metin bulunur.'''
        run_program(self, 'yapilacak.py', stdin='ekle ekmek\ncik\n', shows=['1. eklendi'], creates={'isler.json': ['ekmek']})
