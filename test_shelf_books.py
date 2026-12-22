import unittest
from shelf_books import Book
from shelf_loans import Library


class BookTests(unittest.TestCase):
    def test_book_attributes(self):
        'Book(isbn, title, copies) sinifi: isbn, title ve copies alanlari verilen degerleri aynen tasir; ornek Book(\'978-1\', \'Dune\', 3) icin b.isbn \'978-1\', b.title \'Dune\', b.copies 3 olur.'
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
        "Library.borrow('978-1', member) with no free copy raises ValueError; available('978-1') stays 0, return_book('978-1', 'ali') then makes available 1, and return_book('978-1', 'veli') raises ValueError."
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
        "Library.return_book('978-1', 'veli') for a member who did not borrow it raises ValueError and available('978-1') is unchanged (1 after 'ali' borrowed from 2 copies)."
        lib = self.make_library(2)
        lib.borrow('978-1', 'ali')
        with self.assertRaises(ValueError):
            lib.return_book('978-1', 'veli')
        self.assertEqual(lib.available('978-1'), 1)

    def test_zero_copy_borrow_valueerror(self):
        "Library.borrow('978-0', member) raises ValueError when the book was added via add_book(Book('978-0', title, 0)) with 0 copies, the same error as when no copy is free."
        lib = Library()
        lib.add_book(Book('978-0', 'Dune', 0))
        with self.assertRaises(ValueError):
            lib.borrow('978-0', 'ali')

    def test_zero_copy_failed_borrow_keeps_available_zero(self):
        "After add_book(Book('978-0', 'Dune', 0)) and a failed Library.borrow('978-0', 'ali') raising ValueError, available('978-0') returns 0, not -1."
        lib = Library()
        lib.add_book(Book('978-0', 'Dune', 0))
        with self.assertRaises(ValueError):
            lib.borrow('978-0', 'ali')
        self.assertEqual(lib.available('978-0'), 0)

    def test_zero_copy_failed_borrow_not_in_loans(self):
        "After add_book(Book('978-0', 'Dune', 0)) and a failed Library.borrow('978-0', 'ali') raising ValueError, loans_of('ali') returns an empty list [] that does not contain '978-0'."
        lib = Library()
        lib.add_book(Book('978-0', 'Dune', 0))
        with self.assertRaises(ValueError):
            lib.borrow('978-0', 'ali')
        self.assertEqual(lib.loans_of('ali'), [])

    def test_zero_copy_failed_borrow_keeps_loan_limit(self):
        "After a failed borrow('978-0', 'ali') of a 0-copy book raising ValueError, borrow('978-1') and borrow('978-2') still succeed for 'ali' and loans_of('ali') returns ['978-1', '978-2']."
        lib = Library()
        lib.add_book(Book('978-0', 'Dune', 0))
        lib.add_book(Book('978-1', 'Kitap 1', 2))
        lib.add_book(Book('978-2', 'Kitap 2', 2))
        with self.assertRaises(ValueError):
            lib.borrow('978-0', 'ali')
        lib.borrow('978-1', 'ali')
        lib.borrow('978-2', 'ali')
        self.assertEqual(lib.loans_of('ali'), ['978-1', '978-2'])


class LoanLimitTests(unittest.TestCase):
    def make_library(self):
        lib = Library()
        for isbn in ('978-1', '978-2', '978-3'):
            lib.add_book(Book(isbn, 'Kitap ' + isbn, 2))
        return lib

    def test_member_can_borrow_two_books(self):
        'Bir uye iki farkli kitabi (978-1 ve 978-2) hatasiz odunc alabilir; loans_of 978-1 ve 978-2 dondurur.'
        lib = self.make_library()
        lib.borrow('978-1', 'ali')
        lib.borrow('978-2', 'ali')
        self.assertEqual(lib.loans_of('ali'), ['978-1', '978-2'])

    def test_third_borrow_raises_valueerror(self):
        "A member 'ali' who already borrowed '978-1' and '978-2' makes borrow('978-3', 'ali') raise ValueError; the limit is 2 concurrent loans per member."
        lib = self.make_library()
        lib.borrow('978-1', 'ali')
        lib.borrow('978-2', 'ali')
        with self.assertRaises(ValueError):
            lib.borrow('978-3', 'ali')

    def test_failed_third_borrow_keeps_records(self):
        'Basarisiz ucuncu borrow sonrasi 978-3 icin available 2 kalir ve loans_of degismeden 978-1, 978-2 dondurur.'
        lib = self.make_library()
        lib.borrow('978-1', 'ali')
        lib.borrow('978-2', 'ali')
        with self.assertRaises(ValueError):
            lib.borrow('978-3', 'ali')
        self.assertEqual(lib.available('978-3'), 2)
        self.assertEqual(lib.loans_of('ali'), ['978-1', '978-2'])

    def test_return_allows_borrow_again(self):
        'Uye 978-1 kitabini iade ettikten sonra 978-3 kitabini alabilir; loans_of 978-2 ve 978-3 dondurur.'
        lib = self.make_library()
        lib.borrow('978-1', 'ali')
        lib.borrow('978-2', 'ali')
        lib.return_book('978-1', 'ali')
        lib.borrow('978-3', 'ali')
        self.assertEqual(lib.loans_of('ali'), ['978-2', '978-3'])

    def test_limit_is_per_member(self):
        "After 'ali' borrows '978-1' and '978-2', borrow('978-3', 'veli') succeeds and loans_of('veli') returns ['978-3']."
        lib = self.make_library()
        lib.borrow('978-1', 'ali')
        lib.borrow('978-2', 'ali')
        lib.borrow('978-3', 'veli')
        self.assertEqual(lib.loans_of('veli'), ['978-3'])

    def test_loans_of_sorted(self):
        'loans_of, uyenin kitaplarini ISBN metin siralamasina gore (artan) dondurur; 978-3 once alinsa bile sonuc 978-1, 978-3 olur.'
        lib = self.make_library()
        lib.borrow('978-3', 'ali')
        lib.borrow('978-1', 'ali')
        self.assertEqual(lib.loans_of('ali'), ['978-1', '978-3'])

    def test_loans_of_only_own_loans(self):
        "loans_of('ali') takes a member name str and returns a sorted list of ISBN strings for that member only; after ali borrows '978-1' and veli borrows '978-2', it returns ['978-1']."
        lib = self.make_library()
        lib.borrow('978-1', 'ali')
        lib.borrow('978-2', 'veli')
        self.assertEqual(lib.loans_of('ali'), ['978-1'])

    def test_loans_of_returns_list(self):
        "Library.loans_of(member: str) returns a list object (not a tuple or set) of ISBN strings for a member who currently has a loan, e.g. borrow('978-1','ali') then loans_of('ali')."
        lib = self.make_library()
        lib.borrow('978-1', 'ali')
        self.assertIsInstance(lib.loans_of('ali'), list)

    def test_loans_of_empty_for_new_member(self):
        'Hic gormedigi bir uye icin loans_of bos liste [] dondurur.'
        lib = self.make_library()
        self.assertEqual(lib.loans_of('nobody'), [])

    def test_loans_of_empty_after_return(self):
        "After member 'ali' borrows '978-1' and returns it via return_book('978-1', 'ali'), loans_of('ali') returns an empty list []."
        lib = self.make_library()
        lib.borrow('978-1', 'ali')
        lib.return_book('978-1', 'ali')
        self.assertEqual(lib.loans_of('ali'), [])

    def test_unknown_isbn_at_limit_keyerror(self):
        "With 'ali' holding loans '978-1' and '978-2', borrow('000', 'ali') raises KeyError because the unknown-ISBN check runs before the per-member limit check."
        lib = self.make_library()
        lib.borrow('978-1', 'ali')
        lib.borrow('978-2', 'ali')
        with self.assertRaises(KeyError):
            lib.borrow('000', 'ali')


if __name__ == '__main__':
    unittest.main()
