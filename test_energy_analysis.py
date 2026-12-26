import unittest
from energy_analysis import detect_anomalies, forecast_consumption, generate_recommendations


def flat_days(days, base=1.0):
    return [base] * (24 * days)


class DetectAnomaliesTests(unittest.TestCase):
    def test_spike_detected(self):
        """Bir saatin değeri aynı saatin diğer günlerindeki ortalamanın 1.5 katından büyükse, o saatin indeksi listelenir."""
        h = flat_days(3)
        h[53] = 2.0
        self.assertEqual(detect_anomalies(h), [53])

    def test_exactly_1_5_times_is_not_anomaly(self):
        """Değer tam olarak diğer günlerin aynı saat ortalamasının 1.5 katıysa anomali sayılmaz (sınır dahil değil)."""
        h = flat_days(3)
        h[53] = 1.5
        self.assertEqual(detect_anomalies(h), [])

    def test_just_above_1_5_is_anomaly(self):
        """Değer 1.5 katının hemen üstündeyse (1.5000001) anomali olarak listelenir."""
        h = flat_days(3)
        h[53] = 1.5000001
        self.assertEqual(detect_anomalies(h), [53])

    def test_flat_history_has_no_anomaly(self):
        """Tüm değerler eşitse hiçbir saat anomali olarak listelenmez."""
        self.assertEqual(detect_anomalies(flat_days(3)), [])

    def test_hour_without_other_days_not_reported(self):
        """Yalnızca bir gün varsa karşılaştırılacak diğer gün yoktur, yüksek değer bile listelenmez."""
        h = flat_days(1)
        h[5] = 10.0
        self.assertEqual(detect_anomalies(h), [])

    def test_baseline_is_same_hour_not_overall(self):
        """Her gün 19. saat 3.0, diğer saatler 1.0 ise, saat ortalamasına göre hiçbir saat anomali değildir."""
        h = flat_days(3)
        for d in range(3):
            h[d * 24 + 19] = 3.0
        self.assertEqual(detect_anomalies(h), [])

    def test_two_spikes_sorted_indices(self):
        """İki ayrı anomali varsa indeksler artan sırada, ikisi birden listelenir."""
        h = flat_days(3)
        h[53] = 2.0
        h[30] = 2.0
        self.assertEqual(detect_anomalies(h), [30, 53])


class ForecastTests(unittest.TestCase):
    def test_same_hour_average(self):
        """Tahmin, gelecek saatin günlerdeki aynı saat ortalamasıdır; 48 saatlik geçmişte her saat için (x + x+2)/2 = x+1 beklenir."""
        h = [float(x) for x in range(24)] + [float(x + 2) for x in range(24)]
        result = forecast_consumption(h, 24)
        expected = [float(x + 1) for x in range(24)]
        self.assertEqual(len(result), 24)
        for got, exp in zip(result, expected):
            self.assertAlmostEqual(got, exp)

    def test_length_equals_horizon(self):
        """Dönen tahmin listesi tam olarak horizon kadar değer içerir."""
        h = flat_days(2)
        self.assertEqual(len(forecast_consumption(h, 3)), 3)

    def test_horizon_one_gives_one_value(self):
        """horizon 1 olduğunda tek bir tahmin değeri döner."""
        h = flat_days(2, base=2.5)
        result = forecast_consumption(h, 1)
        self.assertEqual(len(result), 1)
        self.assertAlmostEqual(result[0], 2.5)

    def test_pattern_wraps_after_24_hours(self):
        """Tahmin 24 saatlik döngüyü izler: 25. tahmin değeri 1. tahmin değeriyle aynıdır."""
        h = [float(x % 24) for x in range(48)]
        result = forecast_consumption(h, 30)
        self.assertAlmostEqual(result[24], result[0])

    def test_starts_at_hour_after_history(self):
        """Geçmiş 49 saatse ilk tahmin 50. saate (gün saati 1) aittir ve o saatin ortalamasını verir."""
        h = [float(i % 24) for i in range(49)]
        result = forecast_consumption(h, 1)
        self.assertAlmostEqual(result[0], 1.0)


class RecommendationTests(unittest.TestCase):
    def test_flat_no_anomaly_gives_no_messages(self):
        """Düz geçmiş ve boş anomali listesinde (zirve saati yok) öneri listesi boştur."""
        self.assertEqual(generate_recommendations(flat_days(2), []), [])

    def test_anomaly_triggers_message(self):
        """Anomali indeksleri verildiğinde en az bir öneri metni döner."""
        result = generate_recommendations(flat_days(2), [5])
        self.assertGreaterEqual(len(result), 1)

    def test_messages_are_strings(self):
        """Tüm öneriler metin (str) türündedir."""
        h = [1.0] * 48
        for d in range(2):
            h[d * 24 + 19] = 3.0
        result = generate_recommendations(h, [5])
        self.assertGreaterEqual(len(result), 1)
        for msg in result:
            self.assertIsInstance(msg, str)

    def test_peak_hour_triggers_message(self):
        """Saat ortalaması genel ortalamanın 1.5 katından büyükse (zirve saati), anomali olmasa da en az bir öneri döner."""
        h = [1.0] * 48
        for d in range(2):
            h[d * 24 + 19] = 3.0
        result = generate_recommendations(h, [])
        self.assertGreaterEqual(len(result), 1)


if __name__ == '__main__':
    unittest.main()
