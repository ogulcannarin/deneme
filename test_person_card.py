import unittest
from person_card import Contact
from person_card_repo import ContactRepo
from person_card_service import ContactService


class ContactTests(unittest.TestCase):
    def test_contact_fields_and_equality(self):
        "Contact(id, name, phone) exposes attributes id, name, phone; two Contacts are equal only when id, name and phone all match, e.g. Contact(1,'Ali','1234567') (phone digits only, no '+')."
        c = Contact(1, 'Ali', '1234567')
        self.assertEqual(c.id, 1)
        self.assertEqual(c.name, 'Ali')
        self.assertEqual(c.phone, '1234567')
        self.assertEqual(c, Contact(1, 'Ali', '1234567'))
        self.assertNotEqual(c, Contact(2, 'Ali', '1234567'))
        self.assertNotEqual(c, Contact(1, 'Bora', '1234567'))
        self.assertNotEqual(c, Contact(1, 'Ali', '7654321'))

    def test_contact_id_zero_rejected(self):
        """Contact(0, 'Ali', '1234567') raises ValueError because id must be at least 1."""
        with self.assertRaises(ValueError):
            Contact(0, 'Ali', '1234567')

    def test_contact_id_negative_rejected(self):
        """Contact(-1, 'Ali', '1234567') raises ValueError because id must be at least 1."""
        with self.assertRaises(ValueError):
            Contact(-1, 'Ali', '1234567')

    def test_contact_id_one_accepted(self):
        """Contact(1, 'Ali', '1234567') is accepted and keeps id 1 (the smallest allowed id)."""
        self.assertEqual(Contact(1, 'Ali', '1234567').id, 1)

    def test_contact_blank_name_rejected(self):
        """Contact with name '' or '   ' raises ValueError; a name that is empty or only spaces is invalid."""
        for name in ['', '   ']:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    Contact(1, name, '1234567')

    def test_contact_name_pipe_rejected(self):
        """Contact with name 'A|B' raises ValueError because the name contains the character '|'."""
        with self.assertRaises(ValueError):
            Contact(1, 'A|B', '1234567')

    def test_contact_name_newline_rejected(self):
        """Contact with name 'A', a line break, then 'B' raises ValueError because the name contains a line break."""
        with self.assertRaises(ValueError):
            Contact(1, 'A\nB', '1234567')

    def test_contact_phone_valid_forms(self):
        """Phones '1234567', '+1234567', '123456789012345' and '+123456789012345' are accepted (optional leading '+', 7 to 15 digits)."""
        for phone in ['1234567', '+1234567', '123456789012345', '+123456789012345']:
            with self.subTest(phone=phone):
                self.assertEqual(Contact(1, 'Ali', phone).phone, phone)

    def test_contact_phone_invalid_forms(self):
        """Phones '123456', '1234567890123456', '+123456', '++1234567', '12-34567', '12345 67', '+', '' and 'abc1234567' raise ValueError."""
        for phone in ['123456', '1234567890123456', '+123456', '++1234567', '12-34567', '12345 67', '+', '', 'abc1234567']:
            with self.subTest(phone=phone):
                with self.assertRaises(ValueError):
                    Contact(1, 'Ali', phone)

    def test_register_invalid_name_rejected(self):
        """ContactService.register('a|b', '1234567') raises ValueError because the name contains '|'."""
        service = ContactService(ContactRepo())
        with self.assertRaises(ValueError):
            service.register('a|b', '1234567')


class RepoTests(unittest.TestCase):
    def test_repo_add_then_get(self):
        """After add(Contact(1, 'Ali', '1234567')), get(1) returns a contact equal to it."""
        repo = ContactRepo()
        c = Contact(1, 'Ali', '1234567')
        repo.add(c)
        self.assertEqual(repo.get(1), c)

    def test_repo_add_duplicate_id_rejected(self):
        """Adding a second contact with id 1 to the repo raises ValueError."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', '1234567'))
        with self.assertRaises(ValueError):
            repo.add(Contact(1, 'Bora', '7654321'))

    def test_repo_get_missing_keyerror(self):
        """get(5) on a repo without id 5 raises KeyError."""
        repo = ContactRepo()
        with self.assertRaises(KeyError):
            repo.get(5)

    def test_repo_update_replaces(self):
        """update(Contact(1, 'Bora', '1234567')) replaces the stored contact with id 1; get(1).name is 'Bora'."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', '1234567'))
        repo.update(Contact(1, 'Bora', '1234567'))
        self.assertEqual(repo.get(1).name, 'Bora')

    def test_repo_update_missing_keyerror(self):
        """update(Contact(3, 'Ali', '1234567')) on a repo without id 3 raises KeyError."""
        repo = ContactRepo()
        with self.assertRaises(KeyError):
            repo.update(Contact(3, 'Ali', '1234567'))

    def test_repo_remove_deletes(self):
        """After remove(1), get(1) raises KeyError and all() no longer holds id 1."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', '1234567'))
        repo.add(Contact(2, 'Bora', '7654321'))
        repo.remove(1)
        with self.assertRaises(KeyError):
            repo.get(1)
        self.assertEqual([c.id for c in repo.all()], [2])

    def test_repo_remove_missing_keyerror(self):
        """remove(7) on a repo without id 7 raises KeyError."""
        repo = ContactRepo()
        with self.assertRaises(KeyError):
            repo.remove(7)

    def test_repo_all_sorted_by_id(self):
        """After adding ids 3, 1, 2, all() returns the contacts in the order of ids 1, 2, 3."""
        repo = ContactRepo()
        repo.add(Contact(3, 'Cem', '1000003'))
        repo.add(Contact(1, 'Ali', '1000001'))
        repo.add(Contact(2, 'Bora', '1000002'))
        self.assertEqual([c.id for c in repo.all()], [1, 2, 3])

    def test_repo_dump_format(self):
        """Repo with contacts 2 'Bora' '7654321' and 1 'Ali' '1234567' dumps as the text '1|Ali|1234567', a line break, then '2|Bora|7654321' with no trailing line break."""
        repo = ContactRepo()
        repo.add(Contact(2, 'Bora', '7654321'))
        repo.add(Contact(1, 'Ali', '1234567'))
        self.assertEqual(repo.dump(), '1|Ali|1234567\n2|Bora|7654321')

    def test_repo_dump_empty(self):
        """An empty repo dumps as the empty string ''."""
        self.assertEqual(ContactRepo().dump(), '')

    def test_repo_load_roundtrip(self):
        """ContactRepo.load of the text '1|Ali|1234567', a line break, '2|Bora|7654321' gives a repo whose all() has ids 1 and 2 and whose dump is the same text."""
        text = '1|Ali|1234567\n2|Bora|7654321'
        repo = ContactRepo.load(text)
        self.assertEqual([c.id for c in repo.all()], [1, 2])
        self.assertEqual(repo.dump(), text)

    def test_repo_load_empty_text(self):
        """ContactRepo.load('') gives an empty repo: all() returns an empty list."""
        self.assertEqual(ContactRepo.load('').all(), [])

    def test_load_wrong_field_count_rejected(self):
        """ContactRepo.load of '1|Ali' or '1|Ali|1234567|x' raises ValueError because a line must have exactly 3 fields."""
        for text in ['1|Ali', '1|Ali|1234567|x']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    ContactRepo.load(text)

    def test_load_non_integer_id_rejected(self):
        """ContactRepo.load of 'x|Ali|1234567' raises ValueError because the id is not an integer."""
        with self.assertRaises(ValueError):
            ContactRepo.load('x|Ali|1234567')

    def test_load_invalid_record_rejected(self):
        """ContactRepo.load of '1|  |1234567' (blank name) and of '1|Ali|12' (short phone) raises ValueError because the record is invalid."""
        for text in ['1|  |1234567', '1|Ali|12']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    ContactRepo.load(text)

    def test_load_repeated_id_rejected(self):
        "ContactRepo.load('1|Ali|1234567\\n1|Bora|7654321') (two lines sharing id 1, separated by a newline) must raise ValueError."
        with self.assertRaises(ValueError):
            ContactRepo.load('1|Ali|1234567\n1|Bora|7654321')


class ServiceTests(unittest.TestCase):
    def test_service_stores_repo(self):
        """ContactService(repo).repo is the same repo object that was passed in."""
        repo = ContactRepo()
        service = ContactService(repo)
        self.assertIs(service.repo, repo)

    def test_register_first_id_is_one(self):
        """register('Ali', '1234567') on an empty repo returns contact id 1 with that name and phone, and the repo holds it."""
        repo = ContactRepo()
        service = ContactService(repo)
        c = service.register('Ali', '1234567')
        self.assertEqual(c.id, 1)
        self.assertEqual(c.name, 'Ali')
        self.assertEqual(c.phone, '1234567')
        self.assertEqual(repo.get(1), c)

    def test_register_id_is_max_plus_one(self):
        """With only contact id 5 in the repo, register('Bora', '7654321') returns id 6."""
        repo = ContactRepo()
        repo.add(Contact(5, 'Ali', '1234567'))
        c = ContactService(repo).register('Bora', '7654321')
        self.assertEqual(c.id, 6)

    def test_register_duplicate_phone_rejected(self):
        """After register('Ali', '1234567'), register('Bora', '1234567') raises ValueError because the phone is already registered."""
        service = ContactService(ContactRepo())
        service.register('Ali', '1234567')
        with self.assertRaises(ValueError):
            service.register('Bora', '1234567')

    def test_rename_changes_name(self):
        """rename(1, 'Bora') on contact 1 'Ali' '1234567' returns Contact(1, 'Bora', '1234567') and the repo holds the new name."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', '1234567'))
        c = ContactService(repo).rename(1, 'Bora')
        self.assertEqual(c, Contact(1, 'Bora', '1234567'))
        self.assertEqual(repo.get(1).name, 'Bora')

    def test_rename_missing_keyerror(self):
        """rename(4, 'Bora') on a repo without id 4 raises KeyError."""
        service = ContactService(ContactRepo())
        with self.assertRaises(KeyError):
            service.rename(4, 'Bora')

    def test_rename_invalid_name_rejected(self):
        """rename(1, '') and rename(1, 'a|b') on an existing contact 1 raise ValueError and the name stays 'Ali'."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', '1234567'))
        service = ContactService(repo)
        for name in ['', 'a|b']:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    service.rename(1, name)
        self.assertEqual(repo.get(1).name, 'Ali')

    def test_search_prefix_case_insensitive_sorted(self):
        """search('AL') returns the contacts whose name starts with 'al' ignoring case, sorted by name then id: ids 2, 1, 3 (names al, Ali, Alp); Bora is excluded."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', '9000001'))
        repo.add(Contact(2, 'al', '5000002'))
        repo.add(Contact(3, 'Alp', '1000003'))
        repo.add(Contact(4, 'Bora', '2000004'))
        service = ContactService(repo)
        self.assertEqual([c.id for c in service.search('AL')], [2, 1, 3])
        self.assertEqual([c.id for c in service.search('al')], [2, 1, 3])

    def test_search_ties_sorted_by_id(self):
        """search('ali') on contacts id 2 'Ali' phone '9000002' and id 5 'Ali' phone '1000005' returns ids 2, 5 (equal names ordered by id)."""
        repo = ContactRepo()
        repo.add(Contact(5, 'Ali', '1000005'))
        repo.add(Contact(2, 'Ali', '9000002'))
        self.assertEqual([c.id for c in ContactService(repo).search('ali')], [2, 5])

    def test_export_equals_dump(self):
        """export() returns exactly the repo's dump() text."""
        repo = ContactRepo()
        repo.add(Contact(1, 'Ali', '1234567'))
        repo.add(Contact(2, 'Bora', '7654321'))
        self.assertEqual(ContactService(repo).export(), repo.dump())

    def test_import_replaces_contents(self):
        """import_text with the text '1|Ali|1234567', then a line break, then '2|Bora|7654321' replaces the repo contents: all() gives ids 1 and 2 named Ali and Bora; the old contact 9 is gone."""
        repo = ContactRepo()
        repo.add(Contact(9, 'Zeynep', '5555555'))
        ContactService(repo).import_text('1|Ali|1234567\n2|Bora|7654321')
        self.assertEqual([c.id for c in repo.all()], [1, 2])
        self.assertEqual([c.name for c in repo.all()], ['Ali', 'Bora'])
        with self.assertRaises(KeyError):
            repo.get(9)

    def test_import_invalid_text_keeps_repo(self):
        """import_text('1|Ali') and import_text('1|Ali|12') raise ValueError; the repo still holds only contact 9 'Zeynep' afterwards."""
        repo = ContactRepo()
        repo.add(Contact(9, 'Zeynep', '5555555'))
        service = ContactService(repo)
        for text in ['1|Ali', '1|Ali|12']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    service.import_text(text)
                self.assertEqual(repo.all(), [Contact(9, 'Zeynep', '5555555')])
