import unittest
from datetime import date
from claim_assessment import Policy, Claim, assess_claim, process_claims

START = date(2024, 1, 1)
END = date(2024, 12, 31)


def make_policy(paid=0, limit=10000, deductible=500, causes=('fire', 'theft')):
    return Policy('P1', set(causes), START, END, deductible, limit, paid)


def make_claim(claim_id, amount, cause='fire', loss=date(2024, 6, 1), suspicious=False):
    return Claim(claim_id, 'P1', loss, cause, amount, suspicious)


class CoverageTests(unittest.TestCase):
    def test_covered_cause_is_paid(self):
        '''Poliçe kapsamındaki bir neden (theft) onaylanır ve ödenecek tutar 2000 - 500 = 1500 olur.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), make_claim('C1', 2000, 'theft'))
        self.assertEqual(a.status, 'approved')
        self.assertEqual(a.payable, 1500)

    def test_uncovered_cause_rejected(self):
        '''Kapsam listesinde olmayan bir neden (flood) reddedilir ve ödenecek tutar 0 olur.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), make_claim('C1', 2000, 'flood'))
        self.assertEqual(a.status, 'rejected')
        self.assertEqual(a.payable, 0)


class DateTests(unittest.TestCase):
    def test_loss_on_start_date_accepted(self):
        '''Kayıp tarihi poliçe başlangıç tarihine eşitse (dahil) hasar onaylanır.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), make_claim('C1', 2000, 'fire', START))
        self.assertEqual(a.status, 'approved')
        self.assertEqual(a.payable, 1500)

    def test_loss_on_end_date_accepted(self):
        '''Kayıp tarihi poliçe bitiş tarihine eşitse (dahil) hasar onaylanır.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), make_claim('C1', 2000, 'fire', END))
        self.assertEqual(a.status, 'approved')
        self.assertEqual(a.payable, 1500)

    def test_loss_day_before_start_rejected(self):
        '''Kayıp tarihi başlangıçtan bir gün önceyse hasar reddedilir ve ödenecek tutar 0 olur.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), make_claim('C1', 2000, 'fire', date(2023, 12, 31)))
        self.assertEqual(a.status, 'rejected')
        self.assertEqual(a.payable, 0)

    def test_loss_day_after_end_rejected(self):
        '''Kayıp tarihi bitişten bir gün sonraysa hasar reddedilir ve ödenecek tutar 0 olur.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), make_claim('C1', 2000, 'fire', date(2025, 1, 1)))
        self.assertEqual(a.status, 'rejected')
        self.assertEqual(a.payable, 0)


class DeductibleTests(unittest.TestCase):
    def test_payable_is_amount_minus_deductible(self):
        '''Ödenecek tutar hasar tutarı eksi muafiyet tutarıdır: 1234.5 - 500 = 734.5.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), make_claim('C1', 1234.5))
        self.assertEqual(a.status, 'approved')
        self.assertAlmostEqual(a.payable, 734.5)

    def test_loss_equal_to_deductible_approved_zero(self):
        '''Hasar tutarı muafiyet tutarına eşitse durum 'approved' ve ödenecek tutar 0 olur.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), make_claim('C1', 500))
        self.assertEqual(a.status, 'approved')
        self.assertEqual(a.payable, 0)

    def test_loss_below_deductible_approved_zero(self):
        '''Hasar tutarı muafiyet tutarının altındaysa durum 'approved' ve ödenecek tutar 0 olur.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), make_claim('C1', 300))
        self.assertEqual(a.status, 'approved')
        self.assertEqual(a.payable, 0)

    def test_loss_one_above_deductible_pays_one(self):
        '''Hasar tutarı muafiyet tutarının bir üstündeyse ödenecek tutar 1 olur.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), make_claim('C1', 501))
        self.assertEqual(a.status, 'approved')
        self.assertEqual(a.payable, 1)


class LimitTests(unittest.TestCase):
    def test_payable_capped_at_annual_limit(self):
        '''Tek hasar yıllık sınırı (10000) aşıyorsa ödenecek tutar 10000 ile sınırlanır.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=0), make_claim('C1', 12000))
        self.assertEqual(a.payable, 10000)

    def test_payable_exactly_remaining_limit(self):
        '''Kalan limit tam olarak hasar tutarına eşitse (4000 kaldı, 4000 hasar) tamamı ödenir.'''
        a = assess_claim(make_policy(paid=6000, limit=10000, deductible=0), make_claim('C1', 4000))
        self.assertEqual(a.status, 'approved')
        self.assertEqual(a.payable, 4000)

    def test_cap_at_remaining_limit(self):
        '''Hasar kalan limitten büyükse yalnızca kalan limit kadar (10000 - 4000 = 6000) ödenir.'''
        a = assess_claim(make_policy(paid=4000, limit=10000, deductible=0), make_claim('C1', 8000))
        self.assertEqual(a.status, 'approved')
        self.assertEqual(a.payable, 6000)

    def test_deductible_subtracted_before_limit(self):
        '''Önce muafiyet düşülür, sonra limit uygulanır: (10000 - 1000) ile kalan 500 karşılaştırılır, ödenen 500.'''
        a = assess_claim(make_policy(paid=9500, limit=10000, deductible=1000), make_claim('C1', 10000))
        self.assertEqual(a.payable, 500)

    def test_assess_does_not_change_paid(self):
        '''assess_claim poliçenin paid_this_year değerini değiştirmez (4000 kalır).'''
        p = make_policy(paid=4000, limit=10000, deductible=0)
        assess_claim(p, make_claim('C1', 2000))
        self.assertEqual(p.paid_this_year, 4000)


class ProcessTests(unittest.TestCase):
    def test_process_cumulative_total(self):
        '''Yıllık toplam sınırı aşamaz: 3000, 4000, 5000 hasarları 3000, 4000, 3000 öder; sonra kalan 0 olur.'''
        p = make_policy(paid=0, limit=10000, deductible=0)
        r = process_claims(p, [make_claim('C1', 3000), make_claim('C2', 4000), make_claim('C3', 5000)])
        self.assertEqual([x.payable for x in r], [3000, 4000, 3000])
        self.assertEqual(p.paid_this_year, 10000)
        r2 = process_claims(p, [make_claim('C4', 1000)])
        self.assertEqual(r2[0].payable, 0)

    def test_process_adds_approved_to_paid(self):
        '''Onaylanan ödeme poliçenin paid_this_year değerine eklenir (1500).'''
        p = make_policy(paid=0, limit=10000, deductible=500)
        process_claims(p, [make_claim('C1', 2000)])
        self.assertEqual(p.paid_this_year, 1500)

    def test_rejected_claim_adds_nothing(self):
        '''Reddedilen hasar (kapsam dışı neden) paid_this_year değerini değiştirmez.'''
        p = make_policy(paid=0, limit=10000, deductible=500)
        r = process_claims(p, [make_claim('C1', 2000, 'flood')])
        self.assertEqual(r[0].status, 'rejected')
        self.assertEqual(p.paid_this_year, 0)

    def test_result_order_and_fields(self):
        '''Sonuçlar girdi sırasıyla, her biri için claim_id, status ve payable döner.'''
        p = make_policy(paid=0, limit=10000, deductible=0)
        r = process_claims(p, [make_claim('C1', 2000), make_claim('C2', 3000, 'flood'), make_claim('C3', 1000, suspicious=True)])
        self.assertEqual(len(r), 3)
        self.assertEqual([x.claim_id for x in r], ['C1', 'C2', 'C3'])
        self.assertEqual([x.status for x in r], ['approved', 'rejected', 'review'])
        self.assertEqual([x.payable for x in r], [2000, 0, 0])


class ReviewTests(unittest.TestCase):
    def test_suspicious_claim_goes_to_review(self):
        '''Caller'in suspicious=True verdiği hasar 'review' durumuna alınır ve ödenecek tutar 0 olur.'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), make_claim('C1', 2000, suspicious=True))
        self.assertEqual(a.status, 'review')
        self.assertEqual(a.payable, 0)

    def test_suspicious_claim_not_paid_in_process(self):
        '''process_claims içinde şüpheli hasar 'review' durumunda kalır ve ödenecek tutar 0 olur.'''
        p = make_policy(paid=0, limit=10000, deductible=500)
        r = process_claims(p, [make_claim('C1', 2000, suspicious=True)])
        self.assertEqual(r[0].status, 'review')
        self.assertEqual(r[0].payable, 0)

    def test_suspicious_flag_default_false(self):
        '''suspicious belirtilmezse False kabul edilir ve hasar normal onaylanır (1500).'''
        a = assess_claim(make_policy(paid=0, limit=10000, deductible=500), Claim('C1', 'P1', date(2024, 6, 1), 'fire', 2000))
        self.assertEqual(a.status, 'approved')
        self.assertEqual(a.payable, 1500)

    def test_review_reserves_limit(self):
        '''Review'e giden 6000 hasar limite hemen sayılır; sonraki 6000 hasar yalnızca kalan 4000'i öder.'''
        p = make_policy(paid=0, limit=10000, deductible=0)
        r = process_claims(p, [make_claim('C1', 6000, suspicious=True), make_claim('C2', 6000)])
        self.assertEqual(r[0].status, 'review')
        self.assertEqual(r[1].status, 'approved')
        self.assertEqual(r[1].payable, 4000)
        self.assertEqual(p.paid_this_year, 10000)


class DuplicateTests(unittest.TestCase):
    def test_duplicate_claim_returns_earlier_result(self):
        '''Daha önce karara bağlanmış aynı claim_id önceki sonucu (approved, 3000) döner ve ödeme eklemez (toplam 3000).'''
        p = make_policy(paid=0, limit=10000, deductible=0)
        process_claims(p, [make_claim('C1', 3000)])
        second = process_claims(p, [make_claim('C1', 3000)])
        self.assertEqual(second[0].status, 'approved')
        self.assertEqual(second[0].payable, 3000)
        self.assertEqual(p.paid_this_year, 3000)

    def test_duplicate_claim_in_one_call(self):
        '''Aynı claim_id tek çağrıda iki kez gelirse ikinci kayıt ilkinin sonucunu alır ve toplam 3000 kalır.'''
        p = make_policy(paid=0, limit=10000, deductible=0)
        r = process_claims(p, [make_claim('C1', 3000), make_claim('C1', 3000)])
        self.assertEqual([x.payable for x in r], [3000, 3000])
        self.assertEqual(p.paid_this_year, 3000)


if __name__ == '__main__':
    unittest.main()
