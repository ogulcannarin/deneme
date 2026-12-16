import unittest
from member_record import Member
from member_repo import MemberRepo
from member_service import MemberService


def make_repo(*members):
    repo = MemberRepo()
    for m in members:
        repo.add(m)
    return repo


class MemberRecordTests(unittest.TestCase):
    def test_attributes_stored(self):
        "Member(id, name, phone) öznitelikleri id, name, phone ile saklar; örnek: Member(1, 'Ali', '+905551234567') için m.name 'Ali', m.phone '+905551234567' olur."
        m = Member(1, 'Ali', '+905551234567')
        self.assertEqual(m.id, 1)
        self.assertEqual(m.name, 'Ali')
        self.assertEqual(m.phone, '+905551234567')

    def test_equal_fields_compare_equal(self):
        """Members with the same id, name and phone are == ; a different name makes them unequal."""
        self.assertEqual(Member(1, 'Ali', '05551234567'), Member(1, 'Ali', '05551234567'))
        self.assertNotEqual(Member(1, 'Ali', '05551234567'), Member(1, 'Ayse', '05551234567'))

    def test_id_zero_rejected(self):
        """Member raises ValueError when id is 0."""
        with self.assertRaises(ValueError):
            Member(0, 'Ali', '05551234567')

    def test_id_one_accepted(self):
        """Member accepts id 1, the smallest valid id."""
        self.assertEqual(Member(1, 'Ali', '05551234567').id, 1)

    def test_negative_id_rejected(self):
        """Member raises ValueError when id is negative."""
        with self.assertRaises(ValueError):
            Member(-1, 'Ali', '05551234567')

    def test_blank_name_rejected(self):
        """Member raises ValueError when name is empty or contains only whitespace."""
        for name in ['', ' ', '  \t ']:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    Member(1, name, '05551234567')

    def test_single_character_name_accepted(self):
        """Member accepts a one-character name."""
        self.assertEqual(Member(1, 'A', '05551234567').name, 'A')

    def test_name_with_pipe_rejected(self):
        """Member raises ValueError when name contains the pipe character."""
        with self.assertRaises(ValueError):
            Member(1, 'A|B', '05551234567')

    def test_name_with_line_end_rejected(self):
        """Member raises ValueError when name contains a newline or a carriage return character."""
        for name in ['A\nB', 'A\rB', '\nA', 'A\r']:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    Member(1, name, '05551234567')

    def test_phone_seven_and_fifteen_digits_accepted(self):
        """Member accepts a phone of 7 or 15 digits, with or without one leading plus sign."""
        for phone in ['1234567', '+1234567', '123456789012345', '+123456789012345']:
            with self.subTest(phone=phone):
                self.assertEqual(Member(1, 'Ali', phone).phone, phone)

    def test_phone_length_limits_rejected(self):
        """Member raises ValueError for a phone with 6 digits or with 16 digits."""
        for phone in ['123456', '+123456', '1234567890123456', '+1234567890123456']:
            with self.subTest(phone=phone):
                with self.assertRaises(ValueError):
                    Member(1, 'Ali', phone)

    def test_phone_bad_format_rejected(self):
        """Member raises ValueError for an empty phone, a lone plus, a double plus, letters, spaces or dashes."""
        for phone in ['', '+', '++1234567', '12345a678', '+12 345678', '123-456789', ' 1234567']:
            with self.subTest(phone=phone):
                with self.assertRaises(ValueError):
                    Member(1, 'Ali', phone)


class MemberRepoTests(unittest.TestCase):
    def test_add_then_get_returns_member(self):
        """add stores a member so that get with its id returns an equal member."""
        repo = make_repo(Member(1, 'Ali', '05551234567'))
        self.assertEqual(repo.get(1), Member(1, 'Ali', '05551234567'))

    def test_add_duplicate_id_rejected(self):
        "MemberRepo.add aynı id'li kayıt varsa ValueError fırlatır (örn. Member(1,'Ali',...) varken Member(1,'Ayse',...)); mevcut kayıt değişmez, get(1).name 'Ali' kalır."
        repo = make_repo(Member(1, 'Ali', '05551234567'))
        with self.assertRaises(ValueError):
            repo.add(Member(1, 'Ayse', '05559876543'))
        self.assertEqual(repo.get(1).name, 'Ali')

    def test_get_missing_raises_key_error(self):
        """get raises KeyError when no member has the given id."""
        repo = make_repo(Member(1, 'Ali', '05551234567'))
        with self.assertRaises(KeyError):
            repo.get(2)

    def test_update_replaces_member(self):
        """update replaces the stored member that has the same id."""
        repo = make_repo(Member(1, 'Ali', '05551234567'))
        repo.update(Member(1, 'Ayse', '05559876543'))
        self.assertEqual(repo.get(1), Member(1, 'Ayse', '05559876543'))

    def test_update_missing_raises_key_error(self):
        """update raises KeyError when no member has the id, and adds nothing."""
        repo = make_repo(Member(1, 'Ali', '05551234567'))
        with self.assertRaises(KeyError):
            repo.update(Member(2, 'Ayse', '05559876543'))
        self.assertEqual(len(repo.all()), 1)

    def test_all_ordered_by_id(self):
        """all returns a list of all members ordered by id, whatever the insertion order."""
        repo = make_repo(Member(3, 'C', '05550000003'), Member(1, 'A', '05550000001'), Member(2, 'B', '05550000002'))
        self.assertEqual([m.id for m in repo.all()], [1, 2, 3])

    def test_dump_format_exact(self):
        """dump gives one id|name|phone line per member in id order, joined by newlines, with no trailing newline."""
        repo = make_repo(Member(2, 'Ayse', '05551234567'), Member(1, 'Ali', '+905551234567'))
        self.assertEqual(repo.dump(), '1|Ali|+905551234567\n2|Ayse|05551234567')

    def test_dump_empty_repo_is_empty_string(self):
        """dump of an empty repo is the empty string."""
        self.assertEqual(MemberRepo().dump(), '')

    def test_load_round_trip(self):
        """load of dump output gives a repo whose all() equals the original members."""
        repo = make_repo(Member(2, 'Ayse', '05551234567'), Member(1, 'Ali', '+905551234567'))
        loaded = MemberRepo.load(repo.dump())
        self.assertEqual(loaded.all(), repo.all())

    def test_load_empty_string_gives_empty_repo(self):
        """load of the empty string gives a repo with no members."""
        self.assertEqual(MemberRepo.load('').all(), [])

    def test_load_wrong_field_count_rejected(self):
        """load raises ValueError when a line does not have exactly 3 fields separated by pipes."""
        for text in ['1|Ali', '1|Ali|05551234567|x']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    MemberRepo.load(text)

    def test_load_non_integer_id_rejected(self):
        """load raises ValueError when the id field is not an integer."""
        for text in ['x|Ali|05551234567', '1.5|Ali|05551234567', '|Ali|05551234567']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    MemberRepo.load(text)

    def test_load_invalid_record_rejected(self):
        """load raises ValueError when a record breaks Member rules: id 0, blank name or a short phone."""
        for text in ['0|Ali|05551234567', '2| |05551234567', '3|Ali|12']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    MemberRepo.load(text)

    def test_load_duplicate_id_rejected(self):
        """load raises ValueError when the same id appears on two lines."""
        with self.assertRaises(ValueError):
            MemberRepo.load('1|Ali|05551234567\n1|Ayse|05559876543')


class MemberServiceTests(unittest.TestCase):
    def test_init_keeps_repo(self):
        """MemberService(repo) makes the given repo reachable through the attribute repo."""
        repo = MemberRepo()
        self.assertIs(MemberService(repo).repo, repo)

    def test_register_first_gets_id_one(self):
        """register on an empty repo creates a member with id 1 and stores it."""
        repo = MemberRepo()
        m = MemberService(repo).register('Ali', '05551234567')
        self.assertEqual(m.id, 1)
        self.assertEqual(repo.get(1), m)

    def test_register_uses_max_id_plus_one(self):
        """register gives id equal to the largest existing id plus 1, even when ids have gaps."""
        repo = make_repo(Member(1, 'A', '05550000001'), Member(5, 'B', '05550000005'))
        m = MemberService(repo).register('Ali', '05551234567')
        self.assertEqual(m.id, 6)

    def test_register_after_gap_from_single_member(self):
        """register with only member id 3 present gives id 4."""
        repo = make_repo(Member(3, 'A', '05550000003'))
        self.assertEqual(MemberService(repo).register('Ali', '05551234567').id, 4)

    def test_register_duplicate_phone_rejected(self):
        """register raises ValueError when the phone is already registered, and adds nothing."""
        repo = make_repo(Member(1, 'A', '05551234567'))
        with self.assertRaises(ValueError):
            MemberService(repo).register('Ali', '05551234567')
        self.assertEqual(len(repo.all()), 1)

    def test_register_invalid_name_rejected(self):
        """register raises ValueError when the name is blank."""
        with self.assertRaises(ValueError):
            MemberService(MemberRepo()).register('  ', '05551234567')

    def test_register_invalid_phone_rejected(self):
        """register raises ValueError when the phone has 6 digits."""
        with self.assertRaises(ValueError):
            MemberService(MemberRepo()).register('Ali', '123456')

    def test_rename_returns_and_stores_updated_member(self):
        """rename changes the name of the member with that id, keeps its phone, returns it and stores it."""
        repo = make_repo(Member(1, 'Ali', '05551234567'))
        m = MemberService(repo).rename(1, 'Ayse')
        self.assertEqual(m, Member(1, 'Ayse', '05551234567'))
        self.assertEqual(repo.get(1), m)

    def test_rename_missing_raises_key_error(self):
        """rename raises KeyError when no member has the id."""
        with self.assertRaises(KeyError):
            MemberService(make_repo(Member(1, 'Ali', '05551234567'))).rename(2, 'Ayse')

    def test_rename_invalid_name_rejected(self):
        "MemberService.rename(1, '') boş ad için ValueError fırlatır; hata sonrası depodaki kaydın adı değişmeden 'Ali' kalır."
        repo = make_repo(Member(1, 'Ali', '05551234567'))
        with self.assertRaises(ValueError):
            MemberService(repo).rename(1, '')
        self.assertEqual(repo.get(1).name, 'Ali')

    def test_search_case_insensitive_prefix(self):
        """search returns only names starting with the prefix, ignoring letter case."""
        repo = make_repo(Member(1, 'Ahmet', '05550000001'), Member(2, 'Zeynep', '05550000002'), Member(3, 'Ali', '05550000003'))
        self.assertEqual([m.name for m in MemberService(repo).search('AH')], ['Ahmet'])

    def test_search_prefix_must_match_start(self):
        """search does not return a name that only contains the prefix in its middle."""
        repo = make_repo(Member(1, 'Mehmet', '05550000001'))
        self.assertEqual(MemberService(repo).search('met'), [])

    def test_search_sorted_by_name_ignoring_case(self):
        """search sorts by name case-insensitively, so 'ahmet' comes before 'Ayla' although 'Ayla' has the smaller character code."""
        repo = make_repo(Member(1, 'Ayla', '05550000001'), Member(2, 'ahmet', '05550000002'))
        self.assertEqual([m.id for m in MemberService(repo).search('a')], [2, 1])

    def test_search_ties_sorted_by_id(self):
        """search sorts members with the same name ignoring case by id."""
        repo = make_repo(Member(3, 'Ahmet', '05550000003'), Member(1, 'ahmet', '05550000001'))
        self.assertEqual([m.id for m in MemberService(repo).search('ah')], [1, 3])

    def test_search_no_match_gives_empty_list(self):
        """search returns an empty list when no name starts with the prefix."""
        repo = make_repo(Member(1, 'Ali', '05550000001'))
        self.assertEqual(MemberService(repo).search('zz'), [])

    def test_export_equals_repo_dump(self):
        """export returns the same text as the repo dump."""
        repo = make_repo(Member(1, 'Ali', '05551234567'), Member(2, 'Ayse', '+905559876543'))
        self.assertEqual(MemberService(repo).export(), repo.dump())

    def test_import_text_replaces_contents(self):
        """import_text replaces all members: old members are gone and the members from the text are stored."""
        repo = make_repo(Member(9, 'Old', '05550000009'))
        MemberService(repo).import_text('1|Ali|05551234567\n2|Ayse|+905559876543')
        self.assertEqual([m.id for m in repo.all()], [1, 2])
        with self.assertRaises(KeyError):
            repo.get(9)

    def test_import_empty_text_clears_repo(self):
        """import_text of the empty string leaves the repo with no members."""
        repo = make_repo(Member(1, 'Ali', '05551234567'))
        MemberService(repo).import_text('')
        self.assertEqual(repo.all(), [])

    def test_import_invalid_text_keeps_repo(self):
        """import_text raises ValueError for invalid text and the repo members stay unchanged."""
        repo = make_repo(Member(1, 'Ali', '05551234567'))
        before = repo.all()
        with self.assertRaises(ValueError):
            MemberService(repo).import_text('1|Ali|05551234567\nx|Ayse|05559876543')
        self.assertEqual(repo.all(), before)

    def test_export_import_round_trip(self):
        """Text from export of one service, imported into another service, gives the same export text."""
        src = make_repo(Member(1, 'Ali', '05551234567'), Member(4, 'Ayse', '+905559876543'))
        dst_repo = MemberRepo()
        MemberService(dst_repo).import_text(MemberService(src).export())
        self.assertEqual(MemberService(dst_repo).export(), MemberService(src).export())
