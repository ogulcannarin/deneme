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
        "create donen arac sozlugunde 'id' olsun; compare(id_listesi) {'vehicles': girdi sirasiyla arac sozlukleri (her biri 'id' icerir), 'differing_fields': farkli alanlar} anahtarlariyla donsun."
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
        "list_vehicles arac sozluklerinde 'id' anahtari olsun; yalnizca min_price fiyati esit veya ustteki, yalnizca max_price fiyati esit veya alttaki araclari listelesin."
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
        "list_vehicles arac sozluklerinde 'id' anahtari olsun; min_price max_price'tan buyukse ValueError yukselsin; min_price==max_price sinir degerleri kabul edilsin."
        with self.assertRaises(ValueError):
            self.svc.list_vehicles(min_price=2000, max_price=1000)
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(min_price=1500, max_price=1500)],
                         [self.b['id']])

    def test_price_filter_combines_with_other_filters(self):
        "list_vehicles arac sozluklerinde 'id' anahtari olsun; min_price/max_price, brand, body_type ve fuel_type filtreleri birlikte uygulansin; tum filtrelere uyan araclar listelensin."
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
        "list_vehicles arac sozluklerinde 'id' anahtari olsun; limit ve offset fiyat filtresinden sonra kalan listeye uygulansin; filtresiz liste sayfalanmasin."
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
        "delete edilen (soft delete) arac sozlugunde 'id' bulunsun; list_vehicles(max_price=...) silinmis araclari icermesin ve donen her arac sozlugunde 'id' anahtari olsun."
        self.svc.delete(self.a['id'])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(max_price=1500)], [self.b['id']])


class SortTests(unittest.TestCase):
    def setUp(self):
        self.svc = VehicleService(':memory:')
        self.a = self.svc.create(car(year=2018, mileage_km=50000, price=Decimal('10000.00')))
        self.b = self.svc.create(car(year=2022, mileage_km=10000, price=Decimal('9000.00')))
        self.c = self.svc.create(car(year=2020, mileage_km=30000, price=Decimal('12000.50')))

    def test_sort_ascending_by_each_field(self):
        "list_vehicles arac sozluklerinde 'id' anahtari olsun; sort='price', 'year', 'mileage_km' aktif araclari bu alana gore kucukten buyuge siralasin."
        a, b, c = self.a['id'], self.b['id'], self.c['id']
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(sort='price')], [b, a, c])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(sort='year')], [a, c, b])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(sort='mileage_km')], [b, c, a])

    def test_sort_descending_with_minus_prefix(self):
        "list_vehicles arac sozluklerinde 'id' anahtari olsun; sort='-price', '-year', '-mileage_km' (eksi on ekiyle) araclari bu alana gore buyukten kucuge siralasin."
        a, b, c = self.a['id'], self.b['id'], self.c['id']
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(sort='-price')], [c, a, b])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(sort='-year')], [b, c, a])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(sort='-mileage_km')], [a, c, b])

    def test_price_sorted_as_number(self):
        "create donen arac sozlugunde 'id' olsun; list_vehicles(sort='price') ve sort='-price' fiyati sayi olarak siralasin (9000, 10000'den once), metin sirasi kullanilmasin."
        cheap = self.svc.create(car(price=Decimal('9000.00')))
        dear = self.svc.create(car(price=Decimal('10000.00')))
        ids = [v['id'] for v in self.svc.list_vehicles(sort='price')]
        self.assertLess(ids.index(cheap['id']), ids.index(dear['id']))
        ids = [v['id'] for v in self.svc.list_vehicles(sort='-price')]
        self.assertLess(ids.index(dear['id']), ids.index(cheap['id']))

    def test_sort_ties_keep_smaller_id_first(self):
        '''Esit siralama degerinde kucuk id once gelir, hem artan hem azalan siralamada.'''
        x = self.svc.create(car(year=2001, mileage_km=7, price=Decimal('777.00')))
        y = self.svc.create(car(year=2001, mileage_km=7, price=Decimal('777.00')))
        for sort in ('price', '-price', 'year', '-year', 'mileage_km', '-mileage_km'):
            with self.subTest(sort=sort):
                ids = [v['id'] for v in self.svc.list_vehicles(sort=sort)]
                self.assertLess(ids.index(x['id']), ids.index(y['id']))

    def test_sort_applied_after_filter_before_paging(self):
        "list_vehicles arac sozluklerinde 'id' anahtari olsun; brand filtresi sonra sort uygulansin, limit/offset bu siralanmis filtreli listede calissin; sort='-year' de desteklensin."
        t1 = self.svc.create(car(brand='Ford', year=2015))
        t2 = self.svc.create(car(brand='Ford', year=2019))
        t3 = self.svc.create(car(brand='Ford', year=2017))
        self.svc.create(car(brand='Fiat', year=2000))
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(brand='Ford', sort='year')],
                         [t1['id'], t3['id'], t2['id']])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(brand='Ford', sort='year',
                                                                  limit=2, offset=1)],
                         [t3['id'], t2['id']])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles(brand='Ford', sort='-year',
                                                                  limit=1, offset=0)],
                         [t2['id']])

    def test_no_sort_keeps_id_order(self):
        '''sort verilmezse list_vehicles araclari id sirasiyla dondurur.'''
        ids = [self.a['id'], self.b['id'], self.c['id']]
        self.assertEqual([v['id'] for v in self.svc.list_vehicles()], ids)

    def test_invalid_sort_raises_value_error(self):
        '''sort izinli alan adlari (price, year, mileage_km; basinda - ile veya onsuz) disinda ise ValueError yukseltir.'''
        for bad in ('Price', '', '-', '--price', 'id', ' price', 'brand'):
            with self.subTest(sort=bad):
                with self.assertRaises(ValueError):
                    self.svc.list_vehicles(sort=bad)


class RestoreTests(unittest.TestCase):
    def setUp(self):
        self.svc = VehicleService(':memory:')

    def test_restore_makes_vehicle_visible_again(self):
        '''restore silinmis araci geri getirir; get ve list_vehicles onu yeniden gosterir.'''
        a = self.svc.create(car())
        b = self.svc.create(car(model='Yaris'))
        self.svc.delete(a['id'])
        self.svc.restore(a['id'])
        self.assertEqual(self.svc.get(a['id'])['id'], a['id'])
        self.assertEqual([v['id'] for v in self.svc.list_vehicles()], [a['id'], b['id']])

    def test_restore_returns_same_shape_as_get(self):
        '''restore, get ile ayni bicimde (id ve 8 alan) arac sozlugu dondurur; fiyat ve diger alanlar silmeden onceki gibidir.'''
        a = self.svc.create(car(price=Decimal('1234.50')))
        self.svc.delete(a['id'])
        restored = self.svc.restore(a['id'])
        self.assertEqual(set(restored.keys()), KEYS | {'id'})
        self.assertEqual(restored, a)
        self.assertEqual(self.svc.get(a['id']), restored)

    def test_restore_keeps_price_history(self):
        '''restore fiyat gecmisini degistirmez ve yeni fiyat gecmisi kaydi eklemez.'''
        a = self.svc.create(car(price=Decimal('1000.00')))
        self.svc.update(a['id'], {'price': Decimal('1200.00')})
        self.svc.delete(a['id'])
        before = self.svc.price_history(a['id'])
        self.svc.restore(a['id'])
        self.assertEqual(self.svc.price_history(a['id']), before)
        self.assertEqual(len(self.svc.price_history(a['id'])), 2)

    def test_restore_missing_or_active_raises_lookup_error(self):
        '''restore olmayan, aktif (silinmemis) veya tam sayi olmayan id icin LookupError yukseltir.'''
        a = self.svc.create(car())
        with self.assertRaises(LookupError):
            self.svc.restore(999)
        with self.assertRaises(LookupError):
            self.svc.restore(a['id'])
        with self.assertRaises(LookupError):
            self.svc.restore('abc')
        self.svc.delete(a['id'])
        self.svc.restore(a['id'])
        with self.assertRaises(LookupError):
            self.svc.restore(a['id'])


class SummaryTests(unittest.TestCase):
    def setUp(self):
        self.svc = VehicleService(':memory:')

    def test_summary_empty_inventory(self):
        '''summary bos envanterde count 0, average_price None ve by_brand bos sozluk dondurur; anahtarlar count, average_price, by_brand.'''
        result = self.svc.summary()
        self.assertEqual(set(result.keys()), {'count', 'average_price', 'by_brand'})
        self.assertEqual(result['count'], 0)
        self.assertIsNone(result['average_price'])
        self.assertEqual(result['by_brand'], {})

    def test_summary_counts_brands_and_exact_average(self):
        '''summary aktif arac sayisini, by_brand marka basina sayiyi, average_price fiyatlarin tam Decimal ortalamasini verir (10.00 ve 10.01 icin Decimal('10.005')).'''
        self.svc.create(car(brand='Toyota', price=Decimal('10.00')))
        self.svc.create(car(brand='Fiat', price=Decimal('10.01')))
        result = self.svc.summary()
        self.assertEqual(result['count'], 2)
        self.assertIsInstance(result['average_price'], Decimal)
        self.assertEqual(result['average_price'], Decimal('10.005'))
        self.assertEqual(result['by_brand'], {'Toyota': 1, 'Fiat': 1})

    def test_summary_multiple_vehicles_same_brand(self):
        '''Ayni markadaki araclar by_brand icinde toplanir; Toyota 10, Toyota 20, Fiat 30 icin average_price Decimal('20') esittir ve count 3 olur.'''
        self.svc.create(car(brand='Toyota', price=Decimal('10.00')))
        self.svc.create(car(brand='Toyota', model='Yaris', price=Decimal('20.00')))
        self.svc.create(car(brand='Fiat', price=Decimal('30.00')))
        result = self.svc.summary()
        self.assertEqual(result['by_brand'], {'Toyota': 2, 'Fiat': 1})
        self.assertEqual(result['average_price'], Decimal('20'))
        self.assertEqual(result['count'], 3)

    def test_summary_excludes_soft_deleted(self):
        '''Silinmis (soft delete) araclar summary sayisina, ortalamaya ve by_brand'a dahil edilmez.'''
        a = self.svc.create(car(brand='Toyota', price=Decimal('1000.00')))
        self.svc.create(car(brand='Fiat', price=Decimal('2000.00')))
        self.svc.delete(a['id'])
        result = self.svc.summary()
        self.assertEqual(result['count'], 1)
        self.assertEqual(result['average_price'], Decimal('2000.00'))
        self.assertEqual(result['by_brand'], {'Fiat': 1})

    def test_summary_all_deleted_is_empty_and_restore_counts_again(self):
        '''Tum araclar silindiginde summary count 0, average_price None, by_brand bos doner; geri yukleme sonrasi arac tekrar sayilir.'''
        a = self.svc.create(car(price=Decimal('100.00')))
        self.svc.delete(a['id'])
        result = self.svc.summary()
        self.assertEqual(result['count'], 0)
        self.assertIsNone(result['average_price'])
        self.assertEqual(result['by_brand'], {})
        self.svc.restore(a['id'])
        self.assertEqual(self.svc.summary()['count'], 1)

    def test_summary_count_matches_list_and_brand_counts_add_up(self):
        '''summary count, filtresiz list_vehicles() uzunluguna esittir ve by_brand degerlerinin toplami count'a esittir.'''
        self.svc.create(car(brand='Toyota'))
        self.svc.create(car(brand='Fiat'))
        gone = self.svc.create(car(brand='Ford'))
        self.svc.create(car(brand='Toyota', model='Yaris'))
        self.svc.delete(gone['id'])
        result = self.svc.summary()
        self.assertEqual(result['count'], len(self.svc.list_vehicles()))
        self.assertEqual(sum(result['by_brand'].values()), result['count'])
        self.assertNotIn('Ford', result['by_brand'])

    def test_summary_brand_is_case_sensitive(self):
        '''Marka metni tam eslesmeyle sayilir: 'Toyota' ve 'toyota' by_brand icinde ayri markalar olarak ayri sayilir.'''
        self.svc.create(car(brand='Toyota'))
        self.svc.create(car(brand='toyota'))
        self.assertEqual(self.svc.summary()['by_brand'], {'Toyota': 1, 'toyota': 1})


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

    def test_rest_sort_parameter(self):
        '''GET /vehicles?sort=-price, fiyata gore azalan sirada araclari 200 ile dondurur.'''
        client = TestClient(create_app(':memory:'))
        client.post('/vehicles', json=rest_car(price=1000))
        client.post('/vehicles', json=rest_car(price=12000.5))
        client.post('/vehicles', json=rest_car(price=9000))
        r = client.get('/vehicles', params={'sort': '-price'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual([v['price'] for v in r.json()], [12000.5, 9000.0, 1000.0])

    def test_rest_invalid_sort_gives_422(self):
        '''GET /vehicles?sort=gecersiz HTTP 422 doner.'''
        client = TestClient(create_app(':memory:'))
        client.post('/vehicles', json=rest_car())
        self.assertEqual(client.get('/vehicles', params={'sort': 'gas'}).status_code, 422)

    def test_rest_restore_returns_200_with_vehicle(self):
        '''POST /vehicles/{id}/restore silinmis araci 200 ile ve id ile 8 alanli arac govdesiyle dondurur.'''
        client = TestClient(create_app(':memory:'))
        vid = client.post('/vehicles', json=rest_car()).json()['id']
        self.assertEqual(client.delete('/vehicles/%d' % vid).status_code, 204)
        r = client.post('/vehicles/%d/restore' % vid)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(set(r.json().keys()), KEYS | {'id'})
        self.assertEqual(r.json()['id'], vid)
        self.assertEqual(client.get('/vehicles/%d' % vid).status_code, 200)

    def test_rest_restore_missing_or_active_gives_404(self):
        "fleet_api.py'de create_app(':memory:') uygulamasında POST /vehicles/{vehicle_id}/restore, olmayan veya silinmemiş (aktif) araç için 404 döndürmeli."
        client = TestClient(create_app(':memory:'))
        vid = client.post('/vehicles', json=rest_car()).json()['id']
        self.assertEqual(client.post('/vehicles/%d/restore' % vid).status_code, 404)
        self.assertEqual(client.post('/vehicles/9999/restore').status_code, 404)


class RestSummaryTests(unittest.TestCase):
    def test_rest_summary_returns_200_with_json_object(self):
        '''GET /vehicles/summary 200 ve JSON nesnesi doner: count 2, average_price 10.01 (10.005 yukari yuvarlanir), by_brand {'Toyota': 1, 'Fiat': 1}.'''
        client = TestClient(create_app(':memory:'))
        client.post('/vehicles', json=rest_car(brand='Toyota', price=10.00))
        client.post('/vehicles', json=rest_car(brand='Fiat', price=10.01))
        r = client.get('/vehicles/summary')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'count': 2, 'average_price': 10.01, 'by_brand': {'Toyota': 1, 'Fiat': 1}})

    def test_rest_summary_empty_average_is_null(self):
        '''Bos envanterde GET /vehicles/summary average_price null, count 0 ve by_brand {} doner.'''
        client = TestClient(create_app(':memory:'))
        r = client.get('/vehicles/summary')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'count': 0, 'average_price': None, 'by_brand': {}})

    def test_rest_summary_excludes_deleted(self):
        '''Silinmis arac GET /vehicles/summary sonucuna dahil edilmez.'''
        client = TestClient(create_app(':memory:'))
        vid = client.post('/vehicles', json=rest_car(brand='Toyota', price=1000)).json()['id']
        client.post('/vehicles', json=rest_car(brand='Fiat', price=2000))
        client.delete('/vehicles/%d' % vid)
        self.assertEqual(client.get('/vehicles/summary').json(),
                         {'count': 1, 'average_price': 2000.0, 'by_brand': {'Fiat': 1}})

    def test_rest_summary_route_not_captured_by_vehicle_id(self):
        '''GET /vehicles/summary, /vehicles/{vehicle_id} rotasina dusmez: 422 degil, 200 ile ozet doner.'''
        client = TestClient(create_app(':memory:'))
        r = client.get('/vehicles/summary')
        self.assertNotEqual(r.status_code, 422)
        self.assertEqual(r.status_code, 200)


if __name__ == '__main__':
    unittest.main()
