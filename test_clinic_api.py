import unittest
import uuid
from datetime import datetime, date, time, timedelta
from fastapi.testclient import TestClient
from clinic_service import ClinicService
from clinic_api import create_app

NOW = datetime(2025, 1, 1, 8, 0)
MON = date(2025, 1, 6)
TUE = date(2025, 1, 7)


def at(hour, minute=0, day=MON):
    return datetime(day.year, day.month, day.day, hour, minute)


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.svc = ClinicService(':memory:', clock=lambda: NOW)

    def doctor(self):
        return self.svc.register_doctor('Dr Ayse')['id']

    def patient(self, name='Hasta'):
        return self.svc.register_patient(name)['id']

    def test_register_returns_id_and_name(self):
        '''register_doctor('Ayse Kaya') ve register_patient('Ali') tamsayı 'id' ve verilen 'name' alanı içeren bir sözlük döndürür; name değeri girdiyle birebir aynıdır.'''
        d = self.svc.register_doctor('Ayse Kaya')
        p = self.svc.register_patient('Ali')
        self.assertIsInstance(d['id'], int)
        self.assertEqual(d['name'], 'Ayse Kaya')
        self.assertIsInstance(p['id'], int)
        self.assertEqual(p['name'], 'Ali')

    def test_blank_name_rejected(self):
        '''Boş veya yalnızca boşluktan oluşan doktor ya da hasta adı ValueError fırlatır.'''
        self.assertRaises(ValueError, self.svc.register_doctor, '   ')
        self.assertRaises(ValueError, self.svc.register_patient, '')

    def test_unknown_doctor_hours_key_error(self):
        '''Var olmayan bir doktor için çalışma saati tanımlanırsa KeyError fırlatılır.'''
        self.assertRaises(KeyError, self.svc.set_working_hours, 999999, 0, [(time(9), time(10))])

    def test_weekday_out_of_range(self):
        '''Haftanın günü 0-6 dışındaysa (Pazartesi=0) set_working_hours ValueError fırlatır.'''
        doc = self.doctor()
        self.assertRaises(ValueError, self.svc.set_working_hours, doc, 7, [(time(9), time(10))])
        self.assertRaises(ValueError, self.svc.set_working_hours, doc, -1, [(time(9), time(10))])

    def test_invalid_intervals_rejected(self):
        '''Başlangıcı bitişinden küçük olmayan veya aynı gündeki birbirine çakışan aralıklar ValueError fırlatır.'''
        doc = self.doctor()
        self.assertRaises(ValueError, self.svc.set_working_hours, doc, 0, [(time(10), time(10))])
        self.assertRaises(ValueError, self.svc.set_working_hours, doc, 0, [(time(11), time(10))])
        self.assertRaises(ValueError, self.svc.set_working_hours, doc, 0,
                          [(time(9), time(11)), (time(10), time(12))])

    def test_working_hours_replace(self):
        '''free_slots datetime.datetime listesi döndürür; set_working_hours(doctor_id, weekday, [(time, time)]) gün için önceki aralıkları değiştirir, diğerlerini etkilemez.'''
        doc = self.doctor()
        self.svc.set_working_hours(doc, 0, [(time(9), time(10))])
        self.svc.set_working_hours(doc, 0, [(time(13), time(14))])
        self.svc.set_working_hours(doc, 1, [(time(9), time(10))])
        self.assertEqual(self.svc.free_slots(doc, MON), [at(13), at(13, 30)])
        self.assertEqual(self.svc.free_slots(doc, TUE), [at(9, day=TUE), at(9, 30, day=TUE)])

    def test_free_slots_follow_interval_start_grid(self):
        '''09:15-11:00 aralığında free_slots datetime.datetime listesi döndürür: 09:15, 09:45, 10:15; 30 dk adımlar, bitişi aşmayan başlangıçlar.'''
        doc = self.doctor()
        self.svc.set_working_hours(doc, 0, [(time(9, 15), time(11, 0))])
        self.assertEqual(self.svc.free_slots(doc, MON), [at(9, 15), at(9, 45), at(10, 15)])

    def test_several_intervals_free_slots(self):
        '''Bir günde iki aralık (09:00-10:00 ve 11:00-12:00) varsa free_slots datetime listesi olarak 09:00, 09:30, 11:00, 11:30 sıralı döner.'''
        doc = self.doctor()
        self.svc.set_working_hours(doc, 0, [(time(9), time(10)), (time(11), time(12))])
        self.assertEqual(self.svc.free_slots(doc, MON), [at(9), at(9, 30), at(11), at(11, 30)])

    def test_book_outside_hours_rejected(self):
        '''Çalışma dışı randevu (book(doc, p, saat)) ValueError fırlatır; saat dışı, bitişi aşan veya o gün saati olmayan başlangıçlar reddedilir; 11:30 kabul edilir ve status 'booked' olur.'''
        doc = self.doctor()
        p = self.patient()
        self.svc.set_working_hours(doc, 0, [(time(9), time(12))])
        self.assertRaises(ValueError, self.svc.book, doc, p, at(12))
        self.assertRaises(ValueError, self.svc.book, doc, p, at(10, day=TUE))
        appt = self.svc.book(doc, p, at(11, 30))
        self.assertEqual(appt['status'], 'booked')

    def test_book_off_grid_rejected(self):
        '''Aralık başlangıcından itibaren 30 dakikalık ızgaraya uymayan başlangıç (aralık 09:00'da başlarken 09:15) ValueError fırlatır; 09:00 kabul edilir ve status alanı 'booked' olur.'''
        doc = self.doctor()
        p = self.patient()
        self.svc.set_working_hours(doc, 0, [(time(9), time(12))])
        self.assertRaises(ValueError, self.svc.book, doc, p, at(9, 15))
        self.assertEqual(self.svc.book(doc, p, at(9))['status'], 'booked')

    def test_book_past_rejected(self):
        '''Enjekte edilen saatten (clock) önceki bir başlangıç, çalışma saatleri içinde olsa bile ValueError fırlatır.'''
        doc = self.doctor()
        p = self.patient()
        self.svc.set_working_hours(doc, 0, [(time(9), time(12))])
        self.assertRaises(ValueError, self.svc.book, doc, p, datetime(2024, 12, 30, 9, 0))

    def test_doctor_overlap_rejected(self):
        '''Aynı doktorda çakışan randevu RuntimeError fırlatır; bitişik başlangıç (09:30) kabul edilir ve dönen sözlükte status 'booked' olur.'''
        doc = self.doctor()
        p1 = self.patient('A')
        p2 = self.patient('B')
        self.svc.set_working_hours(doc, 0, [(time(9), time(12))])
        self.svc.book(doc, p1, at(9))
        self.assertRaises(RuntimeError, self.svc.book, doc, p2, at(9))
        self.assertEqual(self.svc.book(doc, p2, at(9, 30))['status'], 'booked')

    def test_patient_overlap_rejected(self):
        '''Hasta farklı doktorlarla da olsa çakışan iki randevuya sahip olamaz; ikinci randevu RuntimeError fırlatır. İkinci doktor register_doctor('Dr Mehmet') ile kaydedilir.'''
        d1 = self.doctor()
        d2 = self.svc.register_doctor('Dr Mehmet')['id']
        p = self.patient()
        self.svc.set_working_hours(d1, 0, [(time(9), time(12))])
        self.svc.set_working_hours(d2, 0, [(time(9), time(12))])
        self.svc.book(d1, p, at(9))
        self.assertRaises(RuntimeError, self.svc.book, d2, p, at(9))

    def test_cancel_frees_slot_and_keeps_row(self):
        '''cancel status 'cancelled' döndürür; satır 'upcoming' listesinde status 'cancelled' ile kalır; 09:00 yeniden boş ve yeni randevu 'booked'.'''
        doc = self.doctor()
        p1 = self.patient('A')
        p2 = self.patient('B')
        self.svc.set_working_hours(doc, 0, [(time(9), time(12))])
        a = self.svc.book(doc, p1, at(9))
        c = self.svc.cancel(a['id'])
        self.assertEqual(c['status'], 'cancelled')
        self.assertIn(at(9), self.svc.free_slots(doc, MON))
        self.assertEqual(self.svc.book(doc, p2, at(9))['status'], 'booked')
        upcoming = self.svc.patient_appointments(p1, NOW)['upcoming']
        self.assertEqual([(x['id'], x['status']) for x in upcoming], [(a['id'], 'cancelled')])

    def test_double_cancel_and_unknown_id(self):
        '''Zaten iptal edilmiş randevuyu iptal etmek RuntimeError, bilinmeyen randevu kimliği KeyError fırlatır.'''
        doc = self.doctor()
        p = self.patient()
        self.svc.set_working_hours(doc, 0, [(time(9), time(12))])
        a = self.svc.book(doc, p, at(9))
        self.svc.cancel(a['id'])
        self.assertRaises(RuntimeError, self.svc.cancel, a['id'])
        self.assertRaises(KeyError, self.svc.cancel, 999999)

    def test_patient_appointments_split_past_upcoming(self):
        '''patient_appointments, başlangıcı now'dan önce olanları 'past', diğerlerini 'upcoming' listesine ayırır; bilinmeyen hasta KeyError.'''
        doc = self.doctor()
        p = self.patient()
        self.svc.set_working_hours(doc, 0, [(time(9), time(12))])
        a1 = self.svc.book(doc, p, at(9))
        a2 = self.svc.book(doc, p, at(11))
        r = self.svc.patient_appointments(p, at(10))
        self.assertEqual([x['id'] for x in r['past']], [a1['id']])
        self.assertEqual([x['id'] for x in r['upcoming']], [a2['id']])
        self.assertRaises(KeyError, self.svc.patient_appointments, 999999, NOW)

    def test_data_survives_restart(self):
        '''Servis aynı SQLite dosyasında yeniden oluşturulduğunda doktor, saat ve randevu verileri korunur.'''
        path = '/tmp/clinic_%s.db' % uuid.uuid4().hex
        s1 = ClinicService(path, clock=lambda: NOW)
        doc = s1.register_doctor('Dr Ayse')['id']
        p1 = s1.register_patient('Ali')['id']
        p2 = s1.register_patient('Veli')['id']
        s1.set_working_hours(doc, 0, [(time(9), time(12))])
        s1.book(doc, p1, at(9))
        s2 = ClinicService(path, clock=lambda: NOW)
        self.assertEqual(s2.get_doctor(doc)['name'], 'Dr Ayse')
        self.assertEqual(len(s2.patient_appointments(p1, NOW)['upcoming']), 1)
        self.assertNotIn(at(9), s2.free_slots(doc, MON))
        self.assertRaises(RuntimeError, s2.book, doc, p2, at(9))


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app(':memory:', clock=lambda: NOW))

    def make_doctor_and_patient(self):
        d = self.client.post('/doctors', json={'name': 'Dr Ayse'}).json()['id']
        p = self.client.post('/patients', json={'name': 'Ali'}).json()['id']
        return d, p

    def test_list_and_view_doctor(self):
        '''GET /doctors kayıtlı doktorların 'name' alanlı listesini, GET /doctors/{id} tek doktor nesnesini 200 ile döndürür; bilinmeyen /doctors/999999 yolu 404 verir.'''
        d = self.client.post('/doctors', json={'name': 'Dr Ayse'}).json()['id']
        listed = self.client.get('/doctors')
        self.assertEqual(listed.status_code, 200)
        self.assertIn('Dr Ayse', [x['name'] for x in listed.json()])
        one = self.client.get('/doctors/%d' % d)
        self.assertEqual(one.status_code, 200)
        self.assertEqual(one.json()['name'], 'Dr Ayse')
        self.assertEqual(self.client.get('/doctors/999999').status_code, 404)

    def test_list_and_view_patient(self):
        '''POST /patients {'name'} 201 ile 'id' döndürür; GET /patients listede adı içerir, GET /patients/{id} 200 verir; GET /patients/999999 404 verir.'''
        r = self.client.post('/patients', json={'name': 'Ali'})
        self.assertEqual(r.status_code, 201)
        pid = r.json()['id']
        self.assertIn('Ali', [x['name'] for x in self.client.get('/patients').json()])
        one = self.client.get('/patients/%d' % pid)
        self.assertEqual(one.status_code, 200)
        self.assertEqual(one.json()['name'], 'Ali')
        self.assertEqual(self.client.get('/patients/999999').status_code, 404)

    def test_openapi_and_swagger_served(self):
        '''GET /openapi.json 200 ile 'paths' içinde '/appointments' yolunu içerir; GET /docs 200 döner (Swagger UI).'''
        r = self.client.get('/openapi.json')
        self.assertEqual(r.status_code, 200)
        self.assertIn('/appointments', r.json()['paths'])
        self.assertEqual(self.client.get('/docs').status_code, 200)

    def test_api_working_hours_put(self):
        "PUT /doctors/{id}/working-hours/0 gövdesi {'intervals':[{'start','end'}]} (200); POST /appointments gövdesi doctor_id, patient_id, starts_at (ISO) ile 201 ve status 'booked' döndürmeli."
        d, p = self.make_doctor_and_patient()
        r = self.client.put('/doctors/%d/working-hours/0' % d,
                            json={'intervals': [{'start': '09:00', 'end': '12:00'}]})
        self.assertEqual(r.status_code, 200)
        r = self.client.post('/appointments', json={'doctor_id': d, 'patient_id': p,
                                                    'starts_at': '2025-01-06T09:00:00'})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['status'], 'booked')
        slots = self.client.get('/doctors/%d/free-slots?date=2025-01-06' % d)
        self.assertEqual(slots.status_code, 200)
        self.assertNotIn('2025-01-06T09:00:00', slots.json())
        self.assertIn('2025-01-06T09:30:00', slots.json())

    def test_api_free_slots_and_patient_appointments(self):
        "GET /doctors/{id}/free-slots?date=YYYY-MM-DD ISO metin listesi; GET /patients/{id}/appointments 'past' ve 'upcoming' anahtarlı sözlük; iptal 200 'cancelled'; GET /patients/999999/appointments 404."
        d, p = self.make_doctor_and_patient()
        r = self.client.put('/doctors/%d/working-hours/0' % d,
                            json={'intervals': [{'start': '09:00', 'end': '11:00'}]})
        self.assertEqual(r.status_code, 200)
        a = self.client.post('/appointments', json={'doctor_id': d, 'patient_id': p,
                                                    'starts_at': '2025-01-06T09:00:00'}).json()['id']
        slots = self.client.get('/doctors/%d/free-slots?date=2025-01-06' % d).json()
        self.assertEqual(slots, ['2025-01-06T09:30:00', '2025-01-06T10:00:00', '2025-01-06T10:30:00'])
        r = self.client.get('/patients/%d/appointments' % p)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['past'], [])
        self.assertEqual([x['id'] for x in r.json()['upcoming']], [a])
        self.assertEqual(self.client.post('/appointments/%d/cancel' % a).status_code, 200)
        up = self.client.get('/patients/%d/appointments' % p).json()['upcoming']
        self.assertEqual([x['status'] for x in up], ['cancelled'])
        self.assertEqual(self.client.get('/patients/999999/appointments').status_code, 404)

    def test_api_booking_status_codes(self):
        "POST /doctors boş gövdeyle 422; POST /patients {'name'} ile id döner; POST /appointments çakışma 409, geçersiz saat 422, bilinmeyen doktor 404; POST /appointments/999999/cancel 404."
        d, p1 = self.make_doctor_and_patient()
        p2 = self.client.post('/patients', json={'name': 'Veli'}).json()['id']
        self.assertEqual(self.client.post('/doctors', json={}).status_code, 422)
        r = self.client.put('/doctors/%d/working-hours/0' % d,
                            json={'intervals': [{'start': '09:00', 'end': '12:00'}]})
        self.assertEqual(r.status_code, 200)
        body = {'doctor_id': d, 'patient_id': p1, 'starts_at': '2025-01-06T09:00:00'}
        r = self.client.post('/appointments', json=body)
        self.assertEqual(r.status_code, 201)
        appt = r.json()['id']
        self.assertEqual(self.client.post('/appointments', json=dict(body, patient_id=p2)).status_code, 409)
        self.assertEqual(self.client.post('/appointments', json=dict(body, starts_at='2025-01-06T12:00:00')).status_code, 422)
        self.assertEqual(self.client.post('/appointments', json=dict(body, starts_at='2025-01-06T09:15:00')).status_code, 422)
        self.assertEqual(self.client.post('/appointments', json=dict(body, doctor_id=999999)).status_code, 404)
        self.assertEqual(self.client.post('/appointments/%d/cancel' % appt).status_code, 200)
        self.assertEqual(self.client.post('/appointments/%d/cancel' % appt).status_code, 409)
        self.assertEqual(self.client.post('/appointments/999999/cancel').status_code, 404)
