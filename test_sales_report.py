import unittest
from decimal import Decimal
from sales_report import Report, build_report, report_to_csv

HEADER = "date,region,product,quantity,unit_price"
NL = chr(10)


def make(*rows):
    return NL.join([HEADER] + list(rows))


SALES = [
    "2024-01-05,East,apple,2,1.50",
    "2024-01-06,East,pear,1,10.00",
    "2024-01-07,West,kiwi,3,4.00",
    "2024-02-01,West,melon,1,5.00",
]


class AggregationTests(unittest.TestCase):
    def test_region_totals(self):
        """region_totals her bölgenin satırların quantity*unit_price toplamını Decimal olarak içerir (East 13.00, West 17.00)."""
        r = build_report(make(*SALES))
        self.assertEqual(r.region_totals, {"East": Decimal("13.00"), "West": Decimal("17.00")})

    def test_month_totals(self):
        """month_totals anahtar olarak YYYY-MM kullanır ve aylık toplamları içerir (2024-01 25.00, 2024-02 5.00)."""
        r = build_report(make(*SALES))
        self.assertEqual(r.month_totals, {"2024-01": Decimal("25.00"), "2024-02": Decimal("5.00")})

    def test_top_three_products_by_total(self):
        """top_products en fazla 3 elemanlı (ürün, toplam) demet listesidir, toplama göre azalan sıralı (kiwi 12.00, pear 10.00, melon 5.00)."""
        r = build_report(make(*SALES))
        self.assertEqual(r.top_products, [("kiwi", Decimal("12.00")), ("pear", Decimal("10.00")), ("melon", Decimal("5.00"))])

    def test_top_ties_alphabetical(self):
        """Eşit toplamda ürün adına göre alfabetik sıralanır; apple, banana, cherry ilk 3 olur, fig dahil edilmez."""
        r = build_report(make(
            "2024-01-01,East,banana,2,5",
            "2024-01-01,East,cherry,1,10",
            "2024-01-01,East,apple,5,2",
            "2024-01-01,East,fig,1,1",
        ))
        self.assertEqual(r.top_products, [("apple", Decimal("10.00")), ("banana", Decimal("10.00")), ("cherry", Decimal("10.00"))])

    def test_fewer_than_three_products(self):
        """Üç'ten az ürün varsa top_products yalnızca mevcut ürünleri, en fazla 3 olacak şekilde içerir (2 ürün için 2 eleman)."""
        r = build_report(make("2024-01-01,East,apple,1,2", "2024-01-01,East,pear,1,1"))
        self.assertEqual(r.top_products, [("apple", Decimal("2.00")), ("pear", Decimal("1.00"))])


class ValidationTests(unittest.TestCase):
    def test_missing_field_rows_reported(self):
        """Eksik alanlı satırlar errors listesine satır numarasıyla (başlık 1. satır) girer ve toplamlara katılmaz."""
        r = build_report(make(
            "2024-01-05,East,apple,2,1.50",
            "2024-01-06,East,,1,2.00",
            "2024-01-07,East,pear,1",
        ))
        self.assertEqual([e[0] for e in r.errors], [3, 4])
        self.assertEqual(r.region_totals, {"East": Decimal("3.00")})

    def test_non_numeric_rows_reported(self):
        """Miktar veya fiyat sayı değilse satır geçersizdir: satır numaraları errors içinde, toplamlarda yer almaz."""
        r = build_report(make(
            "2024-01-05,East,apple,abc,1.00",
            "2024-01-06,East,pear,2,xyz",
        ))
        self.assertEqual([e[0] for e in r.errors], [2, 3])
        self.assertEqual(r.region_totals, {})

    def test_negative_rows_reported(self):
        """Negatif miktar veya negatif fiyat (-0.01 dahil) geçersizdir ve errors listesine satır numarasıyla girer."""
        r = build_report(make(
            "2024-01-05,East,apple,-1,1.00",
            "2024-01-06,East,pear,2,-0.01",
            "2024-01-07,East,kiwi,1,1.00",
        ))
        self.assertEqual([e[0] for e in r.errors], [2, 3])
        self.assertEqual(r.region_totals, {"East": Decimal("1.00")})

    def test_zero_values_are_valid(self):
        """Miktar 0 ve fiyat 0 geçerlidir: satır hataya girmez ve bölge toplamı 0.00 olarak rapora girer."""
        r = build_report(make(
            "2024-01-05,North,apple,0,9.99",
            "2024-01-06,North,pear,2,0",
        ))
        self.assertEqual(r.errors, [])
        self.assertEqual(r.region_totals, {"North": Decimal("0.00")})

    def test_invalid_date_rows_reported(self):
        """Geçersiz takvim tarihi (2024-02-30) ve YYYY-MM-DD dışı biçimler geçersiz satır sayılır; geçerli satır toplama girer."""
        r = build_report(make(
            "2024-02-30,East,apple,1,1.00",
            "05/01/2024,East,apple,1,1.00",
            "2024-03-01,East,apple,1,1.00",
        ))
        self.assertEqual([e[0] for e in r.errors], [2, 3])
        self.assertEqual(r.region_totals, {"East": Decimal("1.00")})
        self.assertEqual(r.month_totals, {"2024-03": Decimal("1.00")})

    def test_errors_hold_row_number_and_reason(self):
        """errors, dosya sırasıyla, her hata için (satır numarası tam sayı, neden boş olmayan metin) çiftleri içerir."""
        r = build_report(make(
            "2024-01-05,East,apple,1,1.00",
            "2024-01-06,East,,1,1.00",
            "2024-01-07,East,pear,x,1.00",
        ))
        self.assertEqual(len(r.errors), 2)
        self.assertEqual([e[0] for e in r.errors], [3, 4])
        for number, reason in r.errors:
            self.assertIsInstance(number, int)
            self.assertIsInstance(reason, str)
            self.assertTrue(reason.strip())


class RoundingTests(unittest.TestCase):
    def test_round_half_up_after_summing(self):
        """Tutarlar önce tam toplanır, sonra 2 ondalığa ROUND_HALF_UP ile yuvarlanır: 0.004+0.004=0.008 bölge toplamı 0.01, tek 0.005 de 0.01 olur."""
        r = build_report(make(
            "2024-01-05,East,apple,1,0.004",
            "2024-01-06,East,apple,1,0.004",
            "2024-01-07,West,kiwi,1,0.005",
        ))
        self.assertEqual(r.region_totals, {"East": Decimal("0.01"), "West": Decimal("0.01")})
        self.assertEqual(r.top_products[0], ("apple", Decimal("0.01")))


class CsvExportTests(unittest.TestCase):
    def test_csv_export_region_table(self):
        """report_to_csv metni ilk satırda region,total başlığı ve sonra bölgeleri alfabetik sırayla içerir (East,13.00 ve West,17.00)."""
        text = report_to_csv(build_report(make(*SALES)))
        self.assertEqual(text.splitlines(), ["region,total", "East,13.00", "West,17.00"])

    def test_csv_export_two_decimals(self):
        """CSV tutarları her zaman 2 ondalık basamakla yazılır (tam sayı 3 toplamı 3.00 olur)."""
        text = report_to_csv(build_report(make("2024-01-05,Bursa,apple,1,3")))
        self.assertEqual(text.splitlines(), ["region,total", "Bursa,3.00"])

    def test_csv_export_header_only_when_no_regions(self):
        """Geçerli satır yoksa report_to_csv yalnızca region,total başlığını içerir."""
        text = report_to_csv(build_report(HEADER))
        self.assertEqual(text.splitlines(), ["region,total"])


class EmptyReportTests(unittest.TestCase):
    def test_header_only_gives_empty_report(self):
        """Yalnızca başlık içeren girdi; region_totals ve month_totals boş sözlük, top_products ve errors boş liste olan bir Report döndürür."""
        r = build_report(HEADER)
        self.assertIsInstance(r, Report)
        self.assertEqual(r.region_totals, {})
        self.assertEqual(r.month_totals, {})
        self.assertEqual(r.top_products, [])
        self.assertEqual(r.errors, [])


if __name__ == "__main__":
    unittest.main()
