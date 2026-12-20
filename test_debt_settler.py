import unittest
from collections import defaultdict

from debt_settler import settle


def expected_shares(spent):
    names = sorted(spent)
    n = len(names)
    total = sum(spent.values())
    base, rem = divmod(total, n)
    return {nm: base + (1 if i < rem else 0) for i, nm in enumerate(names)}


class SettleTests(unittest.TestCase):
    def check_result(self, spent, result):
        self.assertIsInstance(result, list)
        for entry in result:
            self.assertIsInstance(entry, tuple)
            self.assertEqual(len(entry), 3)
            payer, receiver, amount = entry
            self.assertIsInstance(payer, str)
            self.assertIsInstance(receiver, str)
            self.assertIsInstance(amount, int)
            self.assertGreater(amount, 0)
        self.assertLessEqual(len(result), len(spent) - 1)
        given = defaultdict(int)
        received = defaultdict(int)
        for payer, receiver, amount in result:
            given[payer] += amount
            received[receiver] += amount
        shares = expected_shares(spent)
        for nm in spent:
            final = spent[nm] + given[nm] - received[nm]
            self.assertEqual(final, shares[nm])

    def test_settle_liste_dondurur(self):
        """settle(spent) bir liste dondurur; her eleman (odeyen, alan, miktar) uclusudur."""
        result = settle({'ali': 300, 'veli': 0})
        self.assertIsInstance(result, list)
        self.assertEqual(result, [('veli', 'ali', 150)])

    def test_tatil_ornegi_iki_kisi(self):
        """Iki kisilik ornekte eksik kalan, fazla odeyene tam olarak yarisini oder."""
        self.assertEqual(settle({'ali': 1000, 'veli': 200}), [('veli', 'ali', 400)])

    def test_esit_odemelerde_odeme_yok(self):
        """Herkes esit odediyse sonuc bos listedir; gereksiz odeme cikmaz."""
        self.assertEqual(settle({'a': 100, 'b': 100, 'c': 100}), [])

    def test_tek_kisi_bos(self):
        """Tek katilimci varsa hic odeme cikmaz ve sonuc bos listedir."""
        self.assertEqual(settle({'a': 500}), [])

    def test_bos_sozluk_bos_liste(self):
        """Hic katilimci yoksa (bos sozluk) sonuc bos listedir."""
        self.assertEqual(settle({}), [])

    def test_sifir_odeyen_katilimci_dahil(self):
        """Hic odeme yapmayan (0 kurus) anahtar da katilimcidir ve kendi payini oder."""
        spent = {'a': 0, 'b': 90, 'c': 0}
        result = settle(spent)
        self.check_result(spent, result)
        self.assertEqual({p for p, _, _ in result}, {'a', 'c'})
        self.assertEqual(sum(amt for _, _, amt in result), 60)

    def test_her_tutar_pozitif_tam_sayi(self):
        """Sonucta her miktar 0'dan buyuk bir tam sayidir."""
        cases = [
            {'a': 0, 'b': 0, 'c': 900},
            {'a': 13, 'b': 7, 'c': 0, 'd': 4},
            {'x': 1, 'y': 2, 'z': 3, 'w': 500},
        ]
        for spent in cases:
            self.check_result(spent, settle(spent))

    def test_adim_sayisi_en_fazla_kisi_eksi_bir(self):
        """Sonucun eleman sayisi en fazla (kisi sayisi - 1) olur; ornek iki kisi tek odeme yapar."""
        spent = {'a': 300, 'b': 0, 'c': 0}
        result = settle(spent)
        self.assertLessEqual(len(result), 2)
        self.check_result(spent, result)

    def test_bes_kisilik_adim_siniri(self):
        """Bes kisilik ornekte sonuc en fazla dort odeme icerir ve bakiyeler dengelenir."""
        spent = {'a': 1000, 'b': 0, 'c': 0, 'd': 0, 'e': 0}
        result = settle(spent)
        self.assertLessEqual(len(result), 4)
        self.check_result(spent, result)

    def test_bakiyeler_esit_paya_ulasir(self):
        """Odemelerden sonra her katilimcinin toplam odemesi, toplamin esit payina esittir."""
        cases = [
            {'ali': 1000, 'veli': 200, 'ayse': 0},
            {'a': 5, 'b': 17, 'c': 0, 'd': 230},
            {'k': 99, 'l': 1},
        ]
        for spent in cases:
            self.check_result(spent, settle(spent))

    def test_toplam_korunur(self):
        """Paylarin toplami, odemelerin toplamina tam olarak esittir; kurus kaybolmaz."""
        spent = {'a': 10, 'b': 0, 'c': 0}
        shares = expected_shares(spent)
        self.assertEqual(sum(shares.values()), sum(spent.values()))
        self.check_result(spent, settle(spent))

    def test_kalan_kurus_alfabetik_ilk_kisilere(self):
        """Toplam esit bolunmezse artan kurus alfabetik sirada ilk kisilere birer birer verilir."""
        self.assertEqual(settle({'b': 1, 'a': 0}), [('a', 'b', 1)])
        spent = {'c': 10, 'a': 0, 'b': 0}
        shares = expected_shares(spent)
        self.assertEqual(shares, {'a': 4, 'b': 3, 'c': 3})
        self.check_result(spent, settle(spent))

    def test_paylar_en_fazla_bir_kurus_farkli(self):
        """Bolunmeyen toplamda paylar birbirinden en fazla 1 kurus farklidir."""
        spent = {'d': 7, 'a': 0, 'f': 2, 'b': 0, 'e': 0}
        shares = expected_shares(spent)
        self.assertLessEqual(max(shares.values()) - min(shares.values()), 1)
        self.check_result(spent, settle(spent))

    def test_yedi_kisilik_buyuk_ornek(self):
        """Yedi kisilik, bolunmeyen toplamli ornekte bakiyeler ve adim sinirlari dogrudur."""
        spent = {'ece': 1234, 'can': 0, 'deniz': 77, 'ali': 0, 'zeynep': 500, 'bora': 3, 'mert': 0}
        result = settle(spent)
        self.check_result(spent, result)
