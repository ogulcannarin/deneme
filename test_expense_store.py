import unittest
import uuid
from decimal import Decimal
from expense_store import ExpenseStore
from program_runner import run_program


def new_path():
    return '/tmp/harcama_' + uuid.uuid4().hex + '.json'


class ExpenseStoreTests(unittest.TestCase):
    def test_kayit_tutar_aciklama_ve_tarihi_saklar(self):
        "ExpenseStore(yol).add('12,50', 'kahve', '2024-03-05') sonrası entries() tam olarak [('2024-03-05', '12,50', 'kahve')] döner: (tarih YYYY-MM-DD, tutar metni, açıklama) demetleri."
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        self.assertEqual(store.entries(), [('2024-03-05', '12,50', 'kahve')])

    def test_entries_ekleme_sirasini_korur(self):
        "add('1,00', 'su', '2024-03-01') ve add('2,00', 'ekmek', '2024-03-02') sonrası entries() eklenme sırasıyla (tarih YYYY-MM-DD, tutar metni, açıklama) demetlerinin listesini döner."
        store = ExpenseStore(new_path())
        store.add('1,00', 'su', '2024-03-01')
        store.add('2,00', 'ekmek', '2024-03-02')
        self.assertEqual(store.entries(), [('2024-03-01', '1,00', 'su'), ('2024-03-02', '2,00', 'ekmek')])

    def test_cok_kelimeli_aciklama_degismeden_saklanir(self):
        "add('4,00', 'kahve ve simit', '2024-03-05') sonrası entries()[0][2] açıklamayı 'kahve ve simit' olarak, hiç değiştirmeden döndürür."
        store = ExpenseStore(new_path())
        store.add('4,00', 'kahve ve simit', '2024-03-05')
        self.assertEqual(store.entries()[0][2], 'kahve ve simit')

    def test_ay_toplami_yalnizca_o_ayi_toplar(self):
        "add(tutar, açıklama, tarih) tarihi 'YYYY-MM-DD' ve tutarı '12,50' gibi virgül ondalıklı metin alır; month_total(yıl, ay) yalnızca o ayın harcamalarını Decimal olarak toplar."
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        store.add('4,25', 'ekmek', '2024-03-31')
        store.add('100,00', 'kira', '2024-04-01')
        store.add('1,00', 'su', '2024-02-29')
        self.assertEqual(store.month_total(2024, 3), Decimal('16.75'))

    def test_diger_ayin_toplami(self):
        "add(tutar, açıklama, tarih) tarihi 'YYYY-MM-DD' ve tutarı '12,50' gibi virgül ondalıklı metin alır; month_total(2024, 4) yalnızca Nisan 2024 harcamalarını Decimal olarak döner."
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        store.add('100,00', 'kira', '2024-04-01')
        self.assertEqual(store.month_total(2024, 4), Decimal('100'))

    def test_ay_siniri_yil_gecisi(self):
        "add('5,00', 'a', '2023-12-31') ve add('2,00', 'b', '2024-01-01') sonrası month_total(2024, 1) Decimal döner; 2023-12-31 tarihli harcama toplama girmez."
        store = ExpenseStore(new_path())
        store.add('5,00', 'a', '2023-12-31')
        store.add('2,00', 'b', '2024-01-01')
        self.assertEqual(store.month_total(2024, 1), Decimal('2'))

    def test_ayni_aydaki_iki_harcama_toplanir(self):
        "add('12,50', 'kahve', '2024-03-05') ve add('7,25', 'otobus', '2024-03-06') sonrası month_total(2024, 3) iki tutarın Decimal toplamını döner; tarihler 'YYYY-MM-DD'."
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        store.add('7,25', 'otobus', '2024-03-06')
        self.assertEqual(store.month_total(2024, 3), Decimal('19.75'))

    def test_tek_ondalik_basamak_kabul_edilir(self):
        "add('12,5', 'kahve', '2024-03-05') tek ondalık basamaklı tutarı kabul eder (tarih 'YYYY-MM-DD'); month_total(2024, 3) Decimal('12.5') döner."
        store = ExpenseStore(new_path())
        store.add('12,5', 'kahve', '2024-03-05')
        self.assertEqual(store.month_total(2024, 3), Decimal('12.5'))

    def test_bir_kurus_kabul_edilir(self):
        "add('0,01', 'sakiz', '2024-03-05') tutarı geçerli kabul eder (tarih 'YYYY-MM-DD'); month_total(2024, 3) Decimal('0.01') döner."
        store = ExpenseStore(new_path())
        store.add('0,01', 'sakiz', '2024-03-05')
        self.assertEqual(store.month_total(2024, 3), Decimal('0.01'))

    def test_gecersiz_tutar_valueerror_verir(self):
        "add(tutar, 'x', '2024-03-05') şu tutarları ValueError ile reddetmeli: '12.50' (nokta ondalık), '-5,00' (eksi), 'abc' (harf), '' (boş)."
        store = ExpenseStore(new_path())
        for bad in ['12.50', '-5,00', 'abc', '']:
            with self.assertRaises(ValueError):
                store.add(bad, 'x', '2024-03-05')

    def test_kayitlar_dosyada_kalir(self):
        "add('12,50', 'kahve', '2024-03-05') sonrası aynı dosya yoluyla yeni ExpenseStore entries() [('2024-03-05', '12,50', 'kahve')] ve month_total(2024, 3) Decimal('12.50') döner."
        path = new_path()
        first = ExpenseStore(path)
        first.add('12,50', 'kahve', '2024-03-05')
        second = ExpenseStore(path)
        self.assertEqual(second.entries(), [('2024-03-05', '12,50', 'kahve')])
        self.assertEqual(second.month_total(2024, 3), Decimal('12.50'))

    def test_tamsayi_tutar_metni_saklanir(self):
        "add('120', 'kahve', '2024-03-05') ve add('1250', 'kira', '2024-03-06') sonrası entries() tutarları aynen metin olarak tutan (tarih, tutar, açıklama) demetlerini döner."
        store = ExpenseStore(new_path())
        store.add('120', 'kahve', '2024-03-05')
        store.add('1250', 'kira', '2024-03-06')
        self.assertEqual(store.entries(), [('2024-03-05', '120', 'kahve'), ('2024-03-06', '1250', 'kira')])

    def test_binlik_nokta_tutar_metni_saklanir(self):
        "add('1.250,00', 'kira', '2024-03-05') tutarı normalleştirilmeden saklanır; entries() tam olarak [('2024-03-05', '1.250,00', 'kira')] döner (tarih 'YYYY-MM-DD')."
        store = ExpenseStore(new_path())
        store.add('1.250,00', 'kira', '2024-03-05')
        self.assertEqual(store.entries(), [('2024-03-05', '1.250,00', 'kira')])

    def test_binlik_nokta_tam_sayi_kabul_edilir(self):
        "add('1.250') ondalık kısmı olmayan binlik noktalı tutarı kabul eder; month_total(2024, 3) Decimal('1250') döner."
        store = ExpenseStore(new_path())
        store.add('1.250', 'kira', '2024-03-05')
        self.assertEqual(store.month_total(2024, 3), Decimal('1250'))

    def test_binlik_ve_tamsayi_tutarlar_ay_toplamina_girer(self):
        "1.250,00, 120 ve 12.345,67 tutarları aynı ayda toplanır; month_total(2024, 3) Decimal('13715.67') döner."
        store = ExpenseStore(new_path())
        store.add('1.250,00', 'kira', '2024-03-05')
        store.add('120', 'kahve', '2024-03-06')
        store.add('12.345,67', 'tatil', '2024-03-07')
        self.assertEqual(store.month_total(2024, 3), Decimal('13715.67'))

    def test_hatali_binlik_bicimler_reddedilir(self):
        "add() '1.25,00', '12.50' ve '1.2500,00' tutarlarını (binlik gruplar tam üç haneli değil) ValueError ile reddeder."
        store = ExpenseStore(new_path())
        for bad in ['1.25,00', '12.50', '1.2500,00']:
            with self.assertRaises(ValueError):
                store.add(bad, 'x', '2024-03-05')


class HarcamaProgramTests(unittest.TestCase):
    def test_listele_kaydedilen_harcamayi_gosterir(self):
        'ekle 12,50 kahve ile kaydedilen harcama sonraki "listele" ciktisinda "12,50 kahve" olarak gorunur.'
        run_program(self, "harcama.py", args=["ekle", "12,50", "kahve"])
        run_program(self, "harcama.py", args=["listele"], shows=["12,50 kahve"])

    def test_toplam_iki_harcamanin_toplamini_gosterir(self):
        'ekle 12,50 kahve ve ekle 7,25 otobus sonrasi "toplam" "19,75" gosterir ve "19.75" gostermez.'
        run_program(self, "harcama.py", args=["ekle", "12,50", "kahve"])
        run_program(self, "harcama.py", args=["ekle", "7,25", "otobus"])
        run_program(self, "harcama.py", args=["toplam"], shows=["19,75"], hides=["19.75"])

    def test_toplam_kapatilip_acildiktan_sonra_korunur(self):
        'Harcama kapatilip yeniden acildiktan sonra "toplam" hala "12,50" gosterir.'
        run_program(self, "harcama.py", args=["ekle", "12,50", "kahve"])
        run_program(self, "harcama.py", args=["toplam"], shows=["12,50"])

    def test_listele_iki_harcamayi_birlikte_gosterir(self):
        'ekle 12,50 kahve ve ekle 7,25 otobus sonrasi "listele" iki satiri da "12,50 kahve" ve "7,25 otobus" olarak gosterir.'
        run_program(self, "harcama.py", args=["ekle", "12,50", "kahve"])
        run_program(self, "harcama.py", args=["ekle", "7,25", "otobus"])
        run_program(self, "harcama.py", args=["listele"], shows=["12,50 kahve", "7,25 otobus"])

    def test_cok_kelimeli_aciklama_listelenir(self):
        'ekle 4,00 kahve ve simit ile kaydedilen aciklama "listele" ciktisinda "4,00 kahve ve simit" olarak gorunur.'
        run_program(self, "harcama.py", args=["ekle", "4,00", "kahve", "ve", "simit"])
        run_program(self, "harcama.py", args=["listele"], shows=["4,00 kahve ve simit"])

    def test_noktali_tutar_cikis_kodu_2(self):
        'ekle 12.50 kahve (noktali tutar) hata ile biter; cikis kodu 2 olur.'
        run_program(self, "harcama.py", args=["ekle", "12.50", "kahve"], exit_code=2)

    def test_harfli_tutar_cikis_kodu_2(self):
        'ekle abc kahve (harfli tutar) hata ile biter; cikis kodu 2 olur.'
        run_program(self, "harcama.py", args=["ekle", "abc", "kahve"], exit_code=2)

    def test_program_tamsayi_tutar_listelenir(self):
        'ekle 120 kahve ile kaydedilen harcama "listele" ciktisinda "120 kahve" olarak gorunur.'
        run_program(self, "harcama.py", args=["ekle", "120", "kahve"])
        run_program(self, "harcama.py", args=["listele"], shows=["120 kahve"])

    def test_program_binlik_tutar_listelenir(self):
        'ekle 1.250,00 kira ile kaydedilen harcama "listele" ciktisinda "1.250,00 kira" olarak gorunur.'
        run_program(self, "harcama.py", args=["ekle", "1.250,00", "kira"])
        run_program(self, "harcama.py", args=["listele"], shows=["1.250,00 kira"])

    def test_program_binlik_ve_tamsayi_toplami(self):
        'ekle 1.250,00 kira ve ekle 120 kahve sonrasi "toplam" "1370,00" gosterir ve "1370.00" gostermez.'
        run_program(self, "harcama.py", args=["ekle", "1.250,00", "kira"])
        run_program(self, "harcama.py", args=["ekle", "120", "kahve"])
        run_program(self, "harcama.py", args=["toplam"], shows=["1370,00"], hides=["1370.00"])

    def test_program_yeni_tutar_kalici(self):
        'ekle 1.250,00 kira ile kaydedilen harcama program kapatilip acildiktan sonra "listele" ciktisinda "1.250,00 kira" olarak hala gorunur.'
        run_program(self, "harcama.py", args=["ekle", "1.250,00", "kira"])
        run_program(self, "harcama.py", args=["listele"], shows=["1.250,00 kira"])
