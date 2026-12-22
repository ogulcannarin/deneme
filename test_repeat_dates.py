import unittest
from datetime import date, datetime
from repeat_dates import occurrences, next_after


class OccurrencesTests(unittest.TestCase):
    def test_example_monthly_skips_short_months(self):
        'Örnek: monthly, 31 Ocak başlangıç, 30 Haziran sonu -> 31 Ocak, 31 Mart, 31 Mayıs 2026.'
        self.assertEqual(occurrences('monthly', date(2026, 1, 31), date(2026, 6, 30)), [date(2026, 1, 31), date(2026, 3, 31), date(2026, 5, 31)])

    def test_daily_inclusive_both_ends(self):
        'daily: start ve until dahil, her gün; 1-3 Ocak arası 3 gün.'
        self.assertEqual(occurrences('daily', date(2026, 1, 1), date(2026, 1, 3)), [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)])

    def test_single_day_until_equals_start(self):
        'until start ile aynıysa ve gün kurala uyuyorsa sonuç yalnız [start] olur.'
        self.assertEqual(occurrences('daily', date(2026, 1, 1), date(2026, 1, 1)), [date(2026, 1, 1)])

    def test_until_before_start_empty(self):
        'until start gününden önceyse geçerli kuralda sonuç boş liste [] olur.'
        self.assertEqual(occurrences('daily', date(2026, 1, 10), date(2026, 1, 1)), [])

    def test_result_is_date_values_increasing(self):
        'Sonuçtaki her öğe datetime.date değeridir ve liste artan sıradadır.'
        result = occurrences('daily/2', date(2026, 1, 1), date(2026, 1, 10))
        for item in result:
            self.assertTrue(isinstance(item, date) and not isinstance(item, datetime))
        self.assertEqual(result, sorted(result))
        self.assertEqual(len(result), 5)

    def test_daily_n_every_nth_day(self):
        'daily/3: start dahil, her 3 günde bir; 1-10 Ocak için 1, 4, 7, 10 Ocak.'
        self.assertEqual(occurrences('daily/3', date(2026, 1, 1), date(2026, 1, 10)), [date(2026, 1, 1), date(2026, 1, 4), date(2026, 1, 7), date(2026, 1, 10)])

    def test_daily_n_one_is_daily(self):
        'daily/1 (N=1 sınır değeri kabul edilir) günlük kuralla aynı sonucu verir.'
        self.assertEqual(occurrences('daily/1', date(2026, 1, 1), date(2026, 1, 3)), [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)])

    def test_weekly_listed_days(self):
        'weekly:pzt,çar, 5-14 Ocak 2026 arası: 5 Pzt, 7 Çar, 12 Pzt, 14 Çar.'
        self.assertEqual(occurrences('weekly:pzt,çar', date(2026, 1, 5), date(2026, 1, 14)), [date(2026, 1, 5), date(2026, 1, 7), date(2026, 1, 12), date(2026, 1, 14)])

    def test_weekly_duplicate_day_counts_once(self):
        'weekly:pzt,pzt aynı günü bir kez sayar: 5 ve 12 Ocak, ikişer kez değil.'
        self.assertEqual(occurrences('weekly:pzt,pzt', date(2026, 1, 5), date(2026, 1, 12)), [date(2026, 1, 5), date(2026, 1, 12)])

    def test_weekly_start_not_listed_not_counted(self):
        'weekly:sal, başlangıç Pazartesi (listede yok) iken 5 Ocak sayılmaz; 6 ve 13 Ocak döner.'
        self.assertEqual(occurrences('weekly:sal', date(2026, 1, 5), date(2026, 1, 14)), [date(2026, 1, 6), date(2026, 1, 13)])

    def test_monthly_same_day(self):
        'monthly: her ay başlangıçla aynı gün; 15 Ocak-15 Nisan arası 4 tarih.'
        self.assertEqual(occurrences('monthly', date(2026, 1, 15), date(2026, 4, 15)), [date(2026, 1, 15), date(2026, 2, 15), date(2026, 3, 15), date(2026, 4, 15)])

    def test_monthly_skips_missing_day_feb29(self):
        'monthly 29 Ocak 2025: Şubat atlanır; sonuç 29 Ocak ve 29 Mart 2025.'
        self.assertEqual(occurrences('monthly', date(2025, 1, 29), date(2025, 3, 31)), [date(2025, 1, 29), date(2025, 3, 29)])

    def test_monthly_day30_skips_feb(self):
        'monthly 30 Ocak 2026: Şubat atlanır; sonuç 30 Ocak ve 30 Mart 2026.'
        self.assertEqual(occurrences('monthly', date(2026, 1, 30), date(2026, 3, 31)), [date(2026, 1, 30), date(2026, 3, 30)])

    def test_monthly_leap_feb29(self):
        'monthly 29 Ocak 2024: artık yıl olduğu için 29 Şubat dahil; 29 Ocak, 29 Şubat, 29 Mart.'
        self.assertEqual(occurrences('monthly', date(2024, 1, 29), date(2024, 3, 31)), [date(2024, 1, 29), date(2024, 2, 29), date(2024, 3, 29)])

    def test_monthly_last_each_month(self):
        'monthly:last, 15 Ocak başlangıç: her ayın son günü 31 Ocak, 28 Şubat, 31 Mart 2026.'
        self.assertEqual(occurrences('monthly:last', date(2026, 1, 15), date(2026, 3, 31)), [date(2026, 1, 31), date(2026, 2, 28), date(2026, 3, 31)])

    def test_monthly_last_leap_february(self):
        'monthly:last: 2024 artık yılında Şubatın son günü 29 Şubat, sonra 31 Mart.'
        self.assertEqual(occurrences('monthly:last', date(2024, 2, 10), date(2024, 3, 31)), [date(2024, 2, 29), date(2024, 3, 31)])

    def test_yearly_same_month_day(self):
        'yearly: her yıl aynı ay ve gün; 17 Mayıs 2026-2029 arası 4 tarih.'
        self.assertEqual(occurrences('yearly', date(2026, 5, 17), date(2029, 12, 31)), [date(2026, 5, 17), date(2027, 5, 17), date(2028, 5, 17), date(2029, 5, 17)])

    def test_yearly_leap_day_only_leap_years(self):
        'yearly 29 Şubat 2024: yalnız artık yıllar 2024, 2028, 2032 döner.'
        self.assertEqual(occurrences('yearly', date(2024, 2, 29), date(2032, 3, 1)), [date(2024, 2, 29), date(2028, 2, 29), date(2032, 2, 29)])

    def test_count_limit_daily(self):
        'daily x 3: en çok 3 tarih döner, until daha sonra olsa bile (1-3 Ocak).'
        self.assertEqual(occurrences('daily x 3', date(2026, 1, 1), date(2026, 1, 31)), [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)])

    def test_count_limit_exact_count_allowed(self):
        'daily x 3 ve until 3 Ocak: tam K kadar tekrar (3 tarih) kabul edilir.'
        self.assertEqual(len(occurrences('daily x 3', date(2026, 1, 1), date(2026, 1, 3))), 3)

    def test_count_limit_k1(self):
        'daily x 1 (K=1 sınır değeri): yalnız başlangıç günü döner.'
        self.assertEqual(occurrences('daily x 1', date(2026, 1, 1), date(2026, 2, 1)), [date(2026, 1, 1)])

    def test_count_limit_with_step(self):
        'daily/2 x 5: 1, 3, 5, 7, 9 Ocak; toplam 5 tekrar.'
        self.assertEqual(occurrences('daily/2 x 5', date(2026, 1, 1), date(2026, 1, 31)), [date(2026, 1, 1), date(2026, 1, 3), date(2026, 1, 5), date(2026, 1, 7), date(2026, 1, 9)])

    def test_count_limit_weekly(self):
        'weekly:pzt,çar x 3 başlangıç 5 Ocak: 5, 7, 12 Ocak.'
        self.assertEqual(occurrences('weekly:pzt,çar x 3', date(2026, 1, 5), date(2026, 1, 31)), [date(2026, 1, 5), date(2026, 1, 7), date(2026, 1, 12)])

    def test_count_limit_counts_from_start_when_start_not_listed(self):
        'weekly:sal x 2, başlangıç 5 Ocak (listede değil): K başlangıçtan değil gerçek tekrarlardan sayılır: 6 ve 13 Ocak.'
        self.assertEqual(occurrences('weekly:sal x 2', date(2026, 1, 5), date(2026, 2, 28)), [date(2026, 1, 6), date(2026, 1, 13)])

    def test_count_limit_monthly_skips_not_counted(self):
        'monthly x 3, 31 Ocak 2026: atlanan aylar K sayılmaz; 31 Ocak, 31 Mart, 31 Mayıs.'
        self.assertEqual(occurrences('monthly x 3', date(2026, 1, 31), date(2026, 12, 31)), [date(2026, 1, 31), date(2026, 3, 31), date(2026, 5, 31)])

    def test_invalid_rule_name_raises(self):
        'Tanınmayan kural adı (hourly) ValueError verir.'
        with self.assertRaises(ValueError):
            occurrences('hourly', date(2026, 1, 1), date(2026, 1, 31))

    def test_unknown_weekday_raises(self):
        'weekly listesinde tanınmayan gün adı (xyz) ValueError verir.'
        with self.assertRaises(ValueError):
            occurrences('weekly:pzt,xyz', date(2026, 1, 1), date(2026, 1, 31))

    def test_empty_weekday_list_raises(self):
        'Boş gün listesi (weekly:) ValueError verir.'
        with self.assertRaises(ValueError):
            occurrences('weekly:', date(2026, 1, 1), date(2026, 1, 31))

    def test_invalid_n_raises(self):
        'N için 0, -1, metin veya ondalık değer ValueError verir.'
        for rule in ['daily/0', 'daily/-1', 'daily/x', 'daily/1.5']:
            with self.subTest(rule=rule):
                with self.assertRaises(ValueError):
                    occurrences(rule, date(2026, 1, 1), date(2026, 1, 31))

    def test_invalid_k_raises(self):
        'K için 0, -2, metin veya ondalık değer ValueError verir.'
        for rule in ['daily x 0', 'daily x -2', 'daily x abc', 'daily x 1.5']:
            with self.subTest(rule=rule):
                with self.assertRaises(ValueError):
                    occurrences(rule, date(2026, 1, 1), date(2026, 1, 31))

    def test_invalid_rule_raises_even_when_until_before_start(self):
        'Geçersiz kural, until başlangıçtan önce olsa bile ValueError verir.'
        with self.assertRaises(ValueError):
            occurrences('hourly', date(2026, 1, 10), date(2026, 1, 1))


class NextAfterTests(unittest.TestCase):
    def test_next_after_daily_excludes_day(self):
        'next_after daily: day hariç ilk gün; 1 Ocak sonrası 2 Ocak.'
        self.assertEqual(next_after('daily', date(2026, 1, 1), date(2026, 1, 1)), date(2026, 1, 2))

    def test_next_after_skips_non_occurrence_day(self):
        'next_after monthly 31 Ocak: 1 Şubat sonrası ilk tekrar 31 Mart.'
        self.assertEqual(next_after('monthly', date(2026, 1, 31), date(2026, 2, 1)), date(2026, 3, 31))

    def test_next_after_within_limit(self):
        'next_after daily/2 x 3: 3 Ocak sonrası ilk tekrar 5 Ocak (3. tekrar, K içinde).'
        self.assertEqual(next_after('daily/2 x 3', date(2026, 1, 1), date(2026, 1, 3)), date(2026, 1, 5))

    def test_next_after_none_at_last_occurrence(self):
        'next_after daily/2 x 3: son izinli tekrar 5 Ocak; sonrası None.'
        self.assertIsNone(next_after('daily/2 x 3', date(2026, 1, 1), date(2026, 1, 5)))

    def test_next_after_none_past_limit(self):
        'next_after daily x 2 ile tekrarlar bittikten sonra None döner.'
        self.assertIsNone(next_after('daily x 2', date(2026, 1, 1), date(2026, 1, 20)))

    def test_next_after_day_before_start_returns_start(self):
        'next_after: day başlangıçtan önceyse ilk tekrar olan start döner (daily).'
        self.assertEqual(next_after('daily', date(2026, 1, 10), date(2026, 1, 5)), date(2026, 1, 10))

    def test_next_after_weekly_with_limit_counting(self):
        'next_after weekly:pzt,çar x 3, başlangıç 5 Ocak: 7 sonrası 12 Ocak; 12 sonrası None.'
        self.assertEqual(next_after('weekly:pzt,çar x 3', date(2026, 1, 5), date(2026, 1, 7)), date(2026, 1, 12))
        self.assertIsNone(next_after('weekly:pzt,çar x 3', date(2026, 1, 5), date(2026, 1, 12)))

    def test_next_after_invalid_rule_raises(self):
        'next_after geçersiz N, K veya kural adında ValueError verir.'
        for rule in ['daily/0', 'daily x 0', 'hourly']:
            with self.subTest(rule=rule):
                with self.assertRaises(ValueError):
                    next_after(rule, date(2026, 1, 1), date(2026, 1, 2))

    def test_next_after_unlimited(self):
        'next_after K yokken sınırsızdır: 31 Aralık 2030 sonrası 1 Ocak 2031.'
        self.assertEqual(next_after('daily', date(2026, 1, 1), date(2030, 12, 31)), date(2031, 1, 1))

    def test_next_after_yearly_leap(self):
        'next_after yearly 29 Şubat 2024: 1 Mart 2024 sonrası ilk tekrar 29 Şubat 2028.'
        self.assertEqual(next_after('yearly', date(2024, 2, 29), date(2024, 3, 1)), date(2028, 2, 29))
