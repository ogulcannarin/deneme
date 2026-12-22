import unittest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from kupon_api import create_app, app as module_app


def make_client():
    return TestClient(create_app())


def create(client, code='SAVE10', kind='percent', value=10, expires='2030-12-31', **extra):
    body = {'code': code, 'kind': kind, 'value': value, 'expires': expires}
    body.update(extra)
    return client.post('/coupons', json=body)


def act(client, code, action, total=1000, customer='ayse', date='2025-01-01'):
    body = {'total': total, 'customer': customer, 'date': date}
    return client.post('/coupons/' + code + '/' + action, json=body)


class CreateAppTests(unittest.TestCase):
    def test_create_app_is_fresh_each_call(self):
        'create_app() her çağrıda yeni FastAPI örneği döndürür; ilkine POST /coupons ile SAVE10 eklenince, ikincisinde GET /coupons/SAVE10 404 ve {"detail": "coupon not found"} vermeli.'
        first = create_app()
        second = create_app()
        self.assertIsNot(first, second)
        self.assertIsInstance(first, FastAPI)
        create(TestClient(first))
        self.assertEqual(TestClient(second).get('/coupons/SAVE10').status_code, 404)

    def test_module_level_app_is_fastapi(self):
        'Modül düzeyindeki app ile POST /coupons (code MODAPP1) 201 döner; ardından GET /coupons/MODAPP1 200 vermeli.'
        c = TestClient(module_app)
        r = create(c, code='MODAPP1')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(c.get('/coupons/MODAPP1').status_code, 200)

    def test_create_returns_201_with_defaults(self):
        '''POST /coupons 201 ve {code, kind, value, expires, min_total: 0, max_uses: null, uses: 0} döndürür.'''
        c = make_client()
        r = create(c)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json(), {'code': 'SAVE10', 'kind': 'percent', 'value': 10, 'expires': '2030-12-31', 'min_total': 0, 'max_uses': None, 'uses': 0})

    def test_create_echoes_explicit_min_total_and_max_uses(self):
        '''Verilen min_total ve max_uses yanıtta aynen döner.'''
        c = make_client()
        r = create(c, kind='fixed', value=50, min_total=500, max_uses=3)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json(), {'code': 'SAVE10', 'kind': 'fixed', 'value': 50, 'expires': '2030-12-31', 'min_total': 500, 'max_uses': 3, 'uses': 0})

    def test_code_stored_uppercase_and_lookup_ignores_case(self):
        "POST /coupons code 'save10' ile 201 ve yanıt code 'SAVE10'; GET /coupons/save10 200 ve code alanı 'SAVE10' olmalı."
        c = make_client()
        r = create(c, code='save10')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['code'], 'SAVE10')
        g = c.get('/coupons/save10')
        self.assertEqual(g.status_code, 200)
        self.assertEqual(g.json()['code'], 'SAVE10')

    def test_duplicate_code_409(self):
        '''Var olan kodla (büyük/küçük harf farkı dahil) oluşturma 409 ve {'detail': 'code exists'} verir.'''
        c = make_client()
        self.assertEqual(create(c).status_code, 201)
        r = create(c)
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'code exists'})
        r2 = create(c, code='save10')
        self.assertEqual(r2.status_code, 409)
        self.assertEqual(r2.json(), {'detail': 'code exists'})

    def test_code_length_3_and_20_accepted(self):
        '''3 ve 20 karakterlik kodlar kabul edilir.'''
        c = make_client()
        self.assertEqual(create(c, code='ABC').status_code, 201)
        self.assertEqual(create(c, code='A' * 20).status_code, 201)

    def test_code_length_2_and_21_rejected(self):
        '''2 ya da 21 karakterlik kod 422 ile reddedilir.'''
        c = make_client()
        self.assertEqual(create(c, code='AB').status_code, 422)
        self.assertEqual(create(c, code='A' * 21).status_code, 422)

    def test_code_non_alnum_rejected(self):
        '''Yalnız İngilizce harf ve rakam olmayan kodlar 422 ile reddedilir.'''
        c = make_client()
        for code in ['AB-CD1', 'AB_CD12', 'KUPÖN1']:
            self.assertEqual(create(c, code=code).status_code, 422)

    def test_percent_value_bounds(self):
        '''percent için değer 1 ve 100 kabul edilir; 0 ve 101 422 verir.'''
        c = make_client()
        self.assertEqual(create(c, code='PCT1', kind='percent', value=1).status_code, 201)
        self.assertEqual(create(c, code='PCT100', kind='percent', value=100).status_code, 201)
        self.assertEqual(create(c, code='PCT0', kind='percent', value=0).status_code, 422)
        self.assertEqual(create(c, code='PCT101', kind='percent', value=101).status_code, 422)

    def test_fixed_value_bounds(self):
        '''fixed için en az 1 gerekir: 1 kabul, 0 422; 100'den büyük fixed değeri de kabul edilir.'''
        c = make_client()
        self.assertEqual(create(c, code='FIX1', kind='fixed', value=1).status_code, 201)
        self.assertEqual(create(c, code='FIX0', kind='fixed', value=0).status_code, 422)
        self.assertEqual(create(c, code='FIX101', kind='fixed', value=101).status_code, 201)

    def test_kind_invalid_rejected(self):
        "POST /coupons kind 'half' ile 422 vermeli (geçerli kind yalnız 'percent' ya da 'fixed'); sonra GET /coupons/KND1 404 olmalı."
        c = make_client()
        self.assertEqual(create(c, code='KND1', kind='half').status_code, 422)
        self.assertEqual(c.get('/coupons/KND1').status_code, 404)

    def test_min_total_bounds(self):
        '''min_total 0 kabul edilir; negatif değer 422 verir.'''
        c = make_client()
        self.assertEqual(create(c, code='MIN0', min_total=0).status_code, 201)
        self.assertEqual(create(c, code='MINNEG', min_total=-1).status_code, 422)

    def test_max_uses_bounds_and_null(self):
        '''max_uses 1 kabul edilir, 0 422 verir; null sınırsız anlamına gelir ve yanıtta null döner.'''
        c = make_client()
        self.assertEqual(create(c, code='MU1', max_uses=1).status_code, 201)
        self.assertEqual(create(c, code='MU0', max_uses=0).status_code, 422)
        r = create(c, code='MUNULL', max_uses=None)
        self.assertEqual(r.status_code, 201)
        self.assertIsNone(r.json()['max_uses'])

    def test_invalid_expires_rejected(self):
        '''expires YYYY-MM-DD biçiminde geçerli bir tarih olmalı; diğerleri 422 verir.'''
        c = make_client()
        for bad in ['2030/12/31', '2030-13-01', '31-12-2030', '2030-02-30']:
            self.assertEqual(create(c, code='EXP1ABC', expires=bad).status_code, 422)

    def test_create_missing_field_rejected_and_nothing_stored(self):
        'POST /coupons \'value\' alanı eksikken 422 vermeli; sonra GET /coupons/MISS1 404 ve {"detail": "coupon not found"} dönmeli.'
        c = make_client()
        body = {'code': 'MISS1', 'kind': 'percent', 'expires': '2030-12-31'}
        self.assertEqual(c.post('/coupons', json=body).status_code, 422)
        self.assertEqual(c.get('/coupons/MISS1').status_code, 404)

    def test_create_wrong_type_rejected(self):
        '''Yanlış türdeki value, min_total, kind ya da code 422 ile reddedilir.'''
        c = make_client()
        self.assertEqual(create(c, code='TYP1', value='10').status_code, 422)
        self.assertEqual(create(c, code='TYP1', value=10.5).status_code, 422)
        self.assertEqual(create(c, code='TYP1', min_total='0').status_code, 422)
        self.assertEqual(create(c, code='TYP1', kind=1).status_code, 422)
        self.assertEqual(create(c, code=123).status_code, 422)

    def test_get_unknown_code_404(self):
        'Olmayan kod için GET /coupons/NOPE123 404 ve tam olarak {"detail": "coupon not found"} gövdesi vermeli.'
        c = make_client()
        r = c.get('/coupons/NOPE123')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json(), {'detail': 'coupon not found'})

    def test_get_shows_current_uses(self):
        'Bir redeem sonrası GET /coupons/SAVE10 200 ve tam olarak code, kind, value, expires, min_total, max_uses, uses alanlarını içeren gövde (uses güncel) vermeli.'
        c = make_client()
        create(c)
        self.assertEqual(act(c, 'SAVE10', 'redeem').status_code, 200)
        g = c.get('/coupons/SAVE10')
        self.assertEqual(g.status_code, 200)
        self.assertEqual(g.json(), {'code': 'SAVE10', 'kind': 'percent', 'value': 10, 'expires': '2030-12-31', 'min_total': 0, 'max_uses': None, 'uses': 1})


class QuoteRedeemTests(unittest.TestCase):
    def test_quote_percent_rounds_down(self):
        '''percent indirimi toplamın yüzdesidir ve aşağı yuvarlanır: 99 üzerinden %10 = 9, ödenecek 90.'''
        c = make_client()
        create(c, value=10)
        r = act(c, 'SAVE10', 'quote', total=99)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'code': 'SAVE10', 'total': 99, 'discount': 9, 'payable': 90})

    def test_percent_100_discount_equals_total(self):
        '''percent 100 indirimi toplamın tamamına eşittir; ödenecek 0.'''
        c = make_client()
        create(c, code='FULL100', value=100)
        r = act(c, 'FULL100', 'quote', total=250)
        self.assertEqual(r.json(), {'code': 'FULL100', 'total': 250, 'discount': 250, 'payable': 0})

    def test_fixed_discount(self):
        '''fixed indirim value kadardır: 300 değerinde kupon 1000 üzerinden 300, ödenecek 700.'''
        c = make_client()
        create(c, code='FIX300', kind='fixed', value=300)
        r = act(c, 'FIX300', 'quote', total=1000)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'code': 'FIX300', 'total': 1000, 'discount': 300, 'payable': 700})

    def test_fixed_discount_capped_at_total(self):
        '''fixed indirim toplamı aşamaz: 500 değerinde kupon 300 üzerinden 300, ödenecek 0.'''
        c = make_client()
        create(c, code='FIX500', kind='fixed', value=500)
        r = act(c, 'FIX500', 'quote', total=300)
        self.assertEqual(r.json(), {'code': 'FIX500', 'total': 300, 'discount': 300, 'payable': 0})

    def test_quote_does_not_change_uses_or_customer_record(self):
        'POST /coupons/SAVE10/quote (total, customer, date alanlarıyla) iki kez 200 vermeli, uses 0 kalmalı; sonra aynı müşteriyle /redeem 200 olmalı.'
        c = make_client()
        create(c)
        self.assertEqual(act(c, 'SAVE10', 'quote').status_code, 200)
        self.assertEqual(act(c, 'SAVE10', 'quote').status_code, 200)
        self.assertEqual(c.get('/coupons/SAVE10').json()['uses'], 0)
        self.assertEqual(act(c, 'SAVE10', 'redeem').status_code, 200)

    def test_redeem_returns_same_shape_and_increments_uses(self):
        'POST /coupons/SAVE10/redeem yanıtı tam olarak code, total, discount, payable alanlarını içermeli ve uses bir artmalı.'
        c = make_client()
        create(c)
        r = act(c, 'SAVE10', 'redeem', total=1000)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'code': 'SAVE10', 'total': 1000, 'discount': 100, 'payable': 900})
        self.assertEqual(c.get('/coupons/SAVE10').json()['uses'], 1)

    def test_unknown_code_404_for_quote_and_redeem(self):
        '''Olmayan kod için quote ve redeem 404 ve {'detail': 'coupon not found'} verir.'''
        c = make_client()
        for action in ['quote', 'redeem']:
            r = act(c, 'NOPE123', action)
            self.assertEqual(r.status_code, 404)
            self.assertEqual(r.json(), {'detail': 'coupon not found'})

    def test_invalid_path_code_422_for_get_quote_redeem(self):
        '''Biçimi geçersiz yol kodu (ab, a-b) GET, quote ve redeem için 422 verir.'''
        c = make_client()
        create(c)
        for code in ['ab', 'a-b']:
            self.assertEqual(c.get('/coupons/' + code).status_code, 422)
            self.assertEqual(act(c, code, 'quote').status_code, 422)
            self.assertEqual(act(c, code, 'redeem').status_code, 422)

    def test_expired_last_day_valid(self):
        '''Son gün (date = expires) geçerlidir.'''
        c = make_client()
        create(c, expires='2025-01-31')
        self.assertEqual(act(c, 'SAVE10', 'quote', date='2025-01-31').status_code, 200)

    def test_expired_day_after_409(self):
        'expires\'tan sonraki date ile POST /coupons/SAVE10/quote ve /redeem 409 ve {"detail": "expired"} vermeli; uses 0 kalmalı.'
        c = make_client()
        create(c, expires='2025-01-31')
        for action in ['quote', 'redeem']:
            r = act(c, 'SAVE10', action, date='2025-02-01')
            self.assertEqual(r.status_code, 409)
            self.assertEqual(r.json(), {'detail': 'expired'})
        self.assertEqual(c.get('/coupons/SAVE10').json()['uses'], 0)

    def test_expiry_uses_body_date_not_clock(self):
        '''Son kullanma kontrolü istekteki tarihle yapılır; sunucu saati kullanılmaz.'''
        c = make_client()
        create(c, expires='1999-01-01')
        self.assertEqual(act(c, 'SAVE10', 'quote', date='1998-12-31').status_code, 200)
        self.assertEqual(act(c, 'SAVE10', 'quote', date='1999-01-02').status_code, 409)

    def test_used_up_at_max_uses(self):
        'max_uses=2 kuponda iki farklı customer redeem edince, üçüncü customer ile /quote ve /redeem 409 ve {"detail": "used up"} vermeli; uses 2 olmalı.'
        c = make_client()
        create(c, max_uses=2)
        self.assertEqual(act(c, 'SAVE10', 'redeem', customer='ann').status_code, 200)
        self.assertEqual(act(c, 'SAVE10', 'redeem', customer='bob').status_code, 200)
        for action in ['quote', 'redeem']:
            r = act(c, 'SAVE10', action, customer='cem')
            self.assertEqual(r.status_code, 409)
            self.assertEqual(r.json(), {'detail': 'used up'})
        self.assertEqual(c.get('/coupons/SAVE10').json()['uses'], 2)

    def test_already_used_same_customer_normalized(self):
        '''Aynı müşteri (büyük/küçük harf ve baş/son boşluk farkı önemsiz) ikinci kez 409 'already used' alır; redeem müşteriyi kaydeder.'''
        c = make_client()
        create(c)
        self.assertEqual(act(c, 'SAVE10', 'redeem', customer='  Ali  ').status_code, 200)
        for customer in ['ali', 'ALI']:
            for action in ['quote', 'redeem']:
                r = act(c, 'SAVE10', action, customer=customer)
                self.assertEqual(r.status_code, 409)
                self.assertEqual(r.json(), {'detail': 'already used'})
        self.assertEqual(act(c, 'SAVE10', 'redeem', customer='Ayse').status_code, 200)

    def test_inner_spacing_matters(self):
        "POST /coupons/SAVE10/redeem customer 'Ali Veli' ve 'Ali  Veli' (iki boşluk) ile ikisi de 200 vermeli, farklı müşteri sayılmalı; uses 2 olmalı."
        c = make_client()
        create(c)
        self.assertEqual(act(c, 'SAVE10', 'redeem', customer='Ali Veli').status_code, 200)
        self.assertEqual(act(c, 'SAVE10', 'redeem', customer='Ali  Veli').status_code, 200)
        self.assertEqual(c.get('/coupons/SAVE10').json()['uses'], 2)

    def test_total_too_low_boundary(self):
        '''total min_total'den azsa 409 {'detail': 'total too low'}; total = min_total kabul edilir.'''
        c = make_client()
        create(c, min_total=500)
        r = act(c, 'SAVE10', 'redeem', total=499, customer='ayse')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'total too low'})
        self.assertEqual(act(c, 'SAVE10', 'redeem', total=500, customer='ayse').status_code, 200)

    def test_rule_order_expired_first(self):
        '''Süre dolmuşsa, kullanım bitmiş ya da müşteri tekrarlı olsa bile önce 'expired' bildirilir.'''
        c = make_client()
        create(c, expires='2025-01-31', max_uses=1)
        self.assertEqual(act(c, 'SAVE10', 'redeem', date='2025-01-01', customer='ayse').status_code, 200)
        r = act(c, 'SAVE10', 'redeem', date='2025-06-01', customer='bob')
        self.assertEqual(r.json(), {'detail': 'expired'})
        r2 = act(c, 'SAVE10', 'redeem', date='2025-06-01', customer='ayse')
        self.assertEqual(r2.json(), {'detail': 'expired'})

    def test_rule_order_used_up_before_already_used(self):
        '''Kullanım bitmişse ve müşteri daha önce kullanmışsa önce 'used up' bildirilir.'''
        c = make_client()
        create(c, max_uses=1)
        self.assertEqual(act(c, 'SAVE10', 'redeem', customer='ayse').status_code, 200)
        r = act(c, 'SAVE10', 'redeem', customer='ayse')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'used up'})

    def test_rule_order_already_used_before_too_low(self):
        '''Müşteri daha önce kullanmışsa ve total düşükse önce 'already used' bildirilir.'''
        c = make_client()
        create(c, min_total=500)
        self.assertEqual(act(c, 'SAVE10', 'redeem', total=1000, customer='ayse').status_code, 200)
        r = act(c, 'SAVE10', 'redeem', total=100, customer='ayse')
        self.assertEqual(r.json(), {'detail': 'already used'})

    def test_rule_order_expired_before_too_low(self):
        '''Süre dolmuşsa ve total düşükse önce 'expired' bildirilir.'''
        c = make_client()
        create(c, expires='2025-01-31', min_total=500)
        r = act(c, 'SAVE10', 'quote', total=100, date='2025-06-01')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'expired'})

    def test_total_must_be_at_least_one(self):
        '''total 1 kabul edilir; 0 ve negatif değer 422 verir.'''
        c = make_client()
        create(c)
        self.assertEqual(act(c, 'SAVE10', 'quote', total=1).status_code, 200)
        self.assertEqual(act(c, 'SAVE10', 'quote', total=0).status_code, 422)
        self.assertEqual(act(c, 'SAVE10', 'quote', total=-5).status_code, 422)

    def test_blank_customer_422_changes_nothing(self):
        '''Yalnız boşluklardan oluşan müşteri 422 verir ve hiçbir şey değişmez.'''
        c = make_client()
        create(c)
        for action in ['quote', 'redeem']:
            self.assertEqual(act(c, 'SAVE10', action, customer='   ').status_code, 422)
        self.assertEqual(c.get('/coupons/SAVE10').json()['uses'], 0)
        self.assertEqual(act(c, 'SAVE10', 'redeem', customer='   ').status_code, 422)
        self.assertEqual(act(c, 'SAVE10', 'redeem', customer='ayse').status_code, 200)

    def test_invalid_body_422_changes_nothing(self):
        '''Eksik, yanlış tür ya da geçersiz değerli quote/redeem gövdesi 422 verir ve uses değişmez.'''
        c = make_client()
        create(c)
        bodies = [
            {'customer': 'ayse', 'date': '2025-01-01'},
            {'total': 0, 'customer': 'ayse', 'date': '2025-01-01'},
            {'total': '100', 'customer': 'ayse', 'date': '2025-01-01'},
            {'total': 10.5, 'customer': 'ayse', 'date': '2025-01-01'},
            {'total': 100, 'date': '2025-01-01'},
            {'total': 100, 'customer': 123, 'date': '2025-01-01'},
            {'total': 100, 'customer': 'ayse'},
            {'total': 100, 'customer': 'ayse', 'date': '2025-02-30'},
            {'total': 100, 'customer': 'ayse', 'date': '01/01/2025'},
        ]
        for action in ['quote', 'redeem']:
            for body in bodies:
                r = c.post('/coupons/SAVE10/' + action, json=body)
                self.assertEqual(r.status_code, 422)
        self.assertEqual(c.get('/coupons/SAVE10').json()['uses'], 0)
        self.assertEqual(act(c, 'SAVE10', 'redeem', customer='ayse').status_code, 200)

    def test_missing_code_404_beats_invalid_body(self):
        '''Kod yoksa, gövde geçersiz olsa bile 404 coupon not found verilir.'''
        c = make_client()
        body = {'total': 0, 'customer': '', 'date': 'bad'}
        for action in ['quote', 'redeem']:
            r = c.post('/coupons/NOPE123/' + action, json=body)
            self.assertEqual(r.status_code, 404)
            self.assertEqual(r.json(), {'detail': 'coupon not found'})


if __name__ == '__main__':
    unittest.main()
