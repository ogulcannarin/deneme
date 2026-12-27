import unittest


def _lib():
    from oyuncak_api import ToyLibrary
    return ToyLibrary()


def _client():
    from fastapi.testclient import TestClient
    from oyuncak_api import app
    return TestClient(app)


class LibraryLendingTests(unittest.TestCase):
    def test_lent_toy_unavailable_to_others(self):
        """Ödünç verilen oyuncak başka üyeye verilemez; ikinci ödünç ValueError verir."""
        lib = _lib()
        lib.add_toy('t1', 'Lego')
        lib.checkout('m1', 't1')
        with self.assertRaises(ValueError):
            lib.checkout('m2', 't1')

    def test_returned_toy_available_again(self):
        """İade edilen oyuncak kuyruk yoksa return_toy ile None döner ve sonra başka üyeye ödünç verilebilir."""
        lib = _lib()
        lib.add_toy('t1', 'Lego')
        lib.checkout('m1', 't1')
        self.assertIsNone(lib.return_toy('t1'))
        lib.checkout('m2', 't1')
        with self.assertRaises(ValueError):
            lib.checkout('m3', 't1')

    def test_member_may_hold_three_toys(self):
        """Bir üye üç oyuncak alabilir; dördüncü ödünç ValueError verir, alınmaz ve o oyuncak başka üyeye ödünç verilebilir kalır."""
        lib = _lib()
        for t in ['t1', 't2', 't3', 't4']:
            lib.add_toy(t, t)
        lib.checkout('m1', 't1')
        lib.checkout('m1', 't2')
        lib.checkout('m1', 't3')
        with self.assertRaises(ValueError):
            lib.checkout('m1', 't4')
        lib.checkout('m2', 't4')

    def test_return_frees_member_limit(self):
        """Üye bir oyuncak iade edince dördüncü oyuncağı alabilir; alınan oyuncak başka üyeye verilemez ve üçüncü limit yeniden uygulanır."""
        lib = _lib()
        for t in ['t1', 't2', 't3', 't4', 't5']:
            lib.add_toy(t, t)
        lib.checkout('m1', 't1')
        lib.checkout('m1', 't2')
        lib.checkout('m1', 't3')
        with self.assertRaises(ValueError):
            lib.checkout('m1', 't4')
        lib.return_toy('t1')
        lib.checkout('m1', 't4')
        with self.assertRaises(ValueError):
            lib.checkout('m2', 't4')
        with self.assertRaises(ValueError):
            lib.checkout('m1', 't5')

    def test_join_queue_for_lent_toy_accepted(self):
        """Ödünçteki bir oyuncak için sıraya girilebilir; hata verilmez ve None döner."""
        lib = _lib()
        lib.add_toy('t1', 'Lego')
        lib.checkout('m1', 't1')
        self.assertIsNone(lib.join_queue('m2', 't1'))

    def test_return_reserves_for_front_of_queue(self):
        "ToyLibrary: add_toy(toy_id, name), checkout(member_id, toy_id), join_queue(member_id, toy_id); return_toy(toy_id) iade edilince kuyruk başındaki member_id'yi (ör. 'm2') döndürür."
        lib = _lib()
        lib.add_toy('t1', 'Lego')
        lib.checkout('m1', 't1')
        lib.join_queue('m2', 't1')
        lib.join_queue('m3', 't1')
        self.assertEqual(lib.return_toy('t1'), 'm2')

    def test_queue_is_first_in_first_out(self):
        """Kuyruk katılma sırasıyla (FIFO) işler; m2 oyuncağı alınca sıradaki m3 ayrılır."""
        lib = _lib()
        lib.add_toy('t1', 'Lego')
        lib.checkout('m1', 't1')
        lib.join_queue('m2', 't1')
        lib.join_queue('m3', 't1')
        self.assertEqual(lib.return_toy('t1'), 'm2')
        lib.checkout('m2', 't1')
        self.assertEqual(lib.return_toy('t1'), 'm3')

    def test_reserved_toy_not_lent_automatically(self):
        """Ayrılan oyuncak kendiliğinden ödünç verilmez; başka üye alamaz (ValueError), ayrılan üye checkout ile alabilir."""
        lib = _lib()
        lib.add_toy('t1', 'Lego')
        lib.checkout('m1', 't1')
        lib.join_queue('m2', 't1')
        lib.return_toy('t1')
        with self.assertRaises(ValueError):
            lib.checkout('m3', 't1')
        lib.checkout('m2', 't1')

    def test_reserved_member_at_limit_keeps_reservation(self):
        "ToyLibrary'de üye id'leri string (ör. 'ayse'); üç oyuncak tutan ayrılmış üye alamaz, diğer üye de alamaz (ValueError); ayrılmış üye bir oyuncak iade edince alır; boş kuyrukta return_toy None döner."
        lib = _lib()
        for t in ['lego', 'a1', 'a2', 'a3']:
            lib.add_toy(t, t)
        lib.checkout('m1', 'lego')
        lib.join_queue('ayse', 'lego')
        lib.checkout('ayse', 'a1')
        lib.checkout('ayse', 'a2')
        lib.checkout('ayse', 'a3')
        self.assertEqual(lib.return_toy('lego'), 'ayse')
        with self.assertRaises(ValueError):
            lib.checkout('ayse', 'lego')
        with self.assertRaises(ValueError):
            lib.checkout('m3', 'lego')
        self.assertIsNone(lib.return_toy('a1'))
        lib.checkout('ayse', 'lego')


class HttpApiTests(unittest.TestCase):
    def test_post_toys_registers_toy(self):
        """POST /toys ile çalışma zamanında eklenen oyuncak sonradan POST /loans ile ödünç alınabilir (2xx)."""
        client = _client()
        r = client.post('/toys', json={'toy_id': 'h1-t1', 'name': 'Top'})
        self.assertTrue(200 <= r.status_code < 300)
        r2 = client.post('/loans', json={'member_id': 'h1-m1', 'toy_id': 'h1-t1'})
        self.assertTrue(200 <= r2.status_code < 300)

    def test_loan_of_lent_toy_is_409(self):
        """Ödünçteki oyuncak için POST /loans 409 Conflict döner."""
        client = _client()
        client.post('/toys', json={'toy_id': 'h2-t1', 'name': 'Lego'})
        r = client.post('/loans', json={'member_id': 'h2-m1', 'toy_id': 'h2-t1'})
        self.assertTrue(200 <= r.status_code < 300)
        r2 = client.post('/loans', json={'member_id': 'h2-m2', 'toy_id': 'h2-t1'})
        self.assertEqual(r2.status_code, 409)

    def test_fourth_loan_is_409(self):
        """Üye üç oyuncak tutarken dördüncü ödünç POST /loans ile 409 Conflict döner."""
        client = _client()
        for i in range(1, 5):
            client.post('/toys', json={'toy_id': 'h3-t%d' % i, 'name': 'Oyuncak'})
        for i in range(1, 4):
            r = client.post('/loans', json={'member_id': 'h3-m1', 'toy_id': 'h3-t%d' % i})
            self.assertTrue(200 <= r.status_code < 300)
        r4 = client.post('/loans', json={'member_id': 'h3-m1', 'toy_id': 'h3-t4'})
        self.assertEqual(r4.status_code, 409)

    def test_queue_join_for_lent_toy_accepted(self):
        'POST /toys {toy_id, name} ile oyuncak eklenir; POST /loans {member_id, toy_id} ile ödünç verilir; ödünçteki oyuncak için POST /queue {member_id, toy_id} 2xx döndürmelidir.'
        client = _client()
        client.post('/toys', json={'toy_id': 'h5-t1', 'name': 'Bez'})
        client.post('/loans', json={'member_id': 'h5-m1', 'toy_id': 'h5-t1'})
        r = client.post('/queue', json={'member_id': 'h5-m2', 'toy_id': 'h5-t1'})
        self.assertTrue(200 <= r.status_code < 300)

    def test_returned_toy_reserved_for_queued_member_over_http(self):
        "POST /toys {toy_id, name}, POST /loans {member_id, toy_id}, POST /queue {member_id, toy_id}, POST /returns {toy_id} 2xx; sonra başka üyenin POST /loans'ı 409, sıradaki üyenin POST /loans'ı 2xx."
        client = _client()
        client.post('/toys', json={'toy_id': 'h6-t1', 'name': 'Araba'})
        client.post('/loans', json={'member_id': 'h6-m1', 'toy_id': 'h6-t1'})
        client.post('/queue', json={'member_id': 'h6-m2', 'toy_id': 'h6-t1'})
        r = client.post('/returns', json={'toy_id': 'h6-t1'})
        self.assertTrue(200 <= r.status_code < 300)
        r3 = client.post('/loans', json={'member_id': 'h6-m3', 'toy_id': 'h6-t1'})
        self.assertEqual(r3.status_code, 409)
        r2 = client.post('/loans', json={'member_id': 'h6-m2', 'toy_id': 'h6-t1'})
        self.assertTrue(200 <= r2.status_code < 300)
