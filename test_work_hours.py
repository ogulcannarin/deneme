import unittest

from work_hours import total_time


class TotalTimeTests(unittest.TestCase):
    def test_sums_two_entries(self):
        """total_time(["1:30", "0:45"]) "2:15" döndürür (r1, r4)."""
        self.assertEqual(total_time(["1:30", "0:45"]), "2:15")

    def test_empty_list_gives_zero(self):
        """total_time([]) "0:00" döndürür (r5)."""
        self.assertEqual(total_time([]), "0:00")

    def test_single_entry_is_returned_in_same_form(self):
        """total_time(["12:05"]) "12:05" döndürür (r1)."""
        self.assertEqual(total_time(["12:05"]), "12:05")

    def test_single_zero_entry(self):
        """total_time(["0:00"]) "0:00" döndürür (r1, r2)."""
        self.assertEqual(total_time(["0:00"]), "0:00")

    def test_minutes_zero_padded_single_digit(self):
        """total_time(["0:05"]) dakikayı iki haneli "0:05" olarak döndürür (r2)."""
        self.assertEqual(total_time(["0:05"]), "0:05")

    def test_minutes_zero_padded_after_sum(self):
        """total_time(["0:05", "0:02"]) "0:07" döndürür; dakika iki haneli (r1, r2)."""
        self.assertEqual(total_time(["0:05", "0:02"]), "0:07")

    def test_minutes_zero_padded_with_hours(self):
        """total_time(["2:03"]) "2:03" döndürür; dakika iki haneli (r2)."""
        self.assertEqual(total_time(["2:03"]), "2:03")

    def test_minutes_carry_into_hours(self):
        """total_time(["0:45", "0:30"]) "1:15" döndürür; dakikalar saate taşar (r1)."""
        self.assertEqual(total_time(["0:45", "0:30"]), "1:15")

    def test_minutes_exactly_sixty_carry(self):
        """total_time(["0:59", "0:01"]) "1:00" döndürür (r1, r2)."""
        self.assertEqual(total_time(["0:59", "0:01"]), "1:00")

    def test_hours_exceed_24_without_wrap(self):
        """total_time(["12:05", "12:05", "1:00"]) "25:10" döndürür; saat 24'ü geçebilir (r3)."""
        self.assertEqual(total_time(["12:05", "12:05", "1:00"]), "25:10")

    def test_hours_exactly_24(self):
        """total_time(["23:30", "1:00"]) "24:30" döndürür; 24 saat sarmaz (r3)."""
        self.assertEqual(total_time(["23:30", "1:00"]), "24:30")

    def test_large_hours(self):
        """total_time(["100:00"]) "100:00" döndürür; saat üst sınırı yoktur (r3)."""
        self.assertEqual(total_time(["100:00"]), "100:00")

    def test_order_does_not_matter(self):
        """total_time(["0:45", "1:30"]) "2:15" döndürür; sıra toplamı değiştirmez (r1)."""
        self.assertEqual(total_time(["0:45", "1:30"]), "2:15")

    def test_three_entries_sum(self):
        """total_time(["1:10", "2:20", "0:35"]) "4:05" döndürür (r1, r2)."""
        self.assertEqual(total_time(["1:10", "2:20", "0:35"]), "4:05")

    def test_returns_string(self):
        """total_time sonucu str türündedir (r1)."""
        self.assertIsInstance(total_time(["1:30", "0:45"]), str)

    def test_function_is_importable_and_callable(self):
        """work_hours.py içindeki total_time üst düzey çağrılabilir bir fonksiyondur (r6)."""
        self.assertTrue(callable(total_time))
        self.assertEqual(total_time([]), "0:00")


if __name__ == "__main__":
    unittest.main()
