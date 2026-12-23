import unittest
import uuid
from soru_db import SoruDB
from program_runner import run_program


def nova_db():
    return SoruDB('/tmp/soru_%s.db' % uuid.uuid4().hex)


class SoruDBEkleTests(unittest.TestCase):
    def test_db_ekle_ilk_numara_bir(self):
        "SoruDB(yol) boş veritabanına db.ekle('Tarih', 'Osmanli kimdir?', 'Osman') ile eklenen ilk soru 1 döndürür."
        db = nova_db()
        self.assertEqual(db.ekle('Tarih', 'Osmanli kimdir?', 'Osman'), 1)

    def test_db_ekle_sirali_numara(self):
        "ekle('Tarih','S1?','a'), ekle('Tarih','S2?','b'), ekle('Fizik','S3?','c') sırasıyla 1, 2, 3 numara döndürür; argümanlar konu, soru, cevap sırasıdır."
        db = nova_db()
        numbers = [db.ekle('Tarih', 'S1?', 'a'), db.ekle('Tarih', 'S2?', 'b'), db.ekle('Fizik', 'S3?', 'c')]
        self.assertEqual(numbers, [1, 2, 3])

    def test_db_ekle_bosluklar_atilir(self):
        "ekle('  Tarih ', ' Soru? ', 'Osman') sonrası siradaki() tam olarak (1, 'Tarih', 'Soru?') döndürür; konu ve soru baş/son boşlukları atılır."
        db = nova_db()
        db.ekle('  Tarih ', ' Soru? ', 'Osman')
        self.assertEqual(db.siradaki(), (1, 'Tarih', 'Soru?'))

    def test_db_ekle_bos_konu_hata(self):
        '''Boş konu adı ValueError verir.'''
        db = nova_db()
        self.assertRaises(ValueError, db.ekle, '', 'Soru?', 'Osman')

    def test_db_ekle_bos_soru_hata(self):
        '''Yalnız boşluktan oluşan soru metni ValueError verir.'''
        db = nova_db()
        self.assertRaises(ValueError, db.ekle, 'Tarih', '   ', 'Osman')

    def test_db_ekle_bos_cevap_hata(self):
        '''Boş cevap ValueError verir.'''
        db = nova_db()
        self.assertRaises(ValueError, db.ekle, 'Tarih', 'Soru?', '')

    def test_db_ekle_sadece_bosluk_hata(self):
        '''Yalnız boşluklardan oluşan konu, boş sayılıp ValueError verir.'''
        db = nova_db()
        self.assertRaises(ValueError, db.ekle, '   ', 'Soru?', 'Osman')

    def test_db_ekle_hata_kayit_yok(self):
        "ekle('Tarih', '', 'Osman') ValueError verir; sonra ekle('Tarih','Soru?','Osman') 1 döndürür ve istatistik() tam [('Tarih', 1, 0, 0)] verir."
        db = nova_db()
        self.assertRaises(ValueError, db.ekle, 'Tarih', '', 'Osman')
        self.assertEqual(db.ekle('Tarih', 'Soru?', 'Osman'), 1)
        self.assertEqual(db.istatistik(), [('Tarih', 1, 0, 0)])

    def test_db_tablolar_olusur(self):
        '''Yeni bir veritabanı dosyasında tablolar otomatik oluşur; istatistik boş liste döner.'''
        db = nova_db()
        self.assertEqual(db.istatistik(), [])


class SoruDBYanitlaTests(unittest.TestCase):
    def test_db_yanitla_dogru_true(self):
        "ekle('Tarih','Osmanli kimdir?','Osman') sonra yanitla(1, 'Osman') tam olarak True (bool) döndürür."
        db = nova_db()
        db.ekle('Tarih', 'Osmanli kimdir?', 'Osman')
        self.assertIs(db.yanitla(1, 'Osman'), True)

    def test_db_yanitla_yanlis_false(self):
        "ekle('Tarih','Osmanli kimdir?','Osman') sonra yanitla(1, 'Orhan') tam olarak False (bool) döndürür."
        db = nova_db()
        db.ekle('Tarih', 'Osmanli kimdir?', 'Osman')
        self.assertIs(db.yanitla(1, 'Orhan'), False)

    def test_db_yanitla_buyuk_kucuk_bosluk(self):
        "ekle('Tarih','Osmanli kimdir?','Osman') sonra yanitla(1, '  oSMAN ') True döndürür; baş/son boşluk ve büyük/küçük harf karşılaştırmada yok sayılır."
        db = nova_db()
        db.ekle('Tarih', 'Osmanli kimdir?', 'Osman')
        self.assertIs(db.yanitla(1, '  oSMAN '), True)

    def test_db_yanitla_olmayan_keyerror(self):
        "ekle('Tarih','Soru?','Osman') sonra yanitla(0, 'Osman') ve yanitla(2, 'Osman') KeyError verir; argümanlar soru numarası ve cevaptır."
        db = nova_db()
        db.ekle('Tarih', 'Soru?', 'Osman')
        self.assertRaises(KeyError, db.yanitla, 0, 'Osman')
        self.assertRaises(KeyError, db.yanitla, 2, 'Osman')

    def test_db_yanitla_her_cevap_kaydedilir(self):
        "ekle('Tarih','Soru?','Osman') sonra yanitla(1,'Osman') ve yanitla(1,'Orhan') çağrılınca istatistik() tam [('Tarih', 1, 1, 1)] döndürür."
        db = nova_db()
        db.ekle('Tarih', 'Soru?', 'Osman')
        db.yanitla(1, 'Osman')
        db.yanitla(1, 'Orhan')
        self.assertEqual(db.istatistik(), [('Tarih', 1, 1, 1)])


class SoruDBSiradakiTests(unittest.TestCase):
    def test_db_siradaki_bos_none(self):
        '''Hiç soru yokken siradaki None döndürür.'''
        db = nova_db()
        self.assertIsNone(db.siradaki())

    def test_db_siradaki_en_az_dogru(self):
        "ekle('Tarih','Birinci?','A'), ekle('Tarih','Ikinci?','B') ve yanitla(1,'A') sonrası siradaki() tam (2, 'Tarih', 'Ikinci?') döndürür; üçlü (no, konu, soru)."
        db = nova_db()
        db.ekle('Tarih', 'Birinci?', 'A')
        db.ekle('Tarih', 'Ikinci?', 'B')
        db.yanitla(1, 'A')
        self.assertEqual(db.siradaki(), (2, 'Tarih', 'Ikinci?'))

    def test_db_siradaki_esitlik(self):
        "ekle('Tarih','Birinci?','A'), ekle('Tarih','Ikinci?','B'); siradaki()[0] küçük numara 1 olur; yanitla(2,'B') ve yanitla(1,'A') sonrası yine 1 döner."
        db = nova_db()
        db.ekle('Tarih', 'Birinci?', 'A')
        db.ekle('Tarih', 'Ikinci?', 'B')
        self.assertEqual(db.siradaki()[0], 1)
        db.yanitla(2, 'B')
        db.yanitla(1, 'A')
        self.assertEqual(db.siradaki()[0], 1)

    def test_db_siradaki_konu_filtresi(self):
        '''ekle('Tarih','Tarih sorusu?','A'), ekle('Fizik','Fizik sorusu?','B'), yanitla(1,'A'): siradaki() (2,'Fizik','Fizik sorusu?'); siradaki('Tarih') (1,'Tarih','Tarih sorusu?').'''
        db = nova_db()
        db.ekle('Tarih', 'Tarih sorusu?', 'A')
        db.ekle('Fizik', 'Fizik sorusu?', 'B')
        db.yanitla(1, 'A')
        self.assertEqual(db.siradaki(), (2, 'Fizik', 'Fizik sorusu?'))
        self.assertEqual(db.siradaki('Tarih'), (1, 'Tarih', 'Tarih sorusu?'))

    def test_db_siradaki_konu_tam_ad(self):
        '''ekle('Tarih','Soru?','A') sonra siradaki('tarih') None döner: konu adı tam aynı yazılmalıdır.'''
        db = nova_db()
        db.ekle('Tarih', 'Soru?', 'A')
        self.assertIsNone(db.siradaki('tarih'))

    def test_db_siradaki_konu_yok_none(self):
        '''ekle('Tarih','Soru?','A') sonra siradaki('Kimya') None döner: verilen konuda uygun soru yoksa None.'''
        db = nova_db()
        db.ekle('Tarih', 'Soru?', 'A')
        self.assertIsNone(db.siradaki('Kimya'))


class SoruDBIstatistikTests(unittest.TestCase):
    def test_db_istatistik_bos_liste(self):
        '''Hiç soru yokken istatistik boş liste döner.'''
        db = nova_db()
        self.assertEqual(db.istatistik(), [])

    def test_db_istatistik_sayilar(self):
        "Tarih'e 'Birinci?' (cevap Osman) ve 'Ikinci?' (Orhan), Fizik'e 'Isik hizi?' (300) eklenir; 1 yanıtlanır: 'Osman', sonra 'Orhan'; istatistik() [('Fizik', 1, 0, 0), ('Tarih', 2, 1, 1)] döndürür."
        db = nova_db()
        db.ekle('Tarih', 'Birinci?', 'Osman')
        db.ekle('Tarih', 'Ikinci?', 'Orhan')
        db.ekle('Fizik', 'Isik hizi?', '300')
        db.yanitla(1, 'Osman')
        db.yanitla(1, 'Orhan')
        self.assertEqual(db.istatistik(), [('Fizik', 1, 0, 0), ('Tarih', 2, 1, 1)])

    def test_db_istatistik_konu_sirasi(self):
        '''ekle('Tarih','S1?','a'), ekle('fizik','S2?','b'), ekle('Biyoloji','S3?','c') sonra istatistik() konu adlarını ['Biyoloji', 'Tarih', 'fizik'] sırasıyla verir.'''
        db = nova_db()
        db.ekle('Tarih', 'S1?', 'a')
        db.ekle('fizik', 'S2?', 'b')
        db.ekle('Biyoloji', 'S3?', 'c')
        names = [row[0] for row in db.istatistik()]
        self.assertEqual(names, ['Biyoloji', 'Tarih', 'fizik'])

    def test_db_istatistik_tum_yanitlar(self):
        '''ekle('Tarih','Birinci?','Osman'), ekle('Tarih','Ikinci?','Orhan'); yanitla(1,'Osman'), yanitla(1,'x'), yanitla(2,'y') sonra istatistik() [('Tarih', 2, 1, 2)] döndürür.'''
        db = nova_db()
        db.ekle('Tarih', 'Birinci?', 'Osman')
        db.ekle('Tarih', 'Ikinci?', 'Orhan')
        db.yanitla(1, 'Osman')
        db.yanitla(1, 'x')
        db.yanitla(2, 'y')
        self.assertEqual(db.istatistik(), [('Tarih', 2, 1, 2)])


class ProgramTests(unittest.TestCase):
    def test_program_ekle_eklendi_numara(self):
        '''ekle komutu 'eklendi: 1' yazar; numara 1den başlar.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Osmanli kimdir?', 'Osman'], shows=['eklendi: 1'])

    def test_program_numara_ve_kalicilik(self):
        '''Numara her eklemede artar ve kayıtlar program kapandıktan sonra da durur.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Osmanli kurucusu kim?', 'Osman'], shows=['eklendi: 1'])
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Orhan kimdir?', 'Orhan'], shows=['eklendi: 2'])
        run_program(self, 'soru.py', args=['sor'], shows=['1. [Tarih] Osmanli kurucusu kim?'])

    def test_program_cok_kelimeli_konu(self):
        '''Tırnak içinde birden çok kelimelik konu ve soru tek değer olarak kaydedilir ve gösterilir.'''
        run_program(self, 'soru.py', args=['ekle', 'Türk Tarihi', 'Osmanlı\'yı kim kurdu?', 'Osman'], shows=['eklendi: 1'])
        run_program(self, 'soru.py', args=['sor'], shows=['1. [Türk Tarihi] Osmanlı\'yı kim kurdu?'])

    def test_program_veritabani_dosyasi(self):
        '''Eklenen soru, çalışılan klasördeki sorular.db dosyasına yazılır.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Osmanli kurucusu kim?', 'Osman'], shows=['eklendi: 1'], creates={'sorular.db': ['Osmanli kurucusu kim?']})

    def test_program_sor_konu_bos(self):
        '''sor --konu K yalnız o konudan soru gösterir; uygun soru yoksa 'Soru yok.' yazar.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Osmanli kurucusu kim?', 'Osman'], shows=['eklendi: 1'])
        run_program(self, 'soru.py', args=['ekle', 'Matematik', '2 + 2 kac?', '4'], shows=['eklendi: 2'])
        run_program(self, 'soru.py', args=['sor', '--konu', 'Matematik'], shows=['2. [Matematik] 2 + 2 kac?'])
        run_program(self, 'soru.py', args=['sor', '--konu', 'Fizik'], shows=['Soru yok.'])

    def test_program_sor_en_az_dogru(self):
        '''sor, en az doğru yanıtlanmış soruyu gösterir; eşitlikte küçük numara.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Soru bir?', 'A'], shows=['eklendi: 1'])
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Soru iki?', 'B'], shows=['eklendi: 2'])
        run_program(self, 'soru.py', args=['yanitla', '1', 'A'], shows=['doğru'])
        run_program(self, 'soru.py', args=['sor'], shows=['2. [Tarih] Soru iki?'])

    def test_program_sor_bos(self):
        '''Hiç soru yokken sor 'Soru yok.' yazar.'''
        run_program(self, 'soru.py', args=['sor'], shows=['Soru yok.'])

    def test_program_yanitla_dogru(self):
        '''Doğru cevap 'doğru' yazar; baştaki/sondaki boşluk ve büyük/küçük harf farkı önemsizdir.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Osmanli kurucusu kim?', 'Osman'], shows=['eklendi: 1'])
        run_program(self, 'soru.py', args=['yanitla', '1', '  osman '], shows=['doğru'])

    def test_program_yanitla_yanlis(self):
        '''Yanlış cevap 'yanlış, cevap: Osman' yazar.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Osmanli kurucusu kim?', 'Osman'], shows=['eklendi: 1'])
        run_program(self, 'soru.py', args=['yanitla', '1', 'Orhan'], shows=['yanlış, cevap: Osman'])

    def test_program_olmayan_no(self):
        '''Olmayan soru numarası 'soru bulunamadı' yazar ve çıkış kodu 2 olur.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Osmanli kurucusu kim?', 'Osman'], shows=['eklendi: 1'])
        run_program(self, 'soru.py', args=['yanitla', '5', 'Osman'], exit_code=2, shows=['soru bulunamadı'])

    def test_program_istatistik(self):
        '''istatistik her konu için 'konu: N soru, D doğru, Y yanlış' satırı yazar, konular ada göre sıralı.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Birinci?', 'Osman'], shows=['eklendi: 1'])
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Ikinci?', 'Orhan'], shows=['eklendi: 2'])
        run_program(self, 'soru.py', args=['ekle', 'Fizik', 'Isik hizi?', '300'], shows=['eklendi: 3'])
        run_program(self, 'soru.py', args=['yanitla', '1', 'Osman'], shows=['doğru'])
        run_program(self, 'soru.py', args=['yanitla', '1', 'Orhan'], shows=['yanlış, cevap: Osman'])
        run_program(self, 'soru.py', args=['istatistik'], shows=['Fizik: 1 soru, 0 doğru, 0 yanlış', 'Tarih: 2 soru, 1 doğru, 1 yanlış'])

    def test_program_istatistik_bos(self):
        '''Hiç soru yokken istatistik 'Soru yok.' yazar.'''
        run_program(self, 'soru.py', args=['istatistik'], shows=['Soru yok.'])

    def test_program_istatistik_kalici(self):
        '''Verilen yanıtların sayıları program kapanıp yeniden açıldıktan sonra da istatistikte görünür.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Osmanli kurucusu kim?', 'Osman'], shows=['eklendi: 1'])
        run_program(self, 'soru.py', args=['yanitla', '1', 'Orhan'], shows=['yanlış, cevap: Osman'])
        run_program(self, 'soru.py', args=['istatistik'], shows=['Tarih: 1 soru, 0 doğru, 1 yanlış'])

    def test_program_bos_metin_hata(self):
        '''Yalnız boşluktan oluşan konu, hata mesajı ve çıkış kodu 2 verir; kayıt yapılmaz.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', '   ', 'Osman'], exit_code=2, hides=['Traceback'])
        run_program(self, 'soru.py', args=['istatistik'], shows=['Soru yok.'])

    def test_program_eksik_arguman(self):
        '''Eksik argüman çıkış kodu 2 ile biter ve Traceback göstermez.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Osman'], exit_code=2, hides=['Traceback'])

    def test_program_bilinmeyen_komut(self):
        '''Bilinmeyen komut çıkış kodu 2 ile biter ve Traceback göstermez.'''
        run_program(self, 'soru.py', args=['sil', 'Tarih'], exit_code=2, hides=['Traceback'])

    def test_program_sayi_olmayan_no(self):
        '''Sayı olmayan soru numarası çıkış kodu 2 verir, Traceback göstermez ve kayıt değişmez.'''
        run_program(self, 'soru.py', args=['ekle', 'Tarih', 'Osmanli kurucusu kim?', 'Osman'], shows=['eklendi: 1'])
        run_program(self, 'soru.py', args=['yanitla', 'abc', 'Osman'], exit_code=2, hides=['Traceback'])
        run_program(self, 'soru.py', args=['istatistik'], shows=['Tarih: 1 soru, 0 doğru, 0 yanlış'])

    def test_program_hic_komut(self):
        '''Komut verilmezse çıkış kodu 2 olur ve Traceback gösterilmez.'''
        run_program(self, 'soru.py', args=[], exit_code=2, hides=['Traceback'])
