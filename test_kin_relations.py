import unittest
from kin_relations import KinError, KinTree


def family():
    t = KinTree()
    for n in ['Dede', 'Ali', 'Veli', 'Can', 'Ece']:
        t.add(n)
    t.link('Ali', 'Dede')
    t.link('Veli', 'Dede')
    t.link('Can', 'Ali')
    t.link('Ece', 'Veli')
    return t


def build_ladder(t):
    for k in range(201):
        for j in (0, 1):
            t.add('g%d_%d' % (k, j))
    for k in range(1, 201):
        for c in (0, 1):
            for p in (0, 1):
                t.link('g%d_%d' % (k, c), 'g%d_%d' % (k - 1, p))


class TestAdd(unittest.TestCase):
    def test_add_then_query_works(self):
        'Eklenen kişi sorgulanabilir; yeni kişinin atası yoktur (boş sözlük).'
        t = KinTree()
        t.add('A')
        self.assertEqual(t.ancestors('A'), {})

    def test_add_empty_name_raises(self):
        'Boş ad KinError verir.'
        t = KinTree()
        with self.assertRaises(KinError):
            t.add('')

    def test_add_duplicate_raises(self):
        'Zaten kayıtlı bir ad KinError verir.'
        t = KinTree()
        t.add('A')
        with self.assertRaises(KinError):
            t.add('A')

    def test_add_whitespace_name_accepted(self):
        'Yalnız boşluktan oluşan ad (" ") boş sayılmaz ve kabul edilir.'
        t = KinTree()
        t.add(' ')
        self.assertEqual(t.ancestors(' '), {})

    def test_names_are_case_sensitive(self):
        'Ad eşleşmesi büyük-küçük harfe duyarlıdır: "Ali" ve "ali" farklı kişilerdir.'
        t = KinTree()
        t.add('Ali')
        t.add('ali')
        self.assertEqual(t.ancestors('ali'), {})

    def test_kin_error_is_value_error(self):
        'KinError, ValueError alt sınıfıdır ve hatalar ValueError olarak yakalanabilir.'
        self.assertTrue(issubclass(KinError, ValueError))
        t = KinTree()
        with self.assertRaises(ValueError):
            t.add('')


class TestLink(unittest.TestCase):
    def test_link_records_parent(self):
        'link(çocuk, ebeveyn) ebeveyni çocuğun atası yapar; ebeveyn 1 kuşak yukarıdadır.'
        t = KinTree()
        t.add('P')
        t.add('C')
        t.link('C', 'P')
        self.assertEqual(t.ancestors('C'), {'P': 1})

    def test_link_unknown_child_raises(self):
        'Kayıtsız çocuk KinError verir.'
        t = KinTree()
        t.add('P')
        with self.assertRaises(KinError):
            t.link('X', 'P')

    def test_link_unknown_parent_raises(self):
        'Kayıtsız ebeveyn KinError verir.'
        t = KinTree()
        t.add('C')
        with self.assertRaises(KinError):
            t.link('C', 'X')

    def test_duplicate_link_raises(self):
        'Aynı ebeveyn-çocuk bağının tekrarı KinError verir.'
        t = KinTree()
        t.add('P')
        t.add('C')
        t.link('C', 'P')
        with self.assertRaises(KinError):
            t.link('C', 'P')

    def test_two_parents_allowed(self):
        'Bir çocuğun iki ebeveyni olabilir; ikisi de ataları arasında 1 uzaklıkta görünür.'
        t = KinTree()
        for n in ['M', 'F', 'C']:
            t.add(n)
        t.link('C', 'M')
        t.link('C', 'F')
        self.assertEqual(t.ancestors('C'), {'M': 1, 'F': 1})

    def test_third_parent_raises(self):
        'Çocuğun zaten iki ebeveyni varken üçüncü ebeveyn KinError verir.'
        t = KinTree()
        for n in ['M', 'F', 'X', 'C']:
            t.add(n)
        t.link('C', 'M')
        t.link('C', 'F')
        with self.assertRaises(KinError):
            t.link('C', 'X')

    def test_self_link_raises(self):
        'Kişiyi kendi ebeveyni yapan bağ KinError verir.'
        t = KinTree()
        t.add('A')
        with self.assertRaises(KinError):
            t.link('A', 'A')

    def test_direct_cycle_raises(self):
        'A, B nin çocuğuyken B yi A nın çocuğu yapan bağ KinError verir.'
        t = KinTree()
        t.add('A')
        t.add('B')
        t.link('A', 'B')
        with self.assertRaises(KinError):
            t.link('B', 'A')

    def test_indirect_cycle_raises(self):
        'Zincirde bir kişiyi torununun çocuğu yapan bağ KinError verir.'
        t = KinTree()
        for n in ['A', 'B', 'C']:
            t.add(n)
        t.link('B', 'A')
        t.link('C', 'B')
        with self.assertRaises(KinError):
            t.link('A', 'C')

    def test_failed_third_parent_changes_nothing(self):
        'Üçüncü ebeveyn hatasından sonra çocuğun atalarında hiçbir değişiklik olmaz.'
        t = KinTree()
        for n in ['M', 'F', 'X', 'C']:
            t.add(n)
        t.link('C', 'M')
        t.link('C', 'F')
        with self.assertRaises(KinError):
            t.link('C', 'X')
        self.assertEqual(t.ancestors('C'), {'M': 1, 'F': 1})
        self.assertEqual(t.ancestors('X'), {})

    def test_failed_cycle_changes_nothing(self):
        'Döngü hatasından sonra hiçbir ağaç değişmez.'
        t = KinTree()
        for n in ['A', 'B', 'C']:
            t.add(n)
        t.link('B', 'A')
        t.link('C', 'B')
        with self.assertRaises(KinError):
            t.link('A', 'C')
        self.assertEqual(t.ancestors('A'), {})
        self.assertEqual(t.ancestors('C'), {'B': 1, 'A': 2})

    def test_failed_duplicate_changes_nothing(self):
        'Tekrarlanan bağ hatasından sonra atalar aynı kalır.'
        t = KinTree()
        t.add('P')
        t.add('C')
        t.link('C', 'P')
        with self.assertRaises(KinError):
            t.link('C', 'P')
        self.assertEqual(t.ancestors('C'), {'P': 1})


class TestAncestors(unittest.TestCase):
    def test_parent_is_distance_one(self):
        'Ebeveyn 1 kuşak uzaklıktadır; tam sözlük {Ali: 1, Dede: 2} olur.'
        t = family()
        self.assertEqual(t.ancestors('Can'), {'Ali': 1, 'Dede': 2})

    def test_grandparent_distance_two(self):
        'Büyükanne/büyükbaba 2 kuşak uzaklıktadır.'
        t = family()
        self.assertEqual(t.ancestors('Can')['Dede'], 2)

    def test_shortest_distance_used(self):
        'Bir ataya birden çok yoldan ulaşılırsa en kısa uzaklık verilir.'
        t = KinTree()
        for n in ['X', 'A', 'C']:
            t.add(n)
        t.link('C', 'X')
        t.link('C', 'A')
        t.link('X', 'A')
        self.assertEqual(t.ancestors('C'), {'X': 1, 'A': 1})

    def test_ancestors_excludes_self(self):
        'Kişinin kendisi ancestors sözlüğünde yer almaz.'
        t = family()
        self.assertNotIn('Can', t.ancestors('Can'))

    def test_no_parents_gives_empty(self):
        'Ebeveyni olmayan kişinin ataları boş sözlüktür.'
        t = family()
        self.assertEqual(t.ancestors('Dede'), {})

    def test_ancestors_unknown_raises(self):
        'Kayıtsız kişi için ancestors KinError verir.'
        t = family()
        with self.assertRaises(KinError):
            t.ancestors('Nobody')


class TestSiblings(unittest.TestCase):
    def test_full_siblings(self):
        'Aynı iki ebeveyni olan kişiler kardeştir.'
        t = family()
        self.assertEqual(t.siblings('Ali'), ['Veli'])
        self.assertEqual(t.siblings('Veli'), ['Ali'])

    def test_siblings_sorted(self):
        'Kardeşler alfabetik sırada döner.'
        t = KinTree()
        for n in ['Dede', 'Zeynep', 'Ayse', 'Bora', 'Ali']:
            t.add(n)
        for c in ['Zeynep', 'Ayse', 'Bora', 'Ali']:
            t.link(c, 'Dede')
        self.assertEqual(t.siblings('Ali'), ['Ayse', 'Bora', 'Zeynep'])

    def test_half_siblings(self):
        'Yalnız bir ebeveyni ortak olan kişi de kardeştir.'
        t = KinTree()
        for n in ['P', 'Q', 'Ali', 'Veli', 'Ece']:
            t.add(n)
        t.link('Ali', 'P')
        t.link('Ali', 'Q')
        t.link('Veli', 'P')
        t.link('Ece', 'Q')
        self.assertEqual(t.siblings('Ali'), ['Ece', 'Veli'])

    def test_cousins_not_siblings(self):
        'Kuzenler kardeş sayılmaz.'
        t = family()
        self.assertEqual(t.siblings('Can'), [])

    def test_siblings_excludes_self(self):
        'siblings listesinde kişinin kendisi yer almaz.'
        t = family()
        self.assertNotIn('Ali', t.siblings('Ali'))

    def test_siblings_unknown_raises(self):
        'Kayıtsız kişi için siblings KinError verir.'
        t = family()
        with self.assertRaises(KinError):
            t.siblings('Nobody')


class TestDegree(unittest.TestCase):
    def test_same_person_degree(self):
        'Kişinin kendisiyle derecesi (0, 0) dır.'
        t = family()
        self.assertEqual(t.degree('Can', 'Can'), (0, 0))

    def test_parent_and_child_degree(self):
        'Ebeveyn-çocuk derecesi (1, 0) ve tersi (0, 1) dir.'
        t = family()
        self.assertEqual(t.degree('Can', 'Ali'), (1, 0))
        self.assertEqual(t.degree('Ali', 'Can'), (0, 1))

    def test_example_cousins_degree(self):
        'Örnek: degree("Can", "Ece") sonucu (2, 2) dir.'
        t = family()
        self.assertEqual(t.degree('Can', 'Ece'), (2, 2))

    def test_sibling_degree(self):
        'Kardeşlerin derecesi (1, 1) dir.'
        t = family()
        self.assertEqual(t.degree('Ali', 'Veli'), (1, 1))

    def test_aunt_degree(self):
        'Ali ile Ece arasındaki derece (1, 2) dir.'
        t = family()
        self.assertEqual(t.degree('Ali', 'Ece'), (1, 2))

    def test_unrelated_degree_none(self):
        'Ortak atası olmayan iki kişi için degree None döner.'
        t = KinTree()
        t.add('A')
        t.add('B')
        self.assertIsNone(t.degree('A', 'B'))

    def test_tie_prefers_smaller_first_count(self):
        'Toplamları eşit ortak atalarda a tarafındaki sayısı küçük olan seçilir.'
        t = KinTree()
        for n in ['A', 'B', 'M', 'R']:
            t.add(n)
        t.link('A', 'R')
        t.link('M', 'A')
        t.link('B', 'M')
        t.link('B', 'R')
        self.assertEqual(t.degree('A', 'B'), (0, 2))
        self.assertEqual(t.degree('B', 'A'), (1, 1))

    def test_nearest_common_ancestor_chosen(self):
        'En yakın ortak ata (en küçük toplam) seçilir; daha uzak ortak ata yok sayılır.'
        t = KinTree()
        for n in ['G', 'P', 'A', 'B']:
            t.add(n)
        t.link('P', 'G')
        t.link('A', 'P')
        t.link('B', 'P')
        self.assertEqual(t.degree('A', 'B'), (1, 1))

    def test_degree_unknown_raises(self):
        'Kayıtsız a ya da b için degree KinError verir.'
        t = family()
        with self.assertRaises(KinError):
            t.degree('Ali', 'Nobody')
        with self.assertRaises(KinError):
            t.degree('Nobody', 'Ali')


class TestRelation(unittest.TestCase):
    def test_relation_same(self):
        'Aynı kişi için ilişki "same" dir.'
        t = family()
        self.assertEqual(t.relation('Ali', 'Ali'), 'same')

    def test_relation_ancestor(self):
        'Atalar için ilişki "ancestor" dır.'
        t = family()
        self.assertEqual(t.relation('Dede', 'Ece'), 'ancestor')
        self.assertEqual(t.relation('Ali', 'Can'), 'ancestor')

    def test_relation_descendant(self):
        'Torunlar için ilişki "descendant" dır.'
        t = family()
        self.assertEqual(t.relation('Ece', 'Dede'), 'descendant')
        self.assertEqual(t.relation('Can', 'Dede'), 'descendant')

    def test_relation_sibling(self):
        'Kardeşler için ilişki "sibling" dir.'
        t = family()
        self.assertEqual(t.relation('Ali', 'Veli'), 'sibling')

    def test_aunt_uncle_relation(self):
        'Örnek: relation("Ali", "Ece") sonucu "aunt_uncle" dir.'
        t = family()
        self.assertEqual(t.relation('Ali', 'Ece'), 'aunt_uncle')

    def test_great_aunt_relation(self):
        'x = 1 ve y > 2 olan (1, 3) derecesi de "aunt_uncle" dir.'
        t = family()
        t.add('Fay')
        t.link('Fay', 'Ece')
        self.assertEqual(t.degree('Ali', 'Fay'), (1, 3))
        self.assertEqual(t.relation('Ali', 'Fay'), 'aunt_uncle')

    def test_niece_nephew_relation(self):
        'Örnek: relation("Ece", "Ali") sonucu "niece_nephew" dir.'
        t = family()
        self.assertEqual(t.relation('Ece', 'Ali'), 'niece_nephew')

    def test_grand_niece_relation(self):
        'y = 1 ve x > 1 olan (3, 1) derecesi "niece_nephew" dir.'
        t = family()
        t.add('Fay')
        t.link('Fay', 'Ece')
        self.assertEqual(t.degree('Fay', 'Ali'), (3, 1))
        self.assertEqual(t.relation('Fay', 'Ali'), 'niece_nephew')

    def test_cousin_relation(self):
        'Örnek: kuzenler için ilişki "cousin" dir.'
        t = family()
        self.assertEqual(t.relation('Can', 'Ece'), 'cousin')

    def test_relation_unrelated(self):
        'Ortak ata yoksa ilişki "unrelated" dır.'
        t = family()
        t.add('Z')
        self.assertEqual(t.relation('Z', 'Ali'), 'unrelated')

    def test_relation_unknown_raises(self):
        'Kayıtsız kişi için relation KinError verir.'
        t = family()
        with self.assertRaises(KinError):
            t.relation('Ali', 'Nobody')


class TestLadder(unittest.TestCase):
    def test_deep_ladder_queries(self):
        '200 kuşaklık, akraba evlilikli ağaçta sorgular hızlı biter ve doğru sonucu verir.'
        t = KinTree()
        build_ladder(t)
        self.assertEqual(t.degree('g200_0', 'g0_0'), (200, 0))
        self.assertEqual(t.relation('g200_0', 'g0_0'), 'descendant')
        self.assertEqual(t.ancestors('g200_0')['g0_1'], 200)
        self.assertEqual(len(t.ancestors('g200_0')), 400)
        self.assertEqual(t.degree('g200_0', 'g200_1'), (1, 1))
        self.assertEqual(t.siblings('g200_0'), ['g200_1'])
        self.assertEqual(t.relation('g200_0', 'g199_1'), 'descendant')
        self.assertIsNone(t.degree('g0_0', 'g0_1'))
