import unittest
from mentor_match import match, blocking_pairs


def make_example():
    students = {'ali': ['x', 'y'], 'ece': ['x']}
    mentors = {'x': (1, ['ece', 'ali']), 'y': (1, ['ali'])}
    return students, mentors


class MatchTests(unittest.TestCase):

    def test_example_from_request(self):
        'Istek ornegi icin match {ali: y, ece: x} dondurmeli.'
        students, mentors = make_example()
        self.assertEqual(match(students, mentors), {'ali': 'y', 'ece': 'x'})

    def test_result_has_every_student(self):
        'Sonuc her ogrenci icin bir anahtar icermeli; atanamayan ogrenci None almali.'
        students = {'ali': ['x'], 'ece': ['x'], 'can': ['x']}
        mentors = {'x': (1, ['ece', 'ali', 'can'])}
        result = match(students, mentors)
        self.assertEqual(set(result.keys()), {'ali', 'ece', 'can'})
        self.assertEqual(result['ece'], 'x')
        self.assertIsNone(result['ali'])
        self.assertIsNone(result['can'])

    def test_empty_input_gives_empty_result(self):
        'Ogrenci yoksa match bos sozluk dondurmeli.'
        self.assertEqual(match({}, {}), {})

    def test_one_sided_listing_not_paired(self):
        'Yalnizca bir tarafin listeledigi cift eslesmemeli; ogrenci None almali.'
        self.assertEqual(match({'ali': ['x']}, {'x': (1, [])}), {'ali': None})
        students = {'ali': ['x'], 'ece': ['x']}
        mentors = {'x': (1, ['ece'])}
        self.assertEqual(match(students, mentors), {'ali': None, 'ece': 'x'})

    def test_result_is_stable(self):
        'match sonucu hicbir cifte bloke edilmemeli: blocking_pairs bos liste dondurmeli.'
        students = {'a': ['x', 'y'], 'b': ['x', 'y'], 'c': ['y', 'x']}
        mentors = {'x': (1, ['a', 'b', 'c']), 'y': (1, ['c', 'a', 'b'])}
        result = match(students, mentors)
        self.assertEqual(blocking_pairs(students, mentors, result), [])

    def test_student_optimal_between_stable_matchings(self):
        'Iki kararli eslesme varken her ogrenci en iyi kararli danismani almali: a->x, b->y.'
        students = {'a': ['x', 'y'], 'b': ['y', 'x']}
        mentors = {'x': (1, ['b', 'a']), 'y': (1, ['a', 'b'])}
        self.assertEqual(match(students, mentors), {'a': 'x', 'b': 'y'})

    def test_mentor_keeps_preferred_student(self):
        'Kontenjan 1 iken danisman kendi listesinde once gelen ogrenciyi tutmali.'
        students = {'a': ['x'], 'b': ['x']}
        mentors = {'x': (1, ['b', 'a'])}
        self.assertEqual(match(students, mentors), {'a': None, 'b': 'x'})

    def test_student_order_decides_choice(self):
        'Ogrenci kendi listesinde once gelen danismani almali: a icin y, x kontenjani b ye kalmali.'
        students = {'a': ['y', 'x'], 'b': ['x']}
        mentors = {'x': (1, ['a', 'b']), 'y': (1, ['a'])}
        self.assertEqual(match(students, mentors), {'a': 'y', 'b': 'x'})

    def test_displacement_frees_student(self):
        'Danisman daha cok tercih ettigi ogrenciyle yer degistirmeli; cikan ogrenci ikinci tercihine gecmeli.'
        students = {'a': ['x', 'y'], 'b': ['x'], 'c': ['x']}
        mentors = {'x': (1, ['b', 'c', 'a']), 'y': (1, ['a'])}
        self.assertEqual(match(students, mentors), {'a': 'y', 'b': 'x', 'c': None})

    def test_capacity_limit_respected(self):
        'Kontenjan 2 iken tam iki ogrenci atanmali, ucuncu ogrenci None almali.'
        students = {'a': ['x'], 'b': ['x'], 'c': ['x']}
        mentors = {'x': (2, ['a', 'b', 'c'])}
        self.assertEqual(match(students, mentors), {'a': 'x', 'b': 'x', 'c': None})

    def test_capacity_equal_to_applicants(self):
        'Kontenjan basvuran sayisina esitken herkes atanmali.'
        students = {'a': ['x'], 'b': ['x']}
        mentors = {'x': (2, ['a', 'b'])}
        self.assertEqual(match(students, mentors), {'a': 'x', 'b': 'x'})

    def test_capacity_zero_takes_nobody(self):
        'Kontenjan 0 olan danismana kimse atanmamali.'
        students = {'a': ['x']}
        mentors = {'x': (0, ['a'])}
        self.assertEqual(match(students, mentors), {'a': None})

    def test_negative_capacity_raises(self):
        'Negatif kontenjan (-1) match fonksiyonunda ValueError firlatmali.'
        with self.assertRaises(ValueError):
            match({'a': ['x']}, {'x': (-1, ['a'])})

    def test_duplicate_name_in_student_list_raises(self):
        'Bir ogrencinin tercih listesinde ayni danisman iki kez varsa match ValueError firlatmali.'
        with self.assertRaises(ValueError):
            match({'a': ['x', 'x']}, {'x': (1, ['a'])})

    def test_duplicate_name_in_mentor_list_raises(self):
        'Bir danismanin tercih listesinde ayni ogrenci iki kez varsa match ValueError firlatmali.'
        with self.assertRaises(ValueError):
            match({'a': ['x']}, {'x': (1, ['a', 'a'])})

    def test_undefined_mentor_in_student_list_raises(self):
        'Ogrenci listesinde tanimsiz bir danisman varsa match ValueError firlatmali.'
        with self.assertRaises(ValueError):
            match({'a': ['z']}, {'x': (1, ['a'])})

    def test_undefined_student_in_mentor_list_raises(self):
        'Danisman listesinde tanimsiz bir ogrenci varsa match ValueError firlatmali.'
        with self.assertRaises(ValueError):
            match({'a': ['x']}, {'x': (1, ['a', 'q'])})

    def test_match_does_not_modify_inputs(self):
        'match girdi sozluklerini degistirmemeli; sonuc istek ornegi olmali.'
        students, mentors = make_example()
        result = match(students, mentors)
        self.assertEqual(result, {'ali': 'y', 'ece': 'x'})
        self.assertEqual(students, {'ali': ['x', 'y'], 'ece': ['x']})
        self.assertEqual(mentors, {'x': (1, ['ece', 'ali']), 'y': (1, ['ali'])})


class BlockingPairsTests(unittest.TestCase):

    def test_stable_assignment_gives_empty_list(self):
        'Kararli bir atamada blocking_pairs bos liste dondurmeli (istek ornegi).'
        students, mentors = make_example()
        assignment = {'ali': 'y', 'ece': 'x'}
        self.assertEqual(blocking_pairs(students, mentors, assignment), [])

    def test_unassigned_student_with_empty_seat_blocks(self):
        'None veya sozlukte olmayan ogrenci, bos kontenjanli mumkun danismanla kararsiz cift olusturmali.'
        students = {'ali': ['x']}
        mentors = {'x': (1, ['ali'])}
        self.assertEqual(blocking_pairs(students, mentors, {'ali': None}), [('ali', 'x')])
        self.assertEqual(blocking_pairs(students, mentors, {}), [('ali', 'x')])

    def test_full_mentor_prefers_new_student_blocks(self):
        'Dolu danisman, atanmamis ve kendisine daha cok giren ogrenciyi tercih ediyorsa cift kararsizdir.'
        students = {'ali': ['x'], 'ece': ['x']}
        mentors = {'x': (1, ['ece', 'ali'])}
        self.assertEqual(blocking_pairs(students, mentors, {'ali': 'x', 'ece': None}), [('ece', 'x')])

    def test_full_mentor_keeps_preferred_student_not_blocking(self):
        'Dolu danisman zaten daha cok tercih ettigi ogrenciyi tutuyorsa cift kararsiz sayilmamali.'
        students = {'ali': ['x'], 'ece': ['x']}
        mentors = {'x': (1, ['ece', 'ali'])}
        self.assertEqual(blocking_pairs(students, mentors, {'ece': 'x', 'ali': None}), [])

    def test_full_mentor_partial_capacity_blocks(self):
        'Kontenjani dolu danisman, atanmamis ogrenciyi atanmis ogrencilerden en az birine tercih ediyorsa kararsizdir.'
        students = {'a': ['x'], 'b': ['x'], 'c': ['x']}
        mentors = {'x': (2, ['a', 'b', 'c'])}
        self.assertEqual(blocking_pairs(students, mentors, {'a': 'x', 'c': 'x', 'b': None}), [('b', 'x')])

    def test_student_prefers_current_not_blocking(self):
        'Ogrenci mevcut atamasini daha cok tercih ediyorsa cift kararsiz degildir; daha az tercih ediyorsa kararsizdir.'
        students = {'ali': ['x', 'y']}
        mentors = {'x': (1, ['ali']), 'y': (1, ['ali'])}
        self.assertEqual(blocking_pairs(students, mentors, {'ali': 'x'}), [])
        self.assertEqual(blocking_pairs(students, mentors, {'ali': 'y'}), [('ali', 'x')])

    def test_impossible_pair_not_blocking(self):
        'Listelenmeyen (karsilikli olmayan) bir cift kararsiz sayilmamali.'
        students = {'ali': ['x']}
        mentors = {'x': (1, [])}
        self.assertEqual(blocking_pairs(students, mentors, {'ali': None}), [])

    def test_zero_capacity_never_blocks(self):
        'Kontenjani 0 olan danismanla hicbir cift kararsiz olmamali.'
        students = {'a': ['x']}
        mentors = {'x': (0, ['a'])}
        self.assertEqual(blocking_pairs(students, mentors, {'a': None}), [])

    def test_blocking_pairs_sorted_alphabetically(self):
        'Kararsiz ciftler alfabetik sirali (ogrenci, danisman) demet listesi olarak donmeli.'
        students = {'b': ['x', 'y'], 'a': ['x']}
        mentors = {'x': (1, ['a', 'b']), 'y': (1, ['b'])}
        result = blocking_pairs(students, mentors, {'a': None, 'b': None})
        self.assertEqual(result, [('a', 'x'), ('b', 'x'), ('b', 'y')])

    def test_blocking_negative_capacity_raises(self):
        'Negatif kontenjan (-2) blocking_pairs fonksiyonunda ValueError firlatmali.'
        with self.assertRaises(ValueError):
            blocking_pairs({'a': ['x']}, {'x': (-2, ['a'])}, {'a': None})

    def test_blocking_duplicate_name_raises(self):
        'Tercih listesinde tekrar eden isim blocking_pairs fonksiyonunda ValueError firlatmali.'
        with self.assertRaises(ValueError):
            blocking_pairs({'a': ['x', 'x']}, {'x': (1, ['a'])}, {'a': None})
        with self.assertRaises(ValueError):
            blocking_pairs({'a': ['x']}, {'x': (1, ['a', 'a'])}, {'a': None})

    def test_blocking_undefined_name_raises(self):
        'Tanimsiz bir danisman ya da ogrenci tercih listesinde varsa blocking_pairs ValueError firlatmali.'
        with self.assertRaises(ValueError):
            blocking_pairs({'a': ['z']}, {'x': (1, ['a'])}, {'a': None})
        with self.assertRaises(ValueError):
            blocking_pairs({'a': ['x']}, {'x': (1, ['a', 'q'])}, {'a': None})

    def test_blocking_pairs_does_not_modify_inputs(self):
        'blocking_pairs girdi sozluklerini ve atamayi degistirmeli; sonuc iki atanmamis ogrenci icin dogru olmali.'
        students, mentors = make_example()
        assignment = {'ali': None, 'ece': None}
        result = blocking_pairs(students, mentors, assignment)
        self.assertEqual(result, [('ali', 'x'), ('ali', 'y'), ('ece', 'x')])
        self.assertEqual(students, {'ali': ['x', 'y'], 'ece': ['x']})
        self.assertEqual(mentors, {'x': (1, ['ece', 'ali']), 'y': (1, ['ali'])})
        self.assertEqual(assignment, {'ali': None, 'ece': None})

    def test_match_result_has_no_blocking_pairs_on_second_example(self):
        'match sonucu baska bir ornekte de kararli olmali ve blocking_pairs bos donmeli.'
        students = {'a': ['x', 'y'], 'b': ['x'], 'c': ['y']}
        mentors = {'x': (2, ['b', 'a']), 'y': (1, ['a', 'c'])}
        result = match(students, mentors)
        self.assertEqual(blocking_pairs(students, mentors, result), [])


if __name__ == '__main__':
    unittest.main()
