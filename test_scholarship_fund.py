import unittest
from scholarship_fund import Fund


def build(budget, monthly, applicants):
    fund = Fund(annual_budget=budget, monthly_amount=monthly)
    for sid, income, gpa in applicants:
        fund.add_applicant(sid, income, gpa)
    return fund


def months_of(payments, sid):
    return [m for s, m, a in payments if s == sid]


def three_funded(budget):
    fund = build(budget, 500, [('S1', 1, 3.0), ('S2', 2, 3.0), ('S3', 3, 3.0)])
    fund.allocate()
    return fund


class RankingTests(unittest.TestCase):
    def test_income_status_ranks_before_gpa(self):
        'allocate() liste dondurur; income_level kucuk olan once gelir alir: butce bir ogrenciye yetince B (gelir 1, GPA 2.0) A (gelir 2, GPA 4.0) yerine 12 ayin tamamini alir.'
        fund = build(6000, 500, [('A', 2, 4.0), ('B', 1, 2.0)])
        pays = fund.allocate()
        self.assertEqual(months_of(pays, 'B'), list(range(1, 13)))
        self.assertEqual(months_of(pays, 'A'), [])

    def test_gpa_breaks_tie_between_equal_income(self):
        'allocate() liste dondurur; esit income_level icinde yuksek GPA once gelir: butce bir ogrenciye yetince B (GPA 3.8) A (3.0) ve C (3.5) yerine tum 12 ayi alir.'
        fund = build(6000, 500, [('A', 1, 3.0), ('C', 1, 3.5), ('B', 1, 3.8)])
        pays = fund.allocate()
        self.assertEqual(months_of(pays, 'B'), list(range(1, 13)))
        self.assertEqual(months_of(pays, 'A'), [])
        self.assertEqual(months_of(pays, 'C'), [])

    def test_rank_ignores_insertion_order(self):
        'allocate() liste dondurur; siralama eklenme sirasindan bagimsiz: butce iki ogrenciye yetince en dusuk income_level degerli Y ve Z odenir, X odenmez.'
        fund = build(12000, 500, [('X', 3, 3.0), ('Y', 1, 3.0), ('Z', 2, 3.0)])
        pays = fund.allocate()
        self.assertEqual(months_of(pays, 'Y'), list(range(1, 13)))
        self.assertEqual(months_of(pays, 'Z'), list(range(1, 13)))
        self.assertEqual(months_of(pays, 'X'), [])


class AwardTests(unittest.TestCase):
    def test_first_ranked_gets_all_twelve_months(self):
        'allocate() (student_id, month, amount) demetlerinin listesini dondurur; butce tum yila yetince ilk siradaki A 1..12 aylarinin her birinde 500.0 alir.'
        fund = build(6000, 500, [('A', 1, 3.0)])
        pays = fund.allocate()
        self.assertEqual(pays, [('A', m, 500.0) for m in range(1, 13)])

    def test_budget_exactly_covered_gives_all_payments(self):
        'report() anahtarlari payments (sid, ay, tutar demetleri listesi), total_paid ve budget_left; butce tam harcaninca 12 odeme, total_paid 6000.0, budget_left 0.0.'
        fund = build(6000, 500, [('A', 1, 3.0)])
        fund.allocate()
        report = fund.report()
        self.assertEqual(len(report['payments']), 12)
        self.assertEqual(report['total_paid'], 6000.0)
        self.assertEqual(report['budget_left'], 0.0)

    def test_budget_one_short_gives_eleven_payments(self):
        'allocate() odeme listesi 5999 butcede 11 odeme dondurur; report() total_paid 5500.0 olur (anahtarlar: payments, total_paid, budget_left).'
        fund = build(5999, 500, [('A', 1, 3.0)])
        pays = fund.allocate()
        self.assertEqual(len(pays), 11)
        self.assertEqual(fund.report()['total_paid'], 5500.0)

    def test_every_payment_uses_fixed_monthly_amount(self):
        'allocate() (student_id, month, amount) listesi dondurur; her odeme tutari tek sabit aylik tutara (monthly_amount, 500) esit olmali.'
        fund = build(12000, 500, [('A', 1, 3.0), ('B', 2, 3.0), ('C', 3, 3.0)])
        pays = fund.allocate()
        self.assertTrue(len(pays) > 0)
        for sid, m, amount in pays:
            self.assertEqual(amount, 500.0)

    def test_total_never_exceeds_budget(self):
        'report() anahtarlari total_paid ve budget_left; butce 9000 ve 3 ogrenciyle total_paid 9000.0 olur, budget_left 0.0 olur, butce asilmaz.'
        fund = build(9000, 500, [('A', 1, 3.0), ('B', 2, 3.0), ('C', 3, 3.0)])
        fund.allocate()
        report = fund.report()
        self.assertEqual(report['total_paid'], 9000.0)
        self.assertEqual(report['budget_left'], 0.0)

    def test_second_ranked_gets_partial_year(self):
        'Butce 9000 iken ikinci sirada B 1..6 aylarini (kalan 3000) alir, ilk sira A 1..12 aylarini alir, ucuncu C hic odeme almaz; allocate() liste dondurur.'
        fund = build(9000, 500, [('A', 1, 3.0), ('B', 2, 3.0), ('C', 3, 3.0)])
        pays = fund.allocate()
        self.assertEqual(months_of(pays, 'A'), list(range(1, 13)))
        self.assertEqual(months_of(pays, 'B'), list(range(1, 7)))
        self.assertEqual(months_of(pays, 'C'), [])


class CutTests(unittest.TestCase):
    def test_lost_eligibility_stops_payments_from_month(self):
        'remove_student(student_id, reason, month) cagrisi; reason "lost eligibility", month 4: S1 report() payments icinde sadece 1, 2, 3 aylarini tutar.'
        fund = three_funded(12000)
        fund.remove_student('S1', 'lost eligibility', 4)
        pays = fund.report()['payments']
        self.assertEqual(months_of(pays, 'S1'), [1, 2, 3])

    def test_left_school_stops_payments_from_month(self):
        'remove_student(student_id, reason, month) cagrisi; reason "left school", month 4: S1 report() payments icinde sadece 1, 2, 3 aylarini tutar.'
        fund = three_funded(12000)
        fund.remove_student('S1', 'left school', 4)
        pays = fund.report()['payments']
        self.assertEqual(months_of(pays, 'S1'), [1, 2, 3])

    def test_cut_in_month_one_cancels_all_payments(self):
        'remove_student("S1", "left school", 1) cagrisi: S1 odemeleri tamamen iptal olur; siradaki S3 report payments icinde 1..12 aylarini alir.'
        fund = three_funded(12000)
        fund.remove_student('S1', 'left school', 1)
        pays = fund.report()['payments']
        self.assertEqual(months_of(pays, 'S1'), [])
        self.assertEqual(months_of(pays, 'S3'), list(range(1, 13)))

    def test_freed_money_goes_to_next_in_rank(self):
        'remove_student("S1", "lost eligibility", 4) sonrasi bosalan para sadece kesim ayindan (4) itibaren aktarilir: S3 payments icinde 4..12 aylarini alir, S2 1..12 aylarini alir.'
        fund = three_funded(12000)
        fund.remove_student('S1', 'lost eligibility', 4)
        pays = fund.report()['payments']
        self.assertEqual(months_of(pays, 'S3'), list(range(4, 13)))
        self.assertEqual(months_of(pays, 'S2'), list(range(1, 13)))

    def test_only_freed_monthly_amount_is_passed_on(self):
        'remove_student("S1", "lost eligibility", 4) sonrası S3 yalnızca 4..12 aylarını, her biri 500.0 tutarında alır; report payments (sid, ay, tutar), total_paid 12000.0, budget_left 0.0'
        fund = three_funded(12000)
        fund.remove_student('S1', 'lost eligibility', 4)
        report = fund.report()
        self.assertEqual(report['total_paid'], 12000.0)
        self.assertEqual(report['budget_left'], 0.0)
        self.assertEqual(months_of(report['payments'], 'S3'), list(range(4, 13)))
        for sid, m, amount in report['payments']:
            if sid == 'S3':
                self.assertEqual(amount, 500.0)

    def test_partial_award_for_next_applicant(self):
        'Butce 9000; remove_student("S2", "lost eligibility", 4) sonrasi S2 payments icinde 1, 2, 3 kalir; sonraki S3 sadece kesilen aylar 4, 5, 6 icin, kalan butcenin yettigi kadar odeme alir.'
        fund = three_funded(9000)
        fund.remove_student('S2', 'lost eligibility', 4)
        pays = fund.report()['payments']
        self.assertEqual(months_of(pays, 'S2'), [1, 2, 3])
        self.assertEqual(months_of(pays, 'S3'), [4, 5, 6])

    def test_freed_money_without_waiting_applicant_stays_unspent(self):
        'remove_student("S1", "left school", 4) sonrasi bekleyen basvuran yoksa: S1 payments icinde 1, 2, 3 kalir; report budget_left 4500.0 olur.'
        fund = build(12000, 500, [('S1', 1, 3.0), ('S2', 2, 3.0)])
        fund.allocate()
        fund.remove_student('S1', 'left school', 4)
        report = fund.report()
        self.assertEqual(months_of(report['payments'], 'S1'), [1, 2, 3])
        self.assertEqual(report['budget_left'], 4500.0)


class ReportTests(unittest.TestCase):
    def test_report_lists_every_payment(self):
        'report() anahtari payments, allocate() tarafindan dondurulen (student_id, month, amount) demetlerinin tamamini ayni sirayla icerir.'
        fund = build(6000, 500, [('A', 1, 3.0)])
        pays = fund.allocate()
        report = fund.report()
        self.assertEqual(report['payments'], pays)
        self.assertIn(('A', 1, 500.0), report['payments'])

    def test_report_totals_after_cut(self):
        'remove_student("S1", "left school", 4) sonrasi report payments icinde S1 sadece ay 4 den kucuk; total_paid payments tutarlarinin toplami; toplam 12000.0, budget_left 0.0.'
        fund = three_funded(12000)
        fund.remove_student('S1', 'left school', 4)
        report = fund.report()
        for sid, m, amount in report['payments']:
            if sid == 'S1':
                self.assertTrue(m < 4)
        listed = sum(a for _, _, a in report['payments'])
        self.assertEqual(report['total_paid'], listed)
        self.assertEqual(report['total_paid'], 12000.0)
        self.assertEqual(report['budget_left'], 0.0)


if __name__ == '__main__':
    unittest.main()
