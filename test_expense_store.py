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
        "add(tutar, aciklama, tarih) with tutar like '12,50' and tarih 'YYYY-AA-GG'; month_total(yil, ay) returns a Decimal summing only expenses dated in that month (other months excluded)."
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        store.add('4,25', 'ekmek', '2024-03-31')
        store.add('100,00', 'kira', '2024-04-01')
        store.add('1,00', 'su', '2024-02-29')
        self.assertEqual(store.month_total(2024, 3), Decimal('16.75'))

    def test_diger_ayin_toplami(self):
        "add('12,50', 'kahve', '2024-03-05') ve add('100,00', 'kira', '2024-04-01') sonrası month_total(2024, 4) yalnızca Nisan 2024 harcamalarını Decimal('100') olarak döner."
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
        "add('1.250', 'kira', '2024-03-05') ondalık kısmı olmayan binlik noktalı tutarı (tarih 'YYYY-MM-DD' biçiminde) kabul eder; month_total(2024, 3) Decimal('1250') döner."
        store = ExpenseStore(new_path())
        store.add('1.250', 'kira', '2024-03-05')
        self.assertEqual(store.month_total(2024, 3), Decimal('1250'))

    def test_binlik_ve_tamsayi_tutarlar_ay_toplamina_girer(self):
        "add('1.250,00', 'kira', '2024-03-05'), add('120', 'kahve', '2024-03-06') ve add('12.345,67', 'tatil', '2024-03-07') sonrası month_total(2024, 3) Decimal('13715.67') döner."
        store = ExpenseStore(new_path())
        store.add('1.250,00', 'kira', '2024-03-05')
        store.add('120', 'kahve', '2024-03-06')
        store.add('12.345,67', 'tatil', '2024-03-07')
        self.assertEqual(store.month_total(2024, 3), Decimal('13715.67'))

    def test_hatali_binlik_bicimler_reddedilir(self):
        "add() tarih '2024-03-05' ile '1.25,00', '12.50' ve '1.2500,00' tutarlarını (binlik gruplar tam üç haneli değil) ValueError ile reddeder; bu tutarlar kayda eklenmez."
        store = ExpenseStore(new_path())
        for bad in ['1.25,00', '12.50', '1.2500,00']:
            with self.assertRaises(ValueError):
                store.add(bad, 'x', '2024-03-05')

    def test_en_buyuk_sayisal_sirala(self):
        "Harcamalar 2024-03-05 12,50 kahve, 06 7,25 otobus, 07 1.250,00 kira, 08 120,00 market eklenir; largest(2024, 3, 4) 1.250,00, 120,00, 12,50, 7,25 sırasıyla (tarih, tutar, açıklama) döner."
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        store.add('7,25', 'otobus', '2024-03-06')
        store.add('1.250,00', 'kira', '2024-03-07')
        store.add('120,00', 'market', '2024-03-08')
        self.assertEqual(store.largest(2024, 3, 4), [('2024-03-07', '1.250,00', 'kira'), ('2024-03-08', '120,00', 'market'), ('2024-03-05', '12,50', 'kahve'), ('2024-03-06', '7,25', 'otobus')])

    def test_en_buyuk_istenen_sayi_kadar_doner(self):
        "largest(2024, 3, 2) tam 2 demet döndürmeli: tutarı en büyük iki Mart 2024 harcaması, ('2024-03-06', '1.250,00', 'kira') ve ('2024-03-07', '120,00', 'market') sırasıyla."
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        store.add('1.250,00', 'kira', '2024-03-06')
        store.add('120,00', 'market', '2024-03-07')
        result = store.largest(2024, 3, 2)
        self.assertEqual(len(result), 2)
        self.assertEqual(result, [('2024-03-06', '1.250,00', 'kira'), ('2024-03-07', '120,00', 'market')])

    def test_en_buyuk_az_harcama_hepsini_doner(self):
        "add('12,50', 'kahve', '2024-03-05'), add('7,25', 'otobus', '2024-03-06') sonrası largest(2024, 3, 3) bu 2 demetin tamamını döner."
        store = ExpenseStore(new_path())
        store.add('12,50', 'kahve', '2024-03-05')
        store.add('7,25', 'otobus', '2024-03-06')
        self.assertEqual(len(store.largest(2024, 3, 3)), 2)

    def test_en_buyuk_yalniz_o_ay(self):
        "add('500,00', 'nisan', '2024-04-01'), add('900,00', 'eski', '2023-03-05'), add('12,50', 'kahve', '2024-03-05') sonrası largest(2024, 3, 10) yalnızca ('2024-03-05', '12,50', 'kahve') döner."
        store = ExpenseStore(new_path())
        store.add('500,00', 'nisan', '2024-04-01')
        store.add('900,00', 'eski', '2023-03-05')
        store.add('12,50', 'kahve', '2024-03-05')
        self.assertEqual(store.largest(2024, 3, 10), [('2024-03-05', '12,50', 'kahve')])

    def test_en_buyuk_tutari_metin_olarak_doner(self):
        "add('1.250,00', 'kira', '2024-03-07') sonrası largest(2024, 3, 1) tek demet ('2024-03-07', '1.250,00', 'kira') döner; tutar metin kalır."
        store = ExpenseStore(new_path())
        store.add('1.250,00', 'kira', '2024-03-07')
        self.assertEqual(store.largest(2024, 3, 1), [('2024-03-07', '1.250,00', 'kira')])

    def test_taksit_aylara_bolunur(self):
        "add_installments('100,00', 'kira', '2024-03-05', 3) üç kayıt verir: Mart, Nisan, Mayıs 2024 (gün 05); tutarlar '33,33', '33,33', '33,34'."
        store = ExpenseStore(new_path())
        store.add_installments('100,00', 'kira', '2024-03-05', 3)
        self.assertEqual(store.entries(), [('2024-03-05', '33,33', 'kira'), ('2024-04-05', '33,33', 'kira'), ('2024-05-05', '33,34', 'kira')])

    def test_taksit_toplami_tutara_esit(self):
        "add_installments('100,00', 'x', '2024-03-05', 7) taksitleri ilk altısı '14,28', sonuncusu '14,32' olur; toplam tam 100,00 eder (kuruş kaybı yok)."
        store = ExpenseStore(new_path())
        store.add_installments('100,00', 'x', '2024-03-05', 7)
        expected = [('2024-03-05', '14,28', 'x'), ('2024-04-05', '14,28', 'x'), ('2024-05-05', '14,28', 'x'), ('2024-06-05', '14,28', 'x'), ('2024-07-05', '14,28', 'x'), ('2024-08-05', '14,28', 'x'), ('2024-09-05', '14,32', 'x')]
        self.assertEqual(store.entries(), expected)

    def test_taksit_ay_sonu_gunu(self):
        "add_installments('30,00', 'a', '2024-01-31', 3) tarihleri 2024-01-31, 2024-02-29 (şubat sonu), 2024-03-31 olur; her taksit '10,00'."
        store = ExpenseStore(new_path())
        store.add_installments('30,00', 'a', '2024-01-31', 3)
        self.assertEqual(store.entries(), [('2024-01-31', '10,00', 'a'), ('2024-02-29', '10,00', 'a'), ('2024-03-31', '10,00', 'a')])

    def test_taksit_yil_gecisi(self):
        "add_installments('30,00', 'a', '2023-11-15', 3) tarihleri 2023-11-15, 2023-12-15, 2024-01-15 olur."
        store = ExpenseStore(new_path())
        store.add_installments('30,00', 'a', '2023-11-15', 3)
        self.assertEqual([kayit[0] for kayit in store.entries()], ['2023-11-15', '2023-12-15', '2024-01-15'])

    def test_taksit_tek_taksit(self):
        "add_installments('50,00', 'x', '2024-03-05', 1) tam bir kayıt ekler: [('2024-03-05', '50,00', 'x')]."
        store = ExpenseStore(new_path())
        store.add_installments('50,00', 'x', '2024-03-05', 1)
        self.assertEqual(store.entries(), [('2024-03-05', '50,00', 'x')])

    def test_taksit_ay_toplamina_girer(self):
        "add_installments('100,00', 'kira', '2024-03-05', 3) sonrası month_total: Mart 2024 Decimal('33.33'), Nisan 2024 Decimal('33.33'), Mayıs 2024 Decimal('33.34')."
        store = ExpenseStore(new_path())
        store.add_installments('100,00', 'kira', '2024-03-05', 3)
        self.assertEqual(store.month_total(2024, 3), Decimal('33.33'))
        self.assertEqual(store.month_total(2024, 4), Decimal('33.33'))
        self.assertEqual(store.month_total(2024, 5), Decimal('33.34'))

    def test_taksit_gecersiz_tutar_valueerror(self):
        "add_installments(tutar, 'x', '2024-03-05', 3) şu tutarları ValueError ile reddeder: '12.50', '-5,00', 'abc', '' (add ile aynı kurallar)."
        store = ExpenseStore(new_path())
        for bad in ['12.50', '-5,00', 'abc', '']:
            with self.assertRaises(ValueError):
                store.add_installments(bad, 'x', '2024-03-05', 3)

    def test_taksit_gecersiz_sayi_valueerror(self):
        "add_installments('100,00', 'x', '2024-03-05', 0) ve taksit sayısı -1 ValueError verir; taksit sayısı 0 ve altı kabul edilmez."
        store = ExpenseStore(new_path())
        for bad in [0, -1]:
            with self.assertRaises(ValueError):
                store.add_installments('100,00', 'x', '2024-03-05', bad)

    def test_taksit_dosyada_kalir(self):
        "add_installments('100,00', 'kira', '2024-03-05', 3) sonrası aynı dosya yoluyla yeni ExpenseStore aynı üç taksit kaydını ve Mart 2024 toplamı Decimal('33.33') döner."
        path = new_path()
        first = ExpenseStore(path)
        first.add_installments('100,00', 'kira', '2024-03-05', 3)
        second = ExpenseStore(path)
        self.assertEqual(second.entries(), [('2024-03-05', '33,33', 'kira'), ('2024-04-05', '33,33', 'kira'), ('2024-05-05', '33,34', 'kira')])
        self.assertEqual(second.month_total(2024, 3), Decimal('33.33'))


class HarcamaProgramTests(unittest.TestCase):
    def test_listele_kaydedilen_harcamayi_gosterir(self):
        'ekle 12,50 kahve ile kaydedilen harcama sonraki "listele" ciktisinda "12,50 kahve" olarak gorunur.'
        run_program(self, "harcama.py", args=["ekle", "12,50", "kahve"])
        run_program(self, "harcama.py", args=["listele"], shows=["12,50 kahve"])

    def test_ekle_kaydedildi_yazar(self):
        'ekle 12,50 kahve komutu "Harcama kaydedildi." yazar.'
        run_program(self, "harcama.py", args=["ekle", "12,50", "kahve"], shows=["Harcama kaydedildi."])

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

    def test_toplam_verilen_ay_o_ayi_gosterir(self):
        "harcamalar.txt satirlari JSON {tarih, tutar, aciklama}; toplam 2024-03: Mart'ta 12,50 ve 7,25, Nisan'da 100,00 varken '2024-03 ayının toplamı: 19,75' gösterir; 'Bu ayın toplamı' yazmaz."
        run_program(self, "harcama.py", args=["toplam", "2024-03"], files={"harcamalar.txt": '{"tarih": "2024-03-05", "tutar": "12,50", "aciklama": "kahve"}\n{"tarih": "2024-03-06", "tutar": "7,25", "aciklama": "otobus"}\n{"tarih": "2024-04-01", "tutar": "100,00", "aciklama": "kira"}\n'}, shows=["2024-03 ayının toplamı: 19,75"], hides=["Bu ayın toplamı", "119,75"])

    def test_toplam_gelecek_ay_sifir_gosterir(self):
        "toplam 2099-01 (gelecek bir ay) harcama yokken '2099-01 ayının toplamı: 0,00' gösterir ve hata vermez."
        run_program(self, "harcama.py", args=["toplam", "2099-01"], shows=["2099-01 ayının toplamı: 0,00"])

    def test_toplam_gecmis_ay_yil_sinirini_toplar(self):
        "harcamalar.txt satirlari JSON {tarih, tutar, aciklama}; toplam 2023-12: 2023-12-31 5,00 ve 2024-01-01 2,00 varken '2023-12 ayının toplamı: 5,00' gösterir; 2,00 ve 'Bu ayın toplamı' yazmaz."
        run_program(self, "harcama.py", args=["toplam", "2023-12"], files={"harcamalar.txt": '{"tarih": "2023-12-31", "tutar": "5,00", "aciklama": "a"}\n{"tarih": "2024-01-01", "tutar": "2,00", "aciklama": "b"}\n'}, shows=["2023-12 ayının toplamı: 5,00"], hides=["2,00", "Bu ayın toplamı"])

    def test_toplam_harcamasiz_ay_sifir_gosterir(self):
        "toplam 2024-03 ile harcamalar.txt'de yalnızca 2024-04 harcaması (100,00) varken '2024-03 ayının toplamı: 0,00' gösterir ve 100,00 yazmaz."
        run_program(self, "harcama.py", args=["toplam", "2024-03"], files={"harcamalar.txt": '{"tarih": "2024-04-01", "tutar": "100,00", "aciklama": "kira"}\n'}, shows=["2024-03 ayının toplamı: 0,00"], hides=["100,00"])

    def test_toplam_ay_ve_bugun_ayri(self):
        "ekle 12,50 kahve sonrası 'toplam 2024-03' '2024-03 ayının toplamı: 0,00' gösterir ve 12,50 yazmaz; ardından 'toplam' 'Bu ayın toplamı: 12,50' gösterir."
        run_program(self, "harcama.py", args=["ekle", "12,50", "kahve"])
        run_program(self, "harcama.py", args=["toplam", "2024-03"], shows=["2024-03 ayının toplamı: 0,00"], hides=["12,50"])
        run_program(self, "harcama.py", args=["toplam"], shows=["Bu ayın toplamı: 12,50"])

    def test_en_buyuk_en_buyukleri_gosterir(self):
        "harcamalar.txt satirlari JSON {tarih, tutar, aciklama}. en-buyuk 2024-03 2: Mart'in en buyuk iki harcamasi (1.250,00 kira, 120,00 market) gosterilir; 12,50 kahve ve Nisan gorunmez."
        run_program(self, "harcama.py", args=["en-buyuk", "2024-03", "2"], files={"harcamalar.txt": '{"tarih": "2024-03-05", "tutar": "12,50", "aciklama": "kahve"}\n{"tarih": "2024-03-06", "tutar": "1.250,00", "aciklama": "kira"}\n{"tarih": "2024-03-07", "tutar": "120,00", "aciklama": "market"}\n{"tarih": "2024-04-01", "tutar": "9.999,00", "aciklama": "tatil"}\n'}, shows=["2024-03-06 1.250,00 kira", "2024-03-07 120,00 market"], hides=["2024-03-05", "tatil"])

    def test_en_buyuk_satir_bicimi(self):
        "harcamalar.txt satirlari JSON {tarih, tutar, aciklama}. en-buyuk 2024-03 1: tek satir 2024-03-06 1.250,00 kira (listele ile ayni bicim); 120,00 market gorunmez."
        run_program(self, "harcama.py", args=["en-buyuk", "2024-03", "1"], files={"harcamalar.txt": '{"tarih": "2024-03-05", "tutar": "12,50", "aciklama": "kahve"}\n{"tarih": "2024-03-06", "tutar": "1.250,00", "aciklama": "kira"}\n{"tarih": "2024-03-07", "tutar": "120,00", "aciklama": "market"}\n'}, shows=["2024-03-06 1.250,00 kira"], hides=["120,00 market"])

    def test_en_buyuk_istenenden_az_varsa_hepsini_gosterir(self):
        "harcamalar.txt satirlari JSON {tarih, tutar, aciklama}. en-buyuk 2024-03 10: Mart'ta 3 harcama varken ucunu de (12,50 kahve, 1.250,00 kira, 120,00 market) gosterir; Nisan 'tatil' gorunmez."
        run_program(self, "harcama.py", args=["en-buyuk", "2024-03", "10"], files={"harcamalar.txt": '{"tarih": "2024-03-05", "tutar": "12,50", "aciklama": "kahve"}\n{"tarih": "2024-03-06", "tutar": "1.250,00", "aciklama": "kira"}\n{"tarih": "2024-03-07", "tutar": "120,00", "aciklama": "market"}\n{"tarih": "2024-04-01", "tutar": "9.999,00", "aciklama": "tatil"}\n'}, shows=["2024-03-05 12,50 kahve", "2024-03-06 1.250,00 kira", "2024-03-07 120,00 market"], hides=["tatil", "9.999,00"])

    def test_en_buyuk_yalniz_secilen_ayi_gosterir(self):
        "harcamalar.txt satirlari JSON {tarih, tutar, aciklama}. en-buyuk 2024-04 5: yalnizca Nisan'i (2024-04-01 9.999,00 tatil) gosterir; Mart'taki kira ve kahve gorunmez."
        run_program(self, "harcama.py", args=["en-buyuk", "2024-04", "5"], files={"harcamalar.txt": '{"tarih": "2024-03-05", "tutar": "12,50", "aciklama": "kahve"}\n{"tarih": "2024-03-06", "tutar": "1.250,00", "aciklama": "kira"}\n{"tarih": "2024-04-01", "tutar": "9.999,00", "aciklama": "tatil"}\n'}, shows=["2024-04-01 9.999,00 tatil"], hides=["kira", "kahve"])

    def test_en_buyuk_ay_zorunlu(self):
        'en-buyuk komutunda ay verilmezse program hata verir ve cikis kodu 2 olur.'
        run_program(self, "harcama.py", args=["en-buyuk"], exit_code=2)

    def test_en_buyuk_gecersiz_ay_cikis_kodu_2(self):
        'en-buyuk 2024-13 2 (gecersiz ay) hata ile biter; cikis kodu 2 olur.'
        run_program(self, "harcama.py", args=["en-buyuk", "2024-13", "2"], exit_code=2)

    def test_taksit_bu_ay_listelenir_ve_kalir(self):
        'taksit 100 3 kira ile bolunen taksitlerden bu ayinki "{today} 33,33 kira" olarak listelenir; kapatilip acildiktan sonra da gorunur.'
        run_program(self, "harcama.py", args=["taksit", "100", "3", "kira"])
        run_program(self, "harcama.py", args=["listele"], shows=["{today} 33,33 kira"])

    def test_taksit_toplam_yalniz_bu_ay_taksidi(self):
        'taksit 100 3 kira sonrasi "toplam" yalnizca bu ayin taksitini "Bu ayın toplamı: 33,33" olarak gosterir; "100,00" ve "66,66" gostermez.'
        run_program(self, "harcama.py", args=["taksit", "100", "3", "kira"])
        run_program(self, "harcama.py", args=["toplam"], shows=["Bu ayın toplamı: 33,33"], hides=["100,00", "66,66"])

    def test_taksit_cok_kelimeli_aciklama(self):
        'taksit 100 2 kira ve aidat ile kaydedilen taksitler "listele" ciktisinda "{today} 50,00 kira ve aidat" olarak gorunur.'
        run_program(self, "harcama.py", args=["taksit", "100", "2", "kira", "ve", "aidat"])
        run_program(self, "harcama.py", args=["listele"], shows=["{today} 50,00 kira ve aidat"])

    def test_taksit_sayisi_sifir_cikis_kodu_2(self):
        'taksit 100 0 kira (taksit sayisi 0) hata ile biter; cikis kodu 2 olur.'
        run_program(self, "harcama.py", args=["taksit", "100", "0", "kira"], exit_code=2)

    def test_taksit_harfli_sayi_cikis_kodu_2(self):
        'taksit 100 abc kira (taksit sayisi harf) hata ile biter; cikis kodu 2 olur.'
        run_program(self, "harcama.py", args=["taksit", "100", "abc", "kira"], exit_code=2)


if __name__ == "__main__":
    unittest.main()
