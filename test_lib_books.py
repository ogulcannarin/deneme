import unittest
from lib_books import Book
from lib_lending import Library


class BookTests(unittest.TestCase):
    def test_book_attributes_stored(self):
        "Book('111', 'Dune', 3) oluşturulunca b.isbn == '111', b.title == 'Dune' ve b.copies == 3 olmalı; alanlar bu adlarla saklanmalı (lib_books.py, Book sınıfı)."
        b = Book('111', 'Dune', 3)
        self.assertEqual(b.isbn, '111')
        self.assertEqual(b.title, 'Dune')
        self.assertEqual(b.copies, 3)

    def test_book_zero_copies_accepted(self):
        'copies = 0 kabul edilir; Book olusur ve copies 0 olur.'
        b = Book('111', 'Dune', 0)
        self.assertEqual(b.copies, 0)

    def test_book_negative_copies_rejected(self):
        'copies -1 ise Book kurucusu ValueError firlatir.'
        with self.assertRaises(ValueError):
            Book('111', 'Dune', -1)

    def test_book_empty_isbn_rejected(self):
        'isbn bos string ise Book kurucusu ValueError firlatir.'
        with self.assertRaises(ValueError):
            Book('', 'Dune', 1)

    def test_book_empty_title_rejected(self):
        'title bos string ise Book kurucusu ValueError firlatir.'
        with self.assertRaises(ValueError):
            Book('111', '', 1)


class LibraryTests(unittest.TestCase):
    def setUp(self):
        'Her test icin bos bir Library olusturulur.'
        self.lib = Library()

    def test_add_book_makes_copies_available(self):
        'add_book kitabi ekler; available eklenen kitabin copies degerini dondurur.'
        self.lib.add_book(Book('111', 'Dune', 3))
        self.assertEqual(self.lib.available('111'), 3)

    def test_add_duplicate_isbn_rejected(self):
        'Ayni isbn ile ikinci add_book ValueError firlatir ve ilk kitap degismez.'
        self.lib.add_book(Book('111', 'Dune', 3))
        with self.assertRaises(ValueError):
            self.lib.add_book(Book('111', 'Other', 5))
        self.assertEqual(self.lib.available('111'), 3)

    def test_borrow_reduces_available(self):
        'borrow bir kopya oduncer verir; available bir azalir.'
        self.lib.add_book(Book('111', 'Dune', 2))
        self.lib.borrow('111', 'ali')
        self.assertEqual(self.lib.available('111'), 1)

    def test_borrow_unknown_isbn_keyerror(self):
        'Kitap yoksa borrow KeyError firlatir.'
        with self.assertRaises(KeyError):
            self.lib.borrow('999', 'ali')

    def test_borrow_up_to_copies_then_no_free_copy(self):
        'copies kadar kopya odunc verilebilir (2 kopya icin ali ve veli basarili); sonraki borrow ValueError firlatir.'
        self.lib.add_book(Book('111', 'Dune', 2))
        self.lib.borrow('111', 'ali')
        self.lib.borrow('111', 'veli')
        self.assertEqual(self.lib.available('111'), 0)
        with self.assertRaises(ValueError):
            self.lib.borrow('111', 'can')

    def test_borrow_same_member_twice_rejected(self):
        'Uye ayni kitabi zaten oduncse ikinci borrow ValueError firlatir ve kopya sayisi degismez.'
        self.lib.add_book(Book('111', 'Dune', 2))
        self.lib.borrow('111', 'ali')
        with self.assertRaises(ValueError):
            self.lib.borrow('111', 'ali')
        self.assertEqual(self.lib.available('111'), 1)

    def test_return_frees_copy(self):
        'return_book uyenin kopyasini geri alir; kopya tekrar bos olur ve baska uye odunc alabilir.'
        self.lib.add_book(Book('111', 'Dune', 1))
        self.lib.borrow('111', 'ali')
        self.lib.return_book('111', 'ali')
        self.assertEqual(self.lib.available('111'), 1)
        self.lib.borrow('111', 'veli')
        self.assertEqual(self.lib.available('111'), 0)

    def test_return_not_borrowed_rejected(self):
        'Uye kitabi odunc almamissa return_book ValueError firlatir.'
        self.lib.add_book(Book('111', 'Dune', 1))
        with self.assertRaises(ValueError):
            self.lib.return_book('111', 'ali')

    def test_available_counts_free_copies(self):
        'available, copies eksi aktif oduncleri dondurur (3 kopya, 2 odunc: 1).'
        self.lib.add_book(Book('111', 'Dune', 3))
        self.lib.borrow('111', 'ali')
        self.lib.borrow('111', 'veli')
        self.assertEqual(self.lib.available('111'), 1)

    def test_available_unknown_isbn_keyerror(self):
        'Kitap yoksa available KeyError firlatir.'
        with self.assertRaises(KeyError):
            self.lib.available('999')

    def test_failed_borrow_leaves_records_unchanged(self):
        'Basarisiz borrow (kopya yok) kayitlari degistirmez: available 0 kalir, iade sonrasi 1 olur.'
        self.lib.add_book(Book('111', 'Dune', 1))
        self.lib.borrow('111', 'ali')
        with self.assertRaises(ValueError):
            self.lib.borrow('111', 'veli')
        self.assertEqual(self.lib.available('111'), 0)
        self.lib.return_book('111', 'ali')
        self.assertEqual(self.lib.available('111'), 1)

    def test_failed_return_leaves_records_unchanged(self):
        'Basarisiz return_book (odunc alinmamis) available degerini degistirmez.'
        self.lib.add_book(Book('111', 'Dune', 2))
        self.lib.borrow('111', 'ali')
        with self.assertRaises(ValueError):
            self.lib.return_book('111', 'veli')
        self.assertEqual(self.lib.available('111'), 1)


if __name__ == '__main__':
    unittest.main()
