import unittest
from anagrams import group_anagrams


class TestGroupAnagrams(unittest.TestCase):
    def test_returns_list_of_lists(self):
        """group_anagrams returns a list whose items are lists of the input strings."""
        result = group_anagrams(['listen', 'silent', 'google'])
        self.assertIsInstance(result, list)
        for group in result:
            self.assertIsInstance(group, list)
            for word in group:
                self.assertIsInstance(word, str)

    def test_basic_grouping(self):
        """Words with the same letters and counts share one group: ['listen','silent','enlist','google'] gives [['listen','silent','enlist'],['google']]."""
        result = group_anagrams(['listen', 'silent', 'enlist', 'google'])
        self.assertEqual(result, [['listen', 'silent', 'enlist'], ['google']])

    def test_case_insensitive_grouping(self):
        """Letter comparison ignores case: ['Listen','silent'] gives [['Listen','silent']]."""
        self.assertEqual(group_anagrams(['Listen', 'silent']), [['Listen', 'silent']])

    def test_original_casing_kept(self):
        """Each word is output exactly as written, so ['Tea','eat'] gives [['Tea','eat']] with the casing kept."""
        result = group_anagrams(['Tea', 'eat'])
        self.assertEqual(result, [['Tea', 'eat']])
        self.assertEqual(result[0][0], 'Tea')

    def test_groups_ordered_by_first_word(self):
        """Groups are ordered by the position of their first word: ['xy','ab','yx','ba'] gives [['xy','yx'],['ab','ba']]."""
        self.assertEqual(group_anagrams(['xy', 'ab', 'yx', 'ba']), [['xy', 'yx'], ['ab', 'ba']])

    def test_groups_ordered_by_first_appearance_three_groups(self):
        """Three groups appear in order of their first word: ['bat','tab','cat','act','tac'] gives [['bat','tab'],['cat','act','tac']]."""
        self.assertEqual(group_anagrams(['bat', 'tab', 'cat', 'act', 'tac']),
                         [['bat', 'tab'], ['cat', 'act', 'tac']])

    def test_words_inside_group_keep_input_order(self):
        """Words inside a group keep input order: ['tab','bat'] gives [['tab','bat']]."""
        self.assertEqual(group_anagrams(['tab', 'bat']), [['tab', 'bat']])

    def test_repeated_word_appears_again(self):
        """A repeated input word appears again in its group: ['abc','abc','cba'] gives [['abc','abc','cba']]."""
        self.assertEqual(group_anagrams(['abc', 'abc', 'cba']), [['abc', 'abc', 'cba']])

    def test_same_letters_different_counts_not_grouped(self):
        """Words with the same letters but different counts are not grouped: ['aab','ab'] gives [['aab'],['ab']]."""
        self.assertEqual(group_anagrams(['aab', 'ab']), [['aab'], ['ab']])

    def test_different_letters_not_grouped(self):
        """Words with different letters are in separate groups: ['abb','aab'] gives [['abb'],['aab']]."""
        self.assertEqual(group_anagrams(['abb', 'aab']), [['abb'], ['aab']])

    def test_hyphen_counts_in_comparison(self):
        """Non-letter characters count: ['a-b','ab'] gives [['a-b'],['ab']] because the hyphen is a character."""
        self.assertEqual(group_anagrams(['a-b', 'ab']), [['a-b'], ['ab']])

    def test_space_counts_in_comparison(self):
        """Spaces count as characters: ['a b','ba '] gives [['a b','ba ']] because both contain one space, a and b."""
        self.assertEqual(group_anagrams(['a b', 'ba ']), [['a b', 'ba ']])

    def test_apostrophe_counts_in_comparison(self):
        """Apostrophes count as characters: ["it's",'tis'] gives [["it's"],['tis']]."""
        self.assertEqual(group_anagrams(["it's", 'tis']), [["it's"], ['tis']])

    def test_empty_input_gives_empty_list(self):
        """An empty input list gives an empty list []."""
        self.assertEqual(group_anagrams([]), [])

    def test_single_word_gives_one_group(self):
        """A single word gives one group with that word: ['x'] gives [['x']]."""
        self.assertEqual(group_anagrams(['x']), [['x']])

    def test_no_anagrams_each_word_own_group(self):
        """Words with no anagram partner each form their own group: ['abc','def'] gives [['abc'],['def']]."""
        self.assertEqual(group_anagrams(['abc', 'def']), [['abc'], ['def']])

    def test_uppercase_and_lowercase_mixed_group_order(self):
        """Case-insensitive groups keep first-word order: ['Dog','god','Cat','ACT'] gives [['Dog','god'],['Cat','ACT']]."""
        self.assertEqual(group_anagrams(['Dog', 'god', 'Cat', 'ACT']), [['Dog', 'god'], ['Cat', 'ACT']])


if __name__ == '__main__':
    unittest.main()
