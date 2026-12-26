import unittest
import uuid
from decimal import Decimal
from expense_store import ExpenseStore
from program_runner import run_program


def new_path():
    return '/tmp/harcama_' + uuid.uuid4().hex + '.json'


class ExpenseStoreTests(unittest.TestCase):
    def test_kayit_tutar_aciklama_ve_tarihi_saklar(self):
        "ExpenseStore(yol).add(tutar, aciklama, tarih) kaydeder; entries() her harcamayı (tarih 'YYYY-MM-DD', tutar metni, açıklama) demetiyle içeren liste döner."
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        self.assertEqual(store.entries(), [('2024-03-05', '12,50', 'kahve')])

    def test_entries_ekleme_sirasini_korur(self):
        "entries() harcamaları eklenme sırasıyla, her biri (tarih 'YYYY-MM-DD', tutar metni, açıklama) demeti olarak liste halinde döner."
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
        "month_total(yıl, ay) yalnızca o takvim ayına düşen harcamaların (tarih 'YYYY-MM-DD') Decimal toplamını döner; diğer aylar hariç kalır."
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        store.add('4,25', 'ekmek', '2024-03-31')
        store.add('100,00', 'kira', '2024-04-01')
        store.add('1,00', 'su', '2024-02-29')
        self.assertEqual(store.month_total(2024, 3), Decimal('16.75'))

    def test_diger_ayin_toplami(self):
        'month_total(2024, 4) yalnızca Nisan 2024 tarihli harcamaları Decimal olarak toplar; Mart harcamaları toplama girmez.'
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        store.add('100,00', 'kira', '2024-04-01')
        self.assertEqual(store.month_total(2024, 4), Decimal('100'))

    def test_ay_siniri_yil_gecisi(self):
        "Tarihi '2023-12-31' olan harcama month_total(2024, 1) toplamına girmez; ay sınırı yıl geçişinde doğru uygulanır."
        store = ExpenseStore(new_path())
        store.add('5,00', 'a', '2023-12-31')
        store.add('2,00', 'b', '2024-01-01')
        self.assertEqual(store.month_total(2024, 1), Decimal('2'))

    def test_ayni_aydaki_iki_harcama_toplanir(self):
        'Aynı takvim ayındaki birden çok harcama month_total(yıl, ay) ile Decimal olarak toplanır.'
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        store.add('7,25', 'otobus', '2024-03-06')
        self.assertEqual(store.month_total(2024, 3), Decimal('19.75'))

    def test_tek_ondalik_basamak_kabul_edilir(self):
        "Tutar '12,5' (virgül ondalık ayracı, tek basamak) kabul edilir; month_total Decimal('12.5') döner."
        store = ExpenseStore(new_path())
        store.add('12,5', 'kahve', '2024-03-05')
        self.assertEqual(store.month_total(2024, 3), Decimal('12.5'))

    def test_bir_kurus_kabul_edilir(self):
        "Tutar '0,01' geçerli kabul edilir; month_total(yıl, ay) Decimal('0.01') döner."
        store = ExpenseStore(new_path())
        store.add('0,01', 'sakiz', '2024-03-05')
        self.assertEqual(store.month_total(2024, 3), Decimal('0.01'))

    def test_gecersiz_tutar_valueerror_verir(self):
        "add() nokta ayraçlı '12.50', eksi '-5,00', harfli 'abc' ve boş '' tutarlarını ValueError ile reddeder."
        store = ExpenseStore(new_path())
        for bad in ['12.50', '-5,00', 'abc', '']:
            with self.assertRaises(ValueError):
                store.add(bad, 'x', '2024-03-05')

    def test_kayitlar_dosyada_kalir(self):
        'Kayıtlar verilen dosya yoluna yazılır; aynı yolla yeni ExpenseStore, entries() ve month_total() ile önceki kayıtları ve toplamı aynen görür.'
        path = new_path()
        first = ExpenseStore(path)
        first.add('12,50', 'kahve', '2024-03-05')
        second = ExpenseStore(path)
        self.assertEqual(second.entries(), [('2024-03-05', '12,50', 'kahve')])
        self.assertEqual(second.month_total(2024, 3), Decimal('12.50'))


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
