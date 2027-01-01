import unittest
import uuid
from datetime import date
from costume_store import Store
from rental_rules import overlaps, late_days
from program_runner import run_program


def d(day):
    return date(2026, 6, day)


def fresh_store():
    return Store('/tmp/kostum_' + uuid.uuid4().hex + '.db')


def add_pair(store):
    cid = store.add_costume('38', 150.0, 500.0)
    cust = store.add_customer('Ayşe Demir')
    return cid, cust


class RuleTests(unittest.TestCase):
    def test_overlap_when_ranges_share_end_day(self):
        'Aralıklar bir gün ortaklaşırsa (biri bitiş günü, diğeri başlangıç günü) çakışma vardır, iki yönde de.'
        self.assertTrue(overlaps(d(1), d(3), d(3), d(5)))
        self.assertTrue(overlaps(d(3), d(5), d(1), d(3)))

    def test_no_overlap_for_adjacent_days(self):
        'Bir gün ara bırakan bitişik aralıklar (3 ve 4 Haziran) çakışmaz, iki yönde de.'
        self.assertFalse(overlaps(d(1), d(3), d(4), d(5)))
        self.assertFalse(overlaps(d(4), d(5), d(1), d(3)))

    def test_overlap_when_one_range_inside_other(self):
        'Bir aralık diğerinin içindeyse çakışma vardır.'
        self.assertTrue(overlaps(d(1), d(10), d(4), d(5)))

    def test_late_days_counts_days_after_last_day(self):
        'late_days son günden sonra geçen gün sayısını verir: son günde 0, bir gün sonra 1, üç gün sonra 3.'
        self.assertEqual(late_days(d(3), d(3)), 0)
        self.assertEqual(late_days(d(3), d(4)), 1)
        self.assertEqual(late_days(d(3), d(6)), 3)


class StoreTests(unittest.TestCase):
    def test_costume_recorded_with_size_fee_deposit(self):
        'add_costume kaydeder; list_costumes satırı (id, beden, günlük ücret, depozito, tamirde, teslimde) değerleri verir: beden 38, ücret 150.0, depozito 500.0.'
        s = fresh_store()
        cid = s.add_costume('38', 150.0, 500.0)
        rows = [r for r in s.list_costumes() if r[0] == cid]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1:4], ('38', 150.0, 500.0))

    def test_negative_daily_fee_rejected(self):
        'Negatif günlük ücret ValueError verir.'
        s = fresh_store()
        self.assertRaises(ValueError, s.add_costume, '38', -1.0, 500.0)

    def test_negative_deposit_rejected(self):
        'Negatif depozito ValueError verir.'
        s = fresh_store()
        self.assertRaises(ValueError, s.add_costume, '38', 150.0, -1.0)

    def test_zero_fee_and_deposit_accepted(self):
        'Ücret 0 ve depozito 0 kabul edilir ve kayıtta 0.0 olarak durur.'
        s = fresh_store()
        cid = s.add_costume('38', 0.0, 0.0)
        rows = [r for r in s.list_costumes() if r[0] == cid]
        self.assertEqual(rows[0][2:4], (0.0, 0.0))

    def test_customer_full_name_kept_in_due_list(self):
        'Çok kelimeli müşteri adı (Ayşe Demir) due_on listesinde tam olarak görünür.'
        s = fresh_store()
        cid, cust = add_pair(s)
        s.reserve(cid, cust, d(1), d(3))
        due = s.due_on(d(3))
        self.assertEqual(due[0][2], 'Ayşe Demir')

    def test_reserve_refused_when_last_day_is_first_day_of_new(self):
        'Yeni aralığın ilk günü, mevcut rezervasyonun son günüyle aynıysa ValueError verilir (3 Haziran).'
        s = fresh_store()
        cid, cust = add_pair(s)
        s.reserve(cid, cust, d(1), d(3))
        self.assertRaises(ValueError, s.reserve, cid, cust, d(3), d(5))

    def test_reserve_refused_when_first_day_is_last_day_of_old(self):
        'Yeni aralığın son günü, mevcut rezervasyonun ilk günüyle aynıysa ValueError verilir (1 Haziran).'
        s = fresh_store()
        cid, cust = add_pair(s)
        s.reserve(cid, cust, d(1), d(3))
        self.assertRaises(ValueError, s.reserve, cid, cust, d(30) if False else date(2026, 5, 30), d(1))

    def test_reserve_refused_when_range_inside_old(self):
        'Mevcut rezervasyonun içinde kalan tek günlük aralık (2 Haziran) ValueError verir.'
        s = fresh_store()
        cid, cust = add_pair(s)
        s.reserve(cid, cust, d(1), d(3))
        self.assertRaises(ValueError, s.reserve, cid, cust, d(2), d(2))

    def test_reserve_refused_when_range_contains_old(self):
        'Mevcut rezervasyonu içine alan aralık (30 Mayıs - 5 Haziran) ValueError verir.'
        s = fresh_store()
        cid, cust = add_pair(s)
        s.reserve(cid, cust, d(1), d(3))
        self.assertRaises(ValueError, s.reserve, cid, cust, date(2026, 5, 30), d(5))

    def test_reserve_refused_for_identical_range(self):
        'Aynı aralık ikinci kez rezerve edilirse ValueError verilir.'
        s = fresh_store()
        cid, cust = add_pair(s)
        s.reserve(cid, cust, d(1), d(3))
        self.assertRaises(ValueError, s.reserve, cid, cust, d(1), d(3))

    def test_reserve_allowed_day_after_end(self):
        'Bitişten bir gün sonra başlayan aralık (4-5 Haziran) kabul edilir ve int rezervasyon kimliği döner.'
        s = fresh_store()
        cid, cust = add_pair(s)
        s.reserve(cid, cust, d(1), d(3))
        rid = s.reserve(cid, cust, d(4), d(5))
        self.assertIsInstance(rid, int)

    def test_reserve_allowed_day_before_start(self):
        'Başlangıçtan bir gün önce biten aralık (28-31 Mayıs) kabul edilir.'
        s = fresh_store()
        cid, cust = add_pair(s)
        s.reserve(cid, cust, d(1), d(3))
        rid = s.reserve(cid, cust, date(2026, 5, 28), date(2026, 5, 31))
        self.assertIsInstance(rid, int)

    def test_other_costume_same_days_allowed(self):
        'Aynı günler başka bir kostüme rezerve edilebilir.'
        s = fresh_store()
        cid, cust = add_pair(s)
        cid2 = s.add_costume('42', 200.0, 800.0)
        s.reserve(cid, cust, d(1), d(3))
        rid = s.reserve(cid2, cust, d(1), d(3))
        self.assertIsInstance(rid, int)

    def test_single_day_range_accepted(self):
        'Başlangıç ve bitiş aynı gün olan tek günlük aralık kabul edilir.'
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(1))
        self.assertIsInstance(rid, int)

    def test_last_day_before_first_rejected(self):
        'Bitiş günü başlangıçtan önce ise ValueError verilir.'
        s = fresh_store()
        cid, cust = add_pair(s)
        self.assertRaises(ValueError, s.reserve, cid, cust, d(3), d(1))

    def test_reserve_unknown_costume_keyerror(self):
        'Bilinmeyen kostüm kimliğiyle rezervasyon KeyError verir.'
        s = fresh_store()
        cid, cust = add_pair(s)
        self.assertRaises(KeyError, s.reserve, 9999, cust, d(1), d(3))

    def test_reserve_unknown_customer_keyerror(self):
        'Bilinmeyen müşteri kimliğiyle rezervasyon KeyError verir.'
        s = fresh_store()
        cid, cust = add_pair(s)
        self.assertRaises(KeyError, s.reserve, cid, 9999, d(1), d(3))

    def test_reserve_refused_while_in_repair(self):
        'Tamirdeki kostüm rezerve edilemez (ValueError); tamir bitince rezervasyon kabul edilir.'
        s = fresh_store()
        cid, cust = add_pair(s)
        s.send_to_repair(cid)
        self.assertRaises(ValueError, s.reserve, cid, cust, d(1), d(3))
        s.finish_repair(cid)
        rid = s.reserve(cid, cust, d(1), d(3))
        self.assertIsInstance(rid, int)

    def test_send_to_repair_keeps_reservation(self):
        'Tamire gönderilen kostümün mevcut rezervasyonu silinmez: send_to_repair sonrası due_on rezervasyonu hâlâ listeler.'
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(3))
        s.send_to_repair(cid)
        due = s.due_on(d(3))
        self.assertEqual([t[0] for t in due], [rid])

    def test_is_in_repair_flag_follows_repair(self):
        'is_in_repair tamir gönderiminden sonra True, tamir bitince False döner.'
        s = fresh_store()
        cid, cust = add_pair(s)
        s.send_to_repair(cid)
        self.assertTrue(s.is_in_repair(cid))
        s.finish_repair(cid)
        self.assertFalse(s.is_in_repair(cid))

    def test_send_to_repair_unknown_keyerror(self):
        'Bilinmeyen kostüm için send_to_repair KeyError verir.'
        s = fresh_store()
        self.assertRaises(KeyError, s.send_to_repair, 9999)

    def test_finish_repair_unknown_keyerror(self):
        'Bilinmeyen kostüm için finish_repair KeyError verir.'
        s = fresh_store()
        self.assertRaises(KeyError, s.finish_repair, 9999)



    def test_hand_over_unknown_keyerror(self):
        'Bilinmeyen rezervasyon kimliğiyle hand_over KeyError verir.'
        s = fresh_store()
        self.assertRaises(KeyError, s.hand_over, 9999)

    def test_return_on_last_day_no_late_fee(self):
        "return_costume(rid, return_date, damaged, repair_fee) returns a dict with keys 'late_fee' and 'refund'; returning on the last reserved day gives late_fee 0.0 and refund equal to the full deposit."
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(3))
        res = s.return_costume(rid, d(3), False, 0.0)
        self.assertEqual(res['late_fee'], 0.0)
        self.assertEqual(res['refund'], 500.0)

    def test_one_day_late_charges_one_daily_fee(self):
        "return_costume(rid, return_day, damaged, repair_fee) -> dict with 'late_fee' and 'refund'; one day after the last day: late_fee is one daily fee, refund is deposit minus that fee."
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(3))
        res = s.return_costume(rid, d(4), False, 0.0)
        self.assertEqual(res['late_fee'], 150.0)
        self.assertEqual(res['refund'], 350.0)

    def test_late_fee_per_late_day(self):
        "return_costume(rid, return_day, damaged, repair_fee) -> dict with 'late_fee' and 'refund'; late_fee = daily fee x days after the last reserved day; refund = deposit minus late_fee."
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(3))
        res = s.return_costume(rid, d(6), False, 0.0)
        self.assertEqual(res['late_fee'], 450.0)
        self.assertEqual(res['refund'], 50.0)

    def test_repair_fee_deducted_from_deposit(self):
        "return_costume(rid, return_date, True, repair_fee) returns a dict with keys 'repair_fee' and 'refund'; repair_fee is the given amount and refund is the deposit minus repair_fee (plus any late fee)."
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(3))
        res = s.return_costume(rid, d(3), True, 120.0)
        self.assertEqual(res['repair_fee'], 120.0)
        self.assertEqual(res['refund'], 380.0)

    def test_zero_repair_fee_accepted(self):
        'Hasarlı iadede onarım ücreti 0 kabul edilir ve iade 500.0 kalır.'
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(3))
        res = s.return_costume(rid, d(3), True, 0.0)
        self.assertEqual(res['refund'], 500.0)

    def test_negative_repair_fee_rejected(self):
        'return_costume(rid, return_day, damaged, repair_fee) ile negatif onarım ücreti (-5.0) ValueError verir.'
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(3))
        self.assertRaises(ValueError, s.return_costume, rid, d(3), True, -5.0)

    def test_refund_negative_when_fees_exceed_deposit(self):
        "return_costume(rid, return_day, damaged, repair_fee) -> dict; 5 days late at 150 with repair 120 and deposit 500 gives late_fee 750 and refund -370 (deposit minus both fees)."
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(3))
        res = s.return_costume(rid, d(8), True, 120.0)
        self.assertEqual(res['late_fee'], 750.0)
        self.assertEqual(res['refund'], -370.0)

    def test_return_result_has_all_keys(self):
        'return_costume(rid, return_day, damaged, repair_fee) dönüşü late_fee, repair_fee, deposit, refund anahtarlarını taşır; deposit 500.0 ve refund = deposit - late_fee - repair_fee.'
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(3))
        res = s.return_costume(rid, d(4), True, 120.0)
        self.assertEqual(set(res.keys()), {'late_fee', 'repair_fee', 'deposit', 'refund'})
        self.assertEqual(res['deposit'], 500.0)
        self.assertEqual(res['refund'], res['deposit'] - res['late_fee'] - res['repair_fee'])

    def test_return_unknown_reservation_keyerror(self):
        'Bilinmeyen rezervasyon kimliğiyle iade KeyError verir.'
        s = fresh_store()
        self.assertRaises(KeyError, s.return_costume, 9999, d(3), False, 0.0)

    def test_returned_reservation_not_due(self):
        'İade edilen rezervasyon due_on listesinde artık yer almaz.'
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(3))
        s.return_costume(rid, d(3), False, 0.0)
        self.assertEqual(s.due_on(d(3)), [])

    def test_due_on_lists_only_that_last_day(self):
        'due_on yalnızca son günü o gün olan, iade edilmemiş rezervasyonları listeler (3 Haziran için bir, 2 Haziran için hiç).'
        s = fresh_store()
        cid, cust = add_pair(s)
        cid2 = s.add_costume('42', 200.0, 800.0)
        rid1 = s.reserve(cid, cust, d(1), d(3))
        rid2 = s.reserve(cid2, cust, d(2), d(5))
        self.assertEqual([t[0] for t in s.due_on(d(3))], [rid1])
        self.assertEqual([t[0] for t in s.due_on(d(5))], [rid2])
        self.assertEqual(s.due_on(d(2)), [])

    def test_due_on_tuple_contents(self):
        'due_on her kayıt için (rezervasyon kimliği, kostüm kimliği, müşteri adı, son gün date) tuple döner: (rid, cid, Ayşe Demir, 2026-06-03).'
        s = fresh_store()
        cid, cust = add_pair(s)
        rid = s.reserve(cid, cust, d(1), d(3))
        self.assertEqual(s.due_on(d(3))[0], (rid, cid, 'Ayşe Demir', d(3)))

    def test_records_persist_after_reopen(self):
        'Store yeni örnekte aynı dosyayla açılınca list_costumes ilk satırının 1-3. elemanları 38, 150.0, 500.0 olur ve due_on(3 Haziran) ilk kaydının müşteri adı Ayşe Demir olur.'
        path = '/tmp/kostum_' + uuid.uuid4().hex + '.db'
        s1 = Store(path)
        cid, cust = add_pair(s1)
        s1.reserve(cid, cust, d(1), d(3))
        s2 = Store(path)
        self.assertEqual(s2.list_costumes()[0][1:4], ('38', 150.0, 500.0))
        self.assertEqual(s2.due_on(d(3))[0][2], 'Ayşe Demir')

    def test_repair_state_persists_after_reopen(self):
        'Tamirde olma durumu yeni bir Store örneğinde de korunur.'
        path = '/tmp/kostum_' + uuid.uuid4().hex + '.db'
        s1 = Store(path)
        cid, cust = add_pair(s1)
        s1.send_to_repair(cid)
        s2 = Store(path)
        self.assertTrue(s2.is_in_repair(cid))


class ProgramTests(unittest.TestCase):
    def test_program_add_costume_shows_values(self):
        'add-costume 38 150 500 çıktısı beden 38, günlük ücret 150 ve depozito 500 değerlerini gösterir.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'], shows=['38', '150', '500'])

    def test_program_add_customer_shows_full_name(self):
        'add-customer Ayşe Demir çıktısında çok kelimeli ad Ayşe Demir olarak tam görünür.'
        run_program(self, 'rental.py', args=['add-customer', 'Ayşe Demir'], shows=['Ayşe Demir'])

    def test_program_reserve_shows_costume_customer_dates(self):
        'reserve 1 1 2026-06-01 2026-06-03 çıktısı müşteri Ayşe Demir, tarihler 2026-06-01 ve 2026-06-03, beden 38 değerlerini gösterir.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['add-customer', 'Ayşe Demir'])
        run_program(self, 'rental.py', args=['reserve', '1', '1', '2026-06-01', '2026-06-03'], shows=['Ayşe Demir', '2026-06-01', '2026-06-03', '38'])

    def test_program_overlap_refused(self):
        'Çakışan ikinci rezervasyon (3 Haziran başlangıç) çıkış kodu 2 ile reddedilir; due 2026-06-05 çıktısı 2026-06-05 tarihini gösterir ve Ayşe Demir adını göstermez.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['add-customer', 'Ayşe Demir'])
        run_program(self, 'rental.py', args=['reserve', '1', '1', '2026-06-01', '2026-06-03'])
        run_program(self, 'rental.py', args=['reserve', '1', '1', '2026-06-03', '2026-06-05'], exit_code=2)
        run_program(self, 'rental.py', args=['due', '2026-06-05'], shows=['2026-06-05'], hides=['Ayşe Demir'])

    def test_program_repair_costume_not_reserved(self):
        'Tamirdeki kostümün rezervasyonu reddedilir: reserve çıkış kodu 2 ile biter.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['add-customer', 'Ayşe Demir'])
        run_program(self, 'rental.py', args=['repair-start', '1'], shows=['Tamirde'])
        run_program(self, 'rental.py', args=['reserve', '1', '1', '2026-06-01', '2026-06-03'], exit_code=2)

    def test_program_list_shows_out_after_hand_over(self):
        'hand-over sonrası list-costumes kostümü Teslimde olarak gösterir.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['add-customer', 'Ayşe Demir'])
        run_program(self, 'rental.py', args=['reserve', '1', '1', '2026-06-01', '2026-06-03'])
        run_program(self, 'rental.py', args=['hand-over', '1'])
        run_program(self, 'rental.py', args=['list-costumes'], shows=['Teslimde'])

    def test_program_hand_over_shows_out(self):
        'hand-over 1 çıktısı Türkçe Teslim edildi metnini, müşteri Ayşe Demir ve beden 38 bilgisini gösterir.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['add-customer', 'Ayşe Demir'])
        run_program(self, 'rental.py', args=['reserve', '1', '1', '2026-06-01', '2026-06-03'])
        run_program(self, 'rental.py', args=['hand-over', '1'], shows=['Teslim edildi', 'Ayşe Demir', '38'])

    def test_program_return_shows_settlement(self):
        'return 1 2026-06-05 --repair 120 (son gün 3 Haziran, günlük 150, depozito 500) gecikme 300, onarım 120, depozito 500 ve iade 80 değerlerini gösterir.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['add-customer', 'Ayşe Demir'])
        run_program(self, 'rental.py', args=['reserve', '1', '1', '2026-06-01', '2026-06-03'])
        run_program(self, 'rental.py', args=['hand-over', '1'])
        run_program(self, 'rental.py', args=['return', '1', '2026-06-05', '--repair', '120'], shows=['300', '120', '500', '80'])

    def test_program_negative_refund_shown_as_owed(self):
        'Gecikme 750 ve onarım 120 ile return 1 2026-06-08 --repair 120 çıktısı iade -370 olarak (müşteri borçlu) gösterir.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['add-customer', 'Ayşe Demir'])
        run_program(self, 'rental.py', args=['reserve', '1', '1', '2026-06-01', '2026-06-03'])
        run_program(self, 'rental.py', args=['hand-over', '1'])
        run_program(self, 'rental.py', args=['return', '1', '2026-06-08', '--repair', '120'], shows=['750', '-370'])

    def test_program_repair_start_shows_conflict(self):
        'repair-start 1 çıktısı Tamirde bilgisini ve bu kostümün mevcut rezervasyonunu (Ayşe Demir) çakışan olarak gösterir.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['add-customer', 'Ayşe Demir'])
        run_program(self, 'rental.py', args=['reserve', '1', '1', '2026-06-01', '2026-06-03'])
        run_program(self, 'rental.py', args=['repair-start', '1'], shows=['Tamirde', 'Ayşe Demir'])

    def test_program_list_shows_repair_status(self):
        'list-costumes tamir başlayınca Tamirde gösterir; repair-end sonrası liste Tamirde metnini göstermez.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['repair-start', '1'])
        run_program(self, 'rental.py', args=['list-costumes'], shows=['Tamirde'])
        run_program(self, 'rental.py', args=['repair-end', '1'])
        run_program(self, 'rental.py', args=['list-costumes'], hides=['Tamirde'])

    def test_program_due_default_today(self):
        'due komutu gün verilmezse bugünü kullanır: çıktı bugünün tarihini YYYY-MM-DD olarak gösterir.'
        run_program(self, 'rental.py', args=['due'], shows=['{today}'])

    def test_program_due_lists_reservation_of_day(self):
        'due 2026-06-03 son günü 3 Haziran olan Ayşe Demir rezervasyonunu gösterir; due 2026-06-02 aynı müşteriyi göstermez.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['add-customer', 'Ayşe Demir'])
        run_program(self, 'rental.py', args=['reserve', '1', '1', '2026-06-01', '2026-06-03'])
        run_program(self, 'rental.py', args=['due', '2026-06-03'], shows=['Ayşe Demir', '2026-06-03'])
        run_program(self, 'rental.py', args=['due', '2026-06-02'], hides=['Ayşe Demir'])

    def test_program_list_costumes_all(self):
        'list-costumes iki kostümü (38: 150 ve 500; 42: 200 ve 800) beden, günlük ücret ve depozito ile birlikte gösterir.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['add-costume', '42', '200', '800'])
        run_program(self, 'rental.py', args=['list-costumes'], shows=['38', '150', '500', '42', '200', '800'])

    def test_program_records_kept_after_restart(self):
        'Varsayılan kostum.db dosyası sayesinde kapatıp açınca kostüm, rezervasyon ve müşteri kayıtları yeniden görünür.'
        run_program(self, 'rental.py', args=['add-costume', '38', '150', '500'])
        run_program(self, 'rental.py', args=['add-customer', 'Ayşe Demir'])
        run_program(self, 'rental.py', args=['reserve', '1', '1', '2026-06-01', '2026-06-03'])
        run_program(self, 'rental.py', args=['due', '2026-06-03'], shows=['Ayşe Demir'])
        run_program(self, 'rental.py', args=['list-costumes'], shows=['150', '500'])


if __name__ == '__main__':
    unittest.main()
