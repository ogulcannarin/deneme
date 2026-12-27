import unittest
import uuid

from fastapi.testclient import TestClient

from yol_arkadasi_api import app


def _tag():
    return uuid.uuid4().hex


def _make_trip(client, seats=3, departure=None, arrival=None):
    tag = _tag()
    body = {
        'driver': 'surucu-' + tag,
        'departure': departure if departure is not None else 'Ankara ' + tag + ' Kizilay',
        'arrival': arrival if arrival is not None else 'Izmir ' + tag,
        'seats': seats,
    }
    response = client.post('/trips', json=body)
    return body, response


def _find_trip(client, trip):
    response = client.get('/trips', params={'departure': trip['departure']})
    for item in response.json():
        if item['id'] == trip['id']:
            return item
    return None


class CreateTripTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_create_trip_returns_201_with_free_seats_equal_to_seats(self):
        'POST /trips with JSON keys departure, arrival, driver, seats (seats=3) returns 201 with JSON having integer id, seats, and free_seats; free_seats equals seats (3).'
        body, response = _make_trip(self.client, seats=3)
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data['seats'], 3)
        self.assertEqual(data['free_seats'], 3)
        self.assertIsInstance(data['id'], int)

    def test_create_trip_returns_given_fields(self):
        'POST /trips JSON anahtarlari driver, departure, arrival, seats ile gonderilince yanit ayni driver, departure ve arrival degerlerini bu anahtarlarla dondurur.'
        body, response = _make_trip(self.client, seats=2)
        data = response.json()
        self.assertEqual(data['driver'], body['driver'])
        self.assertEqual(data['departure'], body['departure'])
        self.assertEqual(data['arrival'], body['arrival'])


class ReserveTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_reserve_returns_201_with_trip_id_and_passenger(self):
        'Yolcu koltuk ayirtinca 201 doner; yanitta trip_id yolculugun id si ve passenger yolcu adidir.'
        body, response = _make_trip(self.client, seats=3)
        trip = response.json()
        passenger = 'yolcu-' + _tag()
        res = self.client.post('/trips/%d/reservations' % trip['id'], json={'passenger': passenger})
        self.assertEqual(res.status_code, 201)
        data = res.json()
        self.assertEqual(data['trip_id'], trip['id'])
        self.assertEqual(data['passenger'], passenger)

    def test_reserve_decreases_free_seats_by_one(self):
        'Bir koltuk ayirtilinca yolculugun free_seats degeri 3 iken 2 olur.'
        body, response = _make_trip(self.client, seats=3)
        trip = response.json()
        self.client.post('/trips/%d/reservations' % trip['id'], json={'passenger': 'yolcu-' + _tag()})
        item = _find_trip(self.client, trip)
        self.assertEqual(item['free_seats'], 2)

    def test_each_passenger_reservation_lowers_free_seats(self):
        'Iki farkli yolcu koltuk ayirtinca 3 koltuklu yolculukta free_seats 1 olur.'
        body, response = _make_trip(self.client, seats=3)
        trip = response.json()
        url = '/trips/%d/reservations' % trip['id']
        self.assertEqual(self.client.post(url, json={'passenger': 'a-' + _tag()}).status_code, 201)
        self.assertEqual(self.client.post(url, json={'passenger': 'b-' + _tag()}).status_code, 201)
        item = _find_trip(self.client, trip)
        self.assertEqual(item['free_seats'], 1)

    def test_reserve_is_refused_with_409_when_no_free_seat(self):
        'Bos koltugu kalmayan 1 koltuklu yolculukta ikinci ayirtma 409 verir ve free_seats 0 kalir.'
        body, response = _make_trip(self.client, seats=1)
        trip = response.json()
        url = '/trips/%d/reservations' % trip['id']
        self.assertEqual(self.client.post(url, json={'passenger': 'a-' + _tag()}).status_code, 201)
        second = self.client.post(url, json={'passenger': 'b-' + _tag()})
        self.assertEqual(second.status_code, 409)
        item = _find_trip(self.client, trip)
        self.assertEqual(item['free_seats'], 0)

    def test_last_free_seat_can_be_reserved(self):
        'Iki koltuklu yolculukta iki farkli yolcu da ayirtabilir (son bos koltuk alinabilir) ve free_seats 0 olur.'
        body, response = _make_trip(self.client, seats=2)
        trip = response.json()
        url = '/trips/%d/reservations' % trip['id']
        self.assertEqual(self.client.post(url, json={'passenger': 'a-' + _tag()}).status_code, 201)
        self.assertEqual(self.client.post(url, json={'passenger': 'b-' + _tag()}).status_code, 201)
        item = _find_trip(self.client, trip)
        self.assertEqual(item['free_seats'], 0)

    def test_driver_cannot_reserve_own_trip(self):
        'Surucu kendi yolculugundan koltuk ayirtamaz: 403 doner ve free_seats 3 kalir.'
        body, response = _make_trip(self.client, seats=3)
        trip = response.json()
        res = self.client.post('/trips/%d/reservations' % trip['id'], json={'passenger': body['driver']})
        self.assertEqual(res.status_code, 403)
        item = _find_trip(self.client, trip)
        self.assertEqual(item['free_seats'], 3)

    def test_repeat_reservation_returns_existing_reservation(self):
        'Ayni yolcu ayni yolculugu tekrar ayirtirsa mevcut ayirtmanin id si doner ve free_seats yalnizca bir kez duser (2).'
        body, response = _make_trip(self.client, seats=3)
        trip = response.json()
        url = '/trips/%d/reservations' % trip['id']
        passenger = 'yolcu-' + _tag()
        first = self.client.post(url, json={'passenger': passenger}).json()
        second = self.client.post(url, json={'passenger': passenger}).json()
        self.assertEqual(second['id'], first['id'])
        item = _find_trip(self.client, trip)
        self.assertEqual(item['free_seats'], 2)


class CancelTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def _reserve(self, trip, passenger):
        res = self.client.post('/trips/%d/reservations' % trip['id'], json={'passenger': passenger})
        return res.json()

    def _cancel(self, trip, reservation, passenger):
        url = '/trips/%d/reservations/%d' % (trip['id'], reservation['id'])
        return self.client.request('DELETE', url, json={'passenger': passenger})

    def test_cancel_by_maker_returns_cancelled_true(self):
        'Ayirtmayi yapan yolcu iptal ederse 200 ve govde {cancelled: true} olur.'
        body, response = _make_trip(self.client, seats=3)
        trip = response.json()
        passenger = 'yolcu-' + _tag()
        reservation = self._reserve(trip, passenger)
        res = self._cancel(trip, reservation, passenger)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), {'cancelled': True})

    def test_cancel_releases_seat(self):
        'Iptal edilen ayirtma ile free_seats 2 iken 3 olur.'
        body, response = _make_trip(self.client, seats=3)
        trip = response.json()
        passenger = 'yolcu-' + _tag()
        reservation = self._reserve(trip, passenger)
        self._cancel(trip, reservation, passenger)
        item = _find_trip(self.client, trip)
        self.assertEqual(item['free_seats'], 3)

    def test_cancel_by_other_passenger_is_refused_with_403(self):
        'Ayirtmayi yapmayan yolcu iptal etmeye calisirsa 403 doner ve free_seats 2 kalir.'
        body, response = _make_trip(self.client, seats=3)
        trip = response.json()
        reservation = self._reserve(trip, 'yolcu-a-' + _tag())
        res = self._cancel(trip, reservation, 'yolcu-b-' + _tag())
        self.assertEqual(res.status_code, 403)
        item = _find_trip(self.client, trip)
        self.assertEqual(item['free_seats'], 2)

    def test_released_seat_can_be_taken_again(self):
        'Iptal edilen tek koltuk baska bir yolcu tarafindan ayirtilabilir (201).'
        body, response = _make_trip(self.client, seats=1)
        trip = response.json()
        first_passenger = 'a-' + _tag()
        reservation = self._reserve(trip, first_passenger)
        self._cancel(trip, reservation, first_passenger)
        res = self.client.post('/trips/%d/reservations' % trip['id'], json={'passenger': 'b-' + _tag()})
        self.assertEqual(res.status_code, 201)


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def _ids(self, **params):
        response = self.client.get('/trips', params=params)
        self.assertEqual(response.status_code, 200)
        return [item['id'] for item in response.json()]

    def test_departure_search_matches_part_of_place_name(self):
        'Kalkis aramasi, yer adinin ortasindaki bir parcayi (Ankara <etiket> Kizilay icinde etiket) icerir ve yolculugu dondurur.'
        tag = _tag()
        body, response = _make_trip(self.client, departure='Ankara ' + tag + ' Kizilay')
        trip = response.json()
        self.assertIn(trip['id'], self._ids(departure=tag))

    def test_departure_search_ignores_letter_case(self):
        'Kalkis aramasi buyuk-kucuk harfi yok sayar: etiketin buyuk harfli hali ile de yolculuk bulunur.'
        tag = _tag()
        body, response = _make_trip(self.client, departure='Ankara ' + tag + ' Kizilay')
        trip = response.json()
        self.assertIn(trip['id'], self._ids(departure=tag.upper()))

    def test_arrival_search_matches_part_of_place_name(self):
        'Varis aramasi yer adinin icindeki parcayla eslesir ve yolculugu dondurur.'
        tag = _tag()
        body, response = _make_trip(self.client, arrival='Izmir ' + tag + ' Merkez')
        trip = response.json()
        self.assertIn(trip['id'], self._ids(arrival=tag))

    def test_search_excludes_trip_whose_place_does_not_match(self):
        'Kalkis yeri aramayla eslesmeyen yolculuk sonuclarda yer almaz.'
        tag_a = _tag()
        tag_b = _tag()
        _, response_a = _make_trip(self.client, departure='Ankara ' + tag_a)
        _, response_b = _make_trip(self.client, departure='Bursa ' + tag_b)
        trip_a = response_a.json()
        trip_b = response_b.json()
        ids = self._ids(departure=tag_a)
        self.assertIn(trip_a['id'], ids)
        self.assertNotIn(trip_b['id'], ids)

    def test_search_with_both_texts_needs_both_to_match(self):
        'Hem kalkis hem varis verildiginde yolculuk yalnizca ikisi de eslesirse doner.'
        tag_x = _tag()
        tag_y = _tag()
        tag_z = _tag()
        _, response_a = _make_trip(self.client, departure='Ankara ' + tag_x, arrival='Izmir ' + tag_y)
        _, response_b = _make_trip(self.client, departure='Ankara ' + tag_x, arrival='Bursa ' + tag_z)
        trip_a = response_a.json()
        trip_b = response_b.json()
        ids = self._ids(departure=tag_x, arrival=tag_y)
        self.assertIn(trip_a['id'], ids)
        self.assertNotIn(trip_b['id'], ids)

    def test_search_result_contains_seats_and_free_seats(self):
        'GET /trips with query param departure=<text> returns a JSON list of trips, each with keys id, seats, free_seats; after one reservation on a 3-seat trip, its seats is 3 and free_seats is 2.'
        tag = _tag()
        body, response = _make_trip(self.client, seats=3, departure='Ankara ' + tag)
        trip = response.json()
        self.client.post('/trips/%d/reservations' % trip['id'], json={'passenger': 'yolcu-' + _tag()})
        results = self.client.get('/trips', params={'departure': tag}).json()
        item = [r for r in results if r['id'] == trip['id']][0]
        self.assertEqual(item['seats'], 3)
        self.assertEqual(item['free_seats'], 2)
