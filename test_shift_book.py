import unittest
from datetime import datetime
from fastapi.testclient import TestClient
from shift_book import ShiftBook
from gonullu_api import app


def t(hour):
    return datetime(2030, 5, 1, hour)


class ShiftBookTests(unittest.TestCase):
    def setUp(self):
        self.book = ShiftBook()

    def test_open_shift_ids_increase(self):
        '''open_shift her yeni vardiyaya tamsayi ve artan bir id verir (ikinci id birinciden buyuk).'''
        a = self.book.open_shift('Temizlik', t(9), t(10), 2)
        b = self.book.open_shift('Temizlik', t(9), t(10), 2)
        self.assertIsInstance(a, int)
        self.assertTrue(b > a)

    def test_sign_up_fills_capacity_places(self):
        '''Kapasite 2 olan vardiyada bos yer varken iki gonullu yazilabilir; ucuncusu ValueError alir.'''
        s = self.book.open_shift('Temizlik', t(9), t(10), 2)
        self.book.sign_up(s, 'Ali')
        self.book.sign_up(s, 'Veli')
        with self.assertRaises(ValueError):
            self.book.sign_up(s, 'Ayse')

    def test_full_shift_refuses_sign_up(self):
        '''Dolu vardiyaya yazilmak ValueError verir.'''
        s = self.book.open_shift('Temizlik', t(9), t(10), 1)
        self.book.sign_up(s, 'Ali')
        with self.assertRaises(ValueError):
            self.book.sign_up(s, 'Veli')

    def test_refused_sign_up_changes_nothing(self):
        '''Reddedilen yazilma vardiyanin doluluk sayisini degistirmez.'''
        s = self.book.open_shift('Temizlik', t(9), t(10), 2)
        self.book.sign_up(s, 'Ali')
        self.book.sign_up(s, 'Veli')
        with self.assertRaises(ValueError):
            self.book.sign_up(s, 'Ayse')
        self.book.withdraw(s, 'Ali')
        self.book.sign_up(s, 'Deniz')
        with self.assertRaises(ValueError):
            self.book.sign_up(s, 'Elif')

    def test_capacity_boundary_exact_accepted_next_refused(self):
        '''Kapasite 3: tam 3 gonullu kabul edilir, 4. ValueError alir.'''
        s = self.book.open_shift('Temizlik', t(9), t(10), 3)
        for name in ['Ali', 'Veli', 'Ayse']:
            self.book.sign_up(s, name)
        with self.assertRaises(ValueError):
            self.book.sign_up(s, 'Deniz')

    def test_withdraw_frees_one_place(self):
        '''Vazgecen gonullu bir yer acar: kapasite 1 vardiyada Veli yazilabilir, sonra Ayse reddedilir.'''
        s = self.book.open_shift('Temizlik', t(9), t(10), 1)
        self.book.sign_up(s, 'Ali')
        self.book.withdraw(s, 'Ali')
        self.book.sign_up(s, 'Veli')
        with self.assertRaises(ValueError):
            self.book.sign_up(s, 'Ayse')

    def test_same_volunteer_twice_refused(self):
        '''Ayni gonullu ayni vardiyaya ikinci kez yazilamaz (ValueError); yer sayisi bir kez kullanilmis kalir.'''
        s = self.book.open_shift('Temizlik', t(9), t(10), 2)
        self.book.sign_up(s, 'Ali')
        with self.assertRaises(ValueError):
            self.book.sign_up(s, 'Ali')
        self.book.sign_up(s, 'Veli')
        with self.assertRaises(ValueError):
            self.book.sign_up(s, 'Ayse')

    def test_overlapping_shifts_refused(self):
        '''10-12 ve 11-13 saatleri cakisir; ayni gonullu ikincisine yazilamaz (ValueError).'''
        s1 = self.book.open_shift('Temizlik', t(10), t(12), 2)
        s2 = self.book.open_shift('Temizlik', t(11), t(13), 2)
        self.book.sign_up(s1, 'Ali')
        with self.assertRaises(ValueError):
            self.book.sign_up(s2, 'Ali')

    def test_partly_overlapping_contained_shift_refused(self):
        '''10-12 vardiyasi 9-18 vardiyasi icinde kalir; ayni saatlerde cakisma sayilir (ValueError).'''
        s1 = self.book.open_shift('Temizlik', t(10), t(12), 2)
        s2 = self.book.open_shift('Temizlik', t(9), t(18), 2)
        self.book.sign_up(s1, 'Ali')
        with self.assertRaises(ValueError):
            self.book.sign_up(s2, 'Ali')

    def test_touching_shifts_do_not_conflict(self):
        '''9-10 biten ve 10-11 baslayan vardiyalar cakismaz; ayni gonullu ikisine de yazilabilir.'''
        s1 = self.book.open_shift('Temizlik', t(9), t(10), 1)
        s2 = self.book.open_shift('Temizlik', t(10), t(11), 2)
        self.book.sign_up(s1, 'Ali')
        self.book.sign_up(s2, 'Ali')
        self.book.sign_up(s2, 'Veli')
        with self.assertRaises(ValueError):
            self.book.sign_up(s2, 'Ayse')

    def test_different_volunteers_may_overlap(self):
        '''Cakisan iki vardiyada farkli gonulluler olabilir; her biri kendi vardiyasina yazilir.'''
        s1 = self.book.open_shift('Temizlik', t(10), t(12), 1)
        s2 = self.book.open_shift('Temizlik', t(11), t(13), 1)
        self.book.sign_up(s1, 'Ali')
        self.book.sign_up(s2, 'Veli')
        with self.assertRaises(ValueError):
            self.book.sign_up(s2, 'Ayse')

    def test_overlap_cleared_after_withdraw(self):
        '''Ali 10-12 vardiyasindan vazgecince 11-13 vardiyasina yazilabilir.'''
        s1 = self.book.open_shift('Temizlik', t(10), t(12), 1)
        s2 = self.book.open_shift('Temizlik', t(11), t(13), 1)
        self.book.sign_up(s1, 'Ali')
        self.book.withdraw(s1, 'Ali')
        self.book.sign_up(s2, 'Ali')
        with self.assertRaises(ValueError):
            self.book.sign_up(s2, 'Ayse')


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def _name(self):
        return 'gonullu_' + self._testMethodName

    def _shift(self, capacity=2, start='2030-05-01T10:00:00', end='2030-05-01T12:00:00'):
        r = self.client.post('/shifts', json={'event': 'Temizlik', 'start': start, 'end': end, 'capacity': capacity})
        self.assertEqual(r.status_code, 201)
        return r.json()

    def test_api_create_returns_201_with_view(self):
        'POST /shifts returns 201 with JSON keys id (int), event ("Temizlik" as given), start, end (ISO datetimes), capacity, volunteers (empty list).'
        body = self._shift(capacity=2)
        self.assertIsInstance(body['id'], int)
        self.assertEqual(body['event'], 'Temizlik')
        self.assertEqual(body['capacity'], 2)
        self.assertEqual(body['volunteers'], [])
        self.assertEqual(datetime.fromisoformat(body['start']), datetime(2030, 5, 1, 10))
        self.assertEqual(datetime.fromisoformat(body['end']), datetime(2030, 5, 1, 12))

    def test_api_ids_increase(self):
        '''Iki vardiya acilinca ikinci id birinciden buyuktur.'''
        a = self._shift()['id']
        b = self._shift()['id']
        self.assertTrue(b > a)

    def test_api_signup_200_lists_volunteer(self):
        'POST /shifts/{id}/signup with JSON {"volunteer": name} returns 200 with JSON key id and volunteers listing the name.'
        s = self._shift()
        name = self._name()
        r = self.client.post('/shifts/%d/signup' % s['id'], json={'volunteer': name})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['volunteers'], [name])

    def test_api_get_shows_volunteers(self):
        '''GET /shifts/{id} yazilan gonullu adini volunteers listesinde gosterir.'''
        s = self._shift()
        name = self._name()
        self.client.post('/shifts/%d/signup' % s['id'], json={'volunteer': name})
        r = self.client.get('/shifts/%d' % s['id'])
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['volunteers'], [name])

    def test_api_withdraw_removes_volunteer(self):
        '''DELETE /shifts/{id}/signup/{ad} 200 dondurur ve gonulluyu listeden cikarir.'''
        s = self._shift()
        name = self._name()
        self.client.post('/shifts/%d/signup' % s['id'], json={'volunteer': name})
        r = self.client.delete('/shifts/%d/signup/%s' % (s['id'], name))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['volunteers'], [])

    def test_api_withdraw_frees_place(self):
        'DELETE /shifts/{id}/signup/{name} removes the volunteer; a capacity-1 shift then accepts another volunteer via POST signup with 200, volunteers listing only the new one; response includes key id.'
        s = self._shift(capacity=1)
        name = self._name()
        other = name + '_b'
        self.client.post('/shifts/%d/signup' % s['id'], json={'volunteer': name})
        self.client.delete('/shifts/%d/signup/%s' % (s['id'], name))
        r = self.client.post('/shifts/%d/signup' % s['id'], json={'volunteer': other})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['volunteers'], [other])

    def test_api_full_shift_is_409_and_unchanged(self):
        'Signing up to a full shift returns 409 and GET /shifts/{id} still lists only the original volunteer; response and shift JSON include key id.'
        s = self._shift(capacity=1)
        name = self._name()
        other = name + '_b'
        self.client.post('/shifts/%d/signup' % s['id'], json={'volunteer': name})
        r = self.client.post('/shifts/%d/signup' % s['id'], json={'volunteer': other})
        self.assertEqual(r.status_code, 409)
        self.assertEqual(self.client.get('/shifts/%d' % s['id']).json()['volunteers'], [name])

    def test_api_overlap_is_409(self):
        'Shifts are JSON with key id; a volunteer signed up to a shift 10:00-12:00 who signs up to a partly overlapping 11:00-13:00 shift gets 409.'
        s1 = self._shift(start='2030-05-01T10:00:00', end='2030-05-01T12:00:00')
        s2 = self._shift(start='2030-05-01T11:00:00', end='2030-05-01T13:00:00')
        name = self._name()
        r1 = self.client.post('/shifts/%d/signup' % s1['id'], json={'volunteer': name})
        self.assertEqual(r1.status_code, 200)
        r2 = self.client.post('/shifts/%d/signup' % s2['id'], json={'volunteer': name})
        self.assertEqual(r2.status_code, 409)

    def test_api_touching_shifts_allowed(self):
        'Shifts 09:00-10:00 and 10:00-11:00 (JSON key id from creation) let the same volunteer sign up to both with 200; touching ends and starts do not conflict.'
        s1 = self._shift(start='2030-05-01T09:00:00', end='2030-05-01T10:00:00')
        s2 = self._shift(start='2030-05-01T10:00:00', end='2030-05-01T11:00:00')
        name = self._name()
        r1 = self.client.post('/shifts/%d/signup' % s1['id'], json={'volunteer': name})
        r2 = self.client.post('/shifts/%d/signup' % s2['id'], json={'volunteer': name})
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)

    def test_api_duplicate_signup_is_409(self):
        'Signing up the same volunteer twice to one shift returns 409 on the second try; GET /shifts/{id} volunteers lists that name once; shift JSON includes key id.'
        s = self._shift(capacity=2)
        name = self._name()
        r1 = self.client.post('/shifts/%d/signup' % s['id'], json={'volunteer': name})
        r2 = self.client.post('/shifts/%d/signup' % s['id'], json={'volunteer': name})
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 409)
        self.assertEqual(self.client.get('/shifts/%d' % s['id']).json()['volunteers'], [name])


if __name__ == '__main__':
    unittest.main()
