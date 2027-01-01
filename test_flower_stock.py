import unittest
import uuid
from datetime import date
from flower_stock import Stock
from bouquet_recipes import Recipes
from flower_shop_ledger import Shop
from program_runner import run_program


def new_path():
    return '/tmp/florist_' + uuid.uuid4().hex + '.db'


def setup_shop():
    path = new_path()
    return path, Stock(path), Recipes(path), Shop(path)


class StockTests(unittest.TestCase):

    def test_add_batch_returns_int_id(self):
        'add_batch int kimlik döndürür; aynı çiçekten iki parti farklı kimlik alır.'
        s = Stock(new_path())
        a = s.add_batch('rose', 10, 2.5, date(2026, 6, 1), 7)
        b = s.add_batch('rose', 5, 2.5, date(2026, 6, 1), 7)
        self.assertIsInstance(a, int)
        self.assertNotEqual(a, b)

    def test_days_left_is_arrival_plus_shelf_minus_today(self):
        'days_left(bugün) satırı (çiçek, adet, kalan gün, geliş) döndürür; kalan gün = geliş + raf günü eksi bugün; geliş 1 Haziran, raf 7, bugün 3 Haziran için kalan 5.'
        s = Stock(new_path())
        s.add_batch('rose', 10, 2.5, date(2026, 6, 1), 7)
        self.assertEqual(s.days_left(date(2026, 6, 3)), [('rose', 10, 5, date(2026, 6, 1))])

    def test_days_left_sorted_ascending(self):
        'days_left(date) returns a sequence of (flower, quantity, days_left, arrival_date) tuples sorted by days_left ascending; e.g. lily with 3 days left before rose with 5.'
        s = Stock(new_path())
        s.add_batch('rose', 4, 2.0, date(2026, 6, 1), 7)
        s.add_batch('lily', 2, 1.0, date(2026, 6, 3), 3)
        rows = s.days_left(date(2026, 6, 3))
        self.assertEqual([(r[0], r[2]) for r in rows], [('lily', 3), ('rose', 5)])

    def test_days_left_omits_used_up_batch(self):
        'Tamamı kullanılan parti days_left listesinde yer almaz; liste boş döner.'
        s = Stock(new_path())
        s.add_batch('rose', 3, 2.0, date(2026, 6, 1), 7)
        s.use_flowers('rose', 3, date(2026, 6, 3))
        self.assertEqual(s.days_left(date(2026, 6, 3)), [])

    def test_days_left_lists_each_batch(self):
        'days_left(date) returns one (flower, quantity, days_left, arrival_date) row per batch, so two rose batches of quantities 4 and 6 give two rows.'
        s = Stock(new_path())
        s.add_batch('rose', 4, 2.0, date(2026, 6, 1), 7)
        s.add_batch('rose', 6, 2.0, date(2026, 6, 2), 7)
        rows = s.days_left(date(2026, 6, 3))
        self.assertEqual(sorted(r[1] for r in rows), [4, 6])

    def test_about_to_wilt_includes_limit_day(self):
        'about_to_wilt(bugün, 5) kalan günü tam 5 olan partiyi içerir; about_to_wilt(bugün, 4) boş liste döner.'
        s = Stock(new_path())
        s.add_batch('rose', 4, 2.0, date(2026, 6, 1), 7)
        self.assertEqual([r[0] for r in s.about_to_wilt(date(2026, 6, 3), 5)], ['rose'])
        self.assertEqual(s.about_to_wilt(date(2026, 6, 3), 4), [])

    def test_about_to_wilt_excludes_later_batches(self):
        'about_to_wilt(bugün, 5) kalan günü 12 olan partiyi içermez.'
        s = Stock(new_path())
        s.add_batch('rose', 4, 2.0, date(2026, 6, 1), 7)
        s.add_batch('lily', 4, 2.0, date(2026, 6, 1), 14)
        self.assertEqual([r[0] for r in s.about_to_wilt(date(2026, 6, 3), 5)], ['rose'])

    def test_use_flowers_oldest_first_and_cost(self):
        'use_flowers en eski gelişten başlar; 6 rose için maliyet 10.0 (4x1.0 + 2x3.0) ve kalan adet 8.'
        s = Stock(new_path())
        s.add_batch('rose', 4, 1.0, date(2026, 6, 1), 7)
        s.add_batch('rose', 10, 3.0, date(2026, 6, 2), 7)
        cost = s.use_flowers('rose', 6, date(2026, 6, 3))
        self.assertAlmostEqual(cost, 10.0)
        rows = s.days_left(date(2026, 6, 3))
        self.assertEqual([r[1] for r in rows], [8])
        self.assertEqual(rows[0][3], date(2026, 6, 2))

    def test_use_flowers_short_stock_refused_nothing_changed(self):
        'Taze stok yetmezse use_flowers ValueError verir ve stok değişmez (4 adet kalır).'
        s = Stock(new_path())
        s.add_batch('rose', 4, 1.0, date(2026, 6, 1), 7)
        with self.assertRaises(ValueError):
            s.use_flowers('rose', 5, date(2026, 6, 3))
        self.assertEqual([r[1] for r in s.days_left(date(2026, 6, 3))], [4])

    def test_use_flowers_skips_expired_batch(self):
        'Raf ömrü bitmiş parti atlanır: 3 adet için maliyet 9.0; taze partiden 7 adet kalır.'
        s = Stock(new_path())
        s.add_batch('rose', 4, 1.0, date(2026, 3, 1), 5)
        s.add_batch('rose', 10, 3.0, date(2026, 4, 1), 30)
        cost = s.use_flowers('rose', 3, date(2026, 3, 10))
        self.assertAlmostEqual(cost, 9.0)
        fresh = [r[1] for r in s.days_left(date(2026, 3, 10)) if r[3] == date(2026, 4, 1)]
        self.assertEqual(fresh, [7])

    def test_use_flowers_only_expired_refused(self):
        'Yalnız raf ömrü bitmiş stok varsa use_flowers ValueError verir.'
        s = Stock(new_path())
        s.add_batch('rose', 4, 1.0, date(2026, 3, 1), 5)
        with self.assertRaises(ValueError):
            s.use_flowers('rose', 1, date(2026, 3, 10))

    def test_use_flowers_one_day_left_is_usable(self):
        'Kalan günü 1 olan parti kullanılabilir: 2 adet için maliyet 2.0.'
        s = Stock(new_path())
        s.add_batch('rose', 2, 1.0, date(2026, 6, 1), 2)
        self.assertAlmostEqual(s.use_flowers('rose', 2, date(2026, 6, 2)), 2.0)

    def test_use_flowers_zero_days_left_not_usable(self):
        'Kalan günü 0 olan parti kullanılamaz: use_flowers ValueError verir.'
        s = Stock(new_path())
        s.add_batch('rose', 2, 1.0, date(2026, 6, 1), 2)
        with self.assertRaises(ValueError):
            s.use_flowers('rose', 1, date(2026, 6, 3))

    def test_use_flowers_exact_stock_allowed(self):
        'Stoktaki tüm adet kullanılabilir: 4 adet için maliyet 6.0 ve sonra days_left boş.'
        s = Stock(new_path())
        s.add_batch('rose', 4, 1.5, date(2026, 6, 1), 7)
        self.assertAlmostEqual(s.use_flowers('rose', 4, date(2026, 6, 3)), 6.0)
        self.assertEqual(s.days_left(date(2026, 6, 3)), [])

    def test_stock_kept_in_file(self):
        "Stock(path) persists batches in the file at path, so a new Stock(path) days_left(date) returns rows whose first two fields are (flower, quantity), e.g. ('rose', 10)."
        path = new_path()
        Stock(path).add_batch('rose', 10, 2.5, date(2026, 6, 1), 7)
        rows = Stock(path).days_left(date(2026, 6, 3))
        self.assertEqual([(r[0], r[1]) for r in rows], [('rose', 10)])


class RecipeTests(unittest.TestCase):

    def test_define_then_get_returns_parts(self):
        'define sonrası get aynı {rose: 3, lily: 1} sözlüğünü döndürür.'
        r = Recipes(new_path())
        r.define('red', {'rose': 3, 'lily': 1})
        self.assertEqual(r.get('red'), {'rose': 3, 'lily': 1})

    def test_get_unknown_recipe_raises_keyerror(self):
        'Olmayan reçete adı için get KeyError verir.'
        r = Recipes(new_path())
        with self.assertRaises(KeyError):
            r.get('yok')

    def test_recipe_kept_in_file(self):
        'Reçete aynı dosyayla yeni Recipes nesnesinde de bulunur: red {rose: 3}.'
        path = new_path()
        Recipes(path).define('red', {'rose': 3})
        self.assertEqual(Recipes(path).get('red'), {'rose': 3})


class ShopTests(unittest.TestCase):

    def test_sell_returns_price_minus_flower_cost(self):
        'sell_bouquet satış fiyatı eksi reçete maliyeti döndürür: 45.0 - 3x2.0 = 39.0.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 10, 2.0, date(2026, 6, 1), 60)
        recipes.define('red', {'rose': 3})
        profit = shop.sell_bouquet('red', 45.0, date(2026, 6, 2))
        self.assertAlmostEqual(profit, 39.0)

    def test_sell_takes_recipe_flowers_from_stock(self):
        'Satış reçetedeki adetleri stoktan düşürür: 10 rose - 3 = 7 kalır.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 10, 2.0, date(2026, 6, 1), 60)
        recipes.define('red', {'rose': 3})
        shop.sell_bouquet('red', 45.0, date(2026, 6, 2))
        self.assertEqual([r[1] for r in stock.days_left(date(2026, 6, 2))], [7])

    def test_sell_uses_oldest_batch_first(self):
        'sell_bouquet(name, price, date) returns profit (price minus cost of flowers used, oldest first) and days_left(date) rows are (flower, quantity, days_left, arrival_date); 9 roses remain.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 2, 1.0, date(2026, 6, 1), 7)
        stock.add_batch('rose', 10, 3.0, date(2026, 6, 2), 7)
        recipes.define('red', {'rose': 3})
        profit = shop.sell_bouquet('red', 10.0, date(2026, 6, 3))
        self.assertAlmostEqual(profit, 5.0)
        rows = stock.days_left(date(2026, 6, 3))
        self.assertEqual([r[1] for r in rows], [9])

    def test_sell_short_stock_refused_nothing_changed(self):
        'Stok yetmezse (lily yok) sell_bouquet ValueError verir; rose stoğu 5 olarak kalır.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 5, 1.0, date(2026, 6, 1), 7)
        recipes.define('red', {'rose': 3, 'lily': 1})
        with self.assertRaises(ValueError):
            shop.sell_bouquet('red', 45.0, date(2026, 6, 3))
        self.assertEqual([r[1] for r in stock.days_left(date(2026, 6, 3))], [5])

    def test_sell_unknown_bouquet_raises_keyerror(self):
        'Olmayan buket için sell_bouquet KeyError verir.'
        path, stock, recipes, shop = setup_shop()
        with self.assertRaises(KeyError):
            shop.sell_bouquet('yok', 45.0, date(2026, 6, 3))

    def test_sell_skips_expired_batches(self):
        'Satış raf ömrü bitmiş partiyi atlar: 2 rose taze partiden, kâr 14.0; taze partide 3 kalır.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 10, 1.0, date(2026, 3, 1), 5)
        stock.add_batch('rose', 5, 3.0, date(2026, 4, 1), 30)
        recipes.define('red', {'rose': 2})
        profit = shop.sell_bouquet('red', 20.0, date(2026, 3, 10))
        self.assertAlmostEqual(profit, 14.0)
        fresh = [r[1] for r in stock.days_left(date(2026, 3, 10)) if r[3] == date(2026, 4, 1)]
        self.assertEqual(fresh, [3])

    def test_sell_only_expired_refused(self):
        'Yalnız raf ömrü bitmiş çiçek varsa satış ValueError ile reddedilir.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 10, 1.0, date(2026, 3, 1), 5)
        recipes.define('red', {'rose': 2})
        with self.assertRaises(ValueError):
            shop.sell_bouquet('red', 20.0, date(2026, 3, 10))

    def test_order_does_not_change_stock(self):
        "add_order(customer, bouquet, delivery_date, price) with customer 'Ayşe Yılmaz' leaves stock unchanged, so days_left(date) quantities still list [10] for rose."
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 10, 2.0, date(2026, 6, 1), 60)
        recipes.define('red', {'rose': 3})
        shop.add_order('Ayşe Yılmaz', 'red', date(2026, 6, 5), 45.0)
        self.assertEqual([r[1] for r in stock.days_left(date(2026, 6, 5))], [10])

    def test_order_accepted_when_stock_short(self):
        "add_order('Ayşe Yılmaz', 'red', date, 45.0) returns an int id even when stock is short; deliveries_on(date) then lists ('Ayşe Yılmaz', 'red', 45.0) tuples (customer, bouquet, price)."
        path, stock, recipes, shop = setup_shop()
        recipes.define('red', {'rose': 3})
        oid = shop.add_order('Ayşe Yılmaz', 'red', date(2026, 6, 5), 45.0)
        self.assertIsInstance(oid, int)
        self.assertEqual(shop.deliveries_on(date(2026, 6, 5)), [('Ayşe Yılmaz', 'red', 45.0)])

    def test_order_unknown_bouquet_raises_keyerror(self):
        'Olmayan buket için add_order KeyError verir.'
        path, stock, recipes, shop = setup_shop()
        with self.assertRaises(KeyError):
            shop.add_order('Mehmet', 'yok', date(2026, 6, 5), 30.0)

    def test_deliveries_on_lists_orders_of_that_day(self):
        'Recipes(path) ile Shop(path) aynı dosyayı paylaşır; deliveries_on(tarih) yalnız o güne ait siparişleri (müşteri, buket, fiyat) listeler; başka gün dahil edilmez.'
        path, stock, recipes, shop = setup_shop()
        recipes.define('red', {'rose': 3})
        recipes.define('white', {'lily': 2})
        shop.add_order('Ayşe Yılmaz', 'red', date(2026, 6, 5), 45.0)
        shop.add_order('Mehmet Demir', 'white', date(2026, 6, 5), 30.0)
        shop.add_order('Zeynep', 'red', date(2026, 6, 6), 20.0)
        got = shop.deliveries_on(date(2026, 6, 5))
        self.assertEqual(sorted(got), sorted([('Ayşe Yılmaz', 'red', 45.0), ('Mehmet Demir', 'white', 30.0)]))

    def test_mark_delivered_oldest_first_returns_profit(self):
        'Recipes(path) ile Shop(path) aynı dosyayı paylaşır; mark_delivered(sipariş no, tarih) en eski partiden düşer, kârı (fiyat eksi alış maliyeti) döndürür; müşteri Ayşe Yılmaz; kalan adet 9.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 2, 1.0, date(2026, 6, 1), 7)
        stock.add_batch('rose', 10, 3.0, date(2026, 6, 2), 7)
        recipes.define('red', {'rose': 3})
        oid = shop.add_order('Ayşe Yılmaz', 'red', date(2026, 6, 3), 50.0)
        profit = shop.mark_delivered(oid, date(2026, 6, 3))
        self.assertAlmostEqual(profit, 45.0)
        self.assertEqual([r[1] for r in stock.days_left(date(2026, 6, 3))], [9])

    def test_mark_delivered_short_refused_nothing_changed(self):
        'Recipes(path) ile Shop(path) aynı dosyayı paylaşır; teslimatta stok yetmezse mark_delivered ValueError verir; stok değişmez (days_left adet listesi [2]) ve month_earnings(2026, 6) 0.0 kalır.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 2, 1.0, date(2026, 6, 1), 7)
        recipes.define('red', {'rose': 3})
        oid = shop.add_order('Ayşe Yılmaz', 'red', date(2026, 6, 3), 50.0)
        with self.assertRaises(ValueError):
            shop.mark_delivered(oid, date(2026, 6, 3))
        self.assertEqual([r[1] for r in stock.days_left(date(2026, 6, 3))], [2])
        self.assertAlmostEqual(shop.month_earnings(2026, 6), 0.0)

    def test_mark_delivered_skips_expired(self):
        'Recipes(path) ile Shop(path) aynı dosyayı paylaşır; teslimat raf ömrü bitmiş partiyi atlar: kâr 14.0 (20.0 eksi 2 rose taze partiden 6.0).'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 10, 1.0, date(2026, 3, 1), 5)
        stock.add_batch('rose', 5, 3.0, date(2026, 4, 1), 30)
        recipes.define('red', {'rose': 2})
        oid = shop.add_order('Mehmet', 'red', date(2026, 3, 10), 20.0)
        self.assertAlmostEqual(shop.mark_delivered(oid, date(2026, 3, 10)), 14.0)

    def test_month_earnings_sales_minus_cost(self):
        'month_earnings satış fiyatı eksi maliyet: haziran 39.0; temmuzdaki satış dahil edilmez.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 10, 2.0, date(2026, 6, 1), 60)
        recipes.define('red', {'rose': 3})
        shop.sell_bouquet('red', 45.0, date(2026, 6, 2))
        shop.sell_bouquet('red', 45.0, date(2026, 7, 2))
        self.assertAlmostEqual(shop.month_earnings(2026, 6), 39.0)

    def test_month_earnings_adds_delivered_orders(self):
        'Recipes(path) ile Shop(path) aynı dosyayı paylaşır; month_earnings satış geliri eksi satılan çiçeklerin alış maliyeti; teslim edilen Ayşe Yılmaz siparişi bu aya eklenir; sonuç 83.0.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 20, 2.0, date(2026, 6, 1), 60)
        recipes.define('red', {'rose': 3})
        shop.sell_bouquet('red', 45.0, date(2026, 6, 2))
        oid = shop.add_order('Ayşe Yılmaz', 'red', date(2026, 6, 20), 50.0)
        shop.mark_delivered(oid, date(2026, 6, 20))
        self.assertAlmostEqual(shop.month_earnings(2026, 6), 83.0)

    def test_month_earnings_ignores_undelivered_order(self):
        "Recipes(path) and Shop(path) share one file; an undelivered order for customer 'Ayşe Yılmaz' is excluded, so month_earnings(2026, 6) returns 0.0."
        path, stock, recipes, shop = setup_shop()
        recipes.define('red', {'rose': 3})
        shop.add_order('Ayşe Yılmaz', 'red', date(2026, 6, 20), 50.0)
        self.assertAlmostEqual(shop.month_earnings(2026, 6), 0.0)

    def test_month_earnings_calendar_month_edges(self):
        'Recipes(path) ile Shop(path) aynı dosyayı paylaşır; ay sınırları: 30 Haziran satışı dahil, 1 Temmuz satışı hariç; haziran kazancı 39.0.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 10, 2.0, date(2026, 6, 1), 60)
        recipes.define('red', {'rose': 3})
        shop.sell_bouquet('red', 45.0, date(2026, 6, 30))
        shop.sell_bouquet('red', 45.0, date(2026, 7, 1))
        self.assertAlmostEqual(shop.month_earnings(2026, 6), 39.0)

    def test_month_earnings_empty_month_zero(self):
        'Hiç işlem olmayan ayın kazancı 0.0.'
        path, stock, recipes, shop = setup_shop()
        self.assertAlmostEqual(shop.month_earnings(2026, 3), 0.0)

    def test_shop_records_kept_in_file(self):
        'Satış kaydı yeni Shop nesnesinde de görünür: haziran kazancı 39.0.'
        path, stock, recipes, shop = setup_shop()
        stock.add_batch('rose', 10, 2.0, date(2026, 6, 1), 60)
        recipes.define('red', {'rose': 3})
        shop.sell_bouquet('red', 45.0, date(2026, 6, 2))
        self.assertAlmostEqual(Shop(path).month_earnings(2026, 6), 39.0)


class ProgramTests(unittest.TestCase):

    def test_program_keeps_batches_between_starts(self):
        'Program: add-batch rose 10 2.5 2099-01-01 400 ‘added: rose’ gösterir; yeniden başlatılan days-left ‘rose 10 pieces’ satırını gösterir.'
        run_program(self, 'florist_cli.py', args=['add-batch', 'rose', '10', '2.5', '2099-01-01', '400'], shows=['added: rose'])
        run_program(self, 'florist_cli.py', args=['days-left'], shows=['rose 10 pieces'])

    def test_program_wilting_uses_typed_days(self):
        'Program: add-batch lily 4 1.0 2099-01-01 400; wilting 5 lily göstermez; wilting 100000 lily gösterir.'
        run_program(self, 'florist_cli.py', args=['add-batch', 'lily', '4', '1.0', '2099-01-01', '400'], shows=['added: lily'])
        run_program(self, 'florist_cli.py', args=['wilting', '5'], hides=['lily'])
        run_program(self, 'florist_cli.py', args=['wilting', '100000'], shows=['lily'])

    def test_program_sale_shows_profit(self):
        'Program: add-batch rose 10 2.0 2099-01-01 400; define-recipe red rose=3 (‘recipe saved: red’); sell red 45 2099-05-10 ‘sold red’ ve ‘39’ gösterir.'
        run_program(self, 'florist_cli.py', args=['add-batch', 'rose', '10', '2.0', '2099-01-01', '400'], shows=['added: rose'])
        run_program(self, 'florist_cli.py', args=['define-recipe', 'red', 'rose=3'], shows=['recipe saved: red'])
        run_program(self, 'florist_cli.py', args=['sell', 'red', '45', '2099-05-10'], shows=['sold red', '39'])

    def test_program_order_delivery_and_earnings(self):
        'Stok/tarif hazır: add-order Ayşe Yılmaz red 2099-06-01 50 (‘added order 1’); deliveries 2099-06-01 (Ayşe Yılmaz, red); deliver 1 2099-06-01 (‘delivered order 1’); earnings 2099 6 → 44.'
        run_program(self, 'florist_cli.py', args=['add-batch', 'rose', '10', '2.0', '2099-01-01', '400'], shows=['added: rose'])
        run_program(self, 'florist_cli.py', args=['define-recipe', 'red', 'rose=3'], shows=['recipe saved: red'])
        run_program(self, 'florist_cli.py', args=['add-order', 'Ayşe Yılmaz', 'red', '2099-06-01', '50'], shows=['added order 1'])
        run_program(self, 'florist_cli.py', args=['deliveries', '2099-06-01'], shows=['Ayşe Yılmaz', 'red'])
        run_program(self, 'florist_cli.py', args=['deliver', '1', '2099-06-01'], shows=['delivered order 1'])
        run_program(self, 'florist_cli.py', args=['earnings', '2099', '6'], shows=['44'])

    def test_program_refused_sale_changes_nothing(self):
        "florist_cli.py: add-batch rose 2 2.0 2099-01-01 400 → 'added: rose'; define-recipe red rose=3 → 'recipe saved: red'; sell red 45 2099-05-10 (stok yetersiz) → kodu 2; days-left → 'rose 2 pieces'."
        run_program(self, 'florist_cli.py', args=['add-batch', 'rose', '2', '2.0', '2099-01-01', '400'], shows=['added: rose'])
        run_program(self, 'florist_cli.py', args=['define-recipe', 'red', 'rose=3'], shows=['recipe saved: red'])
        run_program(self, 'florist_cli.py', args=['sell', 'red', '45', '2099-05-10'], exit_code=2)
        run_program(self, 'florist_cli.py', args=['days-left'], shows=['rose 2 pieces'])

    def test_program_expired_sale_refused(self):
        'Program: add-batch rose 10 2.0 2099-01-01 400 (‘added: rose’), define-recipe red rose=3 (‘recipe saved: red’); sell red 45 2102-01-01 raf ömrü bitmiş çiçek yüzünden çıkış kodu 2.'
        run_program(self, 'florist_cli.py', args=['add-batch', 'rose', '10', '2.0', '2099-01-01', '400'], shows=['added: rose'])
        run_program(self, 'florist_cli.py', args=['define-recipe', 'red', 'rose=3'], shows=['recipe saved: red'])
        run_program(self, 'florist_cli.py', args=['sell', 'red', '45', '2102-01-01'], exit_code=2)


if __name__ == '__main__':
    unittest.main()
