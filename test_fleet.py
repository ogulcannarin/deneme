import datetime
import unittest
import uuid
from decimal import Decimal

from fastapi.testclient import TestClient

from fleet_api import create_app
from fleet_registry import VehicleService

KEYS = {'brand', 'model', 'year', 'mileage_km', 'fuel_type', 'transmission', 'body_type', 'price'}


def car(**overrides):
    data = {'brand': 'Toyota', 'model': 'Corolla', 'year': 2020, 'mileage_km': 30000,
            'fuel_type': 'petrol', 'transmission': 'manual', 'body_type': 'sedan',
            'price': Decimal('15000.00')}
    data.update(overrides)
    return data


def rest_car(**overrides):
    data = {'brand': 'Toyota', 'model': 'Corolla', 'year': 2020, 'mileage_km': 30000,
            'fuel_type': 'petrol', 'transmission': 'manual', 'body_type': 'sedan',
            'price': 15000.5}
    data.update(overrides)
    return data


class ServiceCrudTests(unittest.TestCase):
    def setUp(self):
        self.svc = VehicleService(':memory:')

    def test_create_returns_id_and_eight_keys(self):
        '''create int id ve tam 8 anahtar (brand, model, year, mileage_km, fuel_type, transmission, body_type, price) iceren sozluk dondurur; price Decimal('15000.50') olarak esit kalir.'''
        v = self.svc.create(car(price=Decimal('15000.50')))
        self.assertIsInstance(v['id'], int)
        self.assertEqual(set(v.keys()), KEYS | {'id'})
        self.assertEqual(v['price'], Decimal('15000.50'))
        self.assertEqual(v['brand'], 'Toyota')

    def test_get_and_list_return_created_vehicles(self):
        '''get kaydedilen degerleri dondurur; list_vehicles araclari id sirasiyla ve ayni degerlerle listeler.'''
        a = self.svc.create(car(model='Corolla'))
        b = self.svc.create(car(model='Yaris', body_type='hatchback'))
        self.assertEqual(self.svc.get(a['id']), a)
        listed = self.svc.list_vehicles()
        self.assertEqual([v['id'] for v in listed], [a['id'], b['id']])
        self.assertEqual(listed[1]['model'], 'Yaris')

    def test_update_partial_keeps_other_fields(self):
        '''update yalnizca verilen alani degistirir; verilmeyen tum alanlar eski degerini korur (kismi guncelleme).'''
        a = self.svc.create(car())
        u = self.svc.update(a['id'], {'mileage_km': 45000})
        self.assertEqual(u['mileage_km'], 45000)
        for key in KEYS - {'mileage_km'}:
            self.assertEqual(u[key], a[key])

    def test_missing_vehicle_raises_lookup_error(self):
        '''Bilinmeyen id ile get, update ve delete LookupError yukseltir.'''
        with self.assertRaises(LookupError):
            self.svc.get(999)
        with self.assertRaises(LookupError):
            self.svc.update(999, {'mileage_km': 1})
        with self.assertRaises(LookupError):
            self.svc.delete(999)

    def test_delete_is_soft_and_hides_vehicle(self):
        '''delete sonrasi arac get ve list_vehicles sonuclarinda yer almaz; ikinci delete ve update LookupError yukseltir.'''
        a = self.svc.create(car())
        b = self.svc.create(car(model='Yaris'))
        self.assertIsNone(self.svc.delete(a['id']))
        with self.assertRaises(LookupError):
            self.svc.get(a['id'])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles()], [b['id']])
        with self.assertRaises(LookupError):
            self.svc.delete(a['id'])
        with self.assertRaises(LookupError):
            self.svc.update(a['id'], {'mileage_km': 1})

    def test_enum_values_accepted_others_rejected(self):
        '''fuel_type, transmission ve body_type yalnizca izinli kucuk harfli degerleri kabul eder; PETROL, cng, bos metin, None ve bilinmeyen degerler ValueError yukseltir.'''
        for fuel in ('petrol', 'diesel', 'lpg', 'hybrid', 'electric'):
            self.assertEqual(self.svc.create(car(fuel_type=fuel))['fuel_type'], fuel)
        for trans in ('manual', 'automatic'):
            self.assertEqual(self.svc.create(car(transmission=trans))['transmission'], trans)
        for body in ('sedan', 'hatchback', 'suv', 'coupe', 'station_wagon', 'minivan'):
            self.assertEqual(self.svc.create(car(body_type=body))['body_type'], body)
        for bad in ('PETROL', 'cng', '', None):
            with self.assertRaises(ValueError):
                self.svc.create(car(fuel_type=bad))
        with self.assertRaises(ValueError):
            self.svc.create(car(transmission='cvt'))
        with self.assertRaises(ValueError):
            self.svc.create(car(body_type='pickup'))

    def test_invalid_payloads_raise_value_error_and_write_nothing(self):
        '''Eksik veya bilinmeyen anahtar, bos marka, yil 1885 veya 9999, negatif km, ondalik km, fiyat 0 veya negatif, 2 haneden fazla fiyat, float fiyat, metin yil ValueError yukseltir; kayit olusmaz.'''
        missing_brand = {k: v for k, v in car().items() if k != 'brand'}
        bad_cases = [
            missing_brand,
            car(extra='x'),
            car(brand='  '),
            car(model=''),
            car(year=1885),
            car(year=9999),
            car(mileage_km=-1),
            car(mileage_km=1.5),
            car(price=Decimal('0')),
            car(price=Decimal('-1.00')),
            car(price=Decimal('10.001')),
            car(price=10.0),
            car(year='2020'),
        ]
        for data in bad_cases:
            with self.subTest(data=data):
                with self.assertRaises(ValueError):
                    self.svc.create(data)
        self.assertEqual(self.svc.list_vehicles(), [])

    def test_boundary_values_accepted_and_just_outside_rejected(self):
        '''Yil 1886, km 0 ve fiyat 0.01 kabul edilir; yil 1885, km -1, fiyat 0 ve fiyat 0.001 ValueError yukseltir.'''
        self.assertEqual(self.svc.create(car(year=1886))['year'], 1886)
        self.assertEqual(self.svc.create(car(mileage_km=0))['mileage_km'], 0)
        self.assertEqual(self.svc.create(car(price=Decimal('0.01')))['price'], Decimal('0.01'))
        with self.assertRaises(ValueError):
            self.svc.create(car(year=1885))
        with self.assertRaises(ValueError):
            self.svc.create(car(mileage_km=-1))
        with self.assertRaises(ValueError):
            self.svc.create(car(price=Decimal('0')))
        with self.assertRaises(ValueError):
            self.svc.create(car(price=Decimal('0.001')))

    def test_invalid_update_raises_and_keeps_stored_values(self):
        '''Bilinmeyen anahtar, gecersiz fuel_type veya negatif fiyatla update ValueError yukseltir ve saklanan arac eski degerlerini korur.'''
        a = self.svc.create(car())
        for bad in ({'colour': 'red'}, {'fuel_type': 'gas'}, {'price': Decimal('-5')}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    self.svc.update(a['id'], bad)
        self.assertEqual(self.svc.get(a['id']), a)

    def test_price_history_records_creation_and_price_changes(self):
        '''price_history {price: Decimal, changed_at: UTC ISO-8601 metni} listesi; olusturma 1 kayit ekler, ayni fiyat kayit eklemez, fiyat degisimi bir kayit ekler, sira kronolojiktir.'''
        a = self.svc.create(car(price=Decimal('1000.00')))
        self.assertEqual([r['price'] for r in self.svc.price_history(a['id'])], [Decimal('1000.00')])
        self.svc.update(a['id'], {'price': Decimal('1000.00')})
        self.assertEqual(len(self.svc.price_history(a['id'])), 1)
        self.svc.update(a['id'], {'mileage_km': 99})
        self.assertEqual(len(self.svc.price_history(a['id'])), 1)
        self.svc.update(a['id'], {'price': Decimal('1200.00')})
        history = self.svc.price_history(a['id'])
        self.assertEqual([r['price'] for r in history], [Decimal('1000.00'), Decimal('1200.00')])
        for record in history:
            self.assertEqual(set(record.keys()), {'price', 'changed_at'})
            self.assertIsNotNone(datetime.datetime.fromisoformat(record['changed_at']).tzinfo)

    def test_price_history_kept_after_delete(self):
        '''Silinen aracin price_history sonucu silinmeden onceki tum kayitlari {price, changed_at} listesi olarak dondurur.'''
        a = self.svc.create(car(price=Decimal('900.00')))
        self.svc.update(a['id'], {'price': Decimal('800.00')})
        self.svc.delete(a['id'])
        self.assertEqual([r['price'] for r in self.svc.price_history(a['id'])], [Decimal('900.00'), Decimal('800.00')])

    def test_data_survives_new_service_on_same_file(self):
        '''Dosya veritabani ile yeni bir VehicleService olusturulunca onceki veriler okunur ve yeni servis mevcut verileri silmez.'''
        path = '/tmp/fleet_%s.db' % uuid.uuid4().hex
        first = VehicleService(path)
        a = first.create(car(price=Decimal('500.00')))
        first.update(a['id'], {'price': Decimal('450.00')})
        second = VehicleService(path)
        self.assertEqual(second.get(a['id'])['price'], Decimal('450.00'))
        self.assertEqual(len(second.price_history(a['id'])), 2)
        second.create(car(model='Yaris'))
        third = VehicleService(path)
        self.assertEqual(len(third.list_vehicles()), 2)

    def test_constructor_rejects_empty_or_non_str_path(self):
        '''VehicleService bos metin, None veya str olmayan yol icin ValueError yukseltir; ':memory:' kabul edilir.'''
        for bad in ('', None, 5):
            with self.subTest(path=bad):
                with self.assertRaises(ValueError):
                    VehicleService(bad)
        self.assertEqual(VehicleService(':memory:').list_vehicles(), [])

    def test_list_filters_and_pagination(self):
        '''list_vehicles marka ve enum alanlarina tam eslesme filtresi uygular; varsayilan limit 100, limit/offset sayfalama yapar; negatif limit ve gecersiz enum filtresi ValueError yukseltir.'''
        self.svc.create(car(brand='Toyota'))
        second = self.svc.create(car(brand='Fiat', fuel_type='diesel'))
        self.svc.create(car(brand='Toyota', body_type='suv', fuel_type='hybrid'))
        self.assertEqual(len(self.svc.list_vehicles(brand='Toyota')), 2)
        self.assertEqual(len(self.svc.list_vehicles(fuel_type='diesel')), 1)
        self.assertEqual(self.svc.list_vehicles(body_type='suv')[0]['brand'], 'Toyota')
        page = self.svc.list_vehicles(limit=1, offset=1)
        self.assertEqual([v['id'] for v in page], [second['id']])
        with self.assertRaises(ValueError):
            self.svc.list_vehicles(limit=-1)
        with self.assertRaises(ValueError):
            self.svc.list_vehicles(fuel_type='gas')
        for _ in range(105):
            self.svc.create(car())
        self.assertEqual(len(self.svc.list_vehicles()), 100)

    def test_compare_returns_vehicles_in_input_order(self):
        '''compare {vehicles: girdi sirasiyla arac sozlukleri, differing_fields: degerleri farkli olan alanlar (brand, model, year, mileage_km, fuel_type, transmission, body_type, price sirasiyla)} dondurur.'''
        a = self.svc.create(car(price=Decimal('1000.00')))
        b = self.svc.create(car(model='Yaris', year=2018, price=Decimal('1000.00')))
        c = self.svc.create(car(price=Decimal('1000.00')))
        result = self.svc.compare([b['id'], a['id']])
        self.assertEqual(set(result.keys()), {'vehicles', 'differing_fields'})
        self.assertEqual([v['id'] for v in result['vehicles']], [b['id'], a['id']])
        self.assertEqual(result['differing_fields'], ['model', 'year'])
        self.assertEqual(self.svc.compare([a['id'], c['id']])['differing_fields'], [])

    def test_compare_rejects_bad_counts_duplicates_and_unknown_ids(self):
        "compare(ids) icin 2-5 id kabul edilir; 1 veya 6 id ya da tekrar eden id ValueError, bilinmeyen veya silinmis id LookupError verir; sonuc dict'inde 'vehicles' anahtarli liste doner."
        ids = [self.svc.create(car())['id'] for _ in range(6)]
        with self.assertRaises(ValueError):
            self.svc.compare([ids[0]])
        with self.assertRaises(ValueError):
            self.svc.compare(ids)
        with self.assertRaises(ValueError):
            self.svc.compare([ids[0], ids[0]])
        self.assertEqual(len(self.svc.compare(ids[:5])['vehicles']), 5)
        with self.assertRaises(LookupError):
            self.svc.compare([ids[0], 999])
        self.svc.delete(ids[1])
        with self.assertRaises(LookupError):
            self.svc.compare([ids[0], ids[1]])


class ValuationAndSimilarityTests(unittest.TestCase):
    def setUp(self):
        self.svc = VehicleService(':memory:')

    def test_estimate_is_non_negative_and_repeatable(self):
        '''estimate_value negatif olmayan bir deger dondurur ve ayni arac ile ayni current_year icin her cagrida ayni sonucu verir.'''
        a = self.svc.create(car(price=Decimal('15000.00')))
        first = self.svc.estimate_value(a['id'], current_year=2024)
        second = self.svc.estimate_value(a['id'], current_year=2024)
        self.assertGreaterEqual(first, 0)
        self.assertEqual(first, second)

    def test_older_and_higher_mileage_vehicles_estimate_lower(self):
        '''Ayni fiyatli araclarda daha eski uretim yili veya daha yuksek km daha dusuk tahmini deger verir; daha yuksek saklanan fiyat daha yuksek tahmin verir.'''
        newer = self.svc.create(car(year=2023, mileage_km=30000))
        older = self.svc.create(car(year=2010, mileage_km=30000))
        low_km = self.svc.create(car(year=2020, mileage_km=10000))
        high_km = self.svc.create(car(year=2020, mileage_km=200000))
        cheap = self.svc.create(car(year=2020, mileage_km=30000, price=Decimal('5000.00')))
        self.assertLess(self.svc.estimate_value(older['id'], current_year=2024),
                        self.svc.estimate_value(newer['id'], current_year=2024))
        self.assertLess(self.svc.estimate_value(high_km['id'], current_year=2024),
                        self.svc.estimate_value(low_km['id'], current_year=2024))
        self.assertLess(self.svc.estimate_value(cheap['id'], current_year=2024),
                        self.svc.estimate_value(low_km['id'], current_year=2024))

    def test_find_similar_excludes_source_and_deleted_and_respects_limit(self):
        '''find_similar kaynak ve silinmis araci dislar, limit kadar arac dondurur; limit verilmezse en fazla 5 arac doner; limit 0 ValueError, bilinmeyen id LookupError verir.'''
        a = self.svc.create(car())
        close = self.svc.create(car(year=2019, mileage_km=35000))
        other = self.svc.create(car(brand='BMW', model='X5', body_type='suv', fuel_type='electric',
                                    transmission='automatic', year=1990, mileage_km=200000))
        gone = self.svc.create(car())
        self.svc.delete(gone['id'])
        ids = [v['id'] for v in self.svc.find_similar(a['id'], limit=5)]
        self.assertNotIn(a['id'], ids)
        self.assertNotIn(gone['id'], ids)
        self.assertEqual(set(ids), {close['id'], other['id']})
        self.assertEqual(len(self.svc.find_similar(a['id'], limit=1)), 1)
        for _ in range(7):
            self.svc.create(car())
        self.assertEqual(len(self.svc.find_similar(a['id'])), 5)
        with self.assertRaises(ValueError):
            self.svc.find_similar(a['id'], limit=0)
        with self.assertRaises(LookupError):
            self.svc.find_similar(999)

    def test_find_similar_ranks_closest_first(self):
        '''find_similar sonuclarinda ayni marka, kasa, yakit ve vitesli ve yakin yil/km tasiyan arac, farkli araclardan once gelir.'''
        a = self.svc.create(car())
        close = self.svc.create(car(year=2019, mileage_km=35000))
        self.svc.create(car(brand='BMW', model='X5', body_type='suv', fuel_type='electric',
                            transmission='automatic', year=1990, mileage_km=200000))
        result = self.svc.find_similar(a['id'], limit=2)
        self.assertEqual(result[0]['id'], close['id'])


class RestApiTests(unittest.TestCase):
    def test_rest_crud_end_to_end(self):
        'REST: POST /vehicles 201, GET /vehicles/{id} 200, GET /vehicles 200, PUT /vehicles/{id} kismi guncelleme 200, DELETE /vehicles/{id} 204; silinen icin GET ve PUT /vehicles/{id} 404 ve liste bos.'
        client = TestClient(create_app(':memory:'))
        r = client.post('/vehicles', json=rest_car())
        self.assertEqual(r.status_code, 201)
        body = r.json()
        self.assertEqual(set(body.keys()), KEYS | {'id'})
        self.assertEqual(body['price'], 15000.5)
        vid = body['id']
        self.assertEqual(client.get('/vehicles/%d' % vid).status_code, 200)
        self.assertEqual(len(client.get('/vehicles').json()), 1)
        r = client.put('/vehicles/%d' % vid, json={'mileage_km': 45000})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['mileage_km'], 45000)
        self.assertEqual(client.delete('/vehicles/%d' % vid).status_code, 204)
        self.assertEqual(client.get('/vehicles/%d' % vid).status_code, 404)
        self.assertEqual(client.put('/vehicles/%d' % vid, json={'mileage_km': 1}).status_code, 404)
        self.assertEqual(client.get('/vehicles').json(), [])

    def test_rest_invalid_input_gives_422(self):
        "POST /vehicles icin izinsiz fuel_type 'gas', eksik 'brand', year 1885, price 0 ve 2 ondalik haneden fazla price (10.001) HTTP 422 doner, kayit olusmaz; GET /vehicles/9999 404 doner."
        client = TestClient(create_app(':memory:'))
        missing = {k: v for k, v in rest_car().items() if k != 'brand'}
        for bad in (rest_car(fuel_type='gas'), missing, rest_car(year=1885),
                    rest_car(price=0), rest_car(price=10.001)):
            with self.subTest(bad=bad):
                self.assertEqual(client.post('/vehicles', json=bad).status_code, 422)
        self.assertEqual(client.get('/vehicles').json(), [])
        self.assertEqual(client.get('/vehicles/9999').status_code, 404)

    def test_rest_docs_and_openapi_available(self):
        "GET /docs ve GET /openapi.json HTTP 200 doner; /openapi.json cevabinda 'paths' anahtari altinda '/vehicles' yolu bulunur."
        client = TestClient(create_app(':memory:'))
        self.assertEqual(client.get('/docs').status_code, 200)
        r = client.get('/openapi.json')
        self.assertEqual(r.status_code, 200)
        self.assertIn('/vehicles', r.json()['paths'])

    def test_rest_valuation_endpoint_returns_non_negative_value(self):
        '''GET /vehicles/{id}/value HTTP 200 ile value anahtarli, negatif olmayan sayisal bir tahmin doner.'''
        client = TestClient(create_app(':memory:'))
        vid = client.post('/vehicles', json=rest_car()).json()['id']
        r = client.get('/vehicles/%d/value' % vid)
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(r.json()['value'], 0)

    def test_rest_data_persists_across_apps_on_same_file(self):
        "Ayni dosya yolu ile create_app yeniden cagrildiginda POST /vehicles ile olusan kayit GET /vehicles/{id} ile 200 doner ve price degeri ayni kalir (JSON'da sayi olarak)."
        path = '/tmp/fleet_api_%s.db' % uuid.uuid4().hex
        first = TestClient(create_app(path))
        vid = first.post('/vehicles', json=rest_car()).json()['id']
        second = TestClient(create_app(path))
        r = second.get('/vehicles/%d' % vid)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['price'], 15000.5)


if __name__ == '__main__':
    unittest.main()
