import unittest
from kargo_paket import Paket
from kargo_sehir import bolge_bul
from kargo_tarife import ucret
from kargo import main


class Sink:
    def __init__(self):
        self.parcalar = []

    def write(self, s):
        self.parcalar.append(s)

    def text(self):
        return "".join(self.parcalar)


def calistir(argv):
    out = Sink()
    err = Sink()
    kod = main(argv, out, err)
    return kod, out.text(), err.text()


def paket_kg(kg):
    return Paket(10, 10, 10, kg)


class PaketTest(unittest.TestCase):
    def test_desi_formula(self):
        """Paket(20,30,40,1).desi equals 20*30*40/3000 = 8.0."""
        self.assertEqual(Paket(20, 30, 40, 1).desi, 8.0)

    def test_desi_rounded_to_two_decimals(self):
        """Paket(10,10,11,1).desi is 1100/3000 rounded to 2 decimals, which is 0.37."""
        self.assertEqual(Paket(10, 10, 11, 1).desi, 0.37)

    def test_desi_property_value(self):
        """Paket(10,20,30,2).desi equals 10*20*30/3000 = 2.0 (a property read, not a method call)."""
        self.assertEqual(Paket(10, 20, 30, 2).desi, 2.0)

    def test_ucretli_agirlik_desi_larger(self):
        """ucretli_agirlik is the larger of desi and weight: Paket(20,30,40,1).ucretli_agirlik is 8.0."""
        self.assertEqual(Paket(20, 30, 40, 1).ucretli_agirlik, 8.0)

    def test_ucretli_agirlik_weight_larger(self):
        """ucretli_agirlik is the weight when it is larger: Paket(10,10,10,5).ucretli_agirlik is 5."""
        self.assertEqual(Paket(10, 10, 10, 5).ucretli_agirlik, 5)

    def test_ucretli_agirlik_property_takes_weight_when_larger(self):
        """Paket(10,10,10,2.5): desi is 1.0, weight 2.5, so the ucretli_agirlik property is 2.5."""
        self.assertEqual(Paket(10, 10, 10, 2.5).ucretli_agirlik, 2.5)

    def test_paket_zero_or_negative_rejected(self):
        """Each of en, boy, yukseklik, agirlik that is 0 or negative raises ValueError."""
        for deger in (0, -1):
            with self.assertRaises(ValueError):
                Paket(deger, 10, 10, 1)
            with self.assertRaises(ValueError):
                Paket(10, deger, 10, 1)
            with self.assertRaises(ValueError):
                Paket(10, 10, deger, 1)
            with self.assertRaises(ValueError):
                Paket(10, 10, 10, deger)

    def test_paket_non_number_rejected(self):
        """A non-numeric dimension such as the string 'abc' raises ValueError."""
        with self.assertRaises(ValueError):
            Paket("abc", 10, 10, 1)

    def test_paket_inf_is_valid_number(self):
        """float('inf') is a number greater than 0: Paket(inf,10,10,1) is accepted and its ucretli_agirlik is over 30."""
        p = Paket(float("inf"), 10, 10, 1)
        self.assertTrue(p.ucretli_agirlik > 30)


class SehirTest(unittest.TestCase):
    def test_region_one_cities(self):
        """İstanbul, Kocaeli and Bursa give region 1."""
        self.assertEqual(bolge_bul("İstanbul"), 1)
        self.assertEqual(bolge_bul("Kocaeli"), 1)
        self.assertEqual(bolge_bul("Bursa"), 1)

    def test_region_two_cities(self):
        """Ankara, İzmir, Konya and Eskişehir give region 2."""
        self.assertEqual(bolge_bul("Ankara"), 2)
        self.assertEqual(bolge_bul("İzmir"), 2)
        self.assertEqual(bolge_bul("Konya"), 2)
        self.assertEqual(bolge_bul("Eskişehir"), 2)

    def test_region_three_cities(self):
        """Antalya, Erzurum, Van and Diyarbakır give region 3."""
        self.assertEqual(bolge_bul("Antalya"), 3)
        self.assertEqual(bolge_bul("Erzurum"), 3)
        self.assertEqual(bolge_bul("Van"), 3)
        self.assertEqual(bolge_bul("Diyarbakır"), 3)

    def test_turkish_case_insensitive(self):
        """'izmir', 'İZMİR' and 'İzmir' all give region 2; 'eskişehir' and 'ESKİŞEHİR' give region 2."""
        self.assertEqual(bolge_bul("izmir"), 2)
        self.assertEqual(bolge_bul("İZMİR"), 2)
        self.assertEqual(bolge_bul("İzmir"), 2)
        self.assertEqual(bolge_bul("eskişehir"), 2)
        self.assertEqual(bolge_bul("ESKİŞEHİR"), 2)

    def test_ascii_city_names_rejected(self):
        """ASCII spellings 'ISTANBUL' and 'IZMIR' raise KeyError; only Turkish spellings match."""
        with self.assertRaises(KeyError):
            bolge_bul("ISTANBUL")
        with self.assertRaises(KeyError):
            bolge_bul("IZMIR")

    def test_surrounding_spaces_ignored(self):
        """Leading and trailing spaces are ignored: '  Ankara  ' gives region 2."""
        self.assertEqual(bolge_bul("  Ankara  "), 2)

    def test_unknown_city_keyerror(self):
        """A city not in the list, such as 'Paris', raises KeyError."""
        with self.assertRaises(KeyError):
            bolge_bul("Paris")


class TarifeTest(unittest.TestCase):
    def test_base_fee_per_region(self):
        """With a 1 kg chargeable weight there is no extra: base fee is 5000, 6500, 8000 kuruş for regions 1, 2, 3."""
        self.assertEqual(ucret(paket_kg(1), 1), 5000)
        self.assertEqual(ucret(paket_kg(1), 2), 6500)
        self.assertEqual(ucret(paket_kg(1), 3), 8000)

    def test_extra_kg_boundaries(self):
        """Region 1: 1.00 kg adds nothing (5000), 1.01 kg adds 1 kg (5900), 8.00 kg adds 7 kg (11300)."""
        self.assertEqual(ucret(paket_kg(1.0), 1), 5000)
        self.assertEqual(ucret(paket_kg(1.01), 1), 5900)
        self.assertEqual(ucret(paket_kg(8.0), 1), 11300)

    def test_extra_kg_region_rates(self):
        """With 3 kg chargeable weight (2 extra kg): region 1 gives 6800, region 2 gives 8900, region 3 gives 11000."""
        self.assertEqual(ucret(paket_kg(3), 1), 6800)
        self.assertEqual(ucret(paket_kg(3), 2), 8900)
        self.assertEqual(ucret(paket_kg(3), 3), 11000)

    def test_desi_drives_price(self):
        """Chargeable weight uses desi: Paket(20,30,40,1) in region 2 costs 14900 kuruş (149 TL)."""
        self.assertEqual(ucret(Paket(20, 30, 40, 1), 2), 14900)

    def test_ekspres_adds_half(self):
        """Express adds half of base plus extras: Paket(20,30,40,1) region 2 ekspres gives 22350; Paket(10,10,10,1) region 1 ekspres gives 7500."""
        self.assertEqual(ucret(Paket(20, 30, 40, 1), 2, ekspres=True), 22350)
        self.assertEqual(ucret(paket_kg(1), 1, ekspres=True), 7500)

    def test_ekspres_default_is_false(self):
        """Without the ekspres argument the price is the normal price: Paket(20,30,40,1) region 2 gives 14900, same as ekspres=False."""
        self.assertEqual(ucret(Paket(20, 30, 40, 1), 2), 14900)
        self.assertEqual(ucret(Paket(20, 30, 40, 1), 2, ekspres=False), 14900)

    def test_ucret_returns_int_kurus(self):
        """ucret returns an int number of kuruş: ucret(paket_kg(1), 1) is an int equal to 5000."""
        valor = ucret(paket_kg(1), 1)
        self.assertIsInstance(valor, int)
        self.assertEqual(valor, 5000)

    def test_exactly_30kg_allowed(self):
        """A chargeable weight of exactly 30 kg is allowed: Paket(10,10,10,30) in region 1 costs 31100."""
        self.assertEqual(ucret(paket_kg(30), 1), 31100)

    def test_over_30kg_rejected(self):
        """A chargeable weight over 30 kg raises ValueError with message 'paket çok ağır'."""
        with self.assertRaises(ValueError) as cm:
            ucret(paket_kg(30.01), 1)
        self.assertEqual(str(cm.exception), "paket çok ağır")

    def test_inf_weight_rejected(self):
        """Paket(inf,10,10,1) has chargeable weight over 30, so ucret raises ValueError 'paket çok ağır'."""
        with self.assertRaises(ValueError) as cm:
            ucret(Paket(float("inf"), 10, 10, 1), 1)
        self.assertEqual(str(cm.exception), "paket çok ağır")

    def test_invalid_region_rejected(self):
        """Regions 0 and 4 raise ValueError."""
        with self.assertRaises(ValueError):
            ucret(paket_kg(1), 0)
        with self.assertRaises(ValueError):
            ucret(paket_kg(1), 4)


class KomutTest(unittest.TestCase):
    def test_cli_success_lines(self):
        """main(['Ankara','20','30','40','1']) returns 0 and prints exactly the lines Bölge: 2, Desi: 8.00, Ücretli ağırlık: 8.00 kg, Ücret: 149.00 TL."""
        kod, out, err = calistir(["Ankara", "20", "30", "40", "1"])
        self.assertEqual(kod, 0)
        self.assertEqual(out.splitlines(), [
            "Bölge: 2",
            "Desi: 8.00",
            "Ücretli ağırlık: 8.00 kg",
            "Ücret: 149.00 TL",
        ])

    def test_cli_comma_decimal_separator(self):
        """Numbers with a comma decimal separator: ['Ankara','20,0','30','40','1,0'] gives the same Ücret line 'Ücret: 149.00 TL' with code 0."""
        kod, out, err = calistir(["Ankara", "20,0", "30", "40", "1,0"])
        self.assertEqual(kod, 0)
        self.assertIn("Ücret: 149.00 TL", out.splitlines())

    def test_cli_desi_display_two_decimals(self):
        """['İstanbul','10','10','11','1'] prints 'Desi: 0.37' and 'Ücret: 50.00 TL' with code 0."""
        kod, out, err = calistir(["İstanbul", "10", "10", "11", "1"])
        self.assertEqual(kod, 0)
        lines = out.splitlines()
        self.assertIn("Desi: 0.37", lines)
        self.assertIn("Ücret: 50.00 TL", lines)

    def test_cli_ekspres_suffix(self):
        """With --ekspres as the last argument the last line is 'Ücret: 223.50 TL (ekspres)' and the code is 0."""
        kod, out, err = calistir(["Ankara", "20", "30", "40", "1", "--ekspres"])
        self.assertEqual(kod, 0)
        self.assertEqual(out.splitlines()[-1], "Ücret: 223.50 TL (ekspres)")

    def test_cli_unknown_city(self):
        """An unknown city gives exit code 2 and the message 'bilinmeyen şehir: Paris' on the error stream."""
        kod, out, err = calistir(["Paris", "20", "30", "40", "1"])
        self.assertEqual(kod, 2)
        self.assertIn("bilinmeyen şehir: Paris", err)

    def test_cli_invalid_number(self):
        """A non-numeric measurement 'abc' gives exit code 2 and a message containing 'geçersiz ölçü'."""
        kod, out, err = calistir(["Ankara", "abc", "30", "40", "1"])
        self.assertEqual(kod, 2)
        self.assertIn("geçersiz ölçü", err)

    def test_cli_zero_or_negative(self):
        """A measurement of 0 or a negative weight '-1' gives exit code 2 and a message containing 'geçersiz ölçü'."""
        kod, out, err = calistir(["Ankara", "0", "30", "40", "1"])
        self.assertEqual(kod, 2)
        self.assertIn("geçersiz ölçü", err)
        kod, out, err = calistir(["Ankara", "20", "30", "40", "-1"])
        self.assertEqual(kod, 2)
        self.assertIn("geçersiz ölçü", err)

    def test_cli_heavy_package(self):
        """A chargeable weight of 31 kg gives exit code 2 and a message containing 'paket çok ağır'."""
        kod, out, err = calistir(["İstanbul", "10", "10", "10", "31"])
        self.assertEqual(kod, 2)
        self.assertIn("paket çok ağır", err)

    def test_cli_exactly_30kg_ok(self):
        """A chargeable weight of exactly 30 kg gives exit code 0 and the line 'Ücret: 311.00 TL'."""
        kod, out, err = calistir(["İstanbul", "10", "10", "10", "30"])
        self.assertEqual(kod, 0)
        self.assertIn("Ücret: 311.00 TL", out.splitlines())

    def test_cli_inf_weight_too_heavy(self):
        """The number inf is valid and over 30 kg: ['Ankara','inf','30','40','1'] gives exit code 2 and a message containing 'paket çok ağır'."""
        kod, out, err = calistir(["Ankara", "inf", "30", "40", "1"])
        self.assertEqual(kod, 2)
        self.assertIn("paket çok ağır", err)

    def test_cli_missing_argument(self):
        """A missing argument gives exit code 2 without an exception being raised."""
        kod, out, err = calistir(["Ankara", "20", "30"])
        self.assertEqual(kod, 2)

    def test_cli_errors_go_to_error_stream(self):
        """Error messages are written to the error stream and not to standard output."""
        kod, out, err = calistir(["Paris", "20", "30", "40", "1"])
        self.assertEqual(kod, 2)
        self.assertIn("bilinmeyen şehir", err)
        self.assertNotIn("bilinmeyen şehir", out)


if __name__ == "__main__":
    unittest.main()
