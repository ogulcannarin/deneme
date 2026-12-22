import unittest
from contact_record import Contact
from contact_repo import ContactRepo
from contact_service import ContactService

NL = chr(10)
P1 = '+905551234567'
P2 = '1234567'
P3 = '7654321'


class ContactRecordTests(unittest.TestCase):
    def test_contact_attributes(self):
        "Contact(7, 'Ali', geçerli telefon) id=7, name='Ali', phone=verilen telefon öznitelikleriyle saklar; değerler aynen korunur."
        c = Contact(7, 'Ali', P1)
        self.assertEqual(c.id, 7)
        self.assertEqual(c.name, 'Ali')
        self.assertEqual(c.phone, P1)

    def test_contact_equal_fields(self):
        """Alanları aynı iki Contact eşittir; herhangi bir alan farklıysa eşit değildir."""
        self.assertEqual(Contact(1, 'Ali', P2), Contact(1, 'Ali', P2))
        self.assertNotEqual(Contact(1, 'Ali', P2), Contact(1, 'Ali', P3))
        self.assertNotEqual(Contact(1, 'Ali', P2), Contact(2, 'Ali', P2))
        self.assertNotEqual(Contact(1, 'Ali', P2), Contact(1, 'Veli', P2))

    def test_contact_id_zero_rejected(self):
        """id 0 ise ValueError fırlatılır."""
        with self.assertRaises(ValueError):
            Contact(0, 'Ali', P2)

    def test_contact_id_one_accepted(self):
        """id tam 1 kabul edilir ve id özniteliğinde saklanır."""
        self.assertEqual(Contact(1, 'Ali', P2).id, 1)

    def test_contact_blank_name_rejected(self):
        """Boş veya yalnız boşluklardan oluşan ad ValueError fırlatır."""
        with self.assertRaises(ValueError):
            Contact(1, '', P2)
        with self.assertRaises(ValueError):
            Contact(1, '   ', P2)

    def test_contact_name_with_pipe_rejected(self):
        """Ad '|' karakteri içeriyorsa ValueError fırlatılır."""
        with self.assertRaises(ValueError):
            Contact(1, 'A|B', P2)

    def test_contact_name_with_newline_rejected(self):
        """Ad satır sonu karakteri içeriyorsa ValueError fırlatılır."""
        with self.assertRaises(ValueError):
            Contact(1, 'A' + NL + 'B', P2)

    def test_contact_name_valid_accepted(self):
        "Boşluk ve Türkçe harf içeren 'Ayşe Y' adı Contact'ta kabul edilir ve name özniteliğinde aynen 'Ayşe Y' olarak saklanır."
        self.assertEqual(Contact(1, 'Ayşe Y', P2).name, 'Ayşe Y')

    def test_phone_seven_digits_accepted(self):
        "Başında + olmayan 7 rakamlı '1234567' telefonu Contact'ta kabul edilir ve phone özniteliğinde aynen saklanır."
        self.assertEqual(Contact(1, 'A', '1234567').phone, '1234567')

    def test_phone_fifteen_digits_accepted(self):
        """Başında + olmayan 15 rakamlı telefon kabul edilir ve phone özniteliğinde saklanır."""
        self.assertEqual(Contact(1, 'A', '1' * 15).phone, '1' * 15)

    def test_phone_leading_plus_accepted(self):
        "Başında tek '+' bulunan 7 rakamlı '+1234567' telefonu Contact'ta kabul edilir ve phone özniteliğinde aynen saklanır."
        self.assertEqual(Contact(1, 'A', '+1234567').phone, '+1234567')

    def test_phone_six_digits_rejected(self):
        """Başında + olmayan 6 rakamlı telefon ValueError fırlatır."""
        with self.assertRaises(ValueError):
            Contact(1, 'A', '123456')

    def test_phone_sixteen_digits_rejected(self):
        """16 rakamlı telefon ValueError fırlatır."""
        with self.assertRaises(ValueError):
            Contact(1, 'A', '1' * 16)

    def test_phone_letters_rejected(self):
        """Harf içeren telefon ValueError fırlatır."""
        with self.assertRaises(ValueError):
            Contact(1, 'A', 'abc1234567')

    def test_phone_double_plus_rejected(self):
        """Çift + ile başlayan telefon ValueError fırlatır."""
        with self.assertRaises(ValueError):
            Contact(1, 'A', '++1234567')

    def test_phone_inner_space_rejected(self):
        """Rakamlar arasında boşluk içeren telefon ValueError fırlatır."""
        with self.assertRaises(ValueError):
            Contact(1, 'A', '123 4567')


class ContactRepoTests(unittest.TestCase):
    def test_add_then_get(self):
        """add ile eklenen kayıt get(id) ile aynı alanlarla geri alınır."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', P2))
        self.assertEqual(repo.get(1), Contact(1, 'Ali', P2))

    def test_add_duplicate_id_rejected(self):
        """Aynı id ile ikinci add çağrısı ValueError fırlatır."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', P2))
        with self.assertRaises(ValueError):
            repo.add(Contact(1, 'Veli', P3))

    def test_get_missing_key_error(self):
        """Var olmayan id için get KeyError fırlatır."""
        with self.assertRaises(KeyError):
            ContactRepo().get(5)

    def test_update_replaces_record(self):
        """update aynı id'li kaydı yeni alanlarla değiştirir."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', P2))
        repo.update(Contact(1, 'Veli', P3))
        self.assertEqual(repo.get(1), Contact(1, 'Veli', P3))
        self.assertEqual(len(repo.all()), 1)

    def test_update_missing_key_error(self):
        """Var olmayan id için update KeyError fırlatır."""
        with self.assertRaises(KeyError):
            ContactRepo().update(Contact(3, 'Ali', P2))

    def test_delete_removes_record(self):
        """delete kaydı siler; sonrasında get KeyError fırlatır."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', P2))
        repo.delete(1)
        with self.assertRaises(KeyError):
            repo.get(1)
        self.assertEqual(repo.all(), [])

    def test_delete_missing_key_error(self):
        """Var olmayan id için delete KeyError fırlatır."""
        with self.assertRaises(KeyError):
            ContactRepo().delete(9)

    def test_all_sorted_by_id(self):
        """all tüm kayıtları id sırasıyla liste olarak döndürür."""
        repo = ContactRepo()
        repo.add(Contact(3, 'C', P2))
        repo.add(Contact(1, 'A', P3))
        repo.add(Contact(2, 'B', P1))
        self.assertEqual([c.id for c in repo.all()], [1, 2, 3])

    def test_dump_line_format(self):
        """dump her kayıt için 'id|name|phone' satırı üretir, id sırasıyla, satırlar satır sonuyla birleşir, sonda satır sonu yoktur."""
        repo = ContactRepo()
        repo.add(Contact(2, 'Veli', P3))
        repo.add(Contact(1, 'Ali', P2))
        self.assertEqual(repo.dump(), '1|Ali|1234567' + NL + '2|Veli|7654321')

    def test_dump_empty_repo(self):
        """Boş depoda dump boş metin döndürür."""
        self.assertEqual(ContactRepo().dump(), '')

    def test_load_round_trip(self):
        """load(dump()) aynı kayıtları id sırasıyla geri verir."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali Veli', P1))
        repo.add(Contact(4, 'Ayşe', P2))
        back = ContactRepo.load(repo.dump())
        self.assertEqual(back.all(), repo.all())

    def test_load_empty_string(self):
        """load('') boş bir depo verir."""
        self.assertEqual(ContactRepo.load('').all(), [])

    def test_load_wrong_field_count(self):
        """Üç alanı olmayan satır ValueError fırlatır."""
        for text in ['1|Ali', '1|Ali|1234567|x']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    ContactRepo.load(text)

    def test_load_non_integer_id(self):
        "ContactRepo.load('x|Ali|1234567') id tam sayı olmadığı için ValueError fırlatır."
        with self.assertRaises(ValueError):
            ContactRepo.load('x|Ali|1234567')

    def test_load_invalid_record(self):
        "ContactRepo.load('1||1234567') boş ad içeren geçersiz kayıt nedeniyle ValueError fırlatır."
        with self.assertRaises(ValueError):
            ContactRepo.load('1||1234567')

    def test_load_repeated_id(self):
        """Aynı id iki kez geçerse load ValueError fırlatır."""
        with self.assertRaises(ValueError):
            ContactRepo.load('1|Ali|1234567' + NL + '1|Veli|7654321')


class ContactServiceTests(unittest.TestCase):
    def make(self):
        repo = ContactRepo()
        return repo, ContactService(repo)

    def test_service_keeps_repo(self):
        """ContactService(repo) verilen depoyu repo özniteliğinde tutar."""
        repo = ContactRepo()
        self.assertIs(ContactService(repo).repo, repo)

    def test_register_empty_repo_gets_id_one(self):
        "Boş depoda register('Ali', telefon) id=1, name='Ali' ve verilen telefonu olan bir Contact döndürür."
        repo, svc = self.make()
        c = svc.register('Ali', P2)
        self.assertEqual(c.id, 1)
        self.assertEqual(c.name, 'Ali')
        self.assertEqual(c.phone, P2)

    def test_register_next_id_after_largest(self):
        """register yeni id'yi mevcut en büyük id + 1 yapar (boşluklu id'lerde de)."""
        repo, svc = self.make()
        repo.add(Contact(5, 'Ali', P2))
        self.assertEqual(svc.register('Veli', P3).id, 6)

    def test_register_stores_contact(self):
        """register ettiği kişiyi depoya ekler."""
        repo, svc = self.make()
        c = svc.register('Ali', P2)
        self.assertEqual(repo.get(c.id), c)

    def test_register_duplicate_phone_rejected(self):
        """Telefonu zaten kayıtlı biri için register ValueError fırlatır ve depo değişmez."""
        repo, svc = self.make()
        svc.register('Ali', P1)
        with self.assertRaises(ValueError):
            svc.register('Veli', P1)
        self.assertEqual(len(repo.all()), 1)

    def test_register_invalid_name_rejected(self):
        "register('A|B', telefon) ad '|' içerdiği için ValueError fırlatır ve sonrasında depo boş kalır (all() == [])."
        repo, svc = self.make()
        with self.assertRaises(ValueError):
            svc.register('A|B', P2)
        self.assertEqual(repo.all(), [])

    def test_register_invalid_phone_rejected(self):
        """Geçersiz telefon (5 rakam) ile register ValueError fırlatır ve depo boş kalır."""
        repo, svc = self.make()
        with self.assertRaises(ValueError):
            svc.register('Ali', '12345')
        self.assertEqual(repo.all(), [])

    def test_rename_returns_and_stores(self):
        """rename güncellenmiş Contact döndürür ve depodaki adı değiştirir."""
        repo, svc = self.make()
        repo.add(Contact(1, 'Ali', P2))
        c = svc.rename(1, 'Veli')
        self.assertEqual(c, Contact(1, 'Veli', P2))
        self.assertEqual(repo.get(1), Contact(1, 'Veli', P2))

    def test_rename_missing_id_key_error(self):
        """Var olmayan id için rename KeyError fırlatır."""
        repo, svc = self.make()
        with self.assertRaises(KeyError):
            svc.rename(3, 'Veli')

    def test_rename_invalid_name_value_error(self):
        "rename(1, 'A|B') ValueError fırlatır; mevcut ad 'Ali' değişmez, repo.get(1).name == 'Ali' kalır."
        repo, svc = self.make()
        repo.add(Contact(1, 'Ali', P2))
        with self.assertRaises(ValueError):
            svc.rename(1, 'A|B')
        self.assertEqual(repo.get(1).name, 'Ali')

    def test_search_prefix_case_insensitive(self):
        """search önek eşleşmesini büyük/küçük harf duyarsız yapar."""
        repo, svc = self.make()
        repo.add(Contact(1, 'Ali', P1))
        repo.add(Contact(2, 'ali', P2))
        repo.add(Contact(3, 'Veli', P3))
        self.assertEqual([c.id for c in svc.search('AL')], [1, 2])

    def test_search_ordering_casefold(self):
        """search adları casefold() ile karşılaştırır: 'aB' (id 2) 'Ac' (id 1)'den önce gelir."""
        repo, svc = self.make()
        repo.add(Contact(1, 'Ac', P1))
        repo.add(Contact(2, 'aB', P2))
        self.assertEqual([c.id for c in svc.search('a')], [2, 1])

    def test_search_tie_broken_by_id(self):
        """Casefold ile eşit adlarda search id'ye göre sıralar."""
        repo, svc = self.make()
        repo.add(Contact(2, 'ali', P1))
        repo.add(Contact(1, 'Ali', P2))
        self.assertEqual([c.id for c in svc.search('a')], [1, 2])

    def test_search_no_match_empty_list(self):
        """Önekle eşleşen kişi yoksa search boş liste döndürür."""
        repo, svc = self.make()
        repo.add(Contact(1, 'Ali', P2))
        self.assertEqual(svc.search('zz'), [])

    def test_export_equals_dump(self):
        """export depo dump çıktısını döndürür."""
        repo, svc = self.make()
        repo.add(Contact(1, 'Ali', P2))
        repo.add(Contact(2, 'Veli', P3))
        self.assertEqual(svc.export(), repo.dump())

    def test_import_replaces_contents(self):
        "import_text('2|Veli|7654321') eski kayıtları siler; sonra repo.all() yalnız id=2, name='Veli' kaydını içeren liste olur."
        repo, svc = self.make()
        repo.add(Contact(1, 'Ali', P2))
        svc.import_text('2|Veli|7654321')
        self.assertEqual(repo.all(), [Contact(2, 'Veli', P3)])

    def test_import_keeps_same_repo_object(self):
        "import_text('1|Ali|1234567') sonrası svc.repo aynı depo nesnesidir ve repo.get(1) bu metindeki kayda eşit bir Contact döndürür."
        repo, svc = self.make()
        svc.import_text('1|Ali|1234567')
        self.assertIs(svc.repo, repo)
        self.assertEqual(repo.get(1), Contact(1, 'Ali', P2))

    def test_import_empty_text_clears_repo(self):
        """Boş metinle import_text tüm kayıtları siler."""
        repo, svc = self.make()
        repo.add(Contact(1, 'Ali', P2))
        svc.import_text('')
        self.assertEqual(repo.all(), [])

    def test_import_invalid_leaves_repo_unchanged(self):
        "import_text('1|Ali') yalnız 2 alan içerdiği için ValueError fırlatır ve repo.dump() çıktısı öncekiyle aynı kalır."
        repo, svc = self.make()
        repo.add(Contact(1, 'Ali', P2))
        before = repo.dump()
        with self.assertRaises(ValueError):
            svc.import_text('1|Ali')
        self.assertEqual(repo.dump(), before)
