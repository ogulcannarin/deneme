import unittest

import smart_parking
from smart_parking import ParkingLot, calculate_fee


class TestParkingLotCreation(unittest.TestCase):
    def test_free_spaces_in_lot_order(self):
        'Boş alanlar, park yerlerinin verildiği sırada (lot sırası) listelenmelidir.'
        lot = ParkingLot(['A1', 'B2', 'C3'])
        self.assertEqual(lot.free_spaces(), ['A1', 'B2', 'C3'])

    def test_constructor_rejects_empty_list(self):
        'Boş bir park yeri listesi ValueError fırlatmalıdır.'
        with self.assertRaises(ValueError):
            ParkingLot([])

    def test_constructor_rejects_duplicates(self):
        'Yinelenen bir park yeri kimliği ValueError fırlatmalıdır.'
        with self.assertRaises(ValueError):
            ParkingLot(['A1', 'A1'])

    def test_free_spaces_empty_when_all_taken(self):
        'Tüm alanlar doluysa free_spaces boş liste dönmelidir.'
        lot = ParkingLot(['A1'])
        lot.occupy('A1', '34ABC01')
        self.assertEqual(lot.free_spaces(), [])


class TestOccupyAndRelease(unittest.TestCase):
    def test_occupy_removes_space_from_free_list(self):
        'Bir araç bir alana park ettiğinde o alan hemen boş listesinden çıkmalıdır.'
        lot = ParkingLot(['A1', 'B2'])
        lot.occupy('A1', '34ABC01')
        self.assertEqual(lot.free_spaces(), ['B2'])

    def test_occupy_occupied_space_refused(self):
        'Dolu bir alana park etmek ValueError fırlatmalıdır.'
        lot = ParkingLot(['A1'])
        lot.occupy('A1', '34ABC01')
        with self.assertRaises(ValueError):
            lot.occupy('A1', '06XYZ99')

    def test_occupy_unknown_space_key_error(self):
        'Bilinmeyen bir park yeri kimliği ile park etmek KeyError fırlatmalıdır.'
        lot = ParkingLot(['A1'])
        with self.assertRaises(KeyError):
            lot.occupy('Z9', '34ABC01')

    def test_release_returns_space_to_free_list(self):
        'Araç ayrıldığında alan yeniden boş listesinde görünmelidir.'
        lot = ParkingLot(['A1', 'B2'])
        lot.occupy('A1', '34ABC01')
        lot.release('A1', 30)
        self.assertEqual(lot.free_spaces(), ['A1', 'B2'])

    def test_release_free_space_refused(self):
        'Dolu olmayan bir alan için release ValueError fırlatmalıdır.'
        lot = ParkingLot(['A1'])
        with self.assertRaises(ValueError):
            lot.release('A1', 10)

    def test_release_negative_minutes_refused(self):
        'Negatif süre ile release ValueError fırlatmalıdır.'
        lot = ParkingLot(['A1'])
        lot.occupy('A1', '34ABC01')
        with self.assertRaises(ValueError):
            lot.release('A1', -1)

    def test_release_zero_minutes_accepted(self):
        'Süre 0 dakika ise release kabul edilmeli ve alan boşalmalıdır.'
        lot = ParkingLot(['A1'])
        lot.occupy('A1', '34ABC01')
        lot.release('A1', 0)
        self.assertEqual(lot.free_spaces(), ['A1'])

    def test_release_unknown_space_key_error(self):
        'Bilinmeyen park yeri kimliği ile release KeyError fırlatmalıdır.'
        lot = ParkingLot(['A1'])
        with self.assertRaises(KeyError):
            lot.release('Z9', 10)

    def test_release_reserved_but_not_occupied_refused(self):
        'Rezerve ama dolu olmayan bir alan için release ValueError fırlatmalıdır.'
        lot = ParkingLot(['A1'])
        lot.reserve('A1', '34ABC01')
        with self.assertRaises(ValueError):
            lot.release('A1', 10)


class TestRecommend(unittest.TestCase):
    def test_recommend_first_free_in_lot_order(self):
        "ParkingLot(spaces) takes space ids in lot order; recommend() returns the first free space id in that order (e.g. 'A1', then 'B2' after occupy('A1', plate)); return a str."
        lot = ParkingLot(['A1', 'B2', 'C3'])
        self.assertEqual(lot.recommend(), 'A1')
        lot.occupy('A1', '34ABC01')
        self.assertEqual(lot.recommend(), 'B2')

    def test_recommend_skips_occupied_space(self):
        'Dolu bir alan asla önerilmemelidir.'
        lot = ParkingLot(['A1', 'B2'])
        lot.occupy('A1', '34ABC01')
        self.assertNotEqual(lot.recommend(), 'A1')

    def test_recommend_skips_reserved_space(self):
        "ParkingLot(['A1','B2']) with reserve('A1', plate) makes recommend() return the space id string 'B2', never a reserved space."
        lot = ParkingLot(['A1', 'B2'])
        lot.reserve('A1', '34ABC01')
        self.assertEqual(lot.recommend(), 'B2')

    def test_recommend_no_free_space_raises_value_error(self):
        'Hiç boş alan yoksa öneri ValueError fırlatmalıdır.'
        lot = ParkingLot(['A1', 'B2'])
        lot.occupy('A1', '34ABC01')
        lot.reserve('B2', '06XYZ99')
        with self.assertRaises(ValueError):
            lot.recommend()


class TestReserve(unittest.TestCase):
    def test_reserve_removes_space_from_free_list(self):
        'Boş bir alan rezerve edildiğinde boş listesinden çıkmalıdır.'
        lot = ParkingLot(['A1', 'B2'])
        lot.reserve('A1', '34ABC01')
        self.assertEqual(lot.free_spaces(), ['B2'])

    def test_reserve_free_space_then_not_recommended(self):
        'Rezerve edilen alan başka sürücülere önerilmemelidir.'
        lot = ParkingLot(['A1', 'B2'])
        lot.reserve('A1', '34ABC01')
        self.assertNotEqual(lot.recommend(), 'A1')

    def test_reserve_occupied_space_refused(self):
        'Dolu bir alan rezerve edilemez; ValueError fırlatmalıdır.'
        lot = ParkingLot(['A1'])
        lot.occupy('A1', '34ABC01')
        with self.assertRaises(ValueError):
            lot.reserve('A1', '06XYZ99')

    def test_reserve_reserved_space_refused(self):
        'Zaten rezerve edilmiş bir alan tekrar rezerve edilemez; ValueError fırlatmalıdır.'
        lot = ParkingLot(['A1'])
        lot.reserve('A1', '34ABC01')
        with self.assertRaises(ValueError):
            lot.reserve('A1', '06XYZ99')

    def test_reserve_unknown_space_key_error(self):
        'Bilinmeyen park yeri kimliği ile rezervasyon KeyError fırlatmalıdır.'
        lot = ParkingLot(['A1'])
        with self.assertRaises(KeyError):
            lot.reserve('Z9', '34ABC01')

    def test_reserved_for_same_plate_can_occupy(self):
        'Alanı rezerve eden plaka o alana park ettiğinde hata olmamalı ve alan dolu sayılmalıdır.'
        lot = ParkingLot(['A1', 'B2'])
        lot.reserve('A1', '34ABC01')
        lot.occupy('A1', '34ABC01')
        self.assertEqual(lot.free_spaces(), ['B2'])
        self.assertFalse(lot.is_wrongly_parked('A1', '34ABC01'))


class TestWrongParking(unittest.TestCase):
    def test_wrong_vehicle_in_reserved_space_is_reported(self):
        'Başka bir plakaya ayrılmış alana park eden araç hatalı park olarak bildirilmelidir.'
        lot = ParkingLot(['A1'])
        lot.reserve('A1', '34ABC01')
        lot.occupy('A1', '06XYZ99')
        self.assertTrue(lot.is_wrongly_parked('A1', '06XYZ99'))

    def test_reserved_owner_not_reported(self):
        'Alanı rezerve eden plakanın aracı hatalı park değildir.'
        lot = ParkingLot(['A1'])
        lot.reserve('A1', '34ABC01')
        self.assertFalse(lot.is_wrongly_parked('A1', '34ABC01'))

    def test_unreserved_space_not_reported(self):
        'Rezervasyonu olmayan bir alana park eden araç hatalı park sayılmaz.'
        lot = ParkingLot(['A1'])
        lot.occupy('A1', '06XYZ99')
        self.assertFalse(lot.is_wrongly_parked('A1', '06XYZ99'))

    def test_wrong_vehicle_occupied_space_not_free(self):
        'Hatalı park eden araç alanı doldurur; alan boş listesinde olmamalıdır.'
        lot = ParkingLot(['A1', 'B2'])
        lot.reserve('A1', '34ABC01')
        lot.occupy('A1', '06XYZ99')
        self.assertEqual(lot.free_spaces(), ['B2'])

    def test_wrong_parking_unknown_space_key_error(self):
        'Bilinmeyen park yeri kimliği ile hatalı park kontrolü KeyError fırlatmalıdır.'
        lot = ParkingLot(['A1'])
        with self.assertRaises(KeyError):
            lot.is_wrongly_parked('Z9', '34ABC01')


class TestCalculateFee(unittest.TestCase):
    def test_fee_rounds_partial_hour_up(self):
        'Kısmi saat, bir sonraki tam saate yuvarlanarak ücretlendirilmelidir: 61 dk, 10.0 ile 20.0; 1 dk, 10.0 ile 10.0.'
        self.assertEqual(calculate_fee(61, 10.0), 20.0)
        self.assertEqual(calculate_fee(1, 10.0), 10.0)

    def test_fee_exact_hours(self):
        'Tam saatler için ücret saat sayısı çarpı saatlik ücrettir: 60 dk 10.0 ile 10.0, 120 dk 10.0 ile 20.0.'
        self.assertEqual(calculate_fee(60, 10.0), 10.0)
        self.assertEqual(calculate_fee(120, 10.0), 20.0)

    def test_fee_hour_boundaries(self):
        'Saat sınırları: 179 dk ve 180 dk 10.0 ile 30.0, 181 dk 40.0 olmalıdır.'
        self.assertEqual(calculate_fee(179, 10.0), 30.0)
        self.assertEqual(calculate_fee(180, 10.0), 30.0)
        self.assertEqual(calculate_fee(181, 10.0), 40.0)

    def test_fee_zero_minutes_is_zero(self):
        'Süre 0 dakika ise ücret 0.0 olmalıdır.'
        self.assertEqual(calculate_fee(0, 10.0), 0.0)

    def test_fee_zero_rate_is_zero(self):
        'Saatlik ücret 0 ise, süre ne olursa olsun ücret 0.0 olmalıdır.'
        self.assertEqual(calculate_fee(90, 0.0), 0.0)

    def test_fee_returns_float(self):
        'Ücret float olarak dönmelidir.'
        self.assertIsInstance(calculate_fee(60, 10), float)

    def test_fee_negative_minutes_refused(self):
        'Negatif süre için calculate_fee ValueError fırlatmalıdır.'
        with self.assertRaises(ValueError):
            calculate_fee(-1, 10.0)

    def test_fee_negative_rate_refused(self):
        'Negatif saatlik ücret için calculate_fee ValueError fırlatmalıdır.'
        with self.assertRaises(ValueError):
            calculate_fee(60, -0.5)


class TestModuleDocstring(unittest.TestCase):
    def test_module_docstring_title(self):
        "Ana modülün docstring'i ilk satırı tam olarak 'Akıllı Otopark Yönetimi' olmalıdır."
        first_line = smart_parking.__doc__.splitlines()[0]
        self.assertEqual(first_line, 'Akıllı Otopark Yönetimi')
