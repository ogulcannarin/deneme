import unittest
from decimal import Decimal

from shopping_cart import Cart


class CartTotalTests(unittest.TestCase):
    def test_bos_sepet_toplami_sifirdir(self):
        'Boş bir sepetin total() değeri Decimal(\'0\') olmalı.'
        self.assertEqual(Cart().total(), Decimal('0'))

    def test_urun_ekleme_toplami_hesaplar(self):
        'add_item ile eklenen satırların adet*birim fiyat toplamı total() ile Decimal(\'5.25\') olarak dönmeli (2 x 1.50 + 1 x 2.25).'
        cart = Cart()
        cart.add_item('elma', 2, Decimal('1.50'))
        cart.add_item('ekmek', 1, Decimal('2.25'))
        self.assertEqual(cart.total(), Decimal('5.25'))

    def test_urun_cikarma_satiri_siler(self):
        'remove_item(ad) o ürünün tüm satırını siler; birim fiyatlar \'1.50\' ve \'2.25\' metin olarak verilebilir. elma (2 x 1.50) çıkarılınca total() Decimal(\'2.25\') olmalı.'
        cart = Cart()
        cart.add_item('elma', 2, '1.50')
        cart.add_item('ekmek', 1, '2.25')
        cart.remove_item('elma')
        self.assertEqual(cart.total(), Decimal('2.25'))

    def test_ayni_urun_adetleri_toplanir(self):
        'Aynı ürün adı iki kez eklenirse adetler tek satırda toplanır: 2 + 3 adet x 1.50 = total() Decimal(\'7.50\') olmalı.'
        cart = Cart()
        cart.add_item('elma', 2, Decimal('1.50'))
        cart.add_item('elma', 3, Decimal('1.50'))
        self.assertEqual(cart.total(), Decimal('7.50'))

    def test_olmayan_urun_cikarma_keyerror(self):
        'Sepette olmayan bir ürün remove_item ile çıkarılmak istenirse KeyError fırlatılmalı.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('1.00'))
        with self.assertRaises(KeyError):
            cart.remove_item('yok')

    def test_str_fiyat_kabul_edilir(self):
        'Birim fiyat metin olarak verildiğinde (\'2.25\') sayısal olarak işlenmeli; tek satırın total() değeri Decimal(\'2.25\') olmalı.'
        cart = Cart()
        cart.add_item('ekmek', 1, '2.25')
        self.assertEqual(cart.total(), Decimal('2.25'))


class CartValidationTests(unittest.TestCase):
    def test_eksi_adet_valueerror(self):
        'Negatif adet (-1) add_item ile verildiğinde ValueError fırlatılmalı.'
        cart = Cart()
        with self.assertRaises(ValueError):
            cart.add_item('elma', -1, Decimal('1.00'))

    def test_sifir_adet_valueerror(self):
        'Adet 0 add_item ile verildiğinde ValueError fırlatılmalı (adet en az 1 olmalı).'
        cart = Cart()
        with self.assertRaises(ValueError):
            cart.add_item('elma', 0, Decimal('1.00'))

    def test_eksi_fiyat_valueerror(self):
        'Negatif birim fiyat (Decimal(\'-0.01\')) add_item ile verildiğinde ValueError fırlatılmalı.'
        cart = Cart()
        with self.assertRaises(ValueError):
            cart.add_item('elma', 1, Decimal('-0.01'))

    def test_sifir_fiyat_kabul_edilir(self):
        'Birim fiyat 0 geçerlidir: add_item ile kabul edilmeli ve total() Decimal(\'0\') olmalı.'
        cart = Cart()
        cart.add_item('hediye', 1, Decimal('0'))
        self.assertEqual(cart.total(), Decimal('0'))


class CartDiscountTests(unittest.TestCase):
    def test_yuzde_indirim_uygulanir(self):
        'İndirim tüm sepet toplamına uygulanır: 100.00 toplamda %15 indirim total() Decimal(\'85.00\') olmalı.'
        cart = Cart()
        cart.add_item('televizyon', 1, Decimal('100.00'))
        cart.apply_discount(15)
        self.assertEqual(cart.total(), Decimal('85.00'))

    def test_indirim_siniri_0_ve_100_kabul(self):
        'İndirim oranı 0 ve 100 sınırlarda kabul edilir: %0 toplamı değiştirmez, %100 total() değerini Decimal(\'0.00\') yapar.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('10.00'))
        cart.apply_discount(0)
        self.assertEqual(cart.total(), Decimal('10.00'))
        cart.apply_discount(100)
        self.assertEqual(cart.total(), Decimal('0.00'))

    def test_indirim_siniri_disi_valueerror(self):
        'İndirim oranı 100.01 veya -0.01 ise ValueError fırlatılmalı; 101 (int) da ValueError fırlatmalı.'
        cart = Cart()
        with self.assertRaises(ValueError):
            cart.apply_discount(Decimal('100.01'))
        with self.assertRaises(ValueError):
            cart.apply_discount(Decimal('-0.01'))
        with self.assertRaises(ValueError):
            cart.apply_discount(101)

    def test_yeni_indirim_eskisinin_yerine_gecer(self):
        'Yeni indirim öncekinin yerine geçmez, bileşik uygulanır: önce %10, sonra %50 uygulanınca 100.00 toplam 45.00 olmalı.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('100.00'))
        cart.apply_discount(10)
        cart.apply_discount(50)
        self.assertEqual(cart.total(), Decimal('45.00'))

    def test_toplam_iki_basamaga_yuvarlanir(self):
        'Toplam 2 ondalık basamağa yarım yukarı (ROUND_HALF_UP) yuvarlanır: 0.99 - %10 = 0.891 -> 0.89; 0.05 - %50 = 0.025 -> 0.03.'
        cart = Cart()
        cart.add_item('a', 1, Decimal('0.99'))
        cart.apply_discount(10)
        self.assertEqual(cart.total(), Decimal('0.89'))
        cart2 = Cart()
        cart2.add_item('b', 1, Decimal('0.05'))
        cart2.apply_discount(50)
        self.assertEqual(cart2.total(), Decimal('0.03'))


class CartCompoundingTests(unittest.TestCase):
    def test_bilesik_indirim_toplami(self):
        'Indirimler art arda uygulanır: 100.00 toplamda önce %10, sonra %20 indirim total() Decimal(\'72.00\') olmalı (100 x 0.90 x 0.80).'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('100.00'))
        cart.apply_discount(10)
        cart.apply_discount(20)
        self.assertEqual(cart.total(), Decimal('72.00'))

    def test_bilesik_indirim_yuzdesi(self):
        'discount_percent iki indirimin toplam etkisini Decimal olarak verir: önce %10 sonra %20 için Decimal(\'28\') olmalı.'
        cart = Cart()
        cart.apply_discount(10)
        cart.apply_discount(20)
        self.assertEqual(cart.discount_percent, Decimal('28'))

    def test_indirim_yok_yuzde_none(self):
        'Hiç indirim uygulanmadığında discount_percent None olmalı; ürün eklemek bunu değiştirmez.'
        cart = Cart()
        self.assertIsNone(cart.discount_percent)
        cart.add_item('elma', 1, Decimal('5.00'))
        self.assertIsNone(cart.discount_percent)

    def test_uc_indirim_birlesir(self):
        'Üç indirim birleşir: 80.00 toplamda üç kez %50 indirim total() Decimal(\'10.00\') ve discount_percent Decimal(\'87.5\') olmalı.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('80.00'))
        cart.apply_discount(50)
        cart.apply_discount(50)
        cart.apply_discount(50)
        self.assertEqual(cart.total(), Decimal('10.00'))
        self.assertEqual(cart.discount_percent, Decimal('87.5'))

    def test_gecersiz_indirim_mevcutu_degistirmez(self):
        'Geçersiz yüzde (101) ValueError fırlatır ve mevcut indirim değişmez: %10 sonrası discount_percent Decimal(\'10\') ve total 90.00 kalır.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('100.00'))
        cart.apply_discount(10)
        with self.assertRaises(ValueError):
            cart.apply_discount(101)
        self.assertEqual(cart.discount_percent, Decimal('10'))
        self.assertEqual(cart.total(), Decimal('90.00'))

    def test_clear_discount_tum_indirimleri_siler(self):
        'clear_discount tüm indirimleri kaldırır: %10 ve %20 sonrası total() ara toplam 100.00 ve discount_percent None olmalı.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('100.00'))
        cart.apply_discount(10)
        cart.apply_discount(20)
        cart.clear_discount()
        self.assertEqual(cart.total(), Decimal('100.00'))
        self.assertIsNone(cart.discount_percent)


if __name__ == '__main__':
    unittest.main()
