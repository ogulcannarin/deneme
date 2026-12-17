import unittest

from phrase_tokens import words, sentences
from phrase_metrics import summary


class WordsTests(unittest.TestCase):
    def test_words_splits_on_whitespace_in_order(self):
        """words splits the text on whitespace and keeps the order of the parts."""
        self.assertEqual(words('alpha beta  gamma'), ['alpha', 'beta', 'gamma'])

    def test_words_splits_on_tabs_and_newlines(self):
        """words treats tab and newline characters as whitespace separators."""
        self.assertEqual(words('a\tb\nc'), ['a', 'b', 'c'])

    def test_words_strips_leading_and_trailing_punctuation(self):
        """words removes leading and trailing punctuation: '\"Hi,\" (said) she!' gives ['Hi', 'said', 'she']."""
        self.assertEqual(words('"Hi," (said) she!'), ['Hi', 'said', 'she'])

    def test_words_strips_each_listed_punctuation_character(self):
        """Each of . , ! ? ; : \" ' ( ) removed from both ends of a word gives the bare word."""
        for ch in '.,!?;:"\'()':
            self.assertEqual(words(ch + 'ok' + ch), ['ok'])

    def test_words_drops_parts_that_become_empty(self):
        """Parts that are empty after stripping punctuation are dropped: words('... , ( ) hi !') gives ['hi']."""
        self.assertEqual(words('... , ( ) hi !'), ['hi'])

    def test_words_keeps_inner_punctuation(self):
        """Punctuation inside a word is kept: words(\"don't e-mail a.b 3.14,\") gives [\"don't\", 'e-mail', 'a.b', '3.14']."""
        self.assertEqual(words("don't e-mail a.b 3.14,"), ["don't", 'e-mail', 'a.b', '3.14'])

    def test_words_keeps_repeated_words(self):
        """Repeated words are each returned: words('a a a') gives ['a', 'a', 'a']."""
        self.assertEqual(words('a a a'), ['a', 'a', 'a'])

    def test_words_empty_or_blank_text_gives_empty_list(self):
        """words('') and words('   ') both return an empty list."""
        self.assertEqual(words(''), [])
        self.assertEqual(words('   '), [])


class SentencesTests(unittest.TestCase):
    def test_sentences_cuts_after_period_exclamation_question(self):
        """sentences cuts after each '.', '!' or '?' and keeps that character: 'One. Two! Three?' gives ['One.', 'Two!', 'Three?']."""
        self.assertEqual(sentences('One. Two! Three?'), ['One.', 'Two!', 'Three?'])

    def test_sentences_strips_surrounding_whitespace(self):
        """Each sentence has leading and trailing whitespace removed: sentences('  One.   Two.  ') gives ['One.', 'Two.']."""
        self.assertEqual(sentences('  One.   Two.  '), ['One.', 'Two.'])

    def test_sentences_drops_empty_sentences(self):
        """Whitespace-only sentences are dropped: sentences('One.   \\n  ') gives ['One.']."""
        self.assertEqual(sentences('One.   \n  '), ['One.'])

    def test_sentences_keeps_trailing_text_without_terminator(self):
        """Text after the last terminator is a sentence too: sentences('One. Two') gives ['One.', 'Two']."""
        self.assertEqual(sentences('One. Two'), ['One.', 'Two'])

    def test_sentences_does_not_split_on_other_characters(self):
        """Commas, semicolons and colons do not end a sentence: sentences('a, b; c: d') gives ['a, b; c: d']."""
        self.assertEqual(sentences('a, b; c: d'), ['a, b; c: d'])

    def test_sentences_empty_text_gives_empty_list(self):
        """sentences('') returns an empty list."""
        self.assertEqual(sentences(''), [])


class SummaryTests(unittest.TestCase):
    def test_summary_has_exactly_the_three_keys(self):
        """summary('Hi.') returns a dict whose key set is exactly 'words', 'sentences' and 'avg_word_length'."""
        result = summary('Hi.')
        self.assertEqual(set(result.keys()), {'words', 'sentences', 'avg_word_length'})

    def test_summary_counts_words_and_sentences(self):
        """summary('Hi, there. Bye!') gives words 3 and sentences 2."""
        result = summary('Hi, there. Bye!')
        self.assertEqual(result['words'], 3)
        self.assertEqual(result['sentences'], 2)

    def test_summary_counts_one_sentence(self):
        """summary('Hello world') gives sentences 1 and words 2."""
        result = summary('Hello world')
        self.assertEqual(result['sentences'], 1)
        self.assertEqual(result['words'], 2)

    def test_summary_avg_word_length_is_mean_of_word_lengths(self):
        """summary('a bb ccc') gives avg_word_length 2.0, the mean of the word lengths 1, 2, 3."""
        self.assertEqual(summary('a bb ccc')['avg_word_length'], 2.0)

    def test_summary_avg_uses_stripped_words(self):
        """Lengths are measured on stripped words: summary('(hello), world.') gives avg_word_length 5.0."""
        self.assertEqual(summary('(hello), world.')['avg_word_length'], 5.0)

    def test_summary_avg_rounded_to_two_decimals(self):
        """summary('a bb bb') gives avg_word_length 1.67 as a float: the mean 5/3 rounded to 2 decimal places."""
        value = summary('a bb bb')['avg_word_length']
        self.assertIsInstance(value, float)
        self.assertEqual(value, 1.67)

    def test_summary_no_words_gives_zero_average(self):
        """summary('...  ') gives words 0 and avg_word_length 0.0 as a float when there are no words."""
        result = summary('...  ')
        self.assertEqual(result['words'], 0)
        self.assertIsInstance(result['avg_word_length'], float)
        self.assertEqual(result['avg_word_length'], 0.0)

    def test_summary_empty_text(self):
        """summary('') returns words 0, sentences 0 and avg_word_length 0.0."""
        self.assertEqual(summary(''), {'words': 0, 'sentences': 0, 'avg_word_length': 0.0})
