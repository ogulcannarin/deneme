import unittest
from datetime import datetime
from cron_expression import CronExpression


class ParseTests(unittest.TestCase):
    def test_bes_alan_zorunlu(self):
        '''Ifade tam bes alan icermeli; 4 veya 6 alanli ya da bos ifade ValueError vermeli.'''
        for expr in ['* * * *', '* * * * * *', '']:
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    CronExpression(expr)

    def test_sinir_degerleri(self):
        '''Alan sinirlari kapsayicidir: dakika 0-59, saat 0-23, gun 1-31, ay 1-12, haftanin gunu 0-6. Sinirlar kabul edilir, disindaki degerler ValueError verir.'''
        CronExpression('0 0 1 1 0')
        CronExpression('59 23 31 12 6')
        for expr in ['60 * * * *', '* 24 * * *', '* * 0 * *', '* * 32 * *', '* * * 0 *', '* * * 13 *']:
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    CronExpression(expr)

    def test_gecersiz_sozdizimi(self):
        '''Bozuk sozdizimi (sayi olmayan metin, bos liste elemani, hatali aralik veya adim) ValueError vermeli.'''
        for expr in ['a * * * *', '1,,2 * * * *', '1-2-3 * * * *', '*/ * * * *', '1-x * * * *', '*/a * * * *']:
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    CronExpression(expr)

    def test_ters_aralik_ve_sifir_adim(self):
        '''Baslangici bitisinden buyuk aralik (50-10) ve adim 0 (*/0) gecersiz ifadedir ve ValueError vermeli.'''
        for expr in ['50-10 * * * *', '*/0 * * * *', '0-30/0 * * * *']:
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    CronExpression(expr)

    def test_hafta_gunu_7_reddedilir(self):
        '''Haftanin gunu 7 gecersizdir (ValueError); haftanin gunu 6 (Cumartesi) kabul edilir.'''
        with self.assertRaises(ValueError):
            CronExpression('0 0 * * 7')
        CronExpression('0 0 * * 6')


class NextRunTests(unittest.TestCase):
    def test_yildiz_ve_tek_sayi(self):
        '''next_after, '30 9 * * *' ifadesi icin 2024-01-01 08:00 sonrasinda 2024-01-01 09:30 dondurmeli.'''
        result = CronExpression('30 9 * * *').next_after(datetime(2024, 1, 1, 8, 0))
        self.assertEqual(result, datetime(2024, 1, 1, 9, 30))

    def test_virgul_listesi(self):
        '''Virgullu liste '0,30 * * * *' icin 10:05 sonrasi next_times(3) sirasiyla 10:30, 11:00, 11:30 dondurmeli.'''
        result = CronExpression('0,30 * * * *').next_times(datetime(2024, 1, 1, 10, 5), 3)
        self.assertEqual(result, [datetime(2024, 1, 1, 10, 30), datetime(2024, 1, 1, 11, 0), datetime(2024, 1, 1, 11, 30)])

    def test_aralik(self):
        '''Aralik '10-12 * * * *' icin 00:00 sonrasi next_times(3) 00:10, 00:11, 00:12 dondurmeli.'''
        result = CronExpression('10-12 * * * *').next_times(datetime(2024, 1, 1, 0, 0), 3)
        self.assertEqual(result, [datetime(2024, 1, 1, 0, 10), datetime(2024, 1, 1, 0, 11), datetime(2024, 1, 1, 0, 12)])

    def test_adim(self):
        '''Adim '*/15' icin 10:01 sonrasi 10:15; '10-30/5' icin 10:11 sonrasi 10:15 ve 10:30 sonrasi 11:10 dondurmeli.'''
        self.assertEqual(CronExpression('*/15 * * * *').next_after(datetime(2024, 1, 1, 10, 1)), datetime(2024, 1, 1, 10, 15))
        step = CronExpression('10-30/5 * * * *')
        self.assertEqual(step.next_after(datetime(2024, 1, 1, 10, 11)), datetime(2024, 1, 1, 10, 15))
        self.assertEqual(step.next_after(datetime(2024, 1, 1, 10, 30)), datetime(2024, 1, 1, 11, 10))

    def test_sonraki_n(self):
        'CronExpression(ifade).next_times(start, n) tam n elemanlı bir list[datetime] döndürmeli; elemanlar artan sırada ve her biri bir öncekinden sonra olmalı; tuple veya generator olmamalı.'
        result = CronExpression('*/20 * * * *').next_times(datetime(2024, 1, 1, 10, 0), 3)
        self.assertEqual(len(result), 3)
        self.assertEqual(result, [datetime(2024, 1, 1, 10, 20), datetime(2024, 1, 1, 10, 40), datetime(2024, 1, 1, 11, 0)])

    def test_saniye_sifirlama(self):
        '''Baslangic saniyeli ise sonuc baslangictan kesin sonra, saniye ve mikrosaniye sifir olmali: 12:00:30 icin 12:01:00; 12:00:00 tam eslesse de 12:01:00.'''
        every = CronExpression('* * * * *')
        self.assertEqual(every.next_after(datetime(2024, 1, 1, 12, 0, 30)), datetime(2024, 1, 1, 12, 1, 0))
        self.assertEqual(every.next_after(datetime(2024, 1, 1, 12, 0, 0)), datetime(2024, 1, 1, 12, 1, 0))

    def test_naive_cikti(self):
        '''Sonuc saat dilimi olmayan (tzinfo None) datetime olmali.'''
        result = CronExpression('5 * * * *').next_after(datetime(2024, 1, 1, 10, 0))
        self.assertIsNone(result.tzinfo)
        self.assertEqual(result.second, 0)

    def test_gun_or(self):
        '''Hem gun (13) hem haftanin gunu (5, Cuma) kisitliysa gun, alanlardan biri eslesirse eslesir: '0 0 13 * 5' icin 2024-03-01 sonrasi 03-08, 03-13, 03-15.'''
        result = CronExpression('0 0 13 * 5').next_times(datetime(2024, 3, 1, 0, 0), 3)
        self.assertEqual(result, [datetime(2024, 3, 8, 0, 0), datetime(2024, 3, 13, 0, 0), datetime(2024, 3, 15, 0, 0)])

    def test_gun_tek_alan(self):
        '''Gun alani '*' ise yalnizca haftanin gunu belirler: '0 0 * * 1' icin 2024-03-01 sonrasi ilk sonuc Pazartesi 2024-03-04 00:00.'''
        result = CronExpression('0 0 * * 1').next_after(datetime(2024, 3, 1, 0, 0))
        self.assertEqual(result, datetime(2024, 3, 4, 0, 0))

    def test_pazar_0(self):
        '''Haftanin gunu 0 Pazar anlamina gelir: '0 0 * * 0' icin 2024-03-01 sonrasi ilk sonuc Pazar 2024-03-03 00:00.'''
        result = CronExpression('0 0 * * 0').next_after(datetime(2024, 3, 1, 0, 0))
        self.assertEqual(result, datetime(2024, 3, 3, 0, 0))

    def test_hic_eslesmeyen(self):
        '''Hic eslesmeyen ifade ('0 0 31 2 *') icin next_after ve next_times ValueError vermeli.'''
        expr = CronExpression('0 0 31 2 *')
        with self.assertRaises(ValueError):
            expr.next_after(datetime(2024, 1, 1, 0, 0))
        with self.assertRaises(ValueError):
            expr.next_times(datetime(2024, 1, 1, 0, 0), 2)
