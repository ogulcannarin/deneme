import unittest
import uuid
from datetime import date

from birthday_book import BirthdayBook
from birthday_cli import handle_command

TODAY = date(2025, 3, 10)


def new_path():
    return '/tmp/bday_' + uuid.uuid4().hex + '.json'


class AddTests(unittest.TestCase):
    def test_add_records_friend(self):
        '''add('Ayse', '15.03.1990') ile eklenen kişi all() içinde ('Ayse', date(1990,3,15)) tuple'ı olarak bulunur.'''
        book = BirthdayBook(new_path())
        book.add('Ayse', '15.03.1990')
        self.assertEqual(book.all(), [('Ayse', date(1990, 3, 15))])

    def test_add_name_with_several_words(self):
        '''add('Ali Can Veli', '01.02.2000') ile eklenen çok kelimeli ad, all() içinde tam olarak 'Ali Can Veli' ve date(2000,2,1) ile kalır.'''
        book = BirthdayBook(new_path())
        book.add('Ali Can Veli', '01.02.2000')
        self.assertEqual(book.all(), [('Ali Can Veli', date(2000, 2, 1))])

    def test_add_invalid_format_raises_value_error(self):
        '''DD.MM.YYYY biçimi dışındaki bir tarih (1990-03-15) ValueError verir.'''
        book = BirthdayBook(new_path())
        with self.assertRaises(ValueError):
            book.add('Ali', '1990-03-15')

    def test_add_impossible_date_raises_value_error(self):
        '''Var olmayan bir tarih (31.02.2020) ValueError verir.'''
        book = BirthdayBook(new_path())
        with self.assertRaises(ValueError):
            book.add('Ali', '31.02.2020')


class PersistenceTests(unittest.TestCase):
    def test_birthdays_survive_restart(self):
        '''BirthdayBook(path) ile add('Ayse', '15.03.1990') yapılan kayıt, aynı path ile yeniden oluşturulan BirthdayBook(path).all() içinde ('Ayse', date(1990,3,15)) olarak görünür.'''
        path = new_path()
        first = BirthdayBook(path)
        first.add('Ayse', '15.03.1990')
        second = BirthdayBook(path)
        self.assertEqual(second.all(), [('Ayse', date(1990, 3, 15))])


class AllTests(unittest.TestCase):
    def test_all_lists_every_friend(self):
        '''add ile eklenen her kişi all() listesinde (ad, date) tuple'ı olarak yer alır; örnekler '15.03.1990', '01.12.1985', '20.07.2001'.'''
        book = BirthdayBook(new_path())
        book.add('Ayse', '15.03.1990')
        book.add('Mehmet', '01.12.1985')
        book.add('Deniz', '20.07.2001')
        result = book.all()
        self.assertEqual(len(result), 3)
        self.assertIn(('Ayse', date(1990, 3, 15)), result)
        self.assertIn(('Mehmet', date(1985, 12, 1)), result)
        self.assertIn(('Deniz', date(2001, 7, 20)), result)


class UpcomingTests(unittest.TestCase):
    def test_birthday_today_is_included(self):
        "upcoming(bugün), add('Ayse', '10.03.1990') ile girilen bugünkü doğum gününü [('Ayse', date(1990,3,10))] olarak döndürmeli; tarih kaydedilen doğum tarihidir, sonraki yıldaki tarih değil."
        book = BirthdayBook(new_path())
        book.add('Ayse', '10.03.1990')
        self.assertEqual(book.upcoming(TODAY), [('Ayse', date(1990, 3, 10))])

    def test_default_window_is_30_days_inclusive(self):
        '''upcoming(bugün) days verilmezse 30 gün penceresi kullanır: add ile '09.04.1990' dahil, '10.04.1990' hariç; sonuç [('Dahil', date(1990,4,9))] listesidir; tarih kaydedilen doğum tarihidir.'''
        book = BirthdayBook(new_path())
        book.add('Dahil', '09.04.1990')
        book.add('Haric', '10.04.1990')
        result = book.upcoming(TODAY)
        self.assertEqual(result, [('Dahil', date(1990, 4, 9))])

    def test_days_argument_sets_window(self):
        '''upcoming(bugün, days=5) çağrısında add ile '13.03.1990' dahil, '20.03.1990' hariç; sonuç [('Yakin', date(1990,3,13))] listesidir; tarih kaydedilen doğum tarihidir.'''
        book = BirthdayBook(new_path())
        book.add('Yakin', '13.03.1990')
        book.add('Uzak', '20.03.1990')
        result = book.upcoming(TODAY, days=5)
        self.assertEqual(result, [('Yakin', date(1990, 3, 13))])

    def test_days_zero_only_today(self):
        '''upcoming(bugün, days=0) yalnızca bugünkü doğum günlerini döndürür: add ile '10.03.1990' dahil, '11.03.1990' hariç; sonuç [('Bugun', date(1990,3,10))] listesidir; tarih kaydedilen doğum tarihidir.'''
        book = BirthdayBook(new_path())
        book.add('Bugun', '10.03.1990')
        book.add('Yarin', '11.03.1990')
        result = book.upcoming(TODAY, days=0)
        self.assertEqual(result, [('Bugun', date(1990, 3, 10))])

    def test_sorted_nearest_first(self):
        '''upcoming(bugün) sonucu '12.03.1990' 'En Yakin', '20.03.1990' 'Orta', '30.03.1990' 'Uzak' kişilerini en yakın tarihten en uzağa sıralı döner.'''
        book = BirthdayBook(new_path())
        book.add('Uzak', '30.03.1990')
        book.add('En Yakin', '12.03.1990')
        book.add('Orta', '20.03.1990')
        names = [name for name, _ in book.upcoming(TODAY)]
        self.assertEqual(names, ['En Yakin', 'Orta', 'Uzak'])

    def test_returns_name_and_date_tuples(self):
        '''upcoming(bugün) her öğeyi (ad, datetime.date) tuple'ı olarak döndürür; add('Ayse', '12.03.1990') sonucu [('Ayse', date(1990,3,12))] olur; tarih kaydedilen doğum tarihidir.'''
        book = BirthdayBook(new_path())
        book.add('Ayse', '12.03.1990')
        result = book.upcoming(TODAY)
        self.assertEqual(result, [('Ayse', date(1990, 3, 12))])

    def test_wraps_over_year_end(self):
        '''upcoming(date(2025,12,20)) yıl sonunda, add ile '05.01.1990' girilen ocak doğum günü pencereye girer ve [('Deniz', date(1990,1,5))] listelenir; tarih kaydedilen doğum tarihidir, 2026 tarihi değildir.'''
        book = BirthdayBook(new_path())
        book.add('Deniz', '05.01.1990')
        result = book.upcoming(date(2025, 12, 20))
        self.assertEqual(result, [('Deniz', date(1990, 1, 5))])

    def test_passed_birthday_this_year_excluded(self):
        '''upcoming(bugün) add ile '01.01.1990' gibi pencere dışında kalan doğum günlerini listeye koymaz; sonuç boş liste [] olur.'''
        book = BirthdayBook(new_path())
        book.add('Gecmis', '01.01.1990')
        self.assertEqual(book.upcoming(TODAY), [])


class CliTests(unittest.TestCase):
    def test_cli_add_records_friend(self):
        '''add NAME DD.MM.YYYY komutu arkadaşı kaydeder: 'add Ali Can Veli 01.02.2000' sonrası all() içinde ('Ali Can Veli', date(2000,2,1)) bulunur.'''
        book = BirthdayBook(new_path())
        handle_command(book, 'add Ali Can Veli 01.02.2000', TODAY)
        self.assertIn(('Ali Can Veli', date(2000, 2, 1)), book.all())

    def test_cli_list_shows_name_and_date(self):
        '''list komutunun çıktısı her arkadaşın adını ve DD.MM.YYYY tarihini içerir; add('Ayse', '15.03.1990') sonrası çıktıda 'Ayse' ve '15.03.1990' metinleri geçer.'''
        book = BirthdayBook(new_path())
        book.add('Ayse', '15.03.1990')
        output = handle_command(book, 'list', TODAY)
        self.assertIn('Ayse', output)
        self.assertIn('15.03.1990', output)

    def test_cli_upcoming_shows_only_window(self):
        '''upcoming komutu pencere içindeki arkadaşı gösterir: bugün 10.03.2025 iken add('Yakin','12.03.1990') ve add('Uzakta','01.12.1990') sonrası çıktıda 'Yakin' ve '12.03.1990' geçer, 'Uzakta' geçmez.'''
        book = BirthdayBook(new_path())
        book.add('Yakin', '12.03.1990')
        book.add('Uzakta', '01.12.1990')
        output = handle_command(book, 'upcoming', TODAY)
        self.assertIn('Yakin', output)
        self.assertIn('12.03.1990', output)
        self.assertNotIn('Uzakta', output)

    def test_cli_upcoming_with_days_argument(self):
        '''upcoming 5 komutu pencereyi 5 güne göre daraltır: bugün 10.03.2025 iken add('Yakin','13.03.1990') ve add('Orta','20.03.1990') sonrası çıktıda 'Yakin' geçer, 'Orta' geçmez.'''
        book = BirthdayBook(new_path())
        book.add('Yakin', '13.03.1990')
        book.add('Orta', '20.03.1990')
        output = handle_command(book, 'upcoming 5', TODAY)
        self.assertIn('Yakin', output)
        self.assertNotIn('Orta', output)


if __name__ == '__main__':
    unittest.main()
