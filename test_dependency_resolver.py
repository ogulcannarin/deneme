import unittest
from dependency_resolver import resolve


class ResolveTests(unittest.TestCase):

    def test_01_kesin_surum_secilir(self):
        'Kesin surum kosulu (==1.0.0) yalnizca o surumu secer; basarili cozumde error None olur.'
        index = {'a': {'1.0.0': {}, '2.0.0': {}}}
        r = resolve({'a': '==1.0.0'}, index)
        self.assertEqual(r.versions, {'a': '1.0.0'})
        self.assertIsNone(r.error)

    def test_02_bagimlilik_birlikte_secilir(self):
        'Bagimlilik olan paket secilirken bagimliligin da kosulu saglayan bir surumu secilir ve ikisi birlikte doner.'
        index = {'a': {'1.0.0': {'b': '>=1.0.0'}}, 'b': {'1.0.0': {}}}
        r = resolve({'a': '>=1.0.0'}, index)
        self.assertEqual(r.versions, {'a': '1.0.0', 'b': '1.0.0'})
        self.assertIsNone(r.error)

    def test_03_en_yeni_surum_secilir(self):
        'Kosulu saglayan birden fazla surum varsa en yeni surum (3.0.0) secilir.'
        index = {'a': {'1.0.0': {}, '2.0.0': {}, '3.0.0': {}}}
        r = resolve({'a': '>=1.0.0'}, index)
        self.assertEqual(r.versions, {'a': '3.0.0'})

    def test_04_aralik_ust_siniri_haric(self):
        'Aralik >=1.0.0,<2.0.0 icin 2.0.0 disarida kalir ve aralik icindeki en yeni 1.9.0 secilir.'
        index = {'a': {'1.0.0': {}, '1.9.0': {}, '2.0.0': {}}}
        r = resolve({'a': '>=1.0.0,<2.0.0'}, index)
        self.assertEqual(r.versions, {'a': '1.9.0'})

    def test_05_surumler_sayisal_karsilastirilir(self):
        'Surumler metin degil sayi olarak karsilastirilir: 1.10.0 surumu 1.9.0 surumunden yenidir.'
        index = {'a': {'1.9.0': {}, '1.10.0': {}}}
        r = resolve({'a': '>=1.0.0'}, index)
        self.assertEqual(r.versions, {'a': '1.10.0'})

    def test_06_ciplak_surum_tam_eslesme(self):
        'Cıplak surum yazimi (1.0.0) kesin surum esitligi gibi davranir ve yalnizca 1.0.0 secilir.'
        index = {'a': {'1.0.0': {}, '2.0.0': {}}}
        r = resolve({'a': '1.0.0'}, index)
        self.assertEqual(r.versions, {'a': '1.0.0'})

    def test_07_alt_sinir_dahil(self):
        'Alt sinir >=1.0.0 degerin kendisini kabul eder: tek surum 1.0.0 secilir.'
        index = {'a': {'1.0.0': {}}}
        r = resolve({'a': '>=1.0.0'}, index)
        self.assertEqual(r.versions, {'a': '1.0.0'})

    def test_08_ust_sinir_dahil(self):
        'Ust sinir <=2.0.0 degerin kendisini kabul eder: 2.0.0 secilir, 2.0.1 secilmez.'
        index = {'a': {'2.0.0': {}, '2.0.1': {}}}
        r = resolve({'a': '<=2.0.0'}, index)
        self.assertEqual(r.versions, {'a': '2.0.0'})

    def test_09_ust_sinir_haric(self):
        'Ust sinir <2.0.0 degeri disarida tutar: 2.0.0 secilmez, 1.5.0 secilir.'
        index = {'a': {'1.5.0': {}, '2.0.0': {}}}
        r = resolve({'a': '<2.0.0'}, index)
        self.assertEqual(r.versions, {'a': '1.5.0'})

    def test_10_alt_sinir_haric(self):
        'Alt sinir >1.0.0 degeri disarida tutar: yalnizca 1.0.0 varsa cozum yoktur, versions None ve error dolu olur.'
        index = {'a': {'1.0.0': {}}}
        r = resolve({'a': '>1.0.0'}, index)
        self.assertIsNone(r.versions)
        self.assertIsNotNone(r.error)

    def test_11_esitsizlik_kosulu(self):
        'Esitsizlik kosulu !=2.0.0 surum 2.0.0 haric en yeni uygun surumu (1.0.0) secer.'
        index = {'a': {'1.0.0': {}, '2.0.0': {}}}
        r = resolve({'a': '!=2.0.0'}, index)
        self.assertEqual(r.versions, {'a': '1.0.0'})

    def test_12_dogrudan_cakisma_mesaji(self):
        'Hicbir surum kosulu saglamazsa versions None olur ve error metni paket adini icerir (lonely-pkg).'
        index = {'lonely-pkg': {'1.0.0': {}}}
        r = resolve({'lonely-pkg': '>=5.0.0'}, index)
        self.assertIsNone(r.versions)
        self.assertIn('lonely-pkg', r.error)

    def test_13_cakisan_bagimlilik_mesaji(self):
        'Iki paketin ayni bagimliliga celisen kosullari varsa error web-server, json-lib ve core-util adlarini icerir.'
        index = {
            'web-server': {'1.0.0': {'core-util': '>=2.0.0'}},
            'json-lib': {'1.0.0': {'core-util': '<2.0.0'}},
            'core-util': {'1.0.0': {}, '2.0.0': {}},
        }
        r = resolve({'web-server': '>=1.0.0', 'json-lib': '>=1.0.0'}, index)
        self.assertIsNone(r.versions)
        self.assertIn('web-server', r.error)
        self.assertIn('json-lib', r.error)
        self.assertIn('core-util', r.error)

    def test_14_eksik_paket_cakismasi(self):
        'Bagimliligi hic surumu olmayan (ghost-pkg) bir paket cozumu imkansiz kilar; error ghost-pkg adini icerir.'
        index = {'app': {'1.0.0': {'ghost-pkg': '>=1.0.0'}}}
        r = resolve({'app': '>=1.0.0'}, index)
        self.assertIsNone(r.versions)
        self.assertIn('ghost-pkg', r.error)

    def test_15_oncelik_sirasi_paket_bazli(self):
        'Paketler sirayla (a once) degerlendirilir; a en yeni surumunu (2.0.0) alir, b bu yuzden 1.0.0 secer, toplam degil.'
        index = {
            'a': {'1.0.0': {}, '2.0.0': {'c': '==1.0.0'}},
            'b': {'1.0.0': {'c': '==1.0.0'}, '2.0.0': {'c': '==2.0.0'}},
            'c': {'1.0.0': {}, '2.0.0': {}},
        }
        r = resolve({'a': '>=1.0.0', 'b': '>=1.0.0'}, index)
        self.assertEqual(r.versions, {'a': '2.0.0', 'b': '1.0.0', 'c': '1.0.0'})

    def test_16_gecerli_en_yeni_surum_bagimlilikla(self):
        'En yeni surum (a 2.0.0) bagimliligi b>=3.0.0 karsilanamadigi icin elenir; gecerli en yeni a 1.0.0 secilir.'
        index = {
            'a': {'1.0.0': {'b': '>=1.0.0'}, '2.0.0': {'b': '>=3.0.0'}},
            'b': {'1.0.0': {}},
        }
        r = resolve({'a': '>=1.0.0'}, index)
        self.assertEqual(r.versions, {'a': '1.0.0', 'b': '1.0.0'})

    def test_17_kurulum_sirasi_zincir(self):
        'Zincirde a->b->c her paket kendi bagimliligindan sonra gelir: c, b, a sirasiyla.'
        index = {
            'a': {'1.0.0': {'b': '>=1.0.0'}},
            'b': {'1.0.0': {'c': '>=1.0.0'}},
            'c': {'1.0.0': {}},
        }
        r = resolve({'a': '>=1.0.0'}, index)
        self.assertEqual(len(r.order), 3)
        self.assertLess(r.order.index('c'), r.order.index('b'))
        self.assertLess(r.order.index('b'), r.order.index('a'))

    def test_18_kurulum_sirasi_her_paket_bir_kez(self):
        'Kurulum sirasi secilen her paketi tam bir kez icerir; herhangi bir gecerli sira kabul edilir.'
        index = {
            'a': {'1.0.0': {'b': '>=1.0.0', 'c': '>=1.0.0'}},
            'b': {'1.0.0': {'d': '>=1.0.0'}},
            'c': {'1.0.0': {'d': '>=1.0.0'}},
            'd': {'1.0.0': {}, '1.1.0': {}},
        }
        r = resolve({'a': '>=1.0.0'}, index)
        self.assertEqual(len(r.order), len(set(r.order)))
        self.assertEqual(set(r.order), set(r.versions))

    def test_19_elmas_bagimlilik(self):
        'Elmas bagimlilikta d tek bir surumle bir kez secilir (en yeni 1.1.0) ve d hem b hem c den once gelir.'
        index = {
            'a': {'1.0.0': {'b': '>=1.0.0', 'c': '>=1.0.0'}},
            'b': {'1.0.0': {'d': '>=1.0.0'}},
            'c': {'1.0.0': {'d': '>=1.0.0'}},
            'd': {'1.0.0': {}, '1.1.0': {}},
        }
        r = resolve({'a': '>=1.0.0'}, index)
        self.assertEqual(r.versions, {'a': '1.0.0', 'b': '1.0.0', 'c': '1.0.0', 'd': '1.1.0'})
        self.assertLess(r.order.index('d'), r.order.index('b'))
        self.assertLess(r.order.index('d'), r.order.index('c'))
        self.assertLess(r.order.index('b'), r.order.index('a'))
        self.assertLess(r.order.index('c'), r.order.index('a'))

    def test_20_cozum_yokken_kurulum_sirasi(self):
        'Cozum olmasa bile kurulum sirasi verilir: lib, app den once gelir ve versions None olur.'
        index = {'app': {'1.0.0': {'lib': '>=2.0.0'}}, 'lib': {'1.0.0': {}}}
        r = resolve({'app': '>=1.0.0'}, index)
        self.assertIsNone(r.versions)
        self.assertIn('app', r.order)
        self.assertIn('lib', r.order)
        self.assertLess(r.order.index('lib'), r.order.index('app'))

    def test_21_birden_fazla_istek(self):
        'Birden fazla istenen paket birlikte cozulur; her biri kendi en yeni uygun surumunu alir.'
        index = {'a': {'1.0.0': {}, '2.0.0': {}}, 'b': {'1.0.0': {}, '3.0.0': {}}}
        r = resolve({'a': '>=1.0.0', 'b': '>=1.0.0'}, index)
        self.assertEqual(r.versions, {'a': '2.0.0', 'b': '3.0.0'})


if __name__ == '__main__':
    unittest.main()
