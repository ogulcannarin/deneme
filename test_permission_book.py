import unittest
from permission_book import PermissionBook


class PermissionNameTests(unittest.TestCase):
    def test_valid_permission_names_accepted(self):
        '''Geçerli yetki adları (a:b, docs:edit, x:yz) hata vermeden kabul edilir; bilinmeyen kullanıcı için False döner.'''
        book = PermissionBook()
        book.add_role('r')
        book.assign('u', 'r')
        for perm in ('a:b', 'docs:edit', 'x:yz'):
            with self.subTest(perm=perm):
                self.assertIs(book.can('u', perm), False)
        self.assertIs(book.can('ghost', 'docs:edit'), False)

    def test_invalid_permission_names_raise_value_error(self):
        '''Geçersiz yetki adları (parça eksik, büyük harf, rakam, fazla iki nokta, boşluk, boş metin, desen) ValueError verir.'''
        book = PermissionBook()
        book.add_role('r')
        book.assign('u', 'r')
        bad = ['docs', 'docs:', ':edit', 'Docs:edit', 'docs:Edit', 'docs:edit1', 'a:b:c', 'docs edit', '', 'docs:*', '*', 'doc-s:edit']
        for perm in bad:
            with self.subTest(perm=perm):
                with self.assertRaises(ValueError):
                    book.can('u', perm)

    def test_who_can_invalid_permission_raises_value_error(self):
        '''who_can geçersiz yetki adı (ör. 'docs' veya '*') için ValueError verir.'''
        book = PermissionBook()
        with self.assertRaises(ValueError):
            book.who_can('docs')
        with self.assertRaises(ValueError):
            book.who_can('*')


class PatternTests(unittest.TestCase):
    def test_valid_patterns_accepted(self):
        '''Geçerli desenler (*, docs:*, docs:edit) ValueError vermeden kural olarak saklanır ve clear_rule ile True döner.'''
        book = PermissionBook()
        book.add_role('r')
        for pattern in ('*', 'docs:*', 'docs:edit'):
            with self.subTest(pattern=pattern):
                book.set_rule('r', pattern, True)
                self.assertIs(book.clear_rule('r', pattern), True)

    def test_invalid_patterns_raise_value_error(self):
        '''Geçersiz desenler (*:edit, docs:, :*, docs:*x, **, boş metin, büyük harf, tek parça, üç parça) set_rule ile ValueError verir.'''
        book = PermissionBook()
        book.add_role('r')
        bad = ['*:edit', 'docs:', ':*', 'docs:*x', '**', '', 'docs:Edit', 'docs', 'a:b:c', 'docs:edit1']
        for pattern in bad:
            with self.subTest(pattern=pattern):
                with self.assertRaises(ValueError):
                    book.set_rule('r', pattern, True)

    def test_clear_rule_invalid_pattern_raises_value_error(self):
        '''clear_rule geçersiz desen (docs) için ValueError verir.'''
        book = PermissionBook()
        book.add_role('r')
        with self.assertRaises(ValueError):
            book.clear_rule('r', 'docs')


class RoleTests(unittest.TestCase):
    def test_add_role_duplicate_raises_value_error(self):
        '''Zaten var olan bir rol add_role ile tekrar eklenirse ValueError verir.'''
        book = PermissionBook()
        book.add_role('r')
        with self.assertRaises(ValueError):
            book.add_role('r')

    def test_add_role_unknown_parent_raises_key_error(self):
        '''add_role'de var olmayan bir üst rol KeyError verir.'''
        book = PermissionBook()
        with self.assertRaises(KeyError):
            book.add_role('r', ('nope',))

    def test_add_role_without_parents_creates_usable_role(self):
        '''Üst rol verilmeden eklenen rol, kendi kuralıyla yetki verir.'''
        book = PermissionBook()
        book.add_role('r')
        book.set_rule('r', 'docs:edit', True)
        book.assign('u', 'r')
        self.assertIs(book.can('u', 'docs:edit'), True)

    def test_add_role_inherits_parent_rules(self):
        '''add_role ile eklenen rol, üst rolünün docs:* kuralını miras alır ve docs:read yetkisi verir.'''
        book = PermissionBook()
        book.add_role('staff')
        book.set_rule('staff', 'docs:*', True)
        book.add_role('intern', ('staff',))
        book.assign('u', 'intern')
        self.assertIs(book.can('u', 'docs:read'), True)


class AddParentTests(unittest.TestCase):
    def test_add_parent_brings_inherited_rules(self):
        '''add_parent ile eklenen üst rolün kuralı, alt rolün kullanıcısına önce False, üst rol eklenince True olarak yansır.'''
        book = PermissionBook()
        book.add_role('a')
        book.add_role('b')
        book.set_rule('b', 'docs:read', True)
        book.assign('u', 'a')
        self.assertIs(book.can('u', 'docs:read'), False)
        book.add_parent('a', 'b')
        self.assertIs(book.can('u', 'docs:read'), True)

    def test_add_parent_self_cycle_raises_and_changes_nothing(self):
        '''Rolün kendisini üst rol yapmak ValueError verir ve mevcut yetki değişmez.'''
        book = PermissionBook()
        book.add_role('a')
        book.set_rule('a', 'docs:read', True)
        book.assign('u', 'a')
        with self.assertRaises(ValueError):
            book.add_parent('a', 'a')
        self.assertIs(book.can('u', 'docs:read'), True)

    def test_add_parent_longer_cycle_raises_and_changes_nothing(self):
        '''c->b->a zincirinde c'nin üstüne a eklemek döngü oluşturur: ValueError verilir ve c'ye a'nın kuralı geçmez.'''
        book = PermissionBook()
        book.add_role('c')
        book.add_role('b', ('c',))
        book.add_role('a', ('b',))
        book.set_rule('a', 'docs:read', True)
        book.assign('u', 'c')
        with self.assertRaises(ValueError):
            book.add_parent('c', 'a')
        self.assertIs(book.can('u', 'docs:read'), False)

    def test_add_parent_unknown_role_raises_key_error(self):
        '''add_parent'de bilinmeyen rol veya bilinmeyen üst rol KeyError verir.'''
        book = PermissionBook()
        book.add_role('a')
        with self.assertRaises(KeyError):
            book.add_parent('nope', 'a')
        with self.assertRaises(KeyError):
            book.add_parent('a', 'nope')


class RuleTests(unittest.TestCase):
    def test_set_rule_replaces_same_pattern(self):
        '''Aynı desen tekrar verilirse eski kural yerine geçer: allow, deny, sonra tekrar allow sırasıyla True, False, True döner.'''
        book = PermissionBook()
        book.add_role('r')
        book.assign('u', 'r')
        book.set_rule('r', 'docs:read', True)
        self.assertIs(book.can('u', 'docs:read'), True)
        book.set_rule('r', 'docs:read', False)
        self.assertIs(book.can('u', 'docs:read'), False)
        book.set_rule('r', 'docs:read', True)
        self.assertIs(book.can('u', 'docs:read'), True)

    def test_clear_rule_returns_true_then_false(self):
        '''clear_rule kuralı varsa True döner ve kuralı siler; ikinci çağrı False döner ve yetki kalkar.'''
        book = PermissionBook()
        book.add_role('r')
        book.assign('u', 'r')
        book.set_rule('r', 'docs:read', True)
        self.assertIs(book.clear_rule('r', 'docs:read'), True)
        self.assertIs(book.can('u', 'docs:read'), False)
        self.assertIs(book.clear_rule('r', 'docs:read'), False)

    def test_clear_rule_missing_pattern_returns_false(self):
        '''Olmayan bir desen için clear_rule False döner; diğer kural etkilenmez.'''
        book = PermissionBook()
        book.add_role('r')
        book.assign('u', 'r')
        book.set_rule('r', 'docs:read', True)
        self.assertIs(book.clear_rule('r', 'docs:*'), False)
        self.assertIs(book.can('u', 'docs:read'), True)

    def test_set_rule_unknown_role_raises_key_error(self):
        '''set_rule'da bilinmeyen rol KeyError verir.'''
        book = PermissionBook()
        with self.assertRaises(KeyError):
            book.set_rule('nope', 'docs:edit', True)

    def test_clear_rule_unknown_role_raises_key_error(self):
        '''clear_rule'da bilinmeyen rol KeyError verir.'''
        book = PermissionBook()
        with self.assertRaises(KeyError):
            book.clear_rule('nope', 'docs:edit')


class AssignmentTests(unittest.TestCase):
    def test_assign_unknown_role_raises_key_error(self):
        '''assign'da bilinmeyen rol KeyError verir.'''
        book = PermissionBook()
        with self.assertRaises(KeyError):
            book.assign('u', 'nope')

    def test_unassign_unknown_role_raises_key_error(self):
        '''unassign'da bilinmeyen rol KeyError verir.'''
        book = PermissionBook()
        with self.assertRaises(KeyError):
            book.unassign('u', 'nope')

    def test_unassign_returns_true_once_then_false(self):
        '''Atanmış rol unassign ile kaldırılınca True, ikinci kez False döner.'''
        book = PermissionBook()
        book.add_role('r')
        book.assign('u', 'r')
        self.assertIs(book.unassign('u', 'r'), True)
        self.assertIs(book.unassign('u', 'r'), False)

    def test_unassign_removes_access(self):
        '''unassign sonrası kullanıcı, o rolün izinlerini kaybeder.'''
        book = PermissionBook()
        book.add_role('r')
        book.set_rule('r', 'docs:read', True)
        book.assign('u', 'r')
        book.unassign('u', 'r')
        self.assertIs(book.can('u', 'docs:read'), False)

    def test_unassign_unknown_user_returns_false(self):
        '''Hiç rol almamış bilinmeyen kullanıcı için unassign False döner.'''
        book = PermissionBook()
        book.add_role('r')
        self.assertIs(book.unassign('ghost', 'r'), False)

    def test_unknown_role_key_error_in_every_method(self):
        '''Rol alan her metot (add_role üst rolü, add_parent, set_rule, clear_rule, assign, unassign) bilinmeyen rol için KeyError verir.'''
        book = PermissionBook()
        book.add_role('r')
        calls = [
            lambda: book.add_role('x', ('nope',)),
            lambda: book.add_parent('nope', 'r'),
            lambda: book.add_parent('r', 'nope'),
            lambda: book.set_rule('nope', 'docs:edit', True),
            lambda: book.clear_rule('nope', 'docs:edit'),
            lambda: book.assign('u', 'nope'),
            lambda: book.unassign('u', 'nope'),
        ]
        for index, call in enumerate(calls):
            with self.subTest(index=index):
                with self.assertRaises(KeyError):
                    call()


class DecisionTests(unittest.TestCase):
    def test_no_matching_rule_returns_false(self):
        '''Eşleşen kural yoksa can False döner.'''
        book = PermissionBook()
        book.add_role('r')
        book.assign('u', 'r')
        book.set_rule('r', 'docs:read', True)
        self.assertIs(book.can('u', 'docs:edit'), False)

    def test_exact_rule_matches_only_that_permission(self):
        '''Tam yetki adı kuralı yalnız o yetkiyi kapsar.'''
        book = PermissionBook()
        book.add_role('r')
        book.assign('u', 'r')
        book.set_rule('r', 'docs:edit', True)
        self.assertIs(book.can('u', 'docs:edit'), True)
        self.assertIs(book.can('u', 'docs:read'), False)
        self.assertIs(book.can('u', 'docs:ed'), False)

    def test_area_wildcard_matches_only_its_area(self):
        '''area:* kuralı o alandaki tüm işlemleri kapsar, başka alanı kapsamaz.'''
        book = PermissionBook()
        book.add_role('r')
        book.assign('u', 'r')
        book.set_rule('r', 'docs:*', True)
        self.assertIs(book.can('u', 'docs:edit'), True)
        self.assertIs(book.can('u', 'docs:read'), True)
        self.assertIs(book.can('u', 'docx:edit'), False)

    def test_star_rule_matches_everything(self):
        "With rule '*' allowed on the user's role, can(user, p) is True for every valid permission, including 'docs:edit' and 'x:y' (single-letter area and action names are valid)."
        book = PermissionBook()
        book.add_role('r')
        book.assign('u', 'r')
        book.set_rule('r', '*', True)
        self.assertIs(book.can('u', 'docs:edit'), True)
        self.assertIs(book.can('u', 'x:y'), True)

    def test_unknown_user_returns_false(self):
        '''Bilinmeyen kullanıcı için can, geçerli bir yetki adıyla False döner.'''
        book = PermissionBook()
        book.add_role('r')
        book.set_rule('r', '*', True)
        self.assertIs(book.can('ghost', 'docs:edit'), False)

    def test_request_example_intern_staff(self):
        '''staff docs:* izinli, intern (üst rolü staff) docs:edit yasak: intern docs:read yapabilir, docs:edit yapamaz.'''
        book = PermissionBook()
        book.add_role('staff')
        book.set_rule('staff', 'docs:*', True)
        book.add_role('intern', ('staff',))
        book.set_rule('intern', 'docs:edit', False)
        book.assign('u', 'intern')
        self.assertIs(book.can('u', 'docs:read'), True)
        self.assertIs(book.can('u', 'docs:edit'), False)

    def test_nearest_allow_beats_farther_deny(self):
        '''Kullanıcının kendi rolündeki (uzaklık 0) izin, üst rolündeki (uzaklık 1) yasaktan önce gelir: True.'''
        book = PermissionBook()
        book.add_role('p')
        book.set_rule('p', 'docs:*', False)
        book.add_role('child', ('p',))
        book.set_rule('child', 'docs:read', True)
        book.assign('u', 'child')
        self.assertIs(book.can('u', 'docs:read'), True)

    def test_nearest_deny_beats_farther_allow(self):
        '''Kendi rolündeki (uzaklık 0) yasak, üst rolündeki (uzaklık 1) izinden önce gelir: False.'''
        book = PermissionBook()
        book.add_role('p')
        book.set_rule('p', 'docs:*', True)
        book.add_role('child', ('p',))
        book.set_rule('child', 'docs:read', False)
        book.assign('u', 'child')
        self.assertIs(book.can('u', 'docs:read'), False)

    def test_shortest_path_decides_distance(self):
        '''A, B ve C'ye doğrudan bağlıdır (B, C'nin alt rolü). C'deki yasak en kısa yolla uzaklık 1'de, B'deki izin de uzaklık 1'de olduğundan sonuç False.'''
        book = PermissionBook()
        book.add_role('C')
        book.add_role('B', ('C',))
        book.add_role('A', ('B', 'C'))
        book.set_rule('C', 'docs:read', False)
        book.set_rule('B', 'docs:read', True)
        book.assign('u', 'A')
        self.assertIs(book.can('u', 'docs:read'), False)

    def test_same_distance_deny_beats_allow(self):
        '''Aynı uzaklıkta (iki üst rol) bir izin ve bir yasak varsa sonuç False.'''
        book = PermissionBook()
        book.add_role('p1')
        book.set_rule('p1', 'docs:read', True)
        book.add_role('p2')
        book.set_rule('p2', 'docs:*', False)
        book.add_role('child', ('p1', 'p2'))
        book.assign('u', 'child')
        self.assertIs(book.can('u', 'docs:read'), False)

    def test_specificity_does_not_matter(self):
        '''Aynı rolde tam ad ve * kuralı aynı uzaklıkta eşleşince özgüllük önemsizdir: yasak kazanır (iki yönde de False).'''
        book = PermissionBook()
        book.add_role('r1')
        book.set_rule('r1', '*', False)
        book.set_rule('r1', 'docs:read', True)
        book.add_role('r2')
        book.set_rule('r2', '*', True)
        book.set_rule('r2', 'docs:read', False)
        book.assign('u1', 'r1')
        book.assign('u2', 'r2')
        self.assertIs(book.can('u1', 'docs:read'), False)
        self.assertIs(book.can('u2', 'docs:read'), False)

    def test_rule_on_unrelated_role_is_ignored(self):
        '''Kullanıcının rolüne bağlı olmayan bir rolün izni kullanıcıya uygulanmaz.'''
        book = PermissionBook()
        book.add_role('other')
        book.set_rule('other', 'docs:read', True)
        book.add_role('r')
        book.assign('u', 'r')
        self.assertIs(book.can('u', 'docs:read'), False)

    def test_multi_level_inheritance(self):
        '''Üç seviyeli zincirde en üstteki izin, en alttaki kullanıcıya ulaşır.'''
        book = PermissionBook()
        book.add_role('g')
        book.set_rule('g', 'docs:read', True)
        book.add_role('p', ('g',))
        book.add_role('c', ('p',))
        book.assign('u', 'c')
        self.assertIs(book.can('u', 'docs:read'), True)

    def test_direct_roles_combined_at_distance_zero(self):
        '''Kullanıcının doğrudan iki rolünden biri yasak, diğeri izin ise (ikisi de uzaklık 0) sonuç False.'''
        book = PermissionBook()
        book.add_role('r1')
        book.add_role('r2')
        book.set_rule('r1', 'docs:read', False)
        book.set_rule('r2', 'docs:read', True)
        book.assign('u', 'r1')
        book.assign('u', 'r2')
        self.assertIs(book.can('u', 'docs:read'), False)


class WhoCanTests(unittest.TestCase):
    def test_who_can_lists_allowed_users_alphabetically(self):
        '''who_can izinli kullanıcıları alfabetik sırada liste olarak döndürür; yasaklı kullanıcı listeye girmez.'''
        book = PermissionBook()
        book.add_role('allow')
        book.set_rule('allow', 'docs:edit', True)
        book.add_role('deny')
        book.set_rule('deny', 'docs:edit', False)
        book.assign('carol', 'allow')
        book.assign('alice', 'allow')
        book.assign('bob', 'deny')
        self.assertEqual(book.who_can('docs:edit'), ['alice', 'carol'])

    def test_who_can_empty_when_nobody_allowed(self):
        '''Kimseye izin verilmemişse who_can boş liste döndürür.'''
        book = PermissionBook()
        book.add_role('r')
        book.assign('u', 'r')
        self.assertEqual(book.who_can('docs:edit'), [])

    def test_who_can_returns_list(self):
        '''who_can bir list döndürür.'''
        book = PermissionBook()
        book.add_role('r')
        book.set_rule('r', '*', True)
        book.assign('u', 'r')
        self.assertIsInstance(book.who_can('docs:edit'), list)

    def test_who_can_excludes_unassigned_user(self):
        '''Rolü kaldırılan kullanıcı who_can sonucunda yer almaz.'''
        book = PermissionBook()
        book.add_role('r')
        book.set_rule('r', 'docs:edit', True)
        book.assign('u', 'r')
        book.unassign('u', 'r')
        self.assertEqual(book.who_can('docs:edit'), [])
