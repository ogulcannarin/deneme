import unittest
from semver_range import parse_version, compare, satisfies, max_satisfying


class ParseVersionTests(unittest.TestCase):
    def test_plain_triple(self):
        '''parse_version of 1.2.3 returns (1, 2, 3, ()) with an empty prerelease tuple.'''
        self.assertEqual(parse_version('1.2.3'), (1, 2, 3, ()))

    def test_v_prefix_prerelease_and_build(self):
        '''parse_version of v1.2.3-rc.1+exp returns (1, 2, 3, ('rc', '1')); the v prefix and build are dropped.'''
        self.assertEqual(parse_version('v1.2.3-rc.1+exp'), (1, 2, 3, ('rc', '1')))

    def test_result_types(self):
        '''parse_version returns int core parts and a tuple of str prerelease identifiers.'''
        r = parse_version('v1.2.3-rc.1')
        self.assertEqual(r[:3], (1, 2, 3))
        for x in r[:3]:
            self.assertIsInstance(x, int)
        self.assertIsInstance(r[3], tuple)
        for x in r[3]:
            self.assertIsInstance(x, str)

    def test_build_metadata_dropped(self):
        '''parse_version drops +build metadata: 1.2.3+build.5 gives (1, 2, 3, ()) and 1.2.3-beta+001 gives (1, 2, 3, ('beta',)).'''
        self.assertEqual(parse_version('1.2.3+build.5'), (1, 2, 3, ()))
        self.assertEqual(parse_version('1.2.3-beta+001'), (1, 2, 3, ('beta',)))

    def test_zero_parts_allowed(self):
        '''parse_version accepts 0.0.0 and 0.0.0-0 as valid versions.'''
        self.assertEqual(parse_version('0.0.0'), (0, 0, 0, ()))
        self.assertEqual(parse_version('0.0.0-0'), (0, 0, 0, ('0',)))

    def test_zero_numeric_identifier_and_alnum_with_leading_zero(self):
        '''parse_version accepts numeric prerelease identifier 0 and the alphanumeric identifier 01a, giving ('x', '01a') for x.01a.'''
        self.assertEqual(parse_version('1.2.3-0.3.7'), (1, 2, 3, ('0', '3', '7')))
        self.assertEqual(parse_version('1.2.3-x.01a'), (1, 2, 3, ('x', '01a')))

    def test_hyphens_allowed_in_identifiers(self):
        '''parse_version keeps hyphens inside prerelease identifiers: 1.2.3-alpha-1.b-2 gives (1, 2, 3, ('alpha-1', 'b-2')).'''
        self.assertEqual(parse_version('1.2.3-alpha-1.b-2'), (1, 2, 3, ('alpha-1', 'b-2')))

    def test_leading_zero_numeric_part_rejected(self):
        '''parse_version raises ValueError for a core part with a leading zero (01.2.3, 1.02.3, 1.2.03, v00.1.1) and accepts 1.2.3.'''
        for text in ['01.2.3', '1.02.3', '1.2.03', 'v00.1.1']:
            with self.subTest(text=text):
                self.assertRaises(ValueError, parse_version, text)
        self.assertEqual(parse_version('1.2.3'), (1, 2, 3, ()))

    def test_leading_zero_numeric_prerelease_rejected(self):
        '''parse_version raises ValueError for a purely numeric prerelease identifier with a leading zero (1.2.3-01, 1.2.3-rc.01) and accepts 1.2.3-rc.1.'''
        for text in ['1.2.3-01', '1.2.3-rc.01']:
            with self.subTest(text=text):
                self.assertRaises(ValueError, parse_version, text)
        self.assertEqual(parse_version('1.2.3-rc.1'), (1, 2, 3, ('rc', '1')))

    def test_malformed_core_rejected(self):
        '''parse_version raises ValueError when the MAJOR.MINOR.PATCH core is missing, extra or non-numeric, and accepts 1.2.3.'''
        for text in ['', '1', '1.2', '1.2.3.4', 'a.b.c', '1.x.0', '1..3']:
            with self.subTest(text=text):
                self.assertRaises(ValueError, parse_version, text)
        self.assertEqual(parse_version('1.2.3'), (1, 2, 3, ()))

    def test_empty_prerelease_or_build_identifier_rejected(self):
        '''parse_version raises ValueError for empty prerelease or build identifiers (1.2.3-, 1.2.3-a..b, 1.2.3-a., 1.2.3+, 1.2.3-a+) and accepts 1.2.3-a.b.'''
        for text in ['1.2.3-', '1.2.3-a..b', '1.2.3-a.', '1.2.3-.a', '1.2.3+', '1.2.3-a+']:
            with self.subTest(text=text):
                self.assertRaises(ValueError, parse_version, text)
        self.assertEqual(parse_version('1.2.3-a.b'), (1, 2, 3, ('a', 'b')))

    def test_unsupported_text_rejected(self):
        '''parse_version raises ValueError for text outside the grammar (1.2.3-rc_1, V1.2.3, vv1.2.3, -1.2.3, leading or trailing space) and accepts v1.2.3.'''
        for text in ['1.2.3-rc_1', 'V1.2.3', 'vv1.2.3', '-1.2.3', ' 1.2.3', '1.2.3 ']:
            with self.subTest(text=text):
                self.assertRaises(ValueError, parse_version, text)
        self.assertEqual(parse_version('v1.2.3'), (1, 2, 3, ()))


class CompareTests(unittest.TestCase):
    def test_numeric_core_compared_numerically(self):
        '''compare orders major, minor and patch numerically: 1.10.0 > 1.9.0, 2.0.0 > 1.99.99, 1.2.10 > 1.2.9, returning 1 or -1.'''
        self.assertEqual(compare('1.10.0', '1.9.0'), 1)
        self.assertEqual(compare('1.9.0', '1.10.0'), -1)
        self.assertEqual(compare('2.0.0', '1.99.99'), 1)
        self.assertEqual(compare('1.2.10', '1.2.9'), 1)
        self.assertEqual(compare('1.2.9', '1.2.10'), -1)

    def test_equal_versions_zero(self):
        '''compare returns 0 for equal versions, including the same version written with a v prefix.'''
        self.assertEqual(compare('1.2.3', 'v1.2.3'), 0)
        self.assertEqual(compare('1.2.3', '1.2.3'), 0)

    def test_prerelease_lower_than_release(self):
        '''compare ranks 1.0.0-alpha lower than 1.0.0 and 1.0.0 higher than 1.0.0-alpha.'''
        self.assertEqual(compare('1.0.0-alpha', '1.0.0'), -1)
        self.assertEqual(compare('1.0.0', '1.0.0-alpha'), 1)

    def test_spec_precedence_chain(self):
        '''compare orders the chain 1.0.0-alpha < 1.0.0-alpha.1 < 1.0.0-alpha.beta < 1.0.0-beta < 1.0.0-beta.2 < 1.0.0-beta.11 < 1.0.0-rc.1 < 1.0.0 in each adjacent step.'''
        chain = ['1.0.0-alpha', '1.0.0-alpha.1', '1.0.0-alpha.beta', '1.0.0-beta', '1.0.0-beta.2', '1.0.0-beta.11', '1.0.0-rc.1', '1.0.0']
        for i in range(len(chain) - 1):
            with self.subTest(a=chain[i], b=chain[i + 1]):
                self.assertEqual(compare(chain[i], chain[i + 1]), -1)
                self.assertEqual(compare(chain[i + 1], chain[i]), 1)

    def test_numeric_prerelease_identifiers_numeric(self):
        '''compare orders numeric prerelease identifiers numerically: 1.0.0-2 < 1.0.0-10.'''
        self.assertEqual(compare('1.0.0-2', '1.0.0-10'), -1)
        self.assertEqual(compare('1.0.0-10', '1.0.0-2'), 1)

    def test_alnum_identifiers_ascii_order(self):
        '''compare orders alphanumeric prerelease identifiers in ASCII order: 1.0.0-Z < 1.0.0-a and 1.0.0-beta > 1.0.0-alpha.'''
        self.assertEqual(compare('1.0.0-Z', '1.0.0-a'), -1)
        self.assertEqual(compare('1.0.0-beta', '1.0.0-alpha'), 1)

    def test_numeric_lower_than_alnum(self):
        '''compare ranks a numeric prerelease identifier lower than an alphanumeric one: 1.0.0-1 < 1.0.0-a and 1.0.0-9 < 1.0.0-a.'''
        self.assertEqual(compare('1.0.0-1', '1.0.0-a'), -1)
        self.assertEqual(compare('1.0.0-a', '1.0.0-1'), 1)
        self.assertEqual(compare('1.0.0-9', '1.0.0-a'), -1)

    def test_shorter_prerelease_lower(self):
        '''compare ranks 1.0.0-a lower than 1.0.0-a.0 when all shared identifiers are equal.'''
        self.assertEqual(compare('1.0.0-a', '1.0.0-a.0'), -1)
        self.assertEqual(compare('1.0.0-a.1', '1.0.0-a'), 1)

    def test_build_metadata_ignored(self):
        '''compare ignores build metadata: 1.0.0+a equals 1.0.0+b, 1.0.0+5 equals 1.0.0 and 1.0.0-rc.1+x equals 1.0.0-rc.1+y.'''
        self.assertEqual(compare('1.0.0+a', '1.0.0+b'), 0)
        self.assertEqual(compare('1.0.0+5', '1.0.0'), 0)
        self.assertEqual(compare('1.0.0-rc.1+x', '1.0.0-rc.1+y'), 0)

    def test_compare_invalid_raises(self):
        '''compare raises ValueError when either argument is not a valid version (1.0 or x), and gives 0 for 1.0.0 against 1.0.0.'''
        self.assertRaises(ValueError, compare, '1.0', '1.0.0')
        self.assertRaises(ValueError, compare, '1.0.0', 'x')
        self.assertEqual(compare('1.0.0', '1.0.0'), 0)


class SatisfiesTests(unittest.TestCase):
    def test_caret_major_nonzero(self):
        '''satisfies with ^1.2.3 holds for 1.2.3 and 1.9.9 and fails for 2.0.0 and 1.2.2.'''
        self.assertTrue(satisfies('1.2.3', '^1.2.3'))
        self.assertTrue(satisfies('1.9.9', '^1.2.3'))
        self.assertFalse(satisfies('2.0.0', '^1.2.3'))
        self.assertFalse(satisfies('1.2.2', '^1.2.3'))

    def test_caret_zero_minor(self):
        '''satisfies with ^0.2.3 holds for 0.2.3 and 0.2.9 and fails for 0.3.0 and 0.2.2.'''
        self.assertTrue(satisfies('0.2.3', '^0.2.3'))
        self.assertTrue(satisfies('0.2.9', '^0.2.3'))
        self.assertFalse(satisfies('0.3.0', '^0.2.3'))
        self.assertFalse(satisfies('0.2.2', '^0.2.3'))

    def test_caret_zero_zero_patch(self):
        '''satisfies with ^0.0.3 holds only for 0.0.3 among 0.0.2, 0.0.3 and 0.0.4.'''
        self.assertTrue(satisfies('0.0.3', '^0.0.3'))
        self.assertFalse(satisfies('0.0.4', '^0.0.3'))
        self.assertFalse(satisfies('0.0.2', '^0.0.3'))

    def test_tilde_bounds(self):
        '''satisfies with ~1.2.3 holds for 1.2.3 and 1.2.9 and fails for 1.3.0 and 1.2.2.'''
        self.assertTrue(satisfies('1.2.3', '~1.2.3'))
        self.assertTrue(satisfies('1.2.9', '~1.2.3'))
        self.assertFalse(satisfies('1.3.0', '~1.2.3'))
        self.assertFalse(satisfies('1.2.2', '~1.2.3'))

    def test_greater_equal_and_greater(self):
        '''satisfies with >=1.2.3 includes 1.2.3 and with >1.2.3 excludes it while including 1.2.4.'''
        self.assertTrue(satisfies('1.2.3', '>=1.2.3'))
        self.assertFalse(satisfies('1.2.2', '>=1.2.3'))
        self.assertFalse(satisfies('1.2.3', '>1.2.3'))
        self.assertTrue(satisfies('1.2.4', '>1.2.3'))

    def test_less_equal_and_less(self):
        '''satisfies with <=1.2.3 includes 1.2.3 and with <1.2.3 excludes it while including 1.2.2.'''
        self.assertTrue(satisfies('1.2.3', '<=1.2.3'))
        self.assertFalse(satisfies('1.2.4', '<=1.2.3'))
        self.assertFalse(satisfies('1.2.3', '<1.2.3'))
        self.assertTrue(satisfies('1.2.2', '<1.2.3'))

    def test_equals_and_bare_exact(self):
        '''satisfies treats =1.2.3 and the bare 1.2.3 as exact matches: only 1.2.3 holds.'''
        self.assertTrue(satisfies('1.2.3', '=1.2.3'))
        self.assertFalse(satisfies('1.2.4', '=1.2.3'))
        self.assertTrue(satisfies('1.2.3', '1.2.3'))
        self.assertFalse(satisfies('1.2.2', '1.2.3'))

    def test_comparators_all_must_hold(self):
        '''satisfies requires every whitespace-separated comparator: >=1.0.0 <2.0.0 holds for 1.0.0 and 1.9.9, fails for 2.0.0 and 0.9.9, and accepts two spaces.'''
        self.assertTrue(satisfies('1.0.0', '>=1.0.0 <2.0.0'))
        self.assertTrue(satisfies('1.9.9', '>=1.0.0 <2.0.0'))
        self.assertFalse(satisfies('2.0.0', '>=1.0.0 <2.0.0'))
        self.assertFalse(satisfies('0.9.9', '>=1.0.0 <2.0.0'))
        self.assertTrue(satisfies('1.5.0', '>=1.0.0  <2.0.0'))

    def test_alternatives_either_holds(self):
        '''satisfies returns True when the version meets at least one || alternative and False when none does.'''
        self.assertTrue(satisfies('1.0.0', '1.0.0 || 2.0.0'))
        self.assertTrue(satisfies('2.0.0', '1.0.0 || 2.0.0'))
        self.assertFalse(satisfies('1.5.0', '1.0.0 || 2.0.0'))
        self.assertTrue(satisfies('0.5.7', '^0.5.0 || >=3.0.0 <4.0.0'))
        self.assertTrue(satisfies('3.5.0', '^0.5.0 || >=3.0.0 <4.0.0'))
        self.assertFalse(satisfies('1.0.0', '^0.5.0 || >=3.0.0 <4.0.0'))
        self.assertFalse(satisfies('4.0.0', '^0.5.0 || >=3.0.0 <4.0.0'))

    def test_prerelease_version_needs_matching_prerelease_comparator(self):
        '''satisfies rejects 1.2.3-rc.1 for ^1.2.0, >=1.2.3 <2.0.0 and >=1.2.0-x <2.0.0, and rejects 1.2.4-rc.1 for ^1.2.3-beta.'''
        self.assertFalse(satisfies('1.2.3-rc.1', '^1.2.0'))
        self.assertFalse(satisfies('1.2.3-rc.1', '>=1.2.3 <2.0.0'))
        self.assertFalse(satisfies('1.2.3-rc.1', '>=1.2.0-x <2.0.0'))
        self.assertFalse(satisfies('1.2.4-rc.1', '^1.2.3-beta'))

    def test_prerelease_comparator_same_core_allows(self):
        '''satisfies accepts 1.2.3-rc.1 for >=1.2.3-beta <1.2.4 and for the exact 1.2.3-rc.1.'''
        self.assertTrue(satisfies('1.2.3-rc.1', '>=1.2.3-beta <1.2.4'))
        self.assertTrue(satisfies('1.2.3-rc.1', '1.2.3-rc.1'))

    def test_prerelease_caret_lower_bound(self):
        '''satisfies with ^1.2.3-beta holds for the prerelease 1.2.3-rc.1, since the named bound is a prerelease with the same core.'''
        self.assertTrue(satisfies('1.2.3-rc.1', '^1.2.3-beta'))

    def test_prerelease_rule_not_applied_to_release(self):
        '''satisfies applies the prerelease rule only to prerelease versions: 1.0.0 satisfies <1.2.3-rc.2 and does not satisfy >=1.2.3-rc.2.'''
        self.assertTrue(satisfies('1.0.0', '<1.2.3-rc.2'))
        self.assertFalse(satisfies('1.0.0', '>=1.2.3-rc.2'))

    def test_prerelease_below_bound_rejected(self):
        '''satisfies rejects 1.2.3-alpha for >=1.2.3-beta <2.0.0 and accepts 1.2.3-beta.2 for >=1.2.3-beta.1 <2.0.0.'''
        self.assertFalse(satisfies('1.2.3-alpha', '>=1.2.3-beta <2.0.0'))
        self.assertTrue(satisfies('1.2.3-beta.2', '>=1.2.3-beta.1 <2.0.0'))

    def test_invalid_range_raises(self):
        '''satisfies raises ValueError for an invalid range (empty, blank, empty alternative, unknown operator, bad version, doubled operator) and accepts ^1.0.0.'''
        for rng in ['', '   ', '>=', '=', '~>1.0.0', '^', '1.0.0 ||', '|| 1.0.0', '^1.0.0 || bogus', '>=1.0', '1.x.0', '!1.0.0', '>>1.0.0']:
            with self.subTest(rng=rng):
                self.assertRaises(ValueError, satisfies, '1.0.0', rng)
        self.assertTrue(satisfies('1.0.0', '^1.0.0'))

    def test_invalid_version_argument_raises(self):
        '''satisfies raises ValueError when the version argument is not a valid version (1.0, v1.0.0-) and accepts 1.0.0.'''
        self.assertRaises(ValueError, satisfies, '1.0', '^1.0.0')
        self.assertRaises(ValueError, satisfies, 'v1.0.0-', '^1.0.0')
        self.assertTrue(satisfies('1.0.0', '^1.0.0'))


class MaxSatisfyingTests(unittest.TestCase):
    def test_highest_candidate_returned_as_given(self):
        '''max_satisfying returns the highest satisfying candidate exactly as given: 1.5.0 from 1.0.0, 1.5.0, 2.0.0 for ^1.0.0, and v1.5.0 when given with a v prefix.'''
        self.assertEqual(max_satisfying(['1.0.0', '1.5.0', '2.0.0'], '^1.0.0'), '1.5.0')
        self.assertEqual(max_satisfying(['v1.5.0', '1.4.0'], '^1.0.0'), 'v1.5.0')

    def test_numeric_ordering_not_textual(self):
        '''max_satisfying compares versions by precedence, not text: 1.10.0 beats 1.9.0 for >=1.0.0.'''
        self.assertEqual(max_satisfying(['1.9.0', '1.10.0'], '>=1.0.0'), '1.10.0')

    def test_none_when_no_match(self):
        '''max_satisfying returns None when no candidate satisfies the range.'''
        self.assertIsNone(max_satisfying(['0.9.0', '2.0.0'], '^1.0.0'))

    def test_none_for_empty_list(self):
        '''max_satisfying returns None for an empty candidate list.'''
        self.assertIsNone(max_satisfying([], '^1.0.0'))

    def test_prerelease_candidate_skipped_without_matching_comparator(self):
        '''max_satisfying skips 1.2.3-rc.1 for ^1.2.2 because no comparator names a prerelease, and returns 1.2.2.'''
        self.assertEqual(max_satisfying(['1.2.3-rc.1', '1.2.2'], '^1.2.2'), '1.2.2')

    def test_prerelease_candidate_chosen_with_matching_comparator(self):
        '''max_satisfying returns 1.2.3-rc.2 for >=1.2.3-rc.1 among 1.2.3-rc.1, 1.2.3-rc.2 and 1.2.2.'''
        self.assertEqual(max_satisfying(['1.2.3-rc.1', '1.2.3-rc.2', '1.2.2'], '>=1.2.3-rc.1'), '1.2.3-rc.2')

    def test_alternatives_in_max_satisfying(self):
        '''max_satisfying considers every || alternative: for ^0.5.0 || >=3.0.0 among 0.5.1, 3.1.0 and 2.0.0 it returns 3.1.0.'''
        self.assertEqual(max_satisfying(['0.5.1', '3.1.0', '2.0.0'], '^0.5.0 || >=3.0.0'), '3.1.0')

    def test_invalid_range_raises_max(self):
        '''max_satisfying raises ValueError for an invalid range bogus and returns 1.0.0 for the valid range ^1.0.0.'''
        self.assertRaises(ValueError, max_satisfying, ['1.0.0'], 'bogus')
        self.assertEqual(max_satisfying(['1.0.0'], '^1.0.0'), '1.0.0')


if __name__ == '__main__':
    unittest.main()
