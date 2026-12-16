import unittest
from shelf_books import Book
from shelf_loans import Library


class BookTests(unittest.TestCase):
    def test_book_attributes(self):
        "Book(isbn, title, copies) sinifi: isbn, title ve copies alanlari verilen degerleri aynen tasir; ornek Book('978-1', 'Dune', 3) icin b.isbn '978-1', b.title 'Dune', b.copies 3 olur."
        b = Book('978-1', 'Dune', 3)
        self.assertEqual(b.isbn, '978-1')
        self.assertEqual(b.title, 'Dune')
        self.assertEqual(b.copies, 3)

    def test_negative_copies_rejected(self):
        'copies 0 dan kucukse Book kurucusu ValueError firlatir (copies = -1).'
        with self.assertRaises(ValueError):
            Book('978-1', 'Dune', -1)

    def test_zero_copies_accepted(self):
        'copies = 0 kabul edilir; ValueError firlatilmaz ve copies 0 olarak tutulur.'
        b = Book('978-1', 'Dune', 0)
        self.assertEqual(b.copies, 0)

    def test_empty_isbn_rejected(self):
        'Bos isbn (empty string) ile Book kurucusu ValueError firlatir.'
        with self.assertRaises(ValueError):
            Book('', 'Dune', 1)

    def test_empty_title_rejected(self):
        'Bos title (empty string) ile Book kurucusu ValueError firlatir.'
        with self.assertRaises(ValueError):
            Book('978-1', '', 1)


class LibraryTests(unittest.TestCase):
    def make_library(self, copies=2):
        lib = Library()
        lib.add_book(Book('978-1', 'Dune', copies))
        return lib

    def test_add_book_returns_none_and_sets_copies(self):
        "Library.add_book(Book('978-1', 'Dune', 4)) None dondurur; ardindan available('978-1') 4 olmali (isbn argumani '978-1' metin olarak verilir)."
        lib = Library()
        result = lib.add_book(Book('978-1', 'Dune', 4))
        self.assertIsNone(result)
        self.assertEqual(lib.available('978-1'), 4)

    def test_duplicate_isbn_rejected(self):
        'Ayni isbn ile ikinci add_book cagrisi ValueError firlatir.'
        lib = self.make_library()
        with self.assertRaises(ValueError):
            lib.add_book(Book('978-1', 'Other', 1))

    def test_borrow_decreases_available(self):
        "borrow('978-1', 'ali') sonrasi available('978-1') bir azalir; ayni uye tekrar borrow ederse ValueError; return_book('978-1', 'ali') sonrasi available geri artar."
        lib = self.make_library(2)
        lib.borrow('978-1', 'ali')
        self.assertEqual(lib.available('978-1'), 1)
        with self.assertRaises(ValueError):
            lib.borrow('978-1', 'ali')
        lib.return_book('978-1', 'ali')
        self.assertEqual(lib.available('978-1'), 2)

    def test_borrow_last_copy_leaves_zero(self):
        "Tek kopyali '978-1' isbn'i icin borrow('978-1', 'ali') cagrildiktan sonra available('978-1') 0 olmali."
        lib = self.make_library(1)
        lib.borrow('978-1', 'ali')
        self.assertEqual(lib.available('978-1'), 0)

    def test_different_members_can_borrow_same_isbn(self):
        "Iki farkli uye ('ali' ve 'veli') borrow('978-1', uye) ile ayni isbn'den birer kopya alabilir; sonra available('978-1') 0 olmali."
        lib = self.make_library(2)
        lib.borrow('978-1', 'ali')
        lib.borrow('978-1', 'veli')
        self.assertEqual(lib.available('978-1'), 0)

    def test_borrow_unknown_isbn_keyerror(self):
        'Kitap yokken borrow KeyError firlatir.'
        lib = Library()
        with self.assertRaises(KeyError):
            lib.borrow('000', 'ali')

    def test_borrow_without_copy_valueerror(self):
        "Tek kopyali '978-1' icin 'ali' odunc aldiktan sonra borrow('978-1', 'veli') ValueError firlatmali."
        lib = self.make_library(1)
        lib.borrow('978-1', 'ali')
        with self.assertRaises(ValueError):
            lib.borrow('978-1', 'veli')

    def test_borrow_same_member_twice_valueerror(self):
        "Uye 'ali' '978-1' kitabini zaten odunc aldiysa borrow('978-1', 'ali') bos kopya olsa bile ValueError firlatmali."
        lib = self.make_library(3)
        lib.borrow('978-1', 'ali')
        with self.assertRaises(ValueError):
            lib.borrow('978-1', 'ali')

    def test_return_increases_available(self):
        "borrow('978-1', 'ali') ardindan return_book('978-1', 'ali') cagrildiktan sonra available('978-1') 1 olmali."
        lib = self.make_library(1)
        lib.borrow('978-1', 'ali')
        lib.return_book('978-1', 'ali')
        self.assertEqual(lib.available('978-1'), 1)

    def test_return_then_borrow_again(self):
        "return_book('978-1', 'ali') ile iade edildikten sonra borrow('978-1', 'ali') basarili olmali ve available('978-1') 0 donmeli."
        lib = self.make_library(1)
        lib.borrow('978-1', 'ali')
        lib.return_book('978-1', 'ali')
        lib.borrow('978-1', 'ali')
        self.assertEqual(lib.available('978-1'), 0)

    def test_return_not_borrowed_valueerror(self):
        "Uye 'ali' '978-1' kitabini odunc almamissa return_book('978-1', 'ali') ValueError firlatmali."
        lib = self.make_library(1)
        with self.assertRaises(ValueError):
            lib.return_book('978-1', 'ali')

    def test_return_unknown_isbn_valueerror(self):
        'Bilinmeyen isbn icin return_book ValueError firlatir (KeyError degil).'
        lib = Library()
        with self.assertRaises(ValueError):
            lib.return_book('000', 'ali')

    def test_available_returns_int(self):
        "available('978-1') kitap icin int tipinde deger dondurmeli (isbn argumani metin '978-1'); iki kopyali kitapta deger 2 olmali."
        lib = self.make_library(2)
        value = lib.available('978-1')
        self.assertIsInstance(value, int)
        self.assertEqual(value, 2)

    def test_available_unknown_keyerror(self):
        'Kitap yokken available KeyError firlatir.'
        lib = Library()
        with self.assertRaises(KeyError):
            lib.available('000')

    def test_failed_add_leaves_library_unchanged(self):
        "Ayni isbn '978-1' ile ikinci add_book(Book('978-1', 'Other', 9)) ValueError firlatmali; sonra available('978-1') degismemis kalmali."
        lib = self.make_library(2)
        with self.assertRaises(ValueError):
            lib.add_book(Book('978-1', 'Other', 9))
        self.assertEqual(lib.available('978-1'), 2)

    def test_failed_borrow_leaves_library_unchanged(self):
        'Hatali borrow (bos kopya yok) sonrasi available ve uyenin durumu degismez.'
        lib = self.make_library(1)
        lib.borrow('978-1', 'ali')
        with self.assertRaises(ValueError):
            lib.borrow('978-1', 'veli')
        self.assertEqual(lib.available('978-1'), 0)
        lib.return_book('978-1', 'ali')
        self.assertEqual(lib.available('978-1'), 1)
        with self.assertRaises(ValueError):
            lib.return_book('978-1', 'veli')

    def test_failed_return_leaves_library_unchanged(self):
        'Hatali return_book sonrasi available sayisi degismez.'
        lib = self.make_library(2)
        lib.borrow('978-1', 'ali')
        with self.assertRaises(ValueError):
            lib.return_book('978-1', 'veli')
        self.assertEqual(lib.available('978-1'), 1)


if __name__ == '__main__':
    unittest.main()
