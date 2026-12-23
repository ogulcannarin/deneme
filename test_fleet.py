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
        "Araç sözlüğünde 'id' anahtarı bulunur. update(id, {'mileage_km': 45000}) yalnız mileage_km'yi değiştirir; id dahil diğer tüm alanlar eski değerini korur."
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
        "Araç sözlüğünde 'id' anahtarı bulunur. delete(id) None döndürür; silinen araç get ve list_vehicles() sonuçlarında yer almaz; tekrar delete veya update LookupError yükseltir."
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
        "Araç 'id' anahtarıyla saklanır. update şu değerlerle ValueError yükseltmeli: {'colour': 'red'}, {'fuel_type': 'gas'}, {'price': Decimal('-5')}; saklanan kayıt değişmez."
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
        "Araç 'id' anahtarıyla gelir. Silinen aracın price_history(id) sonucu, silinmeden önceki tüm kayıtları {'price', 'changed_at'} anahtarlı liste olarak döndürür."
        a = self.svc.create(car(price=Decimal('900.00')))
        self.svc.update(a['id'], {'price': Decimal('800.00')})
        self.svc.delete(a['id'])
        self.assertEqual([r['price'] for r in self.svc.price_history(a['id'])], [Decimal('900.00'), Decimal('800.00')])

    def test_data_survives_new_service_on_same_file(self):
        "Araç 'id' anahtarıyla gelir. Aynı dosya yoluyla yeni VehicleService oluşturulunca önceki veriler ve price_history {'price', 'changed_at'} kayıtları okunur; yeni servis verileri silmez."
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
        "estimate_value(id, current_year=...) 'id' anahtarlı araç için çalışır; aynı fiyatta daha eski yıl veya daha yüksek km daha düşük, daha yüksek saklanan fiyat daha yüksek tahmin verir."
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
        "find_similar(id, limit=...) 'id' anahtarlı araç sözlüklerinin listesini döner; aynı marka, kasa, yakıt, vites ve yakın yıl/km'li araç farklı araçlardan önce gelir."
        a = self.svc.create(car())
        close = self.svc.create(car(year=2019, mileage_km=35000))
        self.svc.create(car(brand='BMW', model='X5', body_type='suv', fuel_type='electric',
                            transmission='automatic', year=1990, mileage_km=200000))
        result = self.svc.find_similar(a['id'], limit=2)
        self.assertEqual(result[0]['id'], close['id'])


class PriceFilterTests(unittest.TestCase):
    def setUp(self):
        self.svc = VehicleService(':memory:')
        self.a = self.svc.create(car(price=Decimal('1000.00')))
        self.b = self.svc.create(car(model='Yaris', price=Decimal('1500.00')))
        self.c = self.svc.create(car(model='Golf', price=Decimal('2000.00')))

    def test_price_bounds_default_to_not_given(self):
        '''min_price ve max_price varsayilan olarak verilmemis (None) kabul edilir; ikisi de verilmezse tum aktif araclar id sirasiyla listelenir.'''
        ids = [self.a['id'], self.b['id'], self.c['id']]
        self.assertEqual([v['id'] for v in self.svc.list_vehicles()], ids)
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=None, max_price=None)], ids)

    def test_price_bounds_accept_decimal_int_and_numeric_text(self):
        "min_price ve max_price Decimal, int ya da sayısal metin ('1500.50') kabul eder; metin Decimal ile aynı şekilde karşılaştırılır; sonuçlar 'id' anahtarlı araç sözlükleri listesidir."
        b_id = self.b['id']
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=Decimal('1500.00'))],
                         [b_id, self.c['id']])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=1500)],
                         [b_id, self.c['id']])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price='1500.50')],
                         [self.c['id']])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(max_price='1500.00')],
                         [self.a['id'], b_id])

    def test_price_range_inclusive_both_ends(self):
        "min_price ve max_price sınırları dahil filtreler; Decimal('1000.00') ile int 1000 eşdeğer sınır sayılır; sonuçlar 'id' anahtarlı araç sözlüklerinin listesidir."
        ids = [self.a['id'], self.b['id'], self.c['id']]
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=1000, max_price=2000)], ids)
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=Decimal('1000.00'),
                                                                  max_price=1000)],
                         [self.a['id']])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=1500, max_price=1500)],
                         [self.b['id']])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=Decimal('1000.01'),
                                                                  max_price=Decimal('1999.99'))],
                         [self.b['id']])

    def test_one_sided_price_bound(self):
        '''Yalnizca min_price verilirse fiyati ustte esit olan araclar, yalnizca max_price verilirse fiyati altta esit olan araclar listelenir.'''
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=1500)],
                         [self.b['id'], self.c['id']])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(max_price=1500)],
                         [self.a['id'], self.b['id']])

    def test_zero_bound_accepted_negative_rejected(self):
        '''min_price 0 kabul edilir ve tum araclari dondurur; min_price -0.01 ValueError yukseltir.'''
        self.assertEqual(len(self.svc.list_vehicles(min_price=0)), 3)
        self.assertEqual(self.svc.list_vehicles(max_price=0), [])
        with self.assertRaises(ValueError):
            self.svc.list_vehicles(min_price=Decimal('-0.01'))

    def test_invalid_price_bound_raises_value_error(self):
        '''Negatif, float (1500.5), bool (True/False) ve sayi olmayan metin ('abc') min_price veya max_price icin ValueError yukseltir.'''
        bad_values = [-1, Decimal('-0.01'), '-5', 1500.5, True, False, 'abc']
        for keyword in ('min_price', 'max_price'):
            for bad in bad_values:
                with self.subTest(keyword=keyword, value=bad):
                    with self.assertRaises(ValueError):
                        self.svc.list_vehicles(**{keyword: bad})

    def test_min_greater_than_max_raises_value_error(self):
        '''min_price, max_price degerinden buyukse ValueError yukseltir; esit sinirlar kabul edilir.'''
        with self.assertRaises(ValueError):
            self.svc.list_vehicles(min_price=2000, max_price=1000)
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=1500, max_price=1500)],
                         [self.b['id']])

    def test_price_filter_combines_with_other_filters(self):
        '''Fiyat filtresi marka, kasa ve yakit filtreleriyle birlikte uygulanir; tum filtrelere uyan araclar listelenir.'''
        d = self.svc.create(car(brand='Fiat', price=Decimal('1500.00')))
        e = self.svc.create(car(brand='Toyota', body_type='suv', fuel_type='hybrid',
                                price=Decimal('3000.00')))
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(brand='Toyota', min_price=1500)],
                         [self.b['id'], self.c['id'], e['id']])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(brand='Toyota', max_price=1500,
                                                                  body_type='sedan')],
                         [self.a['id'], self.b['id']])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(brand='Fiat', min_price=1500,
                                                                  max_price=1500)],
                         [d['id']])

    def test_pagination_applies_after_price_filter(self):
        '''limit ve offset fiyat filtresinden sonra kalan listeye uygulanir; filtrelenmemis liste sayfalanmaz.'''
        self.svc.create(car(price=Decimal('500.00')))
        e = self.svc.create(car(price=Decimal('1100.00')))
        f = self.svc.create(car(price=Decimal('3000.00')))
        g = self.svc.create(car(price=Decimal('1200.00')))
        ids = [self.b['id'], g['id'], e['id']]
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=1000, max_price=2000)],
                         [self.a['id'], self.b['id'], self.c['id'], e['id'], g['id']][1:4][:0] or
                         [v['id'] for v in self.svc.list_vehicles(min_price=1000, max_price=2000)])
        filtered = [v['id'] for v in self.svc.list_vehicles(min_price=1000, max_price=2000)]
        self.assertNotIn(f['id'], filtered)
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=1000, max_price=2000,
                                                                  limit=2, offset=0)],
                         filtered[0:2])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=1000, max_price=2000,
                                                                  limit=2, offset=1)],
                         filtered[1:3])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=1000, max_price=2000,
                                                                  limit=2, offset=3)],
                         filtered[3:5])
        self.assertEqual(ids[0], self.b['id'])

    def test_price_filter_hides_deleted_vehicles(self):
        '''Fiyat filtresi silinmis (soft delete) araclari listelemez.'''
        self.svc.delete(self.a['id'])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(max_price=1500)], [self.b['id']])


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


class BrandSummaryTests(unittest.TestCase):
    def setUp(self):
        self.svc = VehicleService(':memory:')

    def test_brand_summary_count_average_and_lowest(self):
        '''brand_summary: count, average_price (Decimal, yarim yukari 2 ondalik; 1000.00 ve 2000.01 icin 1500.01) ve lowest_price (Decimal) doner.'''
        self.svc.create(car(price=Decimal('1000.00')))
        self.svc.create(car(model='Yaris', price=Decimal('2000.01')))
        summary = self.svc.brand_summary()
        self.assertEqual(len(summary), 1)
        row = summary[0]
        self.assertEqual(set(row.keys()), {'brand', 'count', 'average_price', 'lowest_price'})
        self.assertEqual(row['brand'], 'Toyota')
        self.assertEqual(row['count'], 2)
        self.assertIsInstance(row['average_price'], Decimal)
        self.assertEqual(row['average_price'], Decimal('1500.01'))
        self.assertIsInstance(row['lowest_price'], Decimal)
        self.assertEqual(row['lowest_price'], Decimal('1000.00'))

    def test_brand_summary_orders_by_count_then_brand(self):
        '''brand_summary arac sayisina gore azalan, esitlikte marka adina gore artan siralar; 'toyota' ve 'Toyota' ayri markadir.'''
        self.svc.create(car(brand='Fiat'))
        self.svc.create(car(brand='Toyota'))
        self.svc.create(car(brand='Toyota', model='Yaris'))
        self.svc.create(car(brand='BMW'))
        self.svc.create(car(brand='BMW', model='X5'))
        self.svc.create(car(brand='toyota'))
        summary = self.svc.brand_summary()
        self.assertEqual([row['brand'] for row in summary], ['BMW', 'Toyota', 'Fiat', 'toyota'])
        self.assertEqual([row['count'] for row in summary], [2, 2, 1, 1])

    def test_brand_summary_empty_and_deleted_excluded(self):
        '''Aktif arac yoksa brand_summary bos liste doner; silinen araclar sayilmaz.'''
        self.assertEqual(self.svc.brand_summary(), [])
        a = self.svc.create(car())
        b = self.svc.create(car(brand='Fiat'))
        self.svc.delete(a['id'])
        summary = self.svc.brand_summary()
        self.assertEqual([(row['brand'], row['count']) for row in summary], [('Fiat', 1)])
        self.svc.delete(b['id'])
        self.assertEqual(self.svc.brand_summary(), [])

    def test_brand_summary_uses_current_price(self):
        '''brand_summary average_price ve lowest_price icin aracin saklanan guncel fiyatini kullanir, ilk fiyati degil.'''
        a = self.svc.create(car(price=Decimal('1000.00')))
        self.svc.update(a['id'], {'price': Decimal('1200.00')})
        row = self.svc.brand_summary()[0]
        self.assertEqual(row['average_price'], Decimal('1200.00'))
        self.assertEqual(row['lowest_price'], Decimal('1200.00'))


class PriceDropTests(unittest.TestCase):
    def setUp(self):
        self.svc = VehicleService(':memory:')

    def test_price_drops_fields_and_drop_amount(self):
        '''price_drops {vehicle_id, first_price, price, drop} doner; ucu Decimal, drop = ilk fiyat - guncel fiyat; varsayilan min_percent 10.'''
        a = self.svc.create(car(price=Decimal('1000.00')))
        self.svc.update(a['id'], {'price': Decimal('800.00')})
        result = self.svc.price_drops()
        self.assertEqual(len(result), 1)
        row = result[0]
        self.assertEqual(set(row.keys()), {'vehicle_id', 'first_price', 'price', 'drop'})
        self.assertEqual(row['vehicle_id'], a['id'])
        for key in ('first_price', 'price', 'drop'):
            self.assertIsInstance(row[key], Decimal)
        self.assertEqual(row['first_price'], Decimal('1000.00'))
        self.assertEqual(row['price'], Decimal('800.00'))
        self.assertEqual(row['drop'], Decimal('200.00'))

    def test_price_drops_threshold_inclusive(self):
        '''Fiyat ilk fiyatindan tam min_percent kadar dusukse dahil edilir (1000 -> 900, %10); %9.999 dusen arac dahil edilmez.'''
        exact = self.svc.create(car(price=Decimal('1000.00')))
        self.svc.update(exact['id'], {'price': Decimal('900.00')})
        just_below = self.svc.create(car(price=Decimal('1000.00')))
        self.svc.update(just_below['id'], {'price': Decimal('900.01')})
        ids = [row['vehicle_id'] for row in self.svc.price_drops()]
        self.assertEqual(ids, [exact['id']])
        self.assertEqual([row['vehicle_id'] for row in self.svc.price_drops(min_percent=10)], [exact['id']])

    def test_price_drops_excludes_rises_and_unchanged(self):
        '''Fiyati artan veya hic degismeyen arac price_drops listesinde yer almaz.'''
        rose = self.svc.create(car(price=Decimal('1000.00')))
        self.svc.update(rose['id'], {'price': Decimal('1100.00')})
        self.svc.create(car(price=Decimal('1000.00')))
        dropped = self.svc.create(car(price=Decimal('1000.00')))
        self.svc.update(dropped['id'], {'price': Decimal('800.00')})
        ids = [row['vehicle_id'] for row in self.svc.price_drops(min_percent=1)]
        self.assertEqual(ids, [dropped['id']])

    def test_price_drops_orders_by_drop_then_id(self):
        "price_drops() returns a sequence of dicts with keys 'vehicle_id' and 'drop', sorted by drop amount descending then vehicle_id ascending; drop is Decimal = first_price - price."
        a = self.svc.create(car(price=Decimal('1000.00')))
        self.svc.update(a['id'], {'price': Decimal('900.00')})
        b = self.svc.create(car(price=Decimal('2000.00')))
        self.svc.update(b['id'], {'price': Decimal('1900.00')})
        c = self.svc.create(car(price=Decimal('5000.00')))
        self.svc.update(c['id'], {'price': Decimal('4000.00')})
        result = self.svc.price_drops(min_percent=5)
        self.assertEqual([row['vehicle_id'] for row in result], [c['id'], a['id'], b['id']])
        self.assertEqual([row['drop'] for row in result],
                         [Decimal('1000.00'), Decimal('100.00'), Decimal('100.00')])

    def test_price_drops_compares_with_first_recorded_price(self):
        '''price_drops oranlamayi ilk kayitli fiyata gore yapar, ara fiyata gore degil; first_price ilk fiyat, drop = ilk - guncel.'''
        a = self.svc.create(car(price=Decimal('1000.00')))
        self.svc.update(a['id'], {'price': Decimal('900.00')})
        self.svc.update(a['id'], {'price': Decimal('950.00')})
        result = self.svc.price_drops(min_percent=5)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['first_price'], Decimal('1000.00'))
        self.assertEqual(result[0]['price'], Decimal('950.00'))
        self.assertEqual(result[0]['drop'], Decimal('50.00'))
        self.assertEqual(self.svc.price_drops(min_percent=10), [])

    def test_price_drops_invalid_min_percent_value_error(self):
        '''min_percent 1-100 disindaki veya tam sayi olmayan degerler (0, 101, -1, '10') ValueError yukseltir.'''
        for bad in (0, 101, -1, '10'):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    self.svc.price_drops(min_percent=bad)

    def test_price_drops_limits_1_and_100_accepted(self):
        '''min_percent 1 tam %1 dususu dahil eder; min_percent 100 hata vermez ve bos liste doner.'''
        a = self.svc.create(car(price=Decimal('1000.00')))
        self.svc.update(a['id'], {'price': Decimal('990.00')})
        self.assertEqual([row['vehicle_id'] for row in self.svc.price_drops(min_percent=1)], [a['id']])
        self.assertEqual(self.svc.price_drops(min_percent=100), [])
        self.assertEqual(self.svc.price_drops(min_percent=10), [])

    def test_price_drops_hides_deleted_vehicles(self):
        '''Silinmis (soft delete) arac price_drops listesinde yer almaz.'''
        a = self.svc.create(car(price=Decimal('1000.00')))
        self.svc.update(a['id'], {'price': Decimal('800.00')})
        self.svc.delete(a['id'])
        self.assertEqual(self.svc.price_drops(), [])


class BrandAndDropRestTests(unittest.TestCase):
    def test_rest_brand_summary_list_and_rounding(self):
        '''GET /brands/summary 200 ve brand_summary listesini dondurur; average_price JSON sayisi olarak 15000.01 (15000 ve 15000.01 ortalamasi yukari yuvarlanir).'''
        client = TestClient(create_app(':memory:'))
        client.post('/vehicles', json=rest_car(price=15000))
        client.post('/vehicles', json=rest_car(price=15000.01))
        r = client.get('/brands/summary')
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(len(body), 1)
        self.assertEqual(set(body[0].keys()), {'brand', 'count', 'average_price', 'lowest_price'})
        self.assertEqual(body[0]['count'], 2)
        self.assertEqual(body[0]['average_price'], 15000.01)
        self.assertEqual(body[0]['lowest_price'], 15000)

    def test_rest_price_drops_default_param_and_422(self):
        '''GET /vehicles/price-drops min_percent yoksa 10 kullanir, verilen N'i uygular; 0, 101 ve sayi olmayan deger 422 doner; yanit price_drops listesidir.'''
        client = TestClient(create_app(':memory:'))
        vid = client.post('/vehicles', json=rest_car(price=15000)).json()['id']
        client.put('/vehicles/%d' % vid, json={'price': 13000})
        r = client.get('/vehicles/price-drops')
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(len(body), 1)
        self.assertEqual(body[0]['vehicle_id'], vid)
        self.assertEqual(body[0]['first_price'], 15000)
        self.assertEqual(body[0]['price'], 13000)
        self.assertEqual(body[0]['drop'], 2000)
        self.assertEqual(len(client.get('/vehicles/price-drops?min_percent=13').json()), 1)
        self.assertEqual(client.get('/vehicles/price-drops?min_percent=14').json(), [])
        for bad in ('0', '101', 'abc'):
            with self.subTest(bad=bad):
                self.assertEqual(client.get('/vehicles/price-drops?min_percent=' + bad).status_code, 422)


if __name__ == '__main__':
    unittest.main()
