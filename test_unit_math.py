import unittest
from unit_math import convert_length, convert_weight, convert_temperature
from program_runner import run_program


class LengthTests(unittest.TestCase):
    def test_km_to_m(self):
        """1 km 1000 m eder: convert_length(1, 'km', 'm') 1000'e yakin deger dondurur."""
        self.assertAlmostEqual(convert_length(1, 'km', 'm'), 1000, places=6)

    def test_cm_to_m(self):
        """100 cm 1 m eder: convert_length(100, 'cm', 'm') 1'e yakin deger dondurur."""
        self.assertAlmostEqual(convert_length(100, 'cm', 'm'), 1, places=6)

    def test_mm_to_m(self):
        """1000 mm 1 m eder: convert_length(1000, 'mm', 'm') 1'e yakin deger dondurur."""
        self.assertAlmostEqual(convert_length(1000, 'mm', 'm'), 1, places=6)

    def test_mile_to_feet(self):
        """1 mil 5280 ft eder: convert_length(1, 'mi', 'ft') 5280'e yakin deger dondurur."""
        self.assertAlmostEqual(convert_length(1, 'mi', 'ft'), 5280, places=4)

    def test_feet_to_inches(self):
        """1 ft 12 in eder: convert_length(1, 'ft', 'in') 12'ye yakin deger dondurur."""
        self.assertAlmostEqual(convert_length(1, 'ft', 'in'), 12, places=6)

    def test_inch_to_cm(self):
        """1 in 2.54 cm eder: convert_length(1, 'in', 'cm') 2.54'e yakin deger dondurur."""
        self.assertAlmostEqual(convert_length(1, 'in', 'cm'), 2.54, places=6)

    def test_metre_to_feet(self):
        """1 m yaklasik 3.28084 ft eder: convert_length(1, 'm', 'ft') dogru degere 4 basamak icinde yakin."""
        self.assertAlmostEqual(convert_length(1, 'm', 'ft'), 3.28084, places=4)

    def test_same_length_unit_keeps_value(self):
        """Ayni birime cevirme degeri degistirmez: convert_length(5, 'm', 'm') 5 dondurur."""
        self.assertAlmostEqual(convert_length(5, 'm', 'm'), 5, places=9)


class WeightTests(unittest.TestCase):
    def test_kg_to_g(self):
        """1 kg 1000 g eder: convert_weight(1, 'kg', 'g') 1000'e yakin deger dondurur."""
        self.assertAlmostEqual(convert_weight(1, 'kg', 'g'), 1000, places=6)

    def test_g_to_kg(self):
        """1000 g 1 kg eder: convert_weight(1000, 'g', 'kg') 1'e yakin deger dondurur."""
        self.assertAlmostEqual(convert_weight(1000, 'g', 'kg'), 1, places=6)

    def test_pound_to_ounce(self):
        """1 lb 16 oz eder: convert_weight(1, 'lb', 'oz') 16'ya yakin deger dondurur."""
        self.assertAlmostEqual(convert_weight(1, 'lb', 'oz'), 16, places=6)

    def test_ounce_to_gram(self):
        """1 oz 28.349523125 g eder: convert_weight(1, 'oz', 'g') dogru degere yakin."""
        self.assertAlmostEqual(convert_weight(1, 'oz', 'g'), 28.349523125, places=6)

    def test_kg_to_pound(self):
        """1 kg yaklasik 2.2046 lb eder: convert_weight(1, 'kg', 'lb') 4 basamak icinde yakin."""
        self.assertAlmostEqual(convert_weight(1, 'kg', 'lb'), 2.2046, places=4)

    def test_same_weight_unit_keeps_value(self):
        """Ayni agirlik birimine cevirme degeri degistirmez: convert_weight(7, 'lb', 'lb') 7 dondurur."""
        self.assertAlmostEqual(convert_weight(7, 'lb', 'lb'), 7, places=9)


class TemperatureTests(unittest.TestCase):
    def test_celsius_to_fahrenheit(self):
        """100 C 212 F eder: convert_temperature(100, 'C', 'F') 212'ye yakin deger dondurur."""
        self.assertAlmostEqual(convert_temperature(100, 'C', 'F'), 212, places=6)

    def test_fahrenheit_to_celsius(self):
        """32 F 0 C eder: convert_temperature(32, 'F', 'C') 0'a yakin deger dondurur."""
        self.assertAlmostEqual(convert_temperature(32, 'F', 'C'), 0, places=6)

    def test_fahrenheit_to_celsius_reverse(self):
        """212 F 100 C eder: convert_temperature(212, 'F', 'C') 100'e yakin deger dondurur."""
        self.assertAlmostEqual(convert_temperature(212, 'F', 'C'), 100, places=6)

    def test_celsius_to_kelvin(self):
        """0 C 273.15 K eder (K = C + 273.15): convert_temperature(0, 'C', 'K') 273.15'e yakin."""
        self.assertAlmostEqual(convert_temperature(0, 'C', 'K'), 273.15, places=6)

    def test_kelvin_to_celsius(self):
        """273.15 K 0 C eder (C = K - 273.15): convert_temperature(273.15, 'K', 'C') 0'a yakin."""
        self.assertAlmostEqual(convert_temperature(273.15, 'K', 'C'), 0, places=6)

    def test_absolute_zero_in_celsius(self):
        """-273.15 C 0 K eder: convert_temperature(-273.15, 'C', 'K') 0'a yakin deger dondurur."""
        self.assertAlmostEqual(convert_temperature(-273.15, 'C', 'K'), 0, places=6)

    def test_fahrenheit_to_kelvin(self):
        """32 F 273.15 K eder: convert_temperature(32, 'F', 'K') 273.15'e yakin deger dondurur."""
        self.assertAlmostEqual(convert_temperature(32, 'F', 'K'), 273.15, places=6)

    def test_kelvin_to_fahrenheit(self):
        """273.15 K 32 F eder: convert_temperature(273.15, 'K', 'F') 32'ye yakin deger dondurur."""
        self.assertAlmostEqual(convert_temperature(273.15, 'K', 'F'), 32, places=6)

    def test_minus_40_is_same_in_c_and_f(self):
        """-40 C ve -40 F ayni degerdir: iki yonde de -40 dondurur."""
        self.assertAlmostEqual(convert_temperature(-40, 'C', 'F'), -40, places=6)
        self.assertAlmostEqual(convert_temperature(-40, 'F', 'C'), -40, places=6)

    def test_same_temperature_unit_keeps_value(self):
        """Ayni sicaklik birimine cevirme degeri degistirir: convert_temperature(25, 'C', 'C') 25 dondurur."""
        self.assertAlmostEqual(convert_temperature(25, 'C', 'C'), 25, places=9)


class ProgramTests(unittest.TestCase):
    def test_program_converts_km_to_m(self):
        """Program uzunluk icin 2 km -> m dondurup 2000 gosterir."""
        run_program(self, "converter_app.py", stdin="length\n2\nkm\nm\n", shows=["2000"])

    def test_program_converts_kg_to_g(self):
        """Program agirlik icin 2 kg -> g dondurup 2000 gosterir."""
        run_program(self, "converter_app.py", stdin="weight\n2\nkg\ng\n", shows=["2000"])

    def test_program_converts_celsius_to_fahrenheit(self):
        """Program sicaklik icin 100 C -> F dondurup 212 gosterir."""
        run_program(self, "converter_app.py", stdin="temperature\n100\nC\nF\n", shows=["212"])

    def test_program_converts_celsius_to_kelvin(self):
        """Program sicaklik icin 0 C -> K dondurup 273.15 gosterir."""
        run_program(self, "converter_app.py", stdin="temperature\n0\nC\nK\n", shows=["273.15"])

    def test_program_feet_to_inches(self):
        """Program uzunluk icin 1 ft -> in dondurup 12 gosterir."""
        run_program(self, "converter_app.py", stdin="length\n1\nft\nin\n", shows=["12"])

    def test_program_two_conversions_in_one_start(self):
        """Program ard arda iki donusumu ayni calistirmada gosterir: 2000 ve 3000."""
        run_program(self, "converter_app.py", stdin="length\n2\nkm\nm\nweight\n3\nkg\ng\n", shows=["2000", "3000"])
