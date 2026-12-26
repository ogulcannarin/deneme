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


class CartSetQuantityTests(unittest.TestCase):
    def test_set_quantity_adedi_gunceller(self):
        'set_quantity(ad, adet) satirin adedini verilen adede esitler: elma 2 iken 5 yapilinca items adedi 5 ve total 7.50 olmali.'
        cart = Cart()
        cart.add_item('elma', 2, Decimal('1.50'))
        cart.set_quantity('elma', 5)
        self.assertEqual(cart.items(), [('elma', 5, Decimal('1.50'))])
        self.assertEqual(cart.total(), Decimal('7.50'))

    def test_set_quantity_sira_ve_fiyati_korur(self):
        'set_quantity satirin sirasini ve birim fiyatini degistirmez: ortadaki satirin adedi 5 yapilinca items sirasi ve fiyatlar ayni kalmali.'
        cart = Cart()
        cart.add_item('a', 1, Decimal('1.00'))
        cart.add_item('b', 2, Decimal('2.00'))
        cart.add_item('c', 3, Decimal('3.00'))
        cart.set_quantity('b', 5)
        self.assertEqual(cart.items(), [('a', 1, Decimal('1.00')), ('b', 5, Decimal('2.00')), ('c', 3, Decimal('3.00'))])

    def test_set_quantity_sifir_satiri_siler(self):
        'set_quantity(ad, 0) o urunun tum satirini sepetten cikarir: line_count 1 olmali ve kalan satir items icinde kalmali.'
        cart = Cart()
        cart.add_item('a', 1, Decimal('1.00'))
        cart.add_item('b', 2, Decimal('2.00'))
        cart.set_quantity('a', 0)
        self.assertEqual(cart.line_count, 1)
        self.assertEqual(cart.items(), [('b', 2, Decimal('2.00'))])

    def test_set_quantity_negatif_valueerror(self):
        'Negatif adet (-1 ve -5) set_quantity ile verildiginde ValueError firlatilmali.'
        cart = Cart()
        cart.add_item('elma', 2, Decimal('1.50'))
        with self.assertRaises(ValueError):
            cart.set_quantity('elma', -1)
        with self.assertRaises(ValueError):
            cart.set_quantity('elma', -5)

    def test_set_quantity_sinir_bir_kabul(self):
        'Adet 1 kabul edilir: set_quantity(ad, 1) satiri 1 adede indirir ve items (ad, 1, fiyat) olmali.'
        cart = Cart()
        cart.add_item('elma', 4, Decimal('1.50'))
        cart.set_quantity('elma', 1)
        self.assertEqual(cart.items(), [('elma', 1, Decimal('1.50'))])

    def test_set_quantity_tam_sayi_olmayan_valueerror(self):
        'Tam sayi olmayan adet (1.5, metin olarak 2, 2.0 float, True bool) set_quantity ile ValueError firlatilmali.'
        cart = Cart()
        cart.add_item('elma', 2, Decimal('1.50'))
        for bad in (1.5, '2', 2.0, True):
            with self.assertRaises(ValueError):
                cart.set_quantity('elma', bad)

    def test_set_quantity_olmayan_urun_keyerror(self):
        'Sepette olmayan urun icin set_quantity KeyError firlatmali.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('1.00'))
        with self.assertRaises(KeyError):
            cart.set_quantity('yok', 2)

    def test_set_quantity_gecersiz_adet_once_kontrol(self):
        'Gecersiz adet (-1 veya 2.0) sepette olmayan urun icin de ValueError firlatmali; adet kontrolu urun aramasindan once yapilir.'
        cart = Cart()
        with self.assertRaises(ValueError):
            cart.set_quantity('yok', -1)
        with self.assertRaises(ValueError):
            cart.set_quantity('yok', 2.0)

    def test_set_quantity_ad_bosluklari_atilir(self):
        'set_quantity icinde urun adinin bastaki ve sondaki bosluklari atilarak karsilastirilir: 2 bosluklu ad elma satirini 4 adede ayarlar.'
        cart = Cart()
        cart.add_item('elma', 2, Decimal('1.50'))
        cart.set_quantity('  elma  ', 4)
        self.assertEqual(cart.items(), [('elma', 4, Decimal('1.50'))])


class CartMergeTests(unittest.TestCase):
    def test_merge_satirlari_ekler(self):
        'merge(other) bos sepete other sepetinin tum satirlarini ekler: items other.items() ile ayni olmali.'
        other = Cart()
        other.add_item('a', 2, Decimal('1.00'))
        other.add_item('b', 1, Decimal('2.00'))
        cart = Cart()
        cart.merge(other)
        self.assertEqual(cart.items(), other.items())

    def test_merge_ortak_urun_adetleri_toplar(self):
        'Ayni urun iki sepette de varsa merge adetleri toplar: elma 2 + 3 adet, birim fiyat 1.50 ile items 5 adet ve total 7.50 olmali.'
        cart = Cart()
        cart.add_item('elma', 2, Decimal('1.50'))
        other = Cart()
        other.add_item('elma', 3, Decimal('1.50'))
        cart.merge(other)
        self.assertEqual(cart.items(), [('elma', 5, Decimal('1.50'))])
        self.assertEqual(cart.total(), Decimal('7.50'))

    def test_merge_yeni_urunler_sona_eklenir(self):
        'merge yeni urunleri bu sepetin satirlarindan sonra, diger sepetteki sirayla ekler: sonuc a, c, b sirasinda olmali.'
        cart = Cart()
        cart.add_item('a', 1, Decimal('1.00'))
        other = Cart()
        other.add_item('c', 1, Decimal('3.00'))
        other.add_item('b', 2, Decimal('2.00'))
        other.add_item('a', 1, Decimal('1.00'))
        cart.merge(other)
        self.assertEqual(cart.items(), [('a', 2, Decimal('1.00')), ('c', 1, Decimal('3.00')), ('b', 2, Decimal('2.00'))])

    def test_merge_fiyat_farki_valueerror_degismez(self):
        'Ayni urunun birim fiyati iki sepette farkliysa merge ValueError firlatir ve bu sepet hic degismez.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('1.00'))
        cart.add_item('muz', 1, Decimal('2.00'))
        before_items = cart.items()
        before_total = cart.total()
        other = Cart()
        other.add_item('ekmek', 1, Decimal('0.50'))
        other.add_item('elma', 2, Decimal('1.00'))
        other.add_item('muz', 1, Decimal('3.00'))
        with self.assertRaises(ValueError):
            cart.merge(other)
        self.assertEqual(cart.items(), before_items)
        self.assertEqual(cart.total(), before_total)

    def test_merge_diger_sepet_degismez(self):
        'merge diger sepeti hicbir durumda degistirmez: other items, total ve discount_percent ayni kalir.'
        other = Cart()
        other.add_item('elma', 2, Decimal('1.50'))
        other.add_item('ekmek', 1, Decimal('2.25'))
        other.apply_discount(10)
        before_items = other.items()
        before_total = other.total()
        cart = Cart()
        cart.merge(other)
        self.assertEqual(other.items(), before_items)
        self.assertEqual(other.total(), before_total)
        self.assertEqual(other.discount_percent, Decimal('10'))

    def test_merge_indirim_tasinmaz(self):
        'merge diger sepetin indirimlerini almaz; bu sepet kendi indirimini korur: 100 (%10) + 100 (diger %50) toplam 180.00 olmali, discount_percent 10.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('100.00'))
        cart.apply_discount(10)
        other = Cart()
        other.add_item('ekmek', 1, Decimal('100.00'))
        other.apply_discount(50)
        cart.merge(other)
        self.assertEqual(cart.total(), Decimal('180.00'))
        self.assertEqual(cart.discount_percent, Decimal('10'))

    def test_merge_kendisiyle_adetleri_ikiler(self):
        'self.merge(self) hata vermez; her satir kendisine eklenir: elma 2 -> 4, ekmek 1 -> 2 adet, total 10.50 olmali.'
        cart = Cart()
        cart.add_item('elma', 2, Decimal('1.50'))
        cart.add_item('ekmek', 1, Decimal('2.25'))
        cart.merge(cart)
        self.assertEqual(cart.items(), [('elma', 4, Decimal('1.50')), ('ekmek', 2, Decimal('2.25'))])
        self.assertEqual(cart.total(), Decimal('10.50'))

    def test_merge_bosluklu_ad_ortak_sayilir(self):
        'merge urun adlarini bastaki ve sondaki bosluklari atarak karsilastirir: elma 1 + bosluklu elma 2 tek satirda 3 adet olmali.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('1.00'))
        other = Cart()
        other.add_item('  elma  ', 2, Decimal('1.00'))
        cart.merge(other)
        self.assertEqual(cart.line_count, 1)
        self.assertEqual(cart.items(), [('elma', 3, Decimal('1.00'))])


class CartSummaryTests(unittest.TestCase):
    def test_summary_anahtarlar(self):
        'summary() sozlugunun anahtarlari tam olarak lines, subtotal, discount ve total olmali.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('1.00'))
        self.assertEqual(set(cart.summary().keys()), {'lines', 'subtotal', 'discount', 'total'})

    def test_summary_satirlar_sirali_ve_alanli(self):
        'summary()[lines] satirlari sepet sirasinda, her biri name, quantity, unit_price ve amount alanli sozluk olmali.'
        cart = Cart()
        cart.add_item('a', 2, Decimal('1.50'))
        cart.add_item('b', 1, Decimal('2.25'))
        lines = cart.summary()['lines']
        self.assertEqual(lines, [
            {'name': 'a', 'quantity': 2, 'unit_price': Decimal('1.50'), 'amount': Decimal('3.00')},
            {'name': 'b', 'quantity': 1, 'unit_price': Decimal('2.25'), 'amount': Decimal('2.25')},
        ])

    def test_summary_amount_yuvarlanmaz(self):
        "summary() dict'inin 'lines' anahtarındaki her satırın 'amount' değeri adet x birim fiyat olmalı, yuvarlanmadan; 3 x Decimal('0.333') için amount Decimal('0.999')."
        cart = Cart()
        cart.add_item('ust', 3, Decimal('0.333'))
        self.assertEqual(cart.summary()['lines'][0]['amount'], Decimal('0.999'))

    def test_summary_subtotal_yuvarlar(self):
        'summary() subtotal indirimsiz toplamin 2 ondaliga yarim yukari yuvarlanmis hali olmali: 0.005 icin Decimal(\'0.01\').'
        cart = Cart()
        cart.add_item('a', 1, Decimal('0.005'))
        self.assertEqual(cart.summary()['subtotal'], Decimal('0.01'))

    def test_summary_total_ve_discount(self):
        'summary() total total() ile ayni, discount subtotal - total olmali: 100.00 ve %15 indirimde total 85.00, discount 15.00.'
        cart = Cart()
        cart.add_item('elma', 1, Decimal('100.00'))
        cart.apply_discount(15)
        s = cart.summary()
        self.assertEqual(s['subtotal'], Decimal('100.00'))
        self.assertEqual(s['total'], cart.total())
        self.assertEqual(s['total'], Decimal('85.00'))
        self.assertEqual(s['discount'], Decimal('15.00'))
        self.assertEqual(s['discount'], s['subtotal'] - s['total'])

    def test_summary_para_degerleri_decimal(self):
        "summary() dict'i 'lines' (satır dict'leri: 'unit_price', 'amount', 'quantity'), 'subtotal', 'discount', 'total' anahtarları içermeli; para alanları Decimal, 'quantity' int olmalı."
        cart = Cart()
        cart.add_item('elma', 2, Decimal('1.50'))
        cart.apply_discount(10)
        s = cart.summary()
        line = s['lines'][0]
        self.assertIsInstance(line['unit_price'], Decimal)
        self.assertIsInstance(line['amount'], Decimal)
        self.assertIsInstance(line['quantity'], int)
        self.assertIsInstance(s['subtotal'], Decimal)
        self.assertIsInstance(s['discount'], Decimal)
        self.assertIsInstance(s['total'], Decimal)

    def test_summary_bos_sepet(self):
        'Bos sepetin summary() degeri: lines bos liste, subtotal, discount ve total Decimal 0 olmali.'
        s = Cart().summary()
        self.assertEqual(s['lines'], [])
        self.assertEqual(s['subtotal'], Decimal('0'))
        self.assertEqual(s['discount'], Decimal('0'))
        self.assertEqual(s['total'], Decimal('0'))


class CartShippingTests(unittest.TestCase):
    def test_kargo_varsayilan_sifir(self):
        'Kargo ucreti verilmeden olusturulan sepette shipping_cost Decimal 0 ve grand_total urun toplamina esit olmali: 2 x 1.50 icin grand_total 3.00.'
        cart = Cart()
        cart.add_item('elma', 2, Decimal('1.50'))
        self.assertEqual(cart.shipping_cost(), Decimal('0'))
        self.assertEqual(cart.grand_total(), Decimal('3.00'))

    def test_kargo_esik_altinda_ucret_alinir(self):
        'Sepet tutari esik olan 100 altindayken shipping_cost verilen ucret 12.50 olmali (1 x 50.00 sepette).'
        cart = Cart(shipping_fee=Decimal('12.50'), free_shipping_threshold=Decimal('100'))
        cart.add_item('elma', 1, Decimal('50.00'))
        self.assertEqual(cart.shipping_cost(), Decimal('12.50'))

    def test_kargo_esik_ustunde_bedava(self):
        'Sepet tutari esigin ustundeyse (100.01 ve 150.00 icin) shipping_cost Decimal 0 olmali.'
        cart = Cart(shipping_fee=Decimal('12.50'), free_shipping_threshold=Decimal('100'))
        cart.add_item('elma', 1, Decimal('100.01'))
        self.assertEqual(cart.shipping_cost(), Decimal('0'))
        other = Cart(shipping_fee=Decimal('12.50'), free_shipping_threshold=Decimal('100'))
        other.add_item('elma', 1, Decimal('150.00'))
        self.assertEqual(other.shipping_cost(), Decimal('0'))

    def test_kargo_esik_esitinde_ucret_alinir(self):
        'Sepet tutari esige tam esitken (1 x 100.00, esik 100) kargo bedava degil, ucret 12.50 olmali.'
        cart = Cart(shipping_fee=Decimal('12.50'), free_shipping_threshold=Decimal('100'))
        cart.add_item('elma', 1, Decimal('100.00'))
        self.assertEqual(cart.shipping_cost(), Decimal('12.50'))

    def test_kargo_esik_indirimden_sonra_olculur(self):
        'Esik karsilastirmasi indirimden sonraki toplamla yapilir: 150.00 %50 indirimle 75.00 olur ve ucret 12.50; 110.00 %5 indirimle 104.50 olur ve kargo 0.'
        cart = Cart(shipping_fee=Decimal('12.50'), free_shipping_threshold=Decimal('100'))
        cart.add_item('elma', 1, Decimal('150.00'))
        cart.apply_discount(50)
        self.assertEqual(cart.shipping_cost(), Decimal('12.50'))
        other = Cart(shipping_fee=Decimal('12.50'), free_shipping_threshold=Decimal('100'))
        other.add_item('elma', 1, Decimal('110.00'))
        other.apply_discount(5)
        self.assertEqual(other.shipping_cost(), Decimal('0'))

    def test_kargo_esiksiz_her_zaman_ucret(self):
        'Esik verilmeyen sepette tutar ne olursa olsun shipping_cost verilen ucret 12.50 olmali (1 x 500.00 icin).'
        cart = Cart(shipping_fee=Decimal('12.50'))
        cart.add_item('elma', 1, Decimal('500.00'))
        self.assertEqual(cart.shipping_cost(), Decimal('12.50'))

    def test_total_kargodan_etkilenmez(self):
        'Kargo ucreti tanimliyken total() degismez: 1 x 50.00 sepette total 50.00 ve items ayni kalir; kargo yalnizca shipping_cost ve grand_total ile gelir.'
        cart = Cart(shipping_fee=Decimal('12.50'), free_shipping_threshold=Decimal('100'))
        cart.add_item('elma', 1, Decimal('50.00'))
        self.assertEqual(cart.total(), Decimal('50.00'))
        self.assertEqual(cart.items(), [('elma', 1, Decimal('50.00'))])

    def test_grand_total_urun_arti_kargo(self):
        'grand_total urun toplamini ve kargoyu toplar: 1 x 50.00 ve ucret 12.50 icin 62.50 olmali.'
        cart = Cart(shipping_fee=Decimal('12.50'), free_shipping_threshold=Decimal('100'))
        cart.add_item('elma', 1, Decimal('50.00'))
        self.assertEqual(cart.grand_total(), Decimal('62.50'))

    def test_grand_total_esik_ustunde_urun_toplami(self):
        'Esik ustunde grand_total kargo olmadan urun toplamina esit olmali: 1 x 150.00 icin 150.00.'
        cart = Cart(shipping_fee=Decimal('12.50'), free_shipping_threshold=Decimal('100'))
        cart.add_item('elma', 1, Decimal('150.00'))
        self.assertEqual(cart.grand_total(), Decimal('150.00'))

    def test_grand_total_iki_basamaga_yuvarlanir(self):
        'grand_total 2 ondaliga yarim yukari yuvarlanir: urun 10.00 ve ucret 0.005 icin 10.005 -> 10.01.'
        cart = Cart(shipping_fee=Decimal('0.005'))
        cart.add_item('elma', 1, Decimal('10.00'))
        self.assertEqual(cart.grand_total(), Decimal('10.01'))

    def test_kargo_sepeti_degistirmez(self):
        'shipping_cost ve grand_total sepeti degistirmez: cagrilardan sonra items ve total ayni kalir.'
        cart = Cart(shipping_fee=Decimal('12.50'), free_shipping_threshold=Decimal('100'))
        cart.add_item('elma', 1, Decimal('50.00'))
        before_items = cart.items()
        before_total = cart.total()
        cart.shipping_cost()
        cart.grand_total()
        self.assertEqual(cart.items(), before_items)
        self.assertEqual(cart.total(), before_total)


if __name__ == '__main__':
    unittest.main()
