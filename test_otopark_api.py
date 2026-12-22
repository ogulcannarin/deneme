import unittest
from datetime import datetime, timedelta

from fastapi.testclient import TestClient

from otopark_api import create_app, app

START = datetime(2024, 1, 1, 8, 0)


def stamp(dt):
    return dt.strftime('%Y-%m-%dT%H:%M')


def client(capacity=20):
    return TestClient(create_app(capacity))


def enter(c, plate, time):
    return c.post('/entries', json={'plate': plate, 'time': time})


def leave(c, plate, time):
    return c.post('/exits', json={'plate': plate, 'time': time})


def exit_json(minutes):
    c = client()
    enter(c, 'AB12', stamp(START))
    r = leave(c, 'AB12', stamp(START + timedelta(minutes=minutes)))
    assert r.status_code == 200
    return r.json()


class EntryTests(unittest.TestCase):
    def test_entry_returns_201_and_fields(self):
        'Giriş 201 ile {id, plate, entry_time} döndürür; zaman verildiği gibi saklanır.'
        c = client()
        r = enter(c, '34ABC12', '2024-01-01T10:00')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json(), {'id': 1, 'plate': '34ABC12', 'entry_time': '2024-01-01T10:00'})

    def test_ids_start_at_1_and_increase(self):
        'Kimlikler 1den başlar ve her yeni girişte bir artar.'
        c = client()
        self.assertEqual(enter(c, 'AB12', '2024-01-01T10:00').json()['id'], 1)
        self.assertEqual(enter(c, 'CD34', '2024-01-01T10:01').json()['id'], 2)

    def test_plate_normalized_spaces_and_case(self):
        'Plaka boşlukları atılıp büyük harfe çevrilerek saklanır: 34 abc 12 -> 34ABC12.'
        c = client()
        r = enter(c, '34 abc 12', '2024-01-01T10:00')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['plate'], '34ABC12')

    def test_same_vehicle_other_spacing_already_inside(self):
        'Aynı araç farklı yazımla gelirse 409 ve detail already inside döner.'
        c = client()
        enter(c, '34 abc 12', '2024-01-01T10:00')
        r = enter(c, '34ABC12', '2024-01-01T10:05')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'already inside'})

    def test_already_inside_checked_before_full(self):
        'Araç zaten içerideyse otopark dolu olsa bile önce already inside bildirilir.'
        c = client(1)
        enter(c, 'AB12', '2024-01-01T10:00')
        r = enter(c, 'AB12', '2024-01-01T10:05')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'already inside'})

    def test_full_lot_409(self):
        'Kapasite dolunca yeni araç 409 ve detail full ile reddedilir.'
        c = client(2)
        enter(c, 'AB12', '2024-01-01T10:00')
        enter(c, 'CD34', '2024-01-01T10:00')
        r = enter(c, 'EF56', '2024-01-01T10:00')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'full'})

    def test_entry_capacity_boundary(self):
        'Kapasite tam sayısına kadar girişe izin verilir (3 kapasiteye 3 giriş 201).'
        c = client(3)
        codes = [enter(c, p, '2024-01-01T10:00').status_code for p in ['AB12', 'CD34', 'EF56']]
        self.assertEqual(codes, [201, 201, 201])
        self.assertEqual(c.get('/status').json()['free'], 0)

    def test_default_capacity_20(self):
        'create_app varsayılan kapasitesi 20dir: 20 giriş kabul edilir, 21inci full ile reddedilir.'
        c = TestClient(create_app())
        codes = [enter(c, f'P{i:03d}', '2024-01-01T10:00').status_code for i in range(21)]
        self.assertEqual(codes[:20], [201] * 20)
        self.assertEqual(codes[20], 409)
        self.assertEqual(c.get('/status').json()['capacity'], 20)

    def test_create_app_new_empty_each_call(self):
        'Her create_app çağrısı boş verilerle yeni bir uygulama döndürür.'
        a = client()
        enter(a, 'AB12', '2024-01-01T10:00')
        b = client()
        self.assertEqual(b.get('/status').json()['occupied'], 0)
        self.assertEqual(enter(b, 'AB12', '2024-01-01T10:00').json()['id'], 1)

    def test_module_app_exists(self):
        'Modül düzeyindeki app, kapasitesi 20 olan çalışan bir uygulamadır.'
        body = TestClient(app).get('/status').json()
        self.assertEqual(body['capacity'], 20)
        self.assertEqual(body['occupied'], 0)

    def test_plate_length_bounds_accepted(self):
        'Boşluklar atıldıktan sonra 2 ve 15 karakterlik plakalar kabul edilir.'
        c = client()
        self.assertEqual(enter(c, 'AB', '2024-01-01T10:00').status_code, 201)
        self.assertEqual(enter(c, 'A' * 15, '2024-01-01T10:00').status_code, 201)

    def test_plate_invalid_422(self):
        'Plaka 2-15 harf/rakam değilse 422 döner ve hiçbir şey kaydedilmez.'
        c = client()
        bad = ['A', 'A' * 16, '34-ABC', 'AB_12', '   ', '']
        with self.subTest():
            for plate in bad:
                self.assertEqual(enter(c, plate, '2024-01-01T10:00').status_code, 422)
        self.assertEqual(c.get('/status').json()['occupied'], 0)

    def test_turkish_letters_accepted(self):
        'Türkçe harfler plakada geçerli harftir ve büyük harfe çevrilir: şk 12 -> ŞK12.'
        c = client()
        r = enter(c, 'şk 12', '2024-01-01T10:00')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['plate'], 'ŞK12')

    def test_missing_field_422(self):
        'Gövdede plate veya time alanı eksikse 422 döner ve kayıt yapılmaz.'
        c = client()
        self.assertEqual(c.post('/entries', json={'plate': '34ABC12'}).status_code, 422)
        self.assertEqual(c.post('/entries', json={'time': '2024-01-01T10:00'}).status_code, 422)
        self.assertEqual(c.get('/status').json()['occupied'], 0)

    def test_invalid_time_422(self):
        'Geçersiz zaman (biçim, saat dilimi, geçersiz tarih) 422 ile reddedilir ve kayıt yapılmaz.'
        c = client()
        bad = ['2024-13-01T10:00', '2024-01-01 10:00', 'bugün', '2024-01-01T10:00Z', '2024-02-30T10:00']
        with self.subTest():
            for t in bad:
                self.assertEqual(enter(c, 'AB12', t).status_code, 422)
        self.assertEqual(c.get('/status').json()['occupied'], 0)

    def test_full_with_invalid_plate_422(self):
        'Otopark doluyken bile geçersiz plaka önce doğrulanır ve 422 döner.'
        c = client(1)
        enter(c, 'AB12', '2024-01-01T10:00')
        self.assertEqual(enter(c, 'A', '2024-01-01T10:00').status_code, 422)


class ExitTests(unittest.TestCase):
    def test_exit_returns_200_fields(self):
        'Çıkış 200 ile {id, plate, entry_time, exit_time, minutes, fee} döndürür; 30 dk 40 TL.'
        c = client()
        enter(c, '34ABC12', '2024-01-01T10:00')
        r = leave(c, '34ABC12', '2024-01-01T10:30')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'id': 1, 'plate': '34ABC12', 'entry_time': '2024-01-01T10:00',
                                    'exit_time': '2024-01-01T10:30', 'minutes': 30, 'fee': 40})

    def test_exit_not_inside_404(self):
        'İçeride olmayan araç çıkışı 404 ve detail not inside ile reddedilir.'
        c = client()
        r = leave(c, 'AB12', '2024-01-01T10:00')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json(), {'detail': 'not inside'})

    def test_exit_again_404(self):
        'Çıkış yapmış araç tekrar çıkamaz: 404 not inside.'
        c = client()
        enter(c, 'AB12', '2024-01-01T10:00')
        leave(c, 'AB12', '2024-01-01T10:30')
        r = leave(c, 'AB12', '2024-01-01T11:00')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json(), {'detail': 'not inside'})

    def test_exit_before_entry_422_stays_inside(self):
        'Çıkış girişten önceyse 422 exit before entry; araç içeride kalır.'
        c = client()
        enter(c, 'AB12', '2024-01-01T10:00')
        r = leave(c, 'AB12', '2024-01-01T09:59')
        self.assertEqual(r.status_code, 422)
        self.assertEqual(r.json(), {'detail': 'exit before entry'})
        body = c.get('/status').json()
        self.assertEqual(body['occupied'], 1)
        self.assertEqual(body['plates'], ['AB12'])

    def test_exit_at_entry_time_zero(self):
        'Çıkış zamanı giriş zamanına eşitse kabul edilir: 0 dakika, 0 TL.'
        c = client()
        enter(c, 'AB12', '2024-01-01T10:00')
        r = leave(c, 'AB12', '2024-01-01T10:00')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['minutes'], 0)
        self.assertEqual(r.json()['fee'], 0)

    def test_exit_plate_normalized(self):
        'Çıkışta plaka da aynı biçimde normalize edilir: 34abc12 ile 34 ABC 12 aynı araçtır.'
        c = client()
        enter(c, '34 abc 12', '2024-01-01T10:00')
        r = leave(c, '34abc12', '2024-01-01T10:20')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['plate'], '34ABC12')

    def test_exit_invalid_body_422(self):
        'Çıkışta geçersiz plaka veya zaman 422 döner ve araç içeride kalır.'
        c = client()
        enter(c, 'AB12', '2024-01-01T10:00')
        self.assertEqual(leave(c, 'A', '2024-01-01T10:30').status_code, 422)
        self.assertEqual(leave(c, 'AB12', 'yanlış').status_code, 422)
        self.assertEqual(c.get('/status').json()['occupied'], 1)

    def test_exit_id_matches_entry(self):
        'Çıkış yanıtındaki id, o ziyaretin giriş kimliğidir.'
        c = client()
        enter(c, 'AB12', '2024-01-01T10:00')
        enter(c, 'CD34', '2024-01-01T10:00')
        self.assertEqual(leave(c, 'CD34', '2024-01-01T10:30').json()['id'], 2)


class FeeTests(unittest.TestCase):
    def test_fee_15_minutes_free(self):
        'Kalış 15 dakika ise (15 dahil) ücret 0 TL.'
        self.assertEqual(exit_json(15)['fee'], 0)

    def test_fee_16_minutes_40(self):
        'Kalış 16 dakika ise 40 TL.'
        self.assertEqual(exit_json(16)['fee'], 40)

    def test_fee_60_minutes_40(self):
        'Kalış 60 dakika ise 40 TL.'
        self.assertEqual(exit_json(60)['fee'], 40)

    def test_fee_61_minutes_80(self):
        'Kalış 61 dakika ise 80 TL (başlayan ikinci saat).'
        self.assertEqual(exit_json(61)['fee'], 80)

    def test_fee_10_hours_200(self):
        'Kalış 10 saat ise 200 TL.'
        self.assertEqual(exit_json(600)['fee'], 200)

    def test_fee_24h_200(self):
        'Tam 24 saat kalış 200 TL.'
        self.assertEqual(exit_json(1440)['fee'], 200)

    def test_fee_25h_240(self):
        'Kalış 25 saat ise 240 TL: ilk 24 saat 200, kalan 1 saat 40.'
        self.assertEqual(exit_json(1500)['fee'], 240)

    def test_fee_48h_400(self):
        'Kalış 48 saat ise 400 TL.'
        self.assertEqual(exit_json(2880)['fee'], 400)

    def test_fee_72h_600(self):
        'Kalış 72 saat ise 600 TL: her 24 saatlik dilim en fazla 200 TL.'
        self.assertEqual(exit_json(4320)['fee'], 600)

    def test_fee_block_starts_at_entry(self):
        ' 24 saatlik dilimler girişten başlar: 23:00 girişi 1441 dakikalık kalış 240 TL.'
        c = client()
        enter(c, 'AB12', '2024-01-01T23:00')
        r = leave(c, 'AB12', '2024-01-02T23:01')
        self.assertEqual(r.json()['minutes'], 1441)
        self.assertEqual(r.json()['fee'], 240)

    def test_fee_minutes_field(self):
        'Yanıttaki minutes alanı giriş ile çıkış arasındaki tam dakika sayısıdır.'
        self.assertEqual(exit_json(61)['minutes'], 61)


class StatusTests(unittest.TestCase):
    def test_status_empty_default(self):
        'Boş otoparkta status {capacity: 20, occupied: 0, free: 20, plates: []} döner.'
        r = client().get('/status')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'capacity': 20, 'occupied': 0, 'free': 20, 'plates': []})

    def test_status_counts_sorted_plates(self):
        'Status doluluk sayısını ve içerideki plakaların alfabetik listesini verir.'
        c = client(5)
        for p in ['ZZ11', 'AA22', 'MM33']:
            enter(c, p, '2024-01-01T10:00')
        self.assertEqual(c.get('/status').json(),
                         {'capacity': 5, 'occupied': 3, 'free': 2, 'plates': ['AA22', 'MM33', 'ZZ11']})

    def test_status_custom_capacity(self):
        'create_app(7) ile oluşturulan otoparkın status kapasitesi 7, boş yer 7dir.'
        body = client(7).get('/status').json()
        self.assertEqual(body['capacity'], 7)
        self.assertEqual(body['free'], 7)

    def test_status_after_exit(self):
        'Çıkış yapan araç status plakalar listesinden çıkar ve boş yer artar.'
        c = client(2)
        enter(c, 'AB12', '2024-01-01T10:00')
        leave(c, 'AB12', '2024-01-01T10:30')
        self.assertEqual(c.get('/status').json(),
                         {'capacity': 2, 'occupied': 0, 'free': 2, 'plates': []})


class VisitTests(unittest.TestCase):
    def test_visits_unknown_404(self):
        'GET /vehicles/XX99/visits hiç gelmemiş araçta 404 ve tam olarak {"detail": "unknown vehicle"} döndürmeli.'
        r = client().get('/vehicles/XX99/visits')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json(), {'detail': 'unknown vehicle'})

    def test_visits_invalid_plate_path_404(self):
        'Yoldaki geçersiz plaka ziyaret yoksa 404 unknown vehicle ile sonuçlanır.'
        c = client()
        for plate in ['A', '34-ABC']:
            r = c.get('/vehicles/' + plate + '/visits')
            self.assertEqual(r.status_code, 404)
            self.assertEqual(r.json(), {'detail': 'unknown vehicle'})

    def test_visits_open_visit_nulls(self):
        'GET /vehicles/AB12/visits, içerideki ziyareti {"id","plate","entry_time","exit_time","minutes","fee"} alanlarıyla; exit_time, minutes, fee null olarak 200 döndürmeli.'
        c = client()
        enter(c, 'AB12', '2024-01-01T10:00')
        r = c.get('/vehicles/AB12/visits')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), [{'id': 1, 'plate': 'AB12', 'entry_time': '2024-01-01T10:00',
                                     'exit_time': None, 'minutes': None, 'fee': None}])

    def test_visits_entry_order(self):
        'GET /vehicles/AB12/visits tüm ziyaretleri giriş sırasıyla (id alanı 1,2 ...; entry_time "YYYY-MM-DDTHH:MM") listelemeli; kapalı ve açık ziyaret birlikte olmalı.'
        c = client()
        enter(c, 'AB12', '2024-01-01T10:00')
        leave(c, 'AB12', '2024-01-01T10:30')
        enter(c, 'AB12', '2024-01-01T12:00')
        visits = c.get('/vehicles/AB12/visits').json()
        self.assertEqual([v['id'] for v in visits], [1, 2])
        self.assertEqual(visits[0]['entry_time'], '2024-01-01T10:00')
        self.assertEqual(visits[1]['entry_time'], '2024-01-01T12:00')
        self.assertIsNone(visits[1]['exit_time'])

    def test_visits_closed_fields(self):
        'GET /vehicles/AB12/visits kapalı ziyareti {"id","plate","entry_time","exit_time","minutes","fee"} alanlarıyla, zamanlar "YYYY-MM-DDTHH:MM" biçiminde ve tam sayı minutes/fee ile döndürmeli.'
        c = client()
        enter(c, 'AB12', '2024-01-01T10:00')
        leave(c, 'AB12', '2024-01-01T12:00')
        visit = c.get('/vehicles/AB12/visits').json()[0]
        self.assertEqual(visit, {'id': 1, 'plate': 'AB12', 'entry_time': '2024-01-01T10:00',
                                 'exit_time': '2024-01-01T12:00', 'minutes': 120, 'fee': 80})

    def test_visits_only_that_vehicle(self):
        'GET /vehicles/AB12/visits yalnızca plate alanı "AB12" olan ziyaretleri listelemeli; başka araçların ziyaretleri dahil edilmemeli.'
        c = client()
        enter(c, 'AB12', '2024-01-01T10:00')
        enter(c, 'CD34', '2024-01-01T10:00')
        visits = c.get('/vehicles/AB12/visits').json()
        self.assertEqual(len(visits), 1)
        self.assertEqual(visits[0]['plate'], 'AB12')

    def test_visits_plate_normalized_in_path(self):
        'Yoldaki plaka büyük harfe çevrilip boşluklar atılarak normalize edilmeli: /vehicles/34%20abc%2012/visits ve /vehicles/34abc12/visits aynı aracı (plate "34ABC12") bulmalı, ikisi de 200 dönmeli.'
        c = client()
        enter(c, '34 abc 12', '2024-01-01T10:00')
        by_spaces = c.get('/vehicles/34%20abc%2012/visits')
        self.assertEqual(by_spaces.status_code, 200)
        self.assertEqual(by_spaces.json()[0]['plate'], '34ABC12')
        self.assertEqual(len(c.get('/vehicles/34abc12/visits').json()), 1)


if __name__ == '__main__':
    unittest.main()
