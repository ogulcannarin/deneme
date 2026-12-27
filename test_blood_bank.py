import datetime
import unittest

from blood_bank import BloodBank

TODAY = datetime.date(2030, 1, 15)
GROUPS = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
COMPAT = {
    'O-': ['O-'],
    'O+': ['O-', 'O+'],
    'A-': ['O-', 'A-'],
    'A+': ['O-', 'O+', 'A-', 'A+'],
    'B-': ['O-', 'B-'],
    'B+': ['O-', 'O+', 'B-', 'B+'],
    'AB-': ['O-', 'A-', 'B-', 'AB-'],
    'AB+': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'],
}


def days(n):
    return TODAY + datetime.timedelta(days=n)


class StockTests(unittest.TestCase):
    def setUp(self):
        self.bank = BloodBank()

    def test_add_donation_stock_counts_units(self):
        '''add_donation(blood_group, expiry_date, units) on a BloodBank; stock(blood_group, today) returns an int count; with group O-, expiry in 30 days, 3 units, stock is 3.'''
        self.bank.add_donation('O-', days(30), 3)
        self.assertEqual(self.bank.stock('O-', TODAY), 3)

    def test_stock_counts_only_requested_group(self):
        '''stock(group, today) counts only units of that group; with 2 A+ units donated (expiry in 30 days), stock('O-') and stock('A+') return the counts for those exact group strings.'''
        self.bank.add_donation('A+', days(30), 2)
        self.assertEqual(self.bank.stock('O-', TODAY), 0)
        self.assertEqual(self.bank.stock('A+', TODAY), 2)

    def test_multiple_donations_add_up(self):
        '''Several add_donation('B+', expiry, units) calls with different future expiry dates must sum in stock('B+', today) to the total number of units donated.'''
        self.bank.add_donation('B+', days(30), 2)
        self.bank.add_donation('B+', days(40), 3)
        self.assertEqual(self.bank.stock('B+', TODAY), 5)

    def test_expired_units_not_counted(self):
        '''Son kullanma tarihi geçmiş üniteler stok sayımına dahil edilmemeli.'''
        self.bank.add_donation('O+', days(-1), 4)
        self.bank.add_donation('O+', days(10), 1)
        self.assertEqual(self.bank.stock('O+', TODAY), 1)

    def test_expiry_today_is_usable(self):
        '''A unit whose expiry date equals today counts as usable in stock(group, today) for group AB-, but not on the following day (stock(group, today+1) excludes it); dates are date objects.'''
        self.bank.add_donation('AB-', TODAY, 2)
        self.assertEqual(self.bank.stock('AB-', TODAY), 2)
        self.assertEqual(self.bank.stock('AB-', days(1)), 0)

    def test_invalid_group_add_donation_valueerror(self):
        '''add_donation('X+', expiry_date, 1) must raise ValueError because X+ is not a valid blood group (valid: A+, A-, B+, B-, AB+, AB-, O+, O-).'''
        with self.assertRaises(ValueError):
            self.bank.add_donation('X+', days(30), 1)

    def test_invalid_group_stock_valueerror(self):
        '''stock('Z-', today) must raise ValueError because Z- is not a valid blood group (valid: A+, A-, B+, B-, AB+, AB-, O+, O-).'''
        with self.assertRaises(ValueError):
            self.bank.stock('Z-', TODAY)

    def test_invalid_group_request_valueerror(self):
        '''request('Hastane A', 'C+', 1) must raise ValueError because C+ is not a valid blood group (valid: A+, A-, B+, B-, AB+, AB-, O+, O-); arguments are (hospital, group, units).'''
        with self.assertRaises(ValueError):
            self.bank.request('Hastane A', 'C+', 1)

    def test_invalid_group_threshold_valueerror(self):
        '''set_low_stock_threshold('H+', 2) must raise ValueError because H+ is not a valid blood group (valid: A+, A-, B+, B-, AB+, AB-, O+, O-).'''
        with self.assertRaises(ValueError):
            self.bank.set_low_stock_threshold('H+', 2)


class AllocationTests(unittest.TestCase):
    def setUp(self):
        self.bank = BloodBank()

    def test_compatibility_table_matches_abo_rh(self):
        'For every recipient/donor group pair, BloodBank.process(today) returns a list of records; record[0] is the request id and record[3] the donor group; served only if compatible.'
        for recipient in GROUPS:
            for donor in GROUPS:
                bank = BloodBank()
                bank.add_donation(donor, days(30), 1)
                req = bank.request('Hastane', recipient, 1)
                records = bank.process(TODAY)
                expected = donor in COMPAT[recipient]
                served = len(records) == 1 and records[0][3] == donor
                self.assertEqual(served, expected, (donor, recipient))
                if expected:
                    self.assertEqual(records[0][0], req)

    def test_request_takes_only_compatible_units(self):
        '''With 2 A+ units in stock, request('Hastane', 'O+', 1) then process(today) must return an empty list and leave stock('A+', today) equal to 2, since A+ is not compatible with O+ recipients.'''
        self.bank.add_donation('A+', days(30), 2)
        self.bank.request('Hastane', 'O+', 1)
        records = self.bank.process(TODAY)
        self.assertEqual(records, [])
        self.assertEqual(self.bank.stock('A+', TODAY), 2)

    def test_request_returns_distinct_ints(self):
        '''request(hospital, group, units) returns an int request number; calling request('Hastane A', 'O-', 1) and request('Hastane B', 'O-', 1) must give two different int values.'''
        first = self.bank.request('Hastane A', 'O-', 1)
        second = self.bank.request('Hastane B', 'O-', 1)
        self.assertIsInstance(first, int)
        self.assertIsInstance(second, int)
        self.assertNotEqual(first, second)

    def test_request_does_not_take_stock(self):
        '''After add_donation('O-', expiry in 30 days, 2), calling request('Hastane A', 'O-', 2) must not reduce stock('O-', today), which remains 2 until process() is called.'''
        self.bank.add_donation('O-', days(30), 2)
        self.bank.request('Hastane A', 'O-', 2)
        self.assertEqual(self.bank.stock('O-', TODAY), 2)

    def test_urgent_request_served_first(self):
        "BloodBank.process(today) returns a list of records; record[0] is the request id; urgent requests (urgent=True) are served before normal ones, and the first record is the urgent request's id."
        self.bank.add_donation('O-', days(30), 1)
        normal = self.bank.request('Hastane A', 'O-', 1)
        urgent = self.bank.request('Hastane B', 'O-', 1, urgent=True)
        records = self.bank.process(TODAY)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0][0], urgent)
        self.bank.add_donation('O-', days(30), 1)
        records = self.bank.process(TODAY)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0][0], normal)

    def test_arrival_order_within_urgency_level(self):
        'BloodBank.process(today) returns a list of records; record[0] is the request id; among equal urgency, the earlier request (by request() call order) is served first.'
        first = self.bank.request('Hastane A', 'O-', 1)
        second = self.bank.request('Hastane B', 'O-', 1)
        self.bank.add_donation('O-', days(30), 1)
        records = self.bank.process(TODAY)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0][0], first)
        self.bank.add_donation('O-', days(30), 1)
        records = self.bank.process(TODAY)
        self.assertEqual(records[0][0], second)

    def test_partial_service_leaves_rest_pending(self):
        '''Yetersiz stokta: 3 O+ unitesi, request('Hastane A','O+',5); process(today) [(req,'Hastane A','O+','O+',3)] dondurur; stock('O+',today)=0 olur.'''
        self.bank.add_donation('O+', days(30), 3)
        req = self.bank.request('Hastane A', 'O+', 5)
        records = self.bank.process(TODAY)
        self.assertEqual(records, [(req, 'Hastane A', 'O+', 'O+', 3)])
        self.assertEqual(self.bank.stock('O+', TODAY), 0)

    def test_pending_rest_served_in_next_run(self):
        '''Kalan 2 talep, 4 yeni O+ unitesi eklenip process(today) cagrildiginda kendiliginden karsilanir: [(req,'Hastane A','O+','O+',2)]; talep yeniden gonderilmez.'''
        self.bank.add_donation('O+', days(30), 3)
        req = self.bank.request('Hastane A', 'O+', 5)
        self.bank.process(TODAY)
        self.bank.add_donation('O+', days(30), 4)
        records = self.bank.process(TODAY)
        self.assertEqual(records, [(req, 'Hastane A', 'O+', 'O+', 2)])

    def test_donation_does_not_allocate_by_itself(self):
        '''Yeni bagis tek basina dagitim yapmaz: request('Hastane A','A+',2) once, add_donation('A+',expiry,2) sonra; stock 2 kalir; process(today) [(req,'Hastane A','A+','A+',2)] dondurur.'''
        req = self.bank.request('Hastane A', 'A+', 2)
        self.bank.add_donation('A+', days(30), 2)
        self.assertEqual(self.bank.stock('A+', TODAY), 2)
        records = self.bank.process(TODAY)
        self.assertEqual(records, [(req, 'Hastane A', 'A+', 'A+', 2)])

    def test_expired_units_never_allocated(self):
        '''Son kullanma tarihi gecmis uniteler hicbir talebe verilmez: 2 O- unitesi (dun) ve request('Hastane A','O-',1); process(today) [] dondurur, stock('O-',today)=0.'''
        self.bank.add_donation('O-', days(-1), 2)
        self.bank.request('Hastane A', 'O-', 1)
        records = self.bank.process(TODAY)
        self.assertEqual(records, [])
        self.assertEqual(self.bank.stock('O-', TODAY), 0)

    def test_earliest_expiry_used_first(self):
        '''Dagitim en erken son kullanma tarihli uniteyi once kullanir: O- 1 unite (+1 gun) ve 1 unite (+10 gun); request('Hastane A','O-',1); process sonrasi stock('O-', +5 gun) = 1.'''
        self.bank.add_donation('O-', days(1), 1)
        self.bank.add_donation('O-', days(10), 1)
        self.bank.request('Hastane A', 'O-', 1)
        records = self.bank.process(TODAY)
        self.assertEqual(records[0][4], 1)
        self.assertEqual(self.bank.stock('O-', days(5)), 1)

    def test_process_without_requests_returns_empty_list(self):
        '''Bekleyen talep yokken, 2 O- unitesi stokta olsa bile process(today) bos liste [] dondurur.'''
        self.bank.add_donation('O-', days(30), 2)
        self.assertEqual(self.bank.process(TODAY), [])

    def test_record_fields(self):
        '''Kayit sirasi: (talep no, hastane, istenen grup, kullanilan grup, verilen unite). request('Hastane A','AB+',2) ve 2 O- unitesi icin process(today) [(req,'Hastane A','AB+','O-',2)] dondurur.'''
        self.bank.add_donation('O-', days(30), 2)
        req = self.bank.request('Hastane A', 'AB+', 2)
        records = self.bank.process(TODAY)
        self.assertEqual(records, [(req, 'Hastane A', 'AB+', 'O-', 2)])

    def test_served_request_not_served_again(self):
        '''Tamamen karsilanan talep tekrar karsilanmaz: request('Hastane A','O-',2) ve 2 O- unitesi; ilk process 1 kayit dondurur; yeni 2 unite sonrasi process(today) [] dondurur ve stock 2 olur.'''
        self.bank.add_donation('O-', days(30), 2)
        self.bank.request('Hastane A', 'O-', 2)
        self.assertEqual(len(self.bank.process(TODAY)), 1)
        self.bank.add_donation('O-', days(30), 2)
        self.assertEqual(self.bank.process(TODAY), [])
        self.assertEqual(self.bank.stock('O-', TODAY), 2)


class LowStockTests(unittest.TestCase):
    def setUp(self):
        self.bank = BloodBank()

    def test_low_stock_alert_text(self):
        '''Esik 5 iken 4 O- unitesi: low_stock_alerts(today) tam olarak ['LOW STOCK: O- has 4 units, threshold 5'] dondurur (metin 'LOW STOCK: <grup> has <n> units, threshold <t>').'''
        self.bank.set_low_stock_threshold('O-', 5)
        self.bank.add_donation('O-', days(30), 4)
        self.assertEqual(self.bank.low_stock_alerts(TODAY), ['LOW STOCK: O- has 4 units, threshold 5'])

    def test_alert_only_below_threshold_edge(self):
        '''Uyari yalnizca stok esigin altindayken verilir; stok esige esitken verilmez.'''
        self.bank.set_low_stock_threshold('O-', 5)
        self.bank.add_donation('O-', days(30), 5)
        self.assertEqual(self.bank.low_stock_alerts(TODAY), [])
        self.bank.add_donation('O-', days(30), 1)
        self.bank.request('Hastane A', 'O-', 2)
        self.bank.process(TODAY)
        self.assertEqual(self.bank.stock('O-', TODAY), 4)
        self.assertEqual(self.bank.low_stock_alerts(TODAY), ['LOW STOCK: O- has 4 units, threshold 5'])

    def test_no_alert_without_threshold(self):
        "Use add_donation('A+', expiry, 1) with no threshold set for A+; low_stock_alerts(today) returns an empty list."
        self.bank.add_donation('A+', days(30), 1)
        self.assertEqual(self.bank.low_stock_alerts(TODAY), [])

    def test_alert_after_stock_decrease(self):
        "Use set_low_stock_threshold('O-', 2), add_donation('O-', expiry, 2), request('Hastane A', 'O-', 1) then process(today); low_stock_alerts(today) returns ['LOW STOCK: O- has 1 units, threshold 2']."
        self.bank.set_low_stock_threshold('O-', 2)
        self.bank.add_donation('O-', days(30), 2)
        self.assertEqual(self.bank.low_stock_alerts(TODAY), [])
        self.bank.request('Hastane A', 'O-', 1)
        self.bank.process(TODAY)
        self.assertEqual(self.bank.low_stock_alerts(TODAY), ['LOW STOCK: O- has 1 units, threshold 2'])

    def test_no_alert_when_no_group_low(self):
        "Use set_low_stock_threshold('B+', 1) and add_donation('B+', expiry, 3); low_stock_alerts(today) returns an empty list."
        self.bank.set_low_stock_threshold('B+', 1)
        self.bank.add_donation('B+', days(30), 3)
        self.assertEqual(self.bank.low_stock_alerts(TODAY), [])

    def test_alert_ignores_expired_units(self):
        "Use set_low_stock_threshold('O-', 1) and add_donation('O-', expiry before today, 3); low_stock_alerts(today) returns exactly ['LOW STOCK: O- has 0 units, threshold 1']."
        self.bank.set_low_stock_threshold('O-', 1)
        self.bank.add_donation('O-', days(-1), 3)
        self.assertEqual(self.bank.low_stock_alerts(TODAY), ['LOW STOCK: O- has 0 units, threshold 1'])

    def test_threshold_zero_gives_no_alert(self):
        "Use set_low_stock_threshold('AB-', 0) with zero AB- stock; low_stock_alerts(today) returns an empty list (no alert for a zero threshold)."
        self.bank.set_low_stock_threshold('AB-', 0)
        self.assertEqual(self.bank.low_stock_alerts(TODAY), [])
