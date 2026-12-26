import unittest
from decimal import Decimal, ROUND_HALF_UP, localcontext
from kredi_plani import payment_schedule

Q = Decimal('0.01')
AMOUNT = Decimal('10000.00')
RATE = Decimal('0.015')
MONTHS = 24


def _q(x):
    return x.quantize(Q, rounding=ROUND_HALF_UP)


def _annuity(amount, rate, n):
    with localcontext() as ctx:
        ctx.prec = 50
        return amount * rate / (1 - (1 + rate) ** (-n))


class KrediPlaniTests(unittest.TestCase):

    def setUp(self):
        self.rows = payment_schedule(AMOUNT, RATE, MONTHS)

    def test_satir_sayisi_ay_sayisina_esit(self):
        """Ay sayisi kadar satir donmeli ve aylar 1'den baslayip sirali numaralanmali."""
        self.assertEqual(len(self.rows), MONTHS)
        self.assertEqual([r['month'] for r in self.rows], list(range(1, MONTHS + 1)))

    def test_anahtarlar_ve_sira(self):
        """Her satir month, installment, interest, principal, remaining anahtarlarini icermeli."""
        for row in self.rows:
            self.assertEqual(set(row.keys()), {'month', 'installment', 'interest', 'principal', 'remaining'})

    def test_son_taksit_disindakiler_esit(self):
        """Son taksit disindaki tum taksitler birbirine esit olmali."""
        inst = [r['installment'] for r in self.rows[:-1]]
        self.assertTrue(all(i == inst[0] for i in inst))

    def test_taksit_annuiteye_esit(self):
        """Ilk taksit, esit taksitli odeme formulunun kurusa yuvarlanmis degerine esit olmali."""
        expected = _q(_annuity(AMOUNT, RATE, MONTHS))
        self.assertEqual(self.rows[0]['installment'], expected)

    def test_faiz_kalan_borc_x_oran(self):
        """Her ayin faizi, o aya kadar kalan borcun aylik orana carpiminin kurusa yuvarlanmis degerine esit olmali."""
        prev = AMOUNT
        for row in self.rows:
            self.assertEqual(row['interest'], _q(prev * RATE))
            prev = row['remaining']

    def test_oran_kesir_olarak_yorumlanir(self):
        """Aylik oran 0.02 ise yuzde 2 demektir: 1000.00 tutarin ilk faizi 20.00 olmali."""
        rows = payment_schedule(Decimal('1000.00'), Decimal('0.02'), 12)
        self.assertEqual(rows[0]['interest'], Decimal('20.00'))

    def test_anapara_taksit_eksi_faiz(self):
        "Each row of payment_schedule(amount, monthly_rate, months) (list of dicts with keys 'installment','interest','principal','remaining', Decimal values) has principal equal to installment minus interest."
        for row in self.rows:
            self.assertEqual(row['principal'], row['installment'] - row['interest'])

    def test_kalan_borc_anapara_kadar_azalir(self):
        "Each row's 'remaining' equals the previous row's 'remaining' minus this row's 'principal', where the first previous balance is the loan amount; rows use keys 'principal' and 'remaining' (Decimal)."
        prev = AMOUNT
        for row in self.rows:
            self.assertEqual(row['remaining'], prev - row['principal'])
            prev = row['remaining']

    def test_anapara_toplami_tutara_esit(self):
        "Sum of the 'principal' values over all rows of payment_schedule(amount, monthly_rate, months) (dict rows with key 'principal', Decimal) equals the loan amount exactly."
        total = sum((r['principal'] for r in self.rows), Decimal('0'))
        self.assertEqual(total, AMOUNT)

    def test_son_kalan_tam_sifir(self):
        "The 'remaining' value of the last row returned by payment_schedule(amount, monthly_rate, months) (dict rows with key 'remaining', Decimal) is exactly Decimal('0')."
        self.assertEqual(self.rows[-1]['remaining'], Decimal('0'))

    def test_kurus_iki_ondalik(self):
        """Tum tutar alanlari iki ondalik basamaga yuvarlanmis olmali: her deger kendisinin 0.01'e yuvarlanmis haline esit."""
        for row in self.rows:
            for key in ('installment', 'interest', 'principal', 'remaining'):
                self.assertEqual(row[key], _q(row[key]))

    def test_tutarlar_decimal(self):
        """Tutar alanlari Decimal tipinde olmali."""
        for row in self.rows:
            for key in ('installment', 'interest', 'principal', 'remaining'):
                self.assertIsInstance(row[key], Decimal)

    def test_yarim_kurus_yukari_yuvarlanir(self):
        """Tam yarim kurusa denk gelen faiz yukari yuvarlanmali: 100.00 TL, aylik oran 0.00125, 1 ay icin faiz 0.13 (0.125 -> 0.13)."""
        rows = payment_schedule(Decimal('100.00'), Decimal('0.00125'), 1)
        self.assertEqual(rows[0]['interest'], Decimal('0.13'))
        self.assertEqual(rows[0]['installment'], Decimal('100.13'))
        self.assertEqual(rows[0]['principal'], Decimal('100.00'))
        self.assertEqual(rows[0]['remaining'], Decimal('0'))

    def test_tek_ay_plani(self):
        """Tek aylik planda tek satir olmali, taksit anapara arti faize esit ve kalan borc sifir olmali."""
        rows = payment_schedule(Decimal('500.00'), Decimal('0.01'), 1)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['installment'], rows[0]['principal'] + rows[0]['interest'])
        self.assertEqual(rows[0]['remaining'], Decimal('0'))

    def test_buyuk_plan_tutarli(self):
        """Uzun vadeli planda anapara toplami tutara, son kalan sifira esit ve taksitler son haric esit kalmali."""
        rows = payment_schedule(Decimal('250000.00'), Decimal('0.0041'), 120)
        self.assertEqual(len(rows), 120)
        self.assertEqual(sum((r['principal'] for r in rows), Decimal('0')), Decimal('250000.00'))
        self.assertEqual(rows[-1]['remaining'], Decimal('0'))
        inst = [r['installment'] for r in rows[:-1]]
        self.assertTrue(all(i == inst[0] for i in inst))

    def test_modul_duzeyi_fonksiyon_degeri(self):
        """payment_schedule modul duzeyinde cagrilabilmeli: 100.00 tutar, aylik 0.01, 1 ay icin taksit 101.00, faiz 1.00, kalan 0."""
        rows = payment_schedule(Decimal('100.00'), Decimal('0.01'), 1)
        self.assertEqual(rows[0]['installment'], Decimal('101.00'))
        self.assertEqual(rows[0]['interest'], Decimal('1.00'))
        self.assertEqual(rows[0]['remaining'], Decimal('0'))
