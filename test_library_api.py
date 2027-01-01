import datetime
import unittest
import uuid
from decimal import Decimal

from fastapi.testclient import TestClient
from library_service import LibraryService
from library_api import create_app

DAY0 = datetime.date(2024, 1, 1)
DAY14 = datetime.date(2024, 1, 15)
DAY17 = datetime.date(2024, 1, 18)
DAY28 = datetime.date(2024, 1, 29)


def new_path():
    return '/tmp/library_test_' + uuid.uuid4().hex + '.db'


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.s = LibraryService(':memory:')

    def test_add_book_stores_fields_and_available_equals_copies(self):
        'add_book(title, author, isbn, copies) ile Dune, Frank Herbert, 978-0441013593, 2 saklanır; available 2 olur ve get_book aynı kitabı döner.'
        b = self.s.add_book('Dune', 'Frank Herbert', '978-0441013593', 2)
        self.assertEqual(b.title, 'Dune')
        self.assertEqual(b.author, 'Frank Herbert')
        self.assertEqual(b.isbn, '978-0441013593')
        self.assertEqual(b.copies, 2)
        self.assertEqual(b.available, 2)
        self.assertEqual(self.s.get_book(b.id).title, 'Dune')

    def test_invalid_book_fields_raise_value_error(self):
        'add_book boş title, boş author, boş isbn (sadece boşluk) veya copies -1 ile ValueError verir ve kitap eklemez.'
        cases = [('', 'A', 'I', 1), ('T', '  ', 'I', 1), ('T', 'A', '   ', 1), ('T', 'A', 'I', -1)]
        for title, author, isbn, copies in cases:
            with self.assertRaises(ValueError):
                self.s.add_book(title, author, isbn, copies)
        self.assertEqual(self.s.list_books(), [])

    def test_zero_copies_accepted(self):
        'add_book copies=0 ile kabul edilir; copies 0 ve available 0 olur.'
        b = self.s.add_book('T', 'A', 'I', 0)
        self.assertEqual(b.copies, 0)
        self.assertEqual(b.available, 0)

    def test_update_book_replaces_fields(self):
        'update_book(book_id, title, author, isbn, copies): New, Auth, I2, 3 yazılır; get_book (title, author, isbn, copies, available) = (New, Auth, I2, 3, 3) olur.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        self.s.update_book(b.id, 'New', 'Auth', 'I2', 3)
        g = self.s.get_book(b.id)
        self.assertEqual((g.title, g.author, g.isbn, g.copies, g.available), ('New', 'Auth', 'I2', 3, 3))

    def test_update_copies_below_loaned_conflicts(self):
        'update_book(book_id, title, author, isbn, copies): 2 kopya 1 ödünçte iken copies 0 RuntimeError verir, kayıt 2 ve available 1 kalır; copies 1 kabul edilir, available 0 olur.'
        b = self.s.add_book('A', 'B', 'I1', 2)
        m = self.s.register_member('Ali')
        self.s.borrow(m.id, b.id, DAY0)
        with self.assertRaises(RuntimeError):
            self.s.update_book(b.id, 'A', 'B', 'I1', 0)
        g = self.s.get_book(b.id)
        self.assertEqual((g.copies, g.available), (2, 1))
        self.s.update_book(b.id, 'A', 'B', 'I1', 1)
        g = self.s.get_book(b.id)
        self.assertEqual((g.copies, g.available), (1, 0))

    def test_delete_book_with_active_loan_conflicts(self):
        'delete_book(book_id) aktif ödüncü olan kitabı silmez: RuntimeError verir. return_loan(loan_id, gün) sonrası silme başarılı olur ve get_book KeyError verir.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b.id, DAY0)
        with self.assertRaises(RuntimeError):
            self.s.delete_book(b.id)
        self.assertEqual(self.s.get_book(b.id).title, 'A')
        self.s.return_loan(loan.id, DAY0)
        self.s.delete_book(b.id)
        with self.assertRaises(KeyError):
            self.s.get_book(b.id)

    def test_borrow_without_free_copy_conflicts_and_changes_nothing(self):
        'borrow(member_id, book_id, gün) (önce üye, sonra kitap): boş kopya yokken RuntimeError verir; kitap available 0 kalır ve ikinci üyenin loans_for_member listesi boş olur.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m1 = self.s.register_member('Ali')
        m2 = self.s.register_member('Veli')
        self.s.borrow(m1.id, b.id, DAY0)
        with self.assertRaises(RuntimeError):
            self.s.borrow(m2.id, b.id, DAY0)
        self.assertEqual(self.s.get_book(b.id).available, 0)
        self.assertEqual(self.s.loans_for_member(m2.id), [])

    def test_member_cannot_hold_fourth_loan(self):
        'borrow(member_id, book_id, gün): bir üyenin 4. aktif ödüncü RuntimeError verir ve loans_for_member 3 kayıt döner; return_loan(loan_id, gün) sonrası 4. borrow status active olur.'
        m = self.s.register_member('Ali')
        books = [self.s.add_book('B%d' % i, 'A', 'I%d' % i, 1) for i in range(4)]
        loans = [self.s.borrow(m.id, b.id, DAY0) for b in books[:3]]
        with self.assertRaises(RuntimeError):
            self.s.borrow(m.id, books[3].id, DAY0)
        self.assertEqual(len(self.s.loans_for_member(m.id)), 3)
        self.s.return_loan(loans[0].id, DAY0)
        loan4 = self.s.borrow(m.id, books[3].id, DAY0)
        self.assertEqual(loan4.status, 'active')

    def test_loan_due_date_is_14_days_after_loan(self):
        'borrow(member_id, book_id, gün) yeni ödünçte status active, loan_date gün ve due_date gün+14 olur; gün 2024-01-01 ise due_date 2024-01-15.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b.id, DAY0)
        self.assertEqual(loan.status, 'active')
        self.assertEqual(loan.loan_date, DAY0)
        self.assertEqual(loan.due_date, DAY14)

    def test_on_time_return_has_zero_fine(self):
        'return_loan(loan_id, gün): vade gününde iade status returned, days_overdue 0, fine Decimal 0 verir ve kopya tekrar available olur.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b.id, DAY0)
        r = self.s.return_loan(loan.id, DAY14)
        self.assertEqual(r.status, 'returned')
        self.assertEqual(r.days_overdue, 0)
        self.assertEqual(r.fine, Decimal('0'))
        self.assertEqual(self.s.get_book(b.id).available, 1)

    def test_late_return_charges_default_fine_per_day(self):
        'Varsayılan fine_per_day 1.00 ile return_loan(loan_id, gün) vade gününden 3 gün sonra days_overdue 3 ve fine Decimal 3.00 verir; sonra borrow yeni ödünç için active döner.'
        b1 = self.s.add_book('A', 'B', 'I1', 1)
        b2 = self.s.add_book('C', 'D', 'I2', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b1.id, DAY0)
        r = self.s.return_loan(loan.id, DAY17)
        self.assertEqual(r.days_overdue, 3)
        self.assertEqual(r.fine, Decimal('3.00'))
        loan2 = self.s.borrow(m.id, b2.id, DAY17)
        self.assertEqual(loan2.status, 'active')

    def test_fine_per_day_argument_is_used(self):
        'LibraryService(db, fine_per_day=Decimal 0.50) ile vade gününden 4 gün sonra return_loan days_overdue 4 ve fine Decimal 2.00 verir.'
        s = LibraryService(':memory:', fine_per_day=Decimal('0.50'))
        b = s.add_book('A', 'B', 'I1', 1)
        m = s.register_member('Ali')
        loan = s.borrow(m.id, b.id, DAY0)
        r = s.return_loan(loan.id, datetime.date(2024, 1, 19))
        self.assertEqual(r.days_overdue, 4)
        self.assertEqual(r.fine, Decimal('2.00'))

    def test_returning_inactive_loan_conflicts(self):
        'Aynı ödünç return_loan(loan_id, gün) ile ikinci kez iade edilirse RuntimeError verir.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b.id, DAY0)
        self.s.return_loan(loan.id, DAY0)
        with self.assertRaises(RuntimeError):
            self.s.return_loan(loan.id, DAY0)

    def test_unknown_ids_raise_key_error(self):
        'Bilinmeyen kitap, üye veya ödünç kimliği KeyError verir: get_book, get_member, borrow(member_id, book_id, gün), return_loan(loan_id, gün), loans_for_book, loans_for_member için 999.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        with self.assertRaises(KeyError):
            self.s.get_book(999)
        with self.assertRaises(KeyError):
            self.s.get_member(999)
        with self.assertRaises(KeyError):
            self.s.borrow(m.id, 999, DAY0)
        with self.assertRaises(KeyError):
            self.s.borrow(999, b.id, DAY0)
        with self.assertRaises(KeyError):
            self.s.return_loan(999, DAY0)
        with self.assertRaises(KeyError):
            self.s.loans_for_book(999)
        with self.assertRaises(KeyError):
            self.s.loans_for_member(999)

    def test_search_matches_title_or_author_casefold(self):
        'search_books(q) başlık veya yazarda q alt dizgesini str.casefold ile büyük/küçük harf duyarsız arar; Dune/Frank Herbert ve Emma/Jane Doe için eşleşmeyense [] döner.'
        self.s.add_book('Dune', 'Frank Herbert', 'I1', 1)
        self.s.add_book('Emma', 'Jane Doe', 'I2', 1)
        self.assertEqual([b.title for b in self.s.search_books('dune')], ['Dune'])
        self.assertEqual([b.title for b in self.s.search_books('HERBERT')], ['Dune'])
        self.assertEqual([b.title for b in self.s.search_books('jane doe')], ['Emma'])
        self.assertEqual(self.s.search_books('zzz'), [])

    def test_loan_history_per_book_and_member(self):
        'loans_for_book(book_id) ve loans_for_member(member_id) iade edilenler dahil tüm ödünçleri ödünç sırasıyla liste döner; kitap için status listesi returned, active olur.'
        b1 = self.s.add_book('B1', 'X', 'I1', 2)
        b2 = self.s.add_book('B2', 'X', 'I2', 2)
        m1 = self.s.register_member('Ali')
        m2 = self.s.register_member('Veli')
        l1 = self.s.borrow(m1.id, b1.id, DAY0)
        l2 = self.s.borrow(m2.id, b1.id, DAY0)
        l3 = self.s.borrow(m1.id, b2.id, DAY0)
        self.s.return_loan(l1.id, DAY0)
        book_loans = self.s.loans_for_book(b1.id)
        self.assertEqual([l.id for l in book_loans], [l1.id, l2.id])
        self.assertEqual([l.status for l in book_loans], ['returned', 'active'])
        self.assertEqual([l.id for l in self.s.loans_for_member(m1.id)], [l1.id, l3.id])

    def test_data_survives_restart(self):
        'Aynı SQLite dosyasıyla yeni LibraryService: get_book(id).title Dune, available 0; get_member(id).name Ali; loans_for_member(id) liste, uzunluk 1, status active.'
        path = new_path()
        s1 = LibraryService(path)
        b = s1.add_book('Dune', 'FH', 'I1', 1)
        m = s1.register_member('Ali')
        s1.borrow(m.id, b.id, DAY0)
        s2 = LibraryService(path)
        g = s2.get_book(b.id)
        self.assertEqual(g.title, 'Dune')
        self.assertEqual(g.available, 0)
        self.assertEqual(s2.get_member(m.id).name, 'Ali')
        loans = s2.loans_for_member(m.id)
        self.assertIsInstance(loans, list)
        self.assertEqual(len(loans), 1)
        self.assertEqual(loans[0].status, 'active')

    def test_blank_member_name_rejected(self):
        'register_member(name) boş veya yalnızca boşluk içeren name ile ValueError verir; Ali ile kayıt get_member(id).name olarak Ali döner.'
        with self.assertRaises(ValueError):
            self.s.register_member('   ')
        m = self.s.register_member('Ali')
        self.assertEqual(self.s.get_member(m.id).name, 'Ali')

    def test_renew_adds_period_to_old_due_date(self):
        'renew_loan(loan_id, renew_date): aktif ödüncün due_date değeri eski due_date + LOAN_PERIOD_DAYS (14) olur; loan_date 2024-01-01, renew_date 2024-01-10 ise due_date 2024-01-29, status active kalır.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b.id, DAY0)
        r = self.s.renew_loan(loan.id, datetime.date(2024, 1, 10))
        self.assertEqual(r.id, loan.id)
        self.assertEqual(r.status, 'active')
        self.assertEqual(r.due_date, DAY28)

    def test_renew_persists_due_date(self):
        'renew_loan sonrası loans_for_member ödüncün due_date değerini 2024-01-29 olarak gösterir.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b.id, DAY0)
        self.s.renew_loan(loan.id, DAY0)
        self.assertEqual(self.s.loans_for_member(m.id)[0].due_date, DAY28)

    def test_renew_on_due_date_allowed(self):
        'renew_loan renew_date vade gününe eşitken kabul edilir ve due_date 2024-01-15 + 14 = 2024-01-29 olur.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b.id, DAY0)
        r = self.s.renew_loan(loan.id, DAY14)
        self.assertEqual(r.due_date, DAY28)

    def test_renew_after_due_date_conflicts(self):
        'renew_loan renew_date vade gününden (2024-01-15) bir gün sonra ise RuntimeError verir ve due_date 2024-01-15 olarak kalır.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b.id, DAY0)
        with self.assertRaises(RuntimeError):
            self.s.renew_loan(loan.id, datetime.date(2024, 1, 16))
        self.assertEqual(self.s.loans_for_member(m.id)[0].due_date, DAY14)

    def test_renew_unknown_loan_key_error(self):
        'renew_loan bilinmeyen loan_id 999 ile KeyError verir.'
        with self.assertRaises(KeyError):
            self.s.renew_loan(999, DAY0)

    def test_renew_returned_loan_conflicts(self):
        'renew_loan iade edilmiş bir ödünçte RuntimeError verir.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b.id, DAY0)
        self.s.return_loan(loan.id, DAY0)
        with self.assertRaises(RuntimeError):
            self.s.renew_loan(loan.id, DAY0)

    def test_renew_before_loan_date_value_error(self):
        'renew_loan renew_date ödünç tarihinden (2024-01-01) bir gün önce ise ValueError verir.'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b.id, DAY0)
        with self.assertRaises(ValueError):
            self.s.renew_loan(loan.id, datetime.date(2023, 12, 31))

    def test_renew_many_times_each_adds_period(self):
        'Aynı ödünç renew_loan ile üç kez uzatılır: due_date sırasıyla 2024-01-29, 2024-02-12, 2024-02-26 olur (her seferinde +14).'
        b = self.s.add_book('A', 'B', 'I1', 1)
        m = self.s.register_member('Ali')
        loan = self.s.borrow(m.id, b.id, DAY0)
        dues = [self.s.renew_loan(loan.id, DAY0).due_date for _ in range(3)]
        self.assertEqual(dues, [datetime.date(2024, 1, 29), datetime.date(2024, 2, 12), datetime.date(2024, 2, 26)])


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.c = TestClient(create_app(new_path()))

    def add_book(self, isbn='I1', copies=1):
        r = self.c.post('/books', json={'title': 'Dune', 'author': 'Frank Herbert', 'isbn': isbn, 'copies': copies})
        return r.json()['id']

    def add_member(self, name='Ali'):
        return self.c.post('/members', json={'name': name}).json()['id']

    def test_book_crud_over_http(self):
        'POST /books (title, author, isbn, copies) 201 ve id döner; GET /books/{id} 200; PUT /books/{id} 200 copies 3; DELETE 204; sonra GET 404.'
        c = self.c
        r = c.post('/books', json={'title': 'Dune', 'author': 'Frank Herbert', 'isbn': '978-1', 'copies': 2})
        self.assertEqual(r.status_code, 201)
        bid = r.json()['id']
        g = c.get('/books/%d' % bid)
        self.assertEqual(g.status_code, 200)
        self.assertEqual(g.json()['title'], 'Dune')
        p = c.put('/books/%d' % bid, json={'title': 'Dune Messiah', 'author': 'Frank Herbert', 'isbn': '978-1', 'copies': 3})
        self.assertEqual(p.status_code, 200)
        self.assertEqual(p.json()['copies'], 3)
        d = c.delete('/books/%d' % bid)
        self.assertEqual(d.status_code, 204)
        self.assertEqual(c.get('/books/%d' % bid).status_code, 404)

    def test_invalid_book_body_gives_422(self):
        'POST /books boş title, boş isbn, copies -1 veya eksik author ile 422 döner.'
        bodies = [
            {'title': '', 'author': 'A', 'isbn': 'I', 'copies': 1},
            {'title': 'T', 'author': 'A', 'isbn': '  ', 'copies': 1},
            {'title': 'T', 'author': 'A', 'isbn': 'I', 'copies': -1},
            {'title': 'T', 'isbn': 'I', 'copies': 1},
        ]
        for body in bodies:
            self.assertEqual(self.c.post('/books', json=body).status_code, 422)

    def test_unknown_ids_give_404(self):
        'Bilinmeyen 999 kimlikleri 404: GET /books/999, GET /books/999/loans, GET /members/999, GET /members/999/loans, POST /loans/999/return (return_date), POST /loans (member_id 999).'
        c = self.c
        bid = self.add_book()
        self.assertEqual(c.get('/books/999').status_code, 404)
        self.assertEqual(c.get('/books/999/loans').status_code, 404)
        self.assertEqual(c.get('/members/999').status_code, 404)
        self.assertEqual(c.get('/members/999/loans').status_code, 404)
        self.assertEqual(c.post('/loans/999/return', json={'return_date': '2024-01-15'}).status_code, 404)
        r = c.post('/loans', json={'member_id': 999, 'book_id': bid, 'loan_date': '2024-01-01'})
        self.assertEqual(r.status_code, 404)

    def test_loan_flow_over_http(self):
        'POST /loans (member_id, book_id, loan_date 2024-01-01) 201, status active, due_date 2024-01-15; POST /loans/{id}/return (return_date 2024-01-18) 200, returned, days_overdue 3, fine 3.0.'
        c = self.c
        bid = self.add_book()
        mid = self.add_member()
        r = c.post('/loans', json={'member_id': mid, 'book_id': bid, 'loan_date': '2024-01-01'})
        self.assertEqual(r.status_code, 201)
        loan = r.json()
        self.assertEqual(loan['status'], 'active')
        self.assertEqual(loan['due_date'], '2024-01-15')
        ret = c.post('/loans/%d/return' % loan['id'], json={'return_date': '2024-01-18'})
        self.assertEqual(ret.status_code, 200)
        body = ret.json()
        self.assertEqual(body['status'], 'returned')
        self.assertEqual(body['days_overdue'], 3)
        self.assertEqual(float(body['fine']), 3.0)
        self.assertEqual(c.get('/books/%d' % bid).json()['available'], 1)

    def test_loan_conflicts_over_http(self):
        'Tek kopyalı kitapta ikinci üyenin POST /loans isteği 409 döner; ilk POST /loans 201 döner.'
        c = self.c
        bid = self.add_book(copies=1)
        m1 = self.add_member('Ali')
        m2 = self.add_member('Veli')
        first = c.post('/loans', json={'member_id': m1, 'book_id': bid, 'loan_date': '2024-01-01'})
        self.assertEqual(first.status_code, 201)
        second = c.post('/loans', json={'member_id': m2, 'book_id': bid, 'loan_date': '2024-01-01'})
        self.assertEqual(second.status_code, 409)

    def test_member_limit_over_http(self):
        'Aynı üyenin dördüncü POST /loans isteği 409 döner; ilk üç istek 201 döner.'
        c = self.c
        mid = self.add_member()
        books = [self.add_book(isbn='I%d' % i, copies=1) for i in range(4)]
        for bid in books[:3]:
            r = c.post('/loans', json={'member_id': mid, 'book_id': bid, 'loan_date': '2024-01-01'})
            self.assertEqual(r.status_code, 201)
        r = c.post('/loans', json={'member_id': mid, 'book_id': books[3], 'loan_date': '2024-01-01'})
        self.assertEqual(r.status_code, 409)

    def test_swagger_and_openapi_available(self):
        'GET /docs 200 ve Swagger sayfası döner; GET /openapi.json 200 ve paths anahtarlarında /books bulunur.'
        docs = self.c.get('/docs')
        self.assertEqual(docs.status_code, 200)
        self.assertIn('swagger', docs.text.lower())
        spec = self.c.get('/openapi.json')
        self.assertEqual(spec.status_code, 200)
        self.assertIn('/books', spec.json()['paths'])

    def test_renew_route_returns_updated_loan(self):
        'POST /loans/{id}/renew, gövde {"renew_date": "2024-01-10"} ile 200 döner; güncel ödünçte due_date 2024-01-29 ve status active olur.'
        c = self.c
        bid = self.add_book()
        mid = self.add_member()
        loan = c.post('/loans', json={'member_id': mid, 'book_id': bid, 'loan_date': '2024-01-01'}).json()
        r = c.post('/loans/%d/renew' % loan['id'], json={'renew_date': '2024-01-10'})
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body['id'], loan['id'])
        self.assertEqual(body['status'], 'active')
        self.assertEqual(body['due_date'], '2024-01-29')

    def test_renew_route_error_statuses(self):
        'POST /loans/999/renew (renew_date 2024-01-10) 404; iade edilmiş ödünç 409; vadesi geçmiş ödünç (renew_date 2024-01-20) 409; renew_date 2023-12-31 (ödünç tarihinden önce) 422 döner.'
        c = self.c
        bid = self.add_book()
        mid = self.add_member()
        self.assertEqual(c.post('/loans/999/renew', json={'renew_date': '2024-01-10'}).status_code, 404)
        loan = c.post('/loans', json={'member_id': mid, 'book_id': bid, 'loan_date': '2024-01-01'}).json()
        path = '/loans/%d/renew' % loan['id']
        self.assertEqual(c.post(path, json={'renew_date': '2024-01-20'}).status_code, 409)
        self.assertEqual(c.post(path, json={'renew_date': '2023-12-31'}).status_code, 422)
        c.post('/loans/%d/return' % loan['id'], json={'return_date': '2024-01-01'})
        self.assertEqual(c.post(path, json={'renew_date': '2024-01-05'}).status_code, 409)


if __name__ == '__main__':
    unittest.main()
