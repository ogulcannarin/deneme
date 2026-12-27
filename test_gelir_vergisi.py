import unittest
from gelir_vergisi import income_tax


class TestGelirVergisi(unittest.TestCase):
    def test_tek_dilim_altinda_gelir(self):
        "income_tax(brackets, income) with brackets [(1000, 10)] and income 500 returns dict keys 'total_tax' (50), 'bracket_taxes' (list, [50]), 'take_home' (450)."
        r = income_tax([(1000, 10)], 500)
        self.assertAlmostEqual(r['total_tax'], 50)
        self.assertEqual(len(r['bracket_taxes']), 1)
        self.assertAlmostEqual(r['bracket_taxes'][0], 50)
        self.assertAlmostEqual(r['take_home'], 450)

    def test_gelir_tam_dilim_siniri(self):
        "income_tax([(1000, 10)], 1000) returns dict with 'total_tax' 100 and 'take_home' 900; keys 'total_tax' and 'take_home' are required."
        r = income_tax([(1000, 10)], 1000)
        self.assertAlmostEqual(r['total_tax'], 100)
        self.assertAlmostEqual(r['take_home'], 900)

    def test_sifir_gelir(self):
        "income_tax([(1000, 10), (3000, 20)], 0) returns dict with 'total_tax' 0, 'bracket_taxes' list of one entry per bracket (both 0), and 'take_home' 0."
        r = income_tax([(1000, 10), (3000, 20)], 0)
        self.assertAlmostEqual(r['total_tax'], 0)
        self.assertEqual(len(r['bracket_taxes']), 2)
        self.assertAlmostEqual(r['bracket_taxes'][0], 0)
        self.assertAlmostEqual(r['bracket_taxes'][1], 0)
        self.assertAlmostEqual(r['take_home'], 0)

    def test_iki_dilim_ikinci_dilimde(self):
        "income_tax([(1000, 10), (3000, 20)], 2000) returns dict with 'bracket_taxes' list per bracket, 'total_tax' and 'take_home' keys; expected values follow from the brackets and income."
        r = income_tax([(1000, 10), (3000, 20)], 2000)
        self.assertAlmostEqual(r['bracket_taxes'][0], 100)
        self.assertAlmostEqual(r['bracket_taxes'][1], 200)
        self.assertAlmostEqual(r['total_tax'], 300)
        self.assertAlmostEqual(r['take_home'], 1700)

    def test_yalnizca_ilk_dilim_doldu(self):
        "income_tax([(1000, 10), (3000, 20)], 800) returns dict with 'bracket_taxes' list (one entry per bracket, second entry 0) and 'total_tax' key."
        r = income_tax([(1000, 10), (3000, 20)], 800)
        self.assertAlmostEqual(r['bracket_taxes'][0], 80)
        self.assertAlmostEqual(r['bracket_taxes'][1], 0)
        self.assertAlmostEqual(r['total_tax'], 80)

    def test_gelir_ikinci_dilim_sinirinda(self):
        "income_tax([(1000, 10), (3000, 20)], 3000) returns dict with 'bracket_taxes' list (one entry per bracket) and 'total_tax' key; income equal to the last bracket limit."
        r = income_tax([(1000, 10), (3000, 20)], 3000)
        self.assertAlmostEqual(r['bracket_taxes'][0], 100)
        self.assertAlmostEqual(r['bracket_taxes'][1], 400)
        self.assertAlmostEqual(r['total_tax'], 500)

    def test_son_dilim_ustu_son_yuzdeyle_vergilenir(self):
        "income_tax([(1000, 10), (3000, 20)], 5000) returns dict with 'bracket_taxes' list, 'total_tax' and 'take_home' keys; income above last limit is taxed at the last bracket's percentage."
        r = income_tax([(1000, 10), (3000, 20)], 5000)
        self.assertAlmostEqual(r['bracket_taxes'][0], 100)
        self.assertAlmostEqual(r['bracket_taxes'][1], 800)
        self.assertAlmostEqual(r['total_tax'], 900)
        self.assertAlmostEqual(r['take_home'], 4100)

    def test_tek_dilim_ust_sinir_ustu(self):
        "income_tax([(1000, 10)], 1500) returns dict with 'total_tax', 'bracket_taxes' (list, one entry) and 'take_home'; income above the single bracket's limit is taxed at its percentage."
        r = income_tax([(1000, 10)], 1500)
        self.assertAlmostEqual(r['total_tax'], 150)
        self.assertAlmostEqual(r['bracket_taxes'][0], 150)
        self.assertAlmostEqual(r['take_home'], 1350)

    def test_uc_dilim_toplam_ve_dilim_vergileri(self):
        "income_tax([(1000, 10), (2000, 20), (4000, 30)], 3500) returns dict with 'bracket_taxes' list (one entry per bracket), 'total_tax' and 'take_home' keys."
        r = income_tax([(1000, 10), (2000, 20), (4000, 30)], 3500)
        self.assertAlmostEqual(r['bracket_taxes'][0], 100)
        self.assertAlmostEqual(r['bracket_taxes'][1], 200)
        self.assertAlmostEqual(r['bracket_taxes'][2], 450)
        self.assertAlmostEqual(r['total_tax'], 750)
        self.assertAlmostEqual(r['take_home'], 2750)

    def test_dilim_vergileri_toplami_toplam_vergidir(self):
        "For each income, income_tax returns dict where sum of 'bracket_taxes' equals 'total_tax' and 'take_home' equals income minus 'total_tax'; keys 'bracket_taxes', 'total_tax', 'take_home' required."
        brackets = [(1000, 10), (2000, 20), (4000, 30)]
        for income in (0, 500, 1000, 2500, 4000, 9000):
            r = income_tax(brackets, income)
            self.assertAlmostEqual(sum(r['bracket_taxes']), r['total_tax'])
            self.assertAlmostEqual(r['take_home'], income - r['total_tax'])

    def test_yuzde_ondalikli_oran(self):
        "income_tax([(1000, 12.5)], 1000) accepts percentages as plain numbers (12.5 means 12.5%) and returns dict with 'total_tax' 125 and 'take_home' 875."
        r = income_tax([(1000, 12.5)], 1000)
        self.assertAlmostEqual(r['total_tax'], 125)
        self.assertAlmostEqual(r['take_home'], 875)

    def test_sonuc_anahtarlari(self):
        '''Sonuç sözlüğü tam olarak 'total_tax', 'bracket_taxes' ve 'take_home' anahtarlarını içermeli.'''
        r = income_tax([(1000, 10)], 100)
        self.assertIsInstance(r, dict)
        self.assertIn('total_tax', r)
        self.assertIn('bracket_taxes', r)
        self.assertIn('take_home', r)
        self.assertIsInstance(r['bracket_taxes'], list)
