import unittest
from seat_service import TicketService
from seat_api import handle


def make_event(capacity=2, name='Konser'):
    service = TicketService()
    event_id = service.create_event(name, capacity)
    return service, event_id


class TicketServiceCreateTests(unittest.TestCase):
    def test_create_event_returns_ids_in_sequence(self):
        '''create_event kimliği 1'den başlayarak her yeni etkinlikte 1 artırarak döndürür.'''
        service = TicketService()
        ids = [service.create_event('A', 1), service.create_event('B', 1), service.create_event('C', 1)]
        self.assertEqual(ids, [1, 2, 3])

    def test_create_event_rejects_blank_name(self):
        '''Boş veya yalnız boşluklardan oluşan ad için create_event ValueError verir.'''
        service = TicketService()
        for name in ['', '   ']:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    service.create_event(name, 5)

    def test_create_event_rejects_capacity_below_one(self):
        '''capacity 0 ve -1 için create_event ValueError verir.'''
        service = TicketService()
        for capacity in [0, -1]:
            with self.subTest(capacity=capacity):
                with self.assertRaises(ValueError):
                    service.create_event('A', capacity)

    def test_create_event_accepts_capacity_one(self):
        '''capacity tam 1 kabul edilir ve create_event 1 kimliğini döndürür.'''
        self.assertEqual(TicketService().create_event('A', 1), 1)

    def test_failed_create_does_not_consume_id(self):
        '''Başarısız create_event kayıtları değiştirmez; sonraki başarılı etkinlik kimlik 1 alır.'''
        service = TicketService()
        with self.assertRaises(ValueError):
            service.create_event(' ', 3)
        with self.assertRaises(ValueError):
            service.create_event('A', 0)
        self.assertEqual(service.create_event('B', 2), 1)


class TicketServiceBookTests(unittest.TestCase):
    def test_book_unknown_event_raises_keyerror(self):
        '''Olmayan etkinlik için book KeyError verir.'''
        with self.assertRaises(KeyError):
            TicketService().book(99, 'Ali')

    def test_book_empty_person_raises_valueerror(self):
        '''Boş person ile book ValueError verir.'''
        service, event_id = make_event()
        with self.assertRaises(ValueError):
            service.book(event_id, '')

    def test_book_full_event_raises_valueerror(self):
        '''Dolu etkinliğe yeni kişi eklenirse book ValueError verir.'''
        service, event_id = make_event(capacity=1)
        service.book(event_id, 'Ali')
        with self.assertRaises(ValueError):
            service.book(event_id, 'Veli')

    def test_book_fills_event_exactly_to_capacity(self):
        '''Kapasite kadar kişi kabul edilir; kapasiteyi aşan kişi ValueError alır.'''
        service, event_id = make_event(capacity=3)
        for person in ['A', 'B', 'C']:
            service.book(event_id, person)
        self.assertEqual(service.info(event_id)['remaining'], 0)
        with self.assertRaises(ValueError):
            service.book(event_id, 'D')

    def test_book_duplicate_person_raises_valueerror(self):
        '''Aynı kişi aynı etkinliğe ikinci kez book edilirse ValueError verir.'''
        service, event_id = make_event(capacity=5)
        service.book(event_id, 'Ali')
        with self.assertRaises(ValueError):
            service.book(event_id, 'Ali')


class TicketServiceCancelTests(unittest.TestCase):
    def test_cancel_unknown_event_raises_keyerror(self):
        '''Olmayan etkinlik için cancel KeyError verir.'''
        with self.assertRaises(KeyError):
            TicketService().cancel(99, 'Ali')

    def test_cancel_unregistered_person_raises_valueerror(self):
        '''Kayıtlı olmayan kişi için cancel ValueError verir.'''
        service, event_id = make_event()
        service.book(event_id, 'Ali')
        with self.assertRaises(ValueError):
            service.cancel(event_id, 'Veli')

    def test_cancel_frees_a_seat(self):
        '''cancel sonrası koltuk boşalır: kalan artar ve başka kişi kayıt olabilir.'''
        service, event_id = make_event(capacity=1)
        service.book(event_id, 'Ali')
        service.cancel(event_id, 'Ali')
        service.book(event_id, 'Veli')
        info = service.info(event_id)
        self.assertEqual(info['remaining'], 0)
        self.assertEqual(info['attendees'], ['Veli'])

    def test_failed_cancel_leaves_record_unchanged(self):
        '''Kayıtlı olmayan kişinin cancel hatası katılımcı listesini değiştirmez.'''
        service, event_id = make_event()
        service.book(event_id, 'Ali')
        with self.assertRaises(ValueError):
            service.cancel(event_id, 'Veli')
        self.assertEqual(service.info(event_id)['attendees'], ['Ali'])


class TicketServiceInfoTests(unittest.TestCase):
    def test_info_returns_name_capacity_remaining_attendees(self):
        '''info {'name', 'capacity', 'remaining', 'attendees'} anahtarlı sözlük döndürür; remaining = kapasite - katılımcı sayısı.'''
        service, event_id = make_event(capacity=4, name='Tiyatro')
        service.book(event_id, 'Ali')
        self.assertEqual(service.info(event_id), {'name': 'Tiyatro', 'capacity': 4, 'remaining': 3, 'attendees': ['Ali']})

    def test_info_lists_attendees_in_registration_order(self):
        '''attendees kayıt sırasıyla listelenir.'''
        service, event_id = make_event(capacity=5)
        for person in ['Zeynep', 'Ali', 'Mert']:
            service.book(event_id, person)
        self.assertEqual(service.info(event_id)['attendees'], ['Zeynep', 'Ali', 'Mert'])

    def test_info_unknown_event_raises_keyerror(self):
        '''Olmayan etkinlik için info KeyError verir.'''
        with self.assertRaises(KeyError):
            TicketService().info(99)

    def test_failed_book_leaves_record_unchanged(self):
        '''Dolu etkinlikte veya tekrar kayıtta hata olursa katılımcılar ve kalan kontenjan değişmez.'''
        service, event_id = make_event(capacity=1)
        service.book(event_id, 'Ali')
        with self.assertRaises(ValueError):
            service.book(event_id, 'Veli')
        with self.assertRaises(ValueError):
            service.book(event_id, 'Ali')
        info = service.info(event_id)
        self.assertEqual(info['attendees'], ['Ali'])
        self.assertEqual(info['remaining'], 0)


class ApiCreateEventTests(unittest.TestCase):
    def test_post_events_returns_201_with_id(self):
        '''POST /events geçerli gövdeyle (201, {'id': kimlik}) döndürür; ilk kimlik 1'dir.'''
        status, body = handle(TicketService(), 'POST', '/events', {'name': 'Konser', 'capacity': 2})
        self.assertEqual(status, 201)
        self.assertEqual(body, {'id': 1})

    def test_post_events_invalid_data_returns_400(self):
        '''Boş ad, capacity 0, eksik alan veya gövde yoksa (400, {'error': metin}) döner ve etkinlik oluşmaz.'''
        service = TicketService()
        cases = [{'name': ' ', 'capacity': 2}, {'name': 'A', 'capacity': 0}, {'name': 'A'}, {'capacity': 2}, None]
        for body in cases:
            with self.subTest(body=body):
                status, response = handle(service, 'POST', '/events', body)
                self.assertEqual(status, 400)
                self.assertIn('error', response)
                self.assertIsInstance(response['error'], str)
        status, response = handle(service, 'POST', '/events', {'name': 'B', 'capacity': 1})
        self.assertEqual(response, {'id': 1})


class ApiBookingTests(unittest.TestCase):
    def test_post_bookings_returns_201_with_remaining(self):
        '''POST bookings kişiyi kaydeder ve (201, {'remaining': n}) döndürür.'''
        service, event_id = make_event(capacity=2)
        status, body = handle(service, 'POST', '/events/%d/bookings' % event_id, {'person': 'Ali'})
        self.assertEqual((status, body), (201, {'remaining': 1}))
        self.assertEqual(service.info(event_id)['attendees'], ['Ali'])

    def test_post_bookings_unknown_event_returns_404(self):
        '''Olmayan etkinliğe POST bookings 404 döndürür.'''
        status, body = handle(TicketService(), 'POST', '/events/99/bookings', {'person': 'Ali'})
        self.assertEqual(status, 404)
        self.assertIn('error', body)

    def test_post_bookings_unknown_event_without_person_returns_404(self):
        '''Olmayan etkinlik ve eksik person birlikteyse önce etkinlik kontrolü yapılır: 404 döner.'''
        status, body = handle(TicketService(), 'POST', '/events/99/bookings', {})
        self.assertEqual(status, 404)
        self.assertIn('error', body)

    def test_post_bookings_full_event_returns_409(self):
        '''Dolu etkinliğe POST bookings 409 döndürür.'''
        service, event_id = make_event(capacity=1)
        service.book(event_id, 'Ali')
        status, body = handle(service, 'POST', '/events/%d/bookings' % event_id, {'person': 'Veli'})
        self.assertEqual(status, 409)
        self.assertIn('error', body)

    def test_post_bookings_duplicate_returns_409(self):
        '''Zaten kayıtlı kişi için POST bookings 409 döndürür.'''
        service, event_id = make_event(capacity=3)
        service.book(event_id, 'Ali')
        status, body = handle(service, 'POST', '/events/%d/bookings' % event_id, {'person': 'Ali'})
        self.assertEqual(status, 409)
        self.assertIn('error', body)

    def test_post_bookings_empty_person_returns_409(self):
        '''Boş person ile POST bookings 409 döndürür.'''
        service, event_id = make_event(capacity=3)
        status, body = handle(service, 'POST', '/events/%d/bookings' % event_id, {'person': ''})
        self.assertEqual(status, 409)
        self.assertIn('error', body)

    def test_post_bookings_missing_person_returns_409(self):
        '''Gövdede person yoksa POST bookings 409 döndürür.'''
        service, event_id = make_event(capacity=3)
        status, body = handle(service, 'POST', '/events/%d/bookings' % event_id, {})
        self.assertEqual(status, 409)
        self.assertIn('error', body)

    def test_delete_booking_returns_200_with_remaining(self):
        '''DELETE bookings kayıtlı kişiyi siler ve (200, {'remaining': n}) döndürür.'''
        service, event_id = make_event(capacity=2)
        service.book(event_id, 'Ali')
        status, body = handle(service, 'DELETE', '/events/%d/bookings/Ali' % event_id, None)
        self.assertEqual((status, body), (200, {'remaining': 2}))
        self.assertEqual(service.info(event_id)['attendees'], [])

    def test_delete_booking_unknown_event_returns_404(self):
        '''Olmayan etkinlikte DELETE bookings 404 döndürür.'''
        status, body = handle(TicketService(), 'DELETE', '/events/99/bookings/Ali', None)
        self.assertEqual(status, 404)
        self.assertIn('error', body)

    def test_delete_booking_unregistered_returns_409(self):
        '''Kayıtlı olmayan kişi için DELETE bookings 409 döndürür.'''
        service, event_id = make_event(capacity=2)
        status, body = handle(service, 'DELETE', '/events/%d/bookings/Ali' % event_id, None)
        self.assertEqual(status, 409)
        self.assertIn('error', body)


class ApiQueryTests(unittest.TestCase):
    def test_get_event_returns_info(self):
        '''GET /events/<id> (200, info sonucu) döndürür.'''
        service, event_id = make_event(capacity=3, name='Maç')
        service.book(event_id, 'Ali')
        status, body = handle(service, 'GET', '/events/%d' % event_id, None)
        self.assertEqual(status, 200)
        self.assertEqual(body, service.info(event_id))

    def test_get_unknown_event_returns_404(self):
        '''Olmayan etkinlik için GET /events/<id> 404 ve hata gövdesi döndürür.'''
        status, body = handle(TicketService(), 'GET', '/events/99', None)
        self.assertEqual(status, 404)
        self.assertIn('error', body)

    def test_unknown_route_returns_404(self):
        '''Tanımsız yöntem/yollar 404 ve hata gövdesi döndürür.'''
        service, event_id = make_event()
        routes = [('GET', '/events'), ('PUT', '/events/%d' % event_id), ('GET', '/'), ('POST', '/events/%d' % event_id), ('DELETE', '/events/%d' % event_id)]
        for method, path in routes:
            with self.subTest(method=method, path=path):
                status, body = handle(service, method, path, None)
                self.assertEqual(status, 404)
                self.assertIn('error', body)

    def test_non_numeric_id_returns_404(self):
        '''Sayı olmayan <id> içeren yollar 404 ve hata gövdesi döndürür.'''
        service, event_id = make_event()
        calls = [('GET', '/events/abc', None), ('POST', '/events/abc/bookings', {'person': 'Ali'}), ('DELETE', '/events/abc/bookings/Ali', None)]
        for method, path, body in calls:
            with self.subTest(method=method, path=path):
                status, response = handle(service, method, path, body)
                self.assertEqual(status, 404)
                self.assertIn('error', response)

    def test_error_bodies_have_error_key(self):
        '''Her hata yanıtının gövdesi tam olarak {'error': metin} biçimindedir; metin bir str'dir.'''
        service, event_id = make_event(capacity=1)
        service.book(event_id, 'Ali')
        responses = [
            handle(service, 'POST', '/events', {'name': ' ', 'capacity': 1}),
            handle(service, 'POST', '/events/99/bookings', {'person': 'Veli'}),
            handle(service, 'POST', '/events/%d/bookings' % event_id, {'person': 'Veli'}),
            handle(service, 'DELETE', '/events/%d/bookings/Zeynep' % event_id, None),
            handle(service, 'GET', '/events/abc', None),
            handle(service, 'GET', '/events', None),
        ]
        for status, body in responses:
            with self.subTest(status=status):
                self.assertIn(status, (400, 404, 409))
                self.assertIsInstance(body, dict)
                self.assertEqual(set(body.keys()), {'error'})
                self.assertIsInstance(body['error'], str)

    def test_handle_uses_given_service(self):
        '''handle yalnız verilen TicketService örneğini kullanır; durum tutmaz.'''
        service_a = TicketService()
        service_b = TicketService()
        status, body = handle(service_a, 'POST', '/events', {'name': 'A', 'capacity': 2})
        self.assertEqual((status, body), (201, {'id': 1}))
        self.assertEqual(handle(service_a, 'GET', '/events/1', None)[0], 200)
        self.assertEqual(handle(service_b, 'GET', '/events/1', None)[0], 404)
