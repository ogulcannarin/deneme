import unittest

from patron_record import Contact
from patron_repo import ContactRepo
from patron_service import ContactService

PH1 = '+905551112233'
PH2 = '+905551112244'
PH3 = '+905551112255'


def make_repo(*contacts):
    repo = ContactRepo()
    for c in contacts:
        repo.add(c)
    return repo


class ContactRecordTests(unittest.TestCase):
    def test_attributes_and_equality(self):
        """Contact exposes id, name, phone; contacts with equal fields compare equal and differing fields compare unequal."""
        c = Contact(1, 'Ali', PH1)
        self.assertEqual((c.id, c.name, c.phone), (1, 'Ali', PH1))
        self.assertEqual(Contact(1, 'Ali', PH1), Contact(1, 'Ali', PH1))
        self.assertNotEqual(Contact(1, 'Ali', PH1), Contact(1, 'Veli', PH1))

    def test_id_zero_and_negative_rejected(self):
        """Contact raises ValueError when id is 0 or negative."""
        with self.assertRaises(ValueError):
            Contact(0, 'Ali', PH1)
        with self.assertRaises(ValueError):
            Contact(-1, 'Ali', PH1)

    def test_id_one_accepted(self):
        """Contact accepts id 1, the smallest valid id, and stores it."""
        self.assertEqual(Contact(1, 'Ali', PH1).id, 1)

    def test_blank_name_rejected(self):
        """Contact raises ValueError when name is empty or only whitespace."""
        with self.assertRaises(ValueError):
            Contact(1, '', PH1)
        with self.assertRaises(ValueError):
            Contact(1, '   ', PH1)

    def test_name_with_pipe_rejected(self):
        """Contact raises ValueError when name contains the character pipe."""
        with self.assertRaises(ValueError):
            Contact(1, 'A|B', PH1)

    def test_name_with_newline_rejected(self):
        """Contact raises ValueError when name contains a line break."""
        with self.assertRaises(ValueError):
            Contact(1, 'A\nB', PH1)

    def test_single_char_and_inner_space_name_accepted(self):
        "Contact(1,'A',telefon) ve iç boşluklu Contact(2,'Ali Veli',telefon) kabul edilir; name özniteliği verilen ad olarak döner."
        self.assertEqual(Contact(1, 'A', PH1).name, 'A')
        self.assertEqual(Contact(2, 'Ali Veli', PH1).name, 'Ali Veli')

    def test_phone_plus_and_seven_digits_accepted(self):
        "Telefon '+1234567' (başta +, tam 7 rakam) Contact tarafından kabul edilir; phone özniteliği '+1234567' olur."
        self.assertEqual(Contact(1, 'Ali', '+1234567').phone, '+1234567')

    def test_phone_digits_without_plus_accepted(self):
        "Başında + olmayan '0123456' ve '9000000000' telefonları Contact tarafından kabul edilir; phone özniteliği girilen metin olarak döner."
        self.assertEqual(Contact(1, 'Ali', '0123456').phone, '0123456')
        self.assertEqual(Contact(2, 'Ali', '9000000000').phone, '9000000000')

    def test_phone_fifteen_digits_accepted(self):
        """Contact accepts exactly 15 digits, with or without the leading plus."""
        self.assertEqual(Contact(1, 'Ali', '1' * 15).phone, '1' * 15)
        self.assertEqual(Contact(2, 'Ali', '+' + '1' * 15).phone, '+' + '1' * 15)

    def test_phone_six_digits_rejected(self):
        """Contact raises ValueError for a phone with only 6 digits, with or without plus."""
        with self.assertRaises(ValueError):
            Contact(1, 'Ali', '123456')
        with self.assertRaises(ValueError):
            Contact(1, 'Ali', '+123456')

    def test_phone_sixteen_digits_rejected(self):
        """Contact raises ValueError for a phone with 16 digits, with or without plus."""
        with self.assertRaises(ValueError):
            Contact(1, 'Ali', '1' * 16)
        with self.assertRaises(ValueError):
            Contact(1, 'Ali', '+' + '1' * 16)

    def test_phone_malformed_rejected(self):
        """Contact raises ValueError for an empty phone, a double plus, letters, spaces or a trailing plus."""
        for bad in ['', '++1234567', '12345a678', '+12 34567', '1234567+']:
            with self.subTest(phone=bad):
                with self.assertRaises(ValueError):
                    Contact(1, 'Ali', bad)


class ContactRepoTests(unittest.TestCase):
    def test_repo_add_then_get(self):
        """After add, get with the same id returns an equal contact."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', PH1))
        self.assertEqual(repo.get(1), Contact(1, 'Ali', PH1))

    def test_repo_add_duplicate_id_rejected(self):
        "Aynı id'li kayıt varken add(Contact(1,'Veli',...)) ValueError fırlatır ve get(1).name hâlâ ilk kayıttaki 'Ali' olur."
        repo = make_repo(Contact(1, 'Ali', PH1))
        with self.assertRaises(ValueError):
            repo.add(Contact(1, 'Veli', PH2))
        self.assertEqual(repo.get(1).name, 'Ali')

    def test_repo_get_missing_raises_key_error(self):
        """get raises KeyError for an id that is not stored."""
        with self.assertRaises(KeyError):
            ContactRepo().get(7)

    def test_repo_update_replaces_contact(self):
        """update replaces the stored contact with the same id; get then returns the new fields."""
        repo = make_repo(Contact(1, 'Ali', PH1))
        repo.update(Contact(1, 'Veli', PH2))
        self.assertEqual(repo.get(1), Contact(1, 'Veli', PH2))
        self.assertEqual(len(repo.all()), 1)

    def test_repo_update_missing_raises_key_error(self):
        """update raises KeyError when no contact has that id, and adds nothing."""
        repo = ContactRepo()
        with self.assertRaises(KeyError):
            repo.update(Contact(1, 'Ali', PH1))
        self.assertEqual(repo.all(), [])

    def test_repo_remove_deletes_contact(self):
        """After remove, get for that id raises KeyError and other contacts remain."""
        repo = make_repo(Contact(1, 'Ali', PH1), Contact(2, 'Veli', PH2))
        repo.remove(1)
        with self.assertRaises(KeyError):
            repo.get(1)
        self.assertEqual([c.id for c in repo.all()], [2])

    def test_repo_remove_missing_raises_key_error(self):
        """remove raises KeyError when the id is not stored."""
        with self.assertRaises(KeyError):
            ContactRepo().remove(3)

    def test_repo_all_ordered_by_id(self):
        """all returns a list of contacts ordered by id regardless of insertion order."""
        repo = make_repo(Contact(3, 'C', PH3), Contact(1, 'A', PH1), Contact(2, 'B', PH2))
        self.assertEqual([c.id for c in repo.all()], [1, 2, 3])

    def test_dump_empty_repo_is_empty_string(self):
        """dump of an empty repo is the empty string."""
        self.assertEqual(ContactRepo().dump(), '')

    def test_dump_line_format_and_no_trailing_newline(self):
        """dump gives one 'id|name|phone' line per contact in id order, joined by newline, with no trailing newline."""
        repo = make_repo(Contact(2, 'Veli', PH2), Contact(1, 'Ali', PH1))
        self.assertEqual(repo.dump(), '1|Ali|' + PH1 + '\n2|Veli|' + PH2)

    def test_load_empty_string_gives_empty_repo(self):
        """load of the empty string gives a repo with no contacts."""
        repo = ContactRepo.load('')
        self.assertEqual(repo.all(), [])
        self.assertEqual(repo.dump(), '')

    def test_load_reads_dump_output_back(self):
        """load of dump output gives a repo whose contacts equal the original contacts."""
        repo = make_repo(Contact(1, 'Ali', PH1), Contact(2, 'Veli', PH2))
        loaded = ContactRepo.load(repo.dump())
        self.assertEqual(loaded.all(), repo.all())
        self.assertEqual(loaded.dump(), repo.dump())

    def test_load_wrong_field_count_rejected(self):
        "ContactRepo.load, '1|Ali' (2 alan) ve '1|Ali|<telefon>|x' (4 alan) gibi 3 alanlı olmayan satırlar için ValueError fırlatır; satır biçimi 'id|name|phone'dur."
        with self.assertRaises(ValueError):
            ContactRepo.load('1|Ali')
        with self.assertRaises(ValueError):
            ContactRepo.load('1|Ali|' + PH1 + '|x')

    def test_load_non_integer_id_rejected(self):
        """load raises ValueError when the id field is not an integer."""
        with self.assertRaises(ValueError):
            ContactRepo.load('x|Ali|' + PH1)

    def test_load_invalid_record_rejected(self):
        """load raises ValueError when a record is invalid: blank name or id below 1."""
        with self.assertRaises(ValueError):
            ContactRepo.load('1||' + PH1)
        with self.assertRaises(ValueError):
            ContactRepo.load('0|Ali|' + PH1)

    def test_load_duplicate_id_rejected(self):
        """load raises ValueError when the same id appears on two lines."""
        with self.assertRaises(ValueError):
            ContactRepo.load('1|Ali|' + PH1 + '\n1|Veli|' + PH2)

    def test_load_blank_line_rejected(self):
        """load raises ValueError for a trailing newline, since the empty last line has 1 field."""
        with self.assertRaises(ValueError):
            ContactRepo.load('1|Ali|' + PH1 + '\n')


class ContactServiceTests(unittest.TestCase):
    def test_service_keeps_repo_attribute(self):
        """ContactService stores the given repo under the attribute repo."""
        repo = ContactRepo()
        self.assertIs(ContactService(repo).repo, repo)

    def test_register_first_id_is_one(self):
        """register on an empty repo gives the new contact id 1."""
        s = ContactService(ContactRepo())
        c = s.register('Ali', PH1)
        self.assertEqual(c.id, 1)
        self.assertEqual((c.name, c.phone), ('Ali', PH1))

    def test_register_id_is_max_plus_one_and_stored(self):
        """register gives id equal to the largest existing id plus one and stores the contact in the repo."""
        repo = make_repo(Contact(1, 'Ali', PH1), Contact(5, 'Veli', PH2))
        s = ContactService(repo)
        c = s.register('Zeynep', PH3)
        self.assertEqual(c.id, 6)
        self.assertEqual(repo.get(6), c)

    def test_register_duplicate_phone_rejected(self):
        """register raises ValueError when the phone is already registered, and stores nothing."""
        repo = make_repo(Contact(1, 'Ali', PH1))
        with self.assertRaises(ValueError):
            ContactService(repo).register('Veli', PH1)
        self.assertEqual(len(repo.all()), 1)

    def test_rename_returns_and_stores_new_name(self):
        """rename returns the contact with the new name and the same id and phone, and the repo shows the new name."""
        repo = make_repo(Contact(1, 'Ali', PH1))
        c = ContactService(repo).rename(1, 'Veli')
        self.assertEqual(c, Contact(1, 'Veli', PH1))
        self.assertEqual(repo.get(1), Contact(1, 'Veli', PH1))

    def test_rename_missing_id_raises_key_error(self):
        """rename raises KeyError when no contact has that id."""
        with self.assertRaises(KeyError):
            ContactService(ContactRepo()).rename(9, 'Veli')

    def test_rename_invalid_name_raises_value_error(self):
        "rename(1,'  ') boşluktan oluşan adla ValueError fırlatır ve depodaki kaydın adı değişmeden 'Ali' kalır."
        repo = make_repo(Contact(1, 'Ali', PH1))
        with self.assertRaises(ValueError):
            ContactService(repo).rename(1, '  ')
        self.assertEqual(repo.get(1).name, 'Ali')

    def test_rename_missing_id_checked_before_name(self):
        """rename with a missing id and an invalid name raises KeyError, not ValueError."""
        with self.assertRaises(KeyError):
            ContactService(ContactRepo()).rename(9, '')

    def test_search_case_insensitive_prefix_sorted_by_name_then_id(self):
        """search returns contacts whose name starts with the prefix ignoring case, sorted by name then id."""
        repo = make_repo(Contact(3, 'alp', PH3), Contact(2, 'ali', PH2),
                         Contact(1, 'ali', PH1), Contact(4, 'zeynep', '+905551112266'))
        ids = [c.id for c in ContactService(repo).search('AL')]
        self.assertEqual(ids, [1, 2, 3])

    def test_search_no_match_returns_empty_list(self):
        """search returns an empty list when no name starts with the prefix."""
        repo = make_repo(Contact(1, 'ali', PH1))
        self.assertEqual(ContactService(repo).search('xyz'), [])

    def test_search_empty_prefix_returns_all_sorted(self):
        """search with an empty prefix returns every contact sorted by name then id."""
        repo = make_repo(Contact(1, 'zeynep', PH1), Contact(2, 'ali', PH2))
        self.assertEqual([c.id for c in ContactService(repo).search('')], [2, 1])

    def test_search_uses_casefold(self):
        """search compares case-insensitively using casefold, so STRASSE matches the name Strasse with sharp s."""
        repo = make_repo(Contact(1, 'Stra\u00dfe', PH1))
        self.assertEqual([c.id for c in ContactService(repo).search('STRASSE')], [1])

    def test_export_returns_dump_text(self):
        """export returns exactly the dump text of the repo."""
        repo = make_repo(Contact(1, 'Ali', PH1), Contact(2, 'Veli', PH2))
        self.assertEqual(ContactService(repo).export(), repo.dump())
        self.assertEqual(ContactService(ContactRepo()).export(), '')

    def test_import_replaces_contents(self):
        "import_text('2|Veli|<tel>\\n3|Ayse|<tel>') None döndürür, s.repo aynı depo nesnesidir, depo id'leri [2,3] olur ve id 3 kaydının adı 'Ayse' olur."
        repo = make_repo(Contact(1, 'Ali', PH1))
        s = ContactService(repo)
        result = s.import_text('2|Veli|' + PH2 + '\n3|Ayse|' + PH3)
        self.assertIsNone(result)
        self.assertIs(s.repo, repo)
        self.assertEqual([c.id for c in repo.all()], [2, 3])
        self.assertEqual(repo.get(3).name, 'Ayse')

    def test_import_empty_text_empties_repo(self):
        """import_text with the empty string removes all contacts from the repo."""
        repo = make_repo(Contact(1, 'Ali', PH1))
        ContactService(repo).import_text('')
        self.assertEqual(repo.all(), [])

    def test_import_invalid_text_leaves_repo_unchanged(self):
        """import_text raises ValueError for invalid text and the repo keeps its previous dump."""
        repo = make_repo(Contact(1, 'Ali', PH1))
        before = repo.dump()
        with self.assertRaises(ValueError):
            ContactService(repo).import_text('2|Veli|' + PH2 + '\nbad line')
        self.assertEqual(repo.dump(), before)

    def test_import_trailing_newline_rejected_and_repo_unchanged(self):
        """import_text raises ValueError for text with a trailing newline and leaves the repo unchanged."""
        repo = make_repo(Contact(1, 'Ali', PH1))
        before = repo.dump()
        with self.assertRaises(ValueError):
            ContactService(repo).import_text('2|Veli|' + PH2 + '\n')
        self.assertEqual(repo.dump(), before)


if __name__ == '__main__':
    unittest.main()
