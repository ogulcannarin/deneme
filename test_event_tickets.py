import unittest
from event_tickets import TicketService
from event_tickets_http import handle


def new_event(capacity=2, name='Konser'):
    service = TicketService()
    event_id = service.create_event(name, capacity)
    return service, event_id


class CreateEventTests(unittest.TestCase):
    def test_first_id_is_one(self):
        'create_event ilk etkinlige 1 kimligini dondurur.'
        self.assertEqual(TicketService().create_event('Konser', 2), 1)

    def test_ids_count_up_in_creation_order(self):
        'Etkinlik kimlikleri olusturma sirasina gore 1, 2, 3 seklinde artar.'
        s = TicketService()
        self.assertEqual(s.create_event('A', 1), 1)
        self.assertEqual(s.create_event('B', 1), 2)
        self.assertEqual(s.create_event('C', 1), 3)

    def test_empty_name_rejected(self):
        'Bos isimli etkinlik icin create_event ValueError verir.'
        with self.assertRaises(ValueError):
            TicketService().create_event('', 2)

    def test_whitespace_name_rejected(self):
        'Yalnizca bosluklardan olusan isim icin create_event ValueError verir.'
        with self.assertRaises(ValueError):
            TicketService().create_event('   ', 2)

    def test_capacity_zero_rejected(self):
        'Kapasite 0 icin create_event ValueError verir.'
        with self.assertRaises(ValueError):
            TicketService().create_event('Konser', 0)

    def test_capacity_one_accepted(self):
        'Kapasite tam 1 kabul edilir ve etkinlik olusturulur.'
        self.assertEqual(TicketService().create_event('Konser', 1), 1)

    def test_negative_capacity_rejected(self):
        'Kapasite -1 icin create_event ValueError verir.'
        with self.assertRaises(ValueError):
            TicketService().create_event('Konser', -1)

    def test_name_stored_as_given(self):
        "create_event('  Konser  ', 2) ile verilen ad bosluklar kirpilmadan aynen saklanir; info(eid)['name'] ayni metni ('  Konser  ') dondurur."
        s = TicketService()
        eid = s.create_event('  Konser  ', 2)
        self.assertEqual(s.info(eid)['name'], '  Konser  ')

    def test_failed_create_does_not_consume_id(self):
        'Basarisiz create_event kimlik uretmez; sonraki basarili etkinlik 1 alir.'
        s = TicketService()
        with self.assertRaises(ValueError):
            s.create_event('', 2)
        self.assertEqual(s.create_event('A', 1), 1)
        self.assertEqual(s.create_event('B', 1), 2)


class BookTests(unittest.TestCase):
    def test_book_unknown_event_key_error(self):
        'Olmayan etkinlige book KeyError verir.'
        with self.assertRaises(KeyError):
            TicketService().book(99, 'Ali')

    def test_book_empty_person_rejected(self):
        'Bos kisi adiyla book ValueError verir.'
        s, eid = new_event()
        with self.assertRaises(ValueError):
            s.book(eid, '')

    def test_book_whitespace_person_rejected(self):
        'Yalnizca bosluktan olusan kisi adi book ile ValueError verir.'
        s, eid = new_event()
        with self.assertRaises(ValueError):
            s.book(eid, ' ')

    def test_book_fills_exactly_capacity(self):
        'Kapasite kadar kisi kaydedilebilir; son kayitta kalan 0 olur.'
        s, eid = new_event(capacity=2)
        s.book(eid, 'Ali')
        s.book(eid, 'Veli')
        self.assertEqual(s.info(eid)['remaining'], 0)

    def test_book_full_event_rejected(self):
        'Dolu etkinlige book ValueError verir.'
        s, eid = new_event(capacity=1)
        s.book(eid, 'Ali')
        with self.assertRaises(ValueError):
            s.book(eid, 'Veli')

    def test_duplicate_booking_rejected(self):
        'Ayni kisi ayni etkinlige ikinci kez book ile ValueError alir.'
        s, eid = new_event(capacity=3)
        s.book(eid, 'Ali')
        with self.assertRaises(ValueError):
            s.book(eid, 'Ali')

    def test_person_match_case_sensitive(self):
        'Kisi eslemesi buyuk/kucuk harfe duyarlidir: Ali ve ali farkli kisilerdir.'
        s, eid = new_event(capacity=2)
        s.book(eid, 'Ali')
        s.book(eid, 'ali')
        self.assertEqual(s.info(eid)['attendees'], ['Ali', 'ali'])

    def test_failed_book_full_leaves_records(self):
        'Dolu etkinlige basarisiz book kayitlari degistirmez.'
        s, eid = new_event(capacity=1)
        s.book(eid, 'Ali')
        before = s.info(eid)
        with self.assertRaises(ValueError):
            s.book(eid, 'Veli')
        self.assertEqual(s.info(eid), before)

    def test_failed_duplicate_leaves_records(self):
        'Tekrar kayit denemesi katilimci listesini ve kalan kontenjani degistirmez.'
        s, eid = new_event(capacity=3)
        s.book(eid, 'Ali')
        before = s.info(eid)
        with self.assertRaises(ValueError):
            s.book(eid, 'Ali')
        self.assertEqual(s.info(eid), before)


class CancelInfoTests(unittest.TestCase):
    def test_cancel_unknown_event_key_error(self):
        'Olmayan etkinlikten cancel KeyError verir.'
        with self.assertRaises(KeyError):
            TicketService().cancel(99, 'Ali')

    def test_cancel_not_booked_rejected(self):
        'Kayitli olmayan kisi icin cancel ValueError verir.'
        s, eid = new_event()
        with self.assertRaises(ValueError):
            s.cancel(eid, 'Ali')

    def test_failed_cancel_leaves_records(self):
        'Basarisiz cancel katilimci listesini ve kalan kontenjani degistirmez.'
        s, eid = new_event(capacity=2)
        s.book(eid, 'Veli')
        before = s.info(eid)
        with self.assertRaises(ValueError):
            s.cancel(eid, 'Ali')
        self.assertEqual(s.info(eid), before)

    def test_cancel_frees_a_place(self):
        'Iptal edilen kisi kaldirilir ve kalan kontenjan bir artar.'
        s, eid = new_event(capacity=2)
        s.book(eid, 'Ali')
        s.book(eid, 'Veli')
        s.cancel(eid, 'Ali')
        self.assertEqual(s.info(eid)['remaining'], 1)
        self.assertEqual(s.info(eid)['attendees'], ['Veli'])

    def test_info_fields(self):
        'info name, capacity, remaining ve attendees alanlarini iceren dict dondurur.'
        s, eid = new_event(capacity=5, name='Tiyatro')
        s.book(eid, 'Ali')
        self.assertEqual(s.info(eid), {'name': 'Tiyatro', 'capacity': 5, 'remaining': 4, 'attendees': ['Ali']})

    def test_new_event_info_empty(self):
        'Yeni etkinlikte remaining kapasiteye esittir ve attendees bostur.'
        s, eid = new_event(capacity=3)
        info = s.info(eid)
        self.assertEqual(info['remaining'], 3)
        self.assertEqual(info['attendees'], [])

    def test_attendees_registration_order(self):
        'attendees katilimcilari kayit sirasiyla listeler.'
        s, eid = new_event(capacity=3)
        s.book(eid, 'B')
        s.book(eid, 'A')
        s.book(eid, 'C')
        self.assertEqual(s.info(eid)['attendees'], ['B', 'A', 'C'])

    def test_info_unknown_event_key_error(self):
        'Olmayan etkinlik icin info KeyError verir.'
        with self.assertRaises(KeyError):
            TicketService().info(7)

    def test_events_are_independent(self):
        'Bir etkinlige yapilan kayit digerini etkilemez.'
        s = TicketService()
        e1 = s.create_event('A', 1)
        e2 = s.create_event('B', 1)
        s.book(e1, 'Ali')
        self.assertEqual(s.info(e2)['remaining'], 1)
        self.assertEqual(s.info(e2)['attendees'], [])


class PostEventsTests(unittest.TestCase):
    def test_post_events_creates(self):
        'POST /events gecerli veriyle (201, {"id": 1}) dondurur.'
        s = TicketService()
        self.assertEqual(handle(s, 'POST', '/events', {'name': 'Konser', 'capacity': 2}), (201, {'id': 1}))

    def test_post_events_second_id(self):
        'Ikinci POST /events kimlik 2 dondurur.'
        s = TicketService()
        handle(s, 'POST', '/events', {'name': 'A', 'capacity': 1})
        self.assertEqual(handle(s, 'POST', '/events', {'name': 'B', 'capacity': 1}), (201, {'id': 2}))

    def test_post_events_empty_name_400(self):
        'Bos isim ile POST /events 400 ve error metni dondurur.'
        status, body = handle(TicketService(), 'POST', '/events', {'name': '', 'capacity': 2})
        self.assertEqual(status, 400)
        self.assertIsInstance(body['error'], str)

    def test_post_events_whitespace_name_400(self):
        'Yalnizca bosluk iceren isim ile POST /events 400 dondurur.'
        status, body = handle(TicketService(), 'POST', '/events', {'name': '   ', 'capacity': 2})
        self.assertEqual(status, 400)
        self.assertIsInstance(body['error'], str)

    def test_post_events_capacity_zero_400(self):
        'Kapasite 0 ile POST /events 400 dondurur.'
        status, body = handle(TicketService(), 'POST', '/events', {'name': 'A', 'capacity': 0})
        self.assertEqual(status, 400)
        self.assertIsInstance(body['error'], str)

    def test_post_events_missing_name_400(self):
        'Eksik name alani POST /events icin 400 ve error metni dondurur.'
        status, body = handle(TicketService(), 'POST', '/events', {'capacity': 2})
        self.assertEqual(status, 400)
        self.assertIsInstance(body['error'], str)

    def test_post_events_missing_capacity_400(self):
        'Eksik capacity alani POST /events icin 400 dondurur.'
        status, body = handle(TicketService(), 'POST', '/events', {'name': 'A'})
        self.assertEqual(status, 400)
        self.assertIsInstance(body['error'], str)

    def test_post_events_no_body_400(self):
        'Gövde yokken POST /events 400 dondurur.'
        status, body = handle(TicketService(), 'POST', '/events', None)
        self.assertEqual(status, 400)
        self.assertIsInstance(body['error'], str)


class PostBookingTests(unittest.TestCase):
    def test_post_booking_201(self):
        'POST bookings basarili kayitta (201, {"remaining": n}) dondurur.'
        s, eid = new_event(capacity=2)
        self.assertEqual(handle(s, 'POST', '/events/%d/bookings' % eid, {'person': 'Ali'}), (201, {'remaining': 1}))

    def test_post_booking_unknown_event_404(self):
        'Olmayan etkinlige POST bookings 404 ve error metni dondurur.'
        status, body = handle(TicketService(), 'POST', '/events/99/bookings', {'person': 'Ali'})
        self.assertEqual(status, 404)
        self.assertIsInstance(body['error'], str)

    def test_post_booking_unknown_event_missing_person_404(self):
        'Olmayan etkinlik ve eksik person birlikteyse etkinlik once kontrol edilir: 404.'
        status, body = handle(TicketService(), 'POST', '/events/99/bookings', {})
        self.assertEqual(status, 404)
        self.assertIsInstance(body['error'], str)

    def test_post_booking_unknown_event_empty_person_404(self):
        'Olmayan etkinlik ve bos person birlikteyse etkinlik once kontrol edilir: 404.'
        status, body = handle(TicketService(), 'POST', '/events/99/bookings', {'person': ''})
        self.assertEqual(status, 404)
        self.assertIsInstance(body['error'], str)

    def test_post_booking_full_409(self):
        'Dolu etkinlige POST bookings 409 ve error metni dondurur.'
        s, eid = new_event(capacity=1)
        handle(s, 'POST', '/events/%d/bookings' % eid, {'person': 'Ali'})
        status, body = handle(s, 'POST', '/events/%d/bookings' % eid, {'person': 'Veli'})
        self.assertEqual(status, 409)
        self.assertIsInstance(body['error'], str)

    def test_post_booking_duplicate_409(self):
        'Ayni kisi icin tekrar POST bookings 409 dondurur.'
        s, eid = new_event(capacity=3)
        handle(s, 'POST', '/events/%d/bookings' % eid, {'person': 'Ali'})
        status, body = handle(s, 'POST', '/events/%d/bookings' % eid, {'person': 'Ali'})
        self.assertEqual(status, 409)
        self.assertIsInstance(body['error'], str)

    def test_post_booking_missing_person_409(self):
        'Gecerli etkinlikte person alani eksikse POST bookings 409 dondurur.'
        s, eid = new_event(capacity=2)
        status, body = handle(s, 'POST', '/events/%d/bookings' % eid, {})
        self.assertEqual(status, 409)
        self.assertIsInstance(body['error'], str)

    def test_post_booking_empty_person_409(self):
        'Gecerli etkinlikte bos person ile POST bookings 409 dondurur.'
        s, eid = new_event(capacity=2)
        status, body = handle(s, 'POST', '/events/%d/bookings' % eid, {'person': ' '})
        self.assertEqual(status, 409)
        self.assertIsInstance(body['error'], str)


class DeleteBookingTests(unittest.TestCase):
    def test_delete_booking_200(self):
        'DELETE bookings basarili iptalde (200, {"remaining": n}) dondurur.'
        s, eid = new_event(capacity=2)
        s.book(eid, 'Ali')
        self.assertEqual(handle(s, 'DELETE', '/events/%d/bookings/Ali' % eid), (200, {'remaining': 2}))

    def test_delete_unknown_event_404(self):
        'Olmayan etkinlikten DELETE bookings 404 dondurur.'
        status, body = handle(TicketService(), 'DELETE', '/events/99/bookings/Ali')
        self.assertEqual(status, 404)
        self.assertIsInstance(body['error'], str)

    def test_delete_not_booked_409(self):
        'Kayitli olmayan kisi icin DELETE bookings 409 dondurur.'
        s, eid = new_event(capacity=2)
        status, body = handle(s, 'DELETE', '/events/%d/bookings/Ali' % eid)
        self.assertEqual(status, 409)
        self.assertIsInstance(body['error'], str)


class GetEventTests(unittest.TestCase):
    def test_get_event_200(self):
        'GET /events/<id> (200, info) dondurur.'
        s, eid = new_event(capacity=2, name='Konser')
        s.book(eid, 'Ali')
        self.assertEqual(handle(s, 'GET', '/events/%d' % eid), (200, s.info(eid)))

    def test_get_unknown_event_404(self):
        'Olmayan etkinlik icin GET /events/<id> 404 ve error metni dondurur.'
        status, body = handle(TicketService(), 'GET', '/events/99')
        self.assertEqual(status, 404)
        self.assertIsInstance(body['error'], str)


class RoutingTests(unittest.TestCase):
    def test_unknown_method_404(self):
        'Desteklenmeyen yontem PUT /events icin 404 ve error metni dondurur.'
        status, body = handle(TicketService(), 'PUT', '/events', {'name': 'A', 'capacity': 1})
        self.assertEqual(status, 404)
        self.assertIsInstance(body['error'], str)

    def test_unknown_path_404(self):
        'Tanimsiz yol icin 404 ve error metni dondurur.'
        status, body = handle(TicketService(), 'GET', '/other')
        self.assertEqual(status, 404)
        self.assertIsInstance(body['error'], str)

    def test_non_numeric_id_get_404(self):
        'Sayi olmayan <id> ile GET /events/abc 404 dondurur.'
        status, body = handle(TicketService(), 'GET', '/events/abc')
        self.assertEqual(status, 404)
        self.assertIsInstance(body['error'], str)

    def test_non_numeric_id_post_booking_404(self):
        'Sayi olmayan <id> ile POST bookings 404 dondurur.'
        status, body = handle(TicketService(), 'POST', '/events/x/bookings', {'person': 'Ali'})
        self.assertEqual(status, 404)
        self.assertIsInstance(body['error'], str)

    def test_error_bodies_have_error_key(self):
        'Hata yanitlarinin govdesi yalnizca error anahtarli bir dict olur.'
        s = TicketService()
        responses = [
            handle(s, 'POST', '/events', {'name': '', 'capacity': 1}),
            handle(s, 'GET', '/events/5'),
            handle(s, 'DELETE', '/events/5/bookings/Ali'),
            handle(s, 'PUT', '/events'),
        ]
        for status, body in responses:
            self.assertIn(status, (400, 404, 409))
            self.assertEqual(set(body.keys()), {'error'})
            self.assertIsInstance(body['error'], str)


class HandleStateTests(unittest.TestCase):
    def test_handle_uses_given_service(self):
        'handle verilen TicketService uzerinde calisir; kayit o servisin info sonucunda gorunur.'
        s = TicketService()
        handle(s, 'POST', '/events', {'name': 'Konser', 'capacity': 2})
        handle(s, 'POST', '/events/1/bookings', {'person': 'Ali'})
        self.assertEqual(s.info(1)['attendees'], ['Ali'])

    def test_handle_keeps_no_state(self):
        'handle kendi durumunu tutmaz: baska bir servisteki etkinlik bu servise gorunmez.'
        s1 = TicketService()
        handle(s1, 'POST', '/events', {'name': 'Konser', 'capacity': 2})
        status, body = handle(TicketService(), 'GET', '/events/1')
        self.assertEqual(status, 404)
        self.assertEqual(set(body.keys()), {'error'})
