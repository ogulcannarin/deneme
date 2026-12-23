import datetime
import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from dolap_api import create_app, app as module_app


def client():
    return TestClient(create_app())


def mk_locker(c, size):
    return c.post('/lockers', json={'size': size})


def mk_parcel(c, size='S', recipient='Ali', date='2024-01-01'):
    return c.post('/parcels', json={'size': size, 'recipient': recipient, 'date': date})


def pick(c, pid, code, date):
    return c.post('/parcels/%d/pickup' % pid, json={'code': code, 'date': date})


def lockers(c):
    return c.get('/lockers').json()


class AppTests(unittest.TestCase):
    def test_create_app_returns_fastapi(self):
        'create_app() yeni bir FastAPI uygulamasi dondurur.'
        self.assertIsInstance(create_app(), FastAPI)

    def test_create_app_fresh_each_call(self):
        'Her create_app() cagrisi bos verilerle yeni uygulama verir; biri digerinin verisini gormez.'
        a = client()
        b = client()
        mk_locker(a, 'S')
        self.assertEqual(b.get('/lockers').json(), [])
        self.assertEqual(len(a.get('/lockers').json()), 1)

    def test_module_app_is_fastapi(self):
        'Modul duzeyindeki app bir FastAPI uygulamasidir ve GET /lockers 200 dondurur.'
        self.assertIsInstance(module_app, FastAPI)
        self.assertEqual(TestClient(module_app).get('/lockers').status_code, 200)

    def test_day_comes_from_request(self):
        'Gun istekten alinir: birakma 2000-01-01, sorgu 2000-01-10 ise gecikme 9 gundur.'
        c = client()
        mk_locker(c, 'S')
        mk_parcel(c, 'S', 'Ali', '2000-01-01')
        items = c.get('/parcels', params={'date': '2000-01-10'}).json()
        self.assertEqual(items[0]['days'], 9)


class LockerTests(unittest.TestCase):
    def test_create_locker_201(self):
        'POST /lockers {size M} 201 ve {id 1, size M, parcel_id null} dondurur.'
        r = mk_locker(client(), 'M')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json(), {'id': 1, 'size': 'M', 'parcel_id': None})

    def test_create_locker_invalid_size_422(self):
        'Gecersiz boy XL 422 ile reddedilir ve hicbir goz eklenmez.'
        c = client()
        self.assertEqual(mk_locker(c, 'XL').status_code, 422)
        self.assertEqual(lockers(c), [])

    def test_locker_ids_increase(self):
        'Goz id leri 1 den baslar ve artar: uc goz icin 1, 2, 3.'
        c = client()
        ids = [mk_locker(c, 'S').json()['id'] for _ in range(3)]
        self.assertEqual(ids, [1, 2, 3])

    def test_get_lockers_id_order(self):
        'GET /lockers 200 dondurur, gozleri id sirasiyla listeler.'
        c = client()
        mk_locker(c, 'L')
        mk_locker(c, 'S')
        r = c.get('/lockers')
        self.assertEqual(r.status_code, 200)
        self.assertEqual([(g['id'], g['size']) for g in r.json()], [(1, 'L'), (2, 'S')])

    def test_get_lockers_shows_parcel_id(self):
        'Dolu gozde parcel_id paketin id si, bos gozde null gorunur.'
        c = client()
        mk_locker(c, 'S')
        mk_locker(c, 'S')
        p = mk_parcel(c, 'S').json()
        self.assertEqual([g['parcel_id'] for g in lockers(c)], [p['id'], None])


class SizeFitTests(unittest.TestCase):
    def test_size_fit_rule(self):
        'Paket kendi boyuna veya daha buyuk bir goze sigar; kucuk gozlere sigmaz.'
        c = client()
        mk_locker(c, 'S')
        self.assertEqual(mk_parcel(c, 'M').status_code, 409)
        c2 = client()
        mk_locker(c2, 'M')
        self.assertEqual(mk_parcel(c2, 'S').status_code, 201)
        c3 = client()
        mk_locker(c3, 'M')
        self.assertEqual(mk_parcel(c3, 'L').status_code, 409)


class ParcelDropTests(unittest.TestCase):
    def test_parcel_created_201(self):
        'POST /parcels 201 ve {id, size, recipient, locker_id, date, code} dondurur; ilk paket id 1.'
        c = client()
        mk_locker(c, 'S')
        r = mk_parcel(c, 'S', 'Ayse', '2024-05-01')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(set(r.json().keys()), {'id', 'size', 'recipient', 'locker_id', 'date', 'code'})
        self.assertEqual(r.json(), {'id': 1, 'size': 'S', 'recipient': 'Ayse', 'locker_id': 1, 'date': '2024-05-01', 'code': '000001'})

    def test_recipient_length_bounds(self):
        'Alici adi 1 ile 50 karakter arasinda kabul edilir; 0 ve 51 karakter 422 ile reddedilir.'
        c = client()
        for _ in range(3):
            mk_locker(c, 'S')
        self.assertEqual(mk_parcel(c, recipient='').status_code, 422)
        self.assertEqual(mk_parcel(c, recipient='x' * 51).status_code, 422)
        self.assertEqual(mk_parcel(c, recipient='x').status_code, 201)
        self.assertEqual(mk_parcel(c, recipient='x' * 50).status_code, 201)

    def test_smallest_fitting_locker(self):
        'Paket sigdigi en kucuk bos goze girer; esitlikte en kucuk goz id si secilir.'
        c = client()
        mk_locker(c, 'L')
        mk_locker(c, 'M')
        mk_locker(c, 'S')
        self.assertEqual(mk_parcel(c, 'S').json()['locker_id'], 3)
        self.assertEqual(mk_parcel(c, 'M').json()['locker_id'], 2)
        d = client()
        mk_locker(d, 'M')
        mk_locker(d, 'M')
        self.assertEqual(mk_parcel(d, 'M').json()['locker_id'], 1)
        self.assertEqual(mk_parcel(d, 'M').json()['locker_id'], 2)

    def test_no_free_locker_409(self):
        'Uygun bos goz yoksa POST /parcels 409 ve {detail no free locker} dondurur.'
        c = client()
        r = mk_parcel(c, 'S')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'no free locker'})

    def test_rejected_post_uses_no_id(self):
        'Reddedilen POST /parcels paket id harcamaz; sonraki basarili paket id 1 alir.'
        c = client()
        self.assertEqual(mk_parcel(c, 'S').status_code, 409)
        mk_locker(c, 'S')
        self.assertEqual(mk_parcel(c, 'S').json()['id'], 1)

    def test_code_six_digits(self):
        'Paket kodu id nin alti haneye sifirla tamamlanmis metnidir: id 12 icin 000012.'
        c = client()
        codes = []
        for _ in range(12):
            mk_locker(c, 'S')
        for _ in range(12):
            codes.append(mk_parcel(c, 'S').json()['code'])
        self.assertEqual(codes[0], '000001')
        self.assertEqual(codes[11], '000012')


class PickupTests(unittest.TestCase):
    def drop(self, date='2024-01-01'):
        c = client()
        mk_locker(c, 'S')
        return c, mk_parcel(c, 'S', 'Ali', date).json()

    def test_pickup_200_empties_locker(self):
        'Alma 200 ile {parcel_id, days, fee} dondurur ve goz bosalir.'
        c, p = self.drop()
        r = pick(c, p['id'], p['code'], '2024-01-02')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(set(r.json().keys()), {'parcel_id', 'days', 'fee'})
        self.assertEqual(r.json()['parcel_id'], p['id'])
        self.assertIsNone(lockers(c)[0]['parcel_id'])

    def test_days_from_drop_off(self):
        'days, birakma gunu ile alma gunu arasindaki gun farkidir: 2024-03-01 den 2024-03-06 ya 5.'
        c, p = self.drop('2024-03-01')
        r = pick(c, p['id'], p['code'], '2024-03-06')
        self.assertEqual(r.json()['days'], 5)
        self.assertEqual(r.json()['fee'], 20)

    def test_fee_table(self):
        'Drop-off 2024-01-01 (YYYY-MM-DD) for each case; pickup on the day that is `days` days later (YYYY-MM-DD): fee = max(0, (days-3)*10), so days 0, 2, 3 give fee 0; 4 gives 10; 5 gives 20; 10 gives 70.'
        table = [(0, 0), (2, 0), (3, 0), (4, 10), (5, 20), (10, 70)]
        base = datetime.date(2024, 1, 1)
        for days, fee in table:
            c, p = self.drop('2024-01-01')
            pickup_day = (base + datetime.timedelta(days=days)).isoformat()
            r = pick(c, p['id'], p['code'], pickup_day)
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.json()['days'], days)
            self.assertEqual(r.json()['fee'], fee)

    def test_already_picked_up_409(self):
        'Daha once alinmis paket icin alma 409 ve {detail already picked up} dondurur.'
        c, p = self.drop()
        pick(c, p['id'], p['code'], '2024-01-02')
        r = pick(c, p['id'], p['code'], '2024-01-03')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'already picked up'})

    def test_wrong_code_403(self):
        'Yanlis kod 403 ve {detail wrong code} dondurur.'
        c, p = self.drop()
        r = pick(c, p['id'], '999999', '2024-01-02')
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.json(), {'detail': 'wrong code'})

    def test_date_before_drop_off_422(self):
        'Drop-off 2024-01-10 and pickup 2024-01-09 (both YYYY-MM-DD): the pickup returns 422 with exactly {"detail": "date before drop-off"}.'
        c, p = self.drop('2024-01-10')
        r = pick(c, p['id'], p['code'], '2024-01-09')
        self.assertEqual(r.status_code, 422)
        self.assertEqual(r.json(), {'detail': 'date before drop-off'})

    def test_error_order(self):
        "Bırakma 2024-01-10 (YYYY-MM-DD), alma tarihleri YYYY-MM-DD. Sıra: 409 'already picked up', sonra 403 'wrong code', sonra 422 'date before drop-off'; gövde {'detail': metin} tam bu metinlerle."
        c, p = self.drop('2024-01-10')
        pick(c, p['id'], p['code'], '2024-01-10')
        self.assertEqual(pick(c, p['id'], 'wrong', '2024-01-10').status_code, 409)
        self.assertEqual(pick(c, p['id'], p['code'], '2024-01-05').status_code, 409)
        c2, q = self.drop('2024-01-10')
        r = pick(c2, q['id'], 'wrong', '2024-01-05')
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.json(), {'detail': 'wrong code'})

    def test_missing_parcel_404(self):
        'Olmayan paket icin alma 404 ve {detail parcel not found} dondurur.'
        c, p = self.drop()
        r = pick(c, 999, p['code'], '2024-01-02')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json(), {'detail': 'parcel not found'})

    def test_failed_pickup_changes_nothing(self):
        "Drop-off 2024-01-01 (YYYY-MM-DD). A pickup with code 'wrong' on 2024-01-02 returns 403 wrong code and GET /lockers still shows the parcel id; then the correct code with date 2024-01-02 returns 200."
        c, p = self.drop('2024-01-01')
        self.assertEqual(pick(c, p['id'], 'wrong', '2024-01-02').status_code, 403)
        self.assertEqual(lockers(c)[0]['parcel_id'], p['id'])
        self.assertEqual(pick(c, p['id'], p['code'], '2024-01-02').status_code, 200)

    def test_missing_parcel_before_other_checks(self):
        'Olmayan paket icin 404 once gelir: gecersiz tarih veya kod olsa bile 404 dondurulur.'
        c, p = self.drop()
        self.assertEqual(pick(c, 999, 'wrong', 'bad-date').status_code, 404)
        self.assertEqual(pick(c, 999, 'wrong', '2024-01-02').status_code, 404)


class OverdueTests(unittest.TestCase):
    def test_overdue_threshold(self):
        'Birakilmasinin uzerinden 3 gun gecmis paket gecikmis sayilmaz; 4 gun gecmisse listelenir.'
        c = client()
        mk_locker(c, 'S')
        p = mk_parcel(c, 'S', 'Ali', '2024-01-01').json()
        self.assertEqual(c.get('/parcels', params={'date': '2024-01-04'}).json(), [])
        items = c.get('/parcels', params={'date': '2024-01-05'}).json()
        self.assertEqual([i['id'] for i in items], [p['id']])
        pick(c, p['id'], p['code'], '2024-01-05')
        self.assertEqual(c.get('/parcels', params={'date': '2024-01-10'}).json(), [])

    def test_overdue_item_fields(self):
        'GET /parcels?date=YYYY-MM-DD returns a JSON list whose items have exactly the keys {"id", "recipient", "locker_id", "days"}, with days counted up to the given date.'
        c = client()
        mk_locker(c, 'S')
        p = mk_parcel(c, 'S', 'Zeynep', '2024-01-01').json()
        items = c.get('/parcels', params={'date': '2024-01-08'}).json()
        self.assertEqual(len(items), 1)
        self.assertEqual(set(items[0].keys()), {'id', 'recipient', 'locker_id', 'days'})
        self.assertEqual(items[0], {'id': p['id'], 'recipient': 'Zeynep', 'locker_id': p['locker_id'], 'days': 7})

    def test_overdue_sort(self):
        'Gecikmis liste days azalan, esitlikte id artan sirali olur.'
        c = client()
        for _ in range(3):
            mk_locker(c, 'S')
        mk_parcel(c, 'S', 'A', '2024-01-01')
        mk_parcel(c, 'S', 'B', '2024-01-02')
        mk_parcel(c, 'S', 'C', '2024-01-01')
        items = c.get('/parcels', params={'date': '2024-01-10'}).json()
        self.assertEqual([(i['id'], i['days']) for i in items], [(1, 9), (3, 9), (2, 8)])

    def test_date_query_required(self):
        'GET /parcels tarih sorgusu olmadan 422 dondurur.'
        self.assertEqual(client().get('/parcels').status_code, 422)


class ValidationTests(unittest.TestCase):
    def test_parcel_missing_field_422(self):
        'Eksik alan (tarih yok) 422 ile reddedilir ve hicbir sey degismez.'
        c = client()
        mk_locker(c, 'S')
        r = c.post('/parcels', json={'size': 'S', 'recipient': 'Ali'})
        self.assertEqual(r.status_code, 422)
        self.assertIsNone(lockers(c)[0]['parcel_id'])
        self.assertEqual(mk_parcel(c, 'S').json()['id'], 1)

    def test_parcel_invalid_size_422(self):
        'Gecersiz paket boyu 422 ile reddedilir ve paket id harcanmaz.'
        c = client()
        mk_locker(c, 'S')
        self.assertEqual(mk_parcel(c, 'XL').status_code, 422)
        self.assertEqual(mk_parcel(c, 'S').json()['id'], 1)

    def test_parcel_invalid_date_422(self):
        'Gecersiz tarih (YYYY-MM-DD degil ya da olmayan gun) 422 ile reddedilir.'
        c = client()
        mk_locker(c, 'S')
        self.assertEqual(mk_parcel(c, 'S', 'Ali', '2024-13-01').status_code, 422)
        self.assertEqual(mk_parcel(c, 'S', 'Ali', '01.01.2024').status_code, 422)
        self.assertIsNone(lockers(c)[0]['parcel_id'])

    def test_parcel_wrong_type_422(self):
        'Yanlis tur (alici adi liste) 422 ile reddedilir ve goz dolmaz.'
        c = client()
        mk_locker(c, 'S')
        r = c.post('/parcels', json={'size': 'S', 'recipient': [], 'date': '2024-01-01'})
        self.assertEqual(r.status_code, 422)
        self.assertIsNone(lockers(c)[0]['parcel_id'])

    def test_pickup_invalid_date_422(self):
        'Alma icin gecersiz tarih 422 ile reddedilir ve goz dolu kalir.'
        c = client()
        mk_locker(c, 'S')
        p = mk_parcel(c, 'S', 'Ali', '2024-01-01').json()
        self.assertEqual(pick(c, p['id'], p['code'], 'bad-date').status_code, 422)
        self.assertEqual(lockers(c)[0]['parcel_id'], p['id'])

    def test_pickup_missing_field_422(self):
        'Alma govdesinde eksik tarih 422 ile reddedilir ve goz dolu kalir.'
        c = client()
        mk_locker(c, 'S')
        p = mk_parcel(c, 'S', 'Ali', '2024-01-01').json()
        r = c.post('/parcels/%d/pickup' % p['id'], json={'code': p['code']})
        self.assertEqual(r.status_code, 422)
        self.assertEqual(lockers(c)[0]['parcel_id'], p['id'])

    def test_overdue_invalid_date_422(self):
        'GET /parcels icin gecersiz tarih (2024-02-30) 422 ile reddedilir.'
        self.assertEqual(client().get('/parcels', params={'date': '2024-02-30'}).status_code, 422)
