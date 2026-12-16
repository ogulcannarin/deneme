import unittest

from text_splitter import words, sentences
from word_metrics import summary


class WordsTests(unittest.TestCase):
    def test_words_splits_on_any_whitespace(self):
        """words() splits on any whitespace (spaces, tabs, newlines), giving ['a', 'b', 'c', 'd'] for 'a b\\tc\\nd'."""
        self.assertEqual(words('a b\tc\nd'), ['a', 'b', 'c', 'd'])

    def test_words_strips_each_punctuation_char(self):
        """Each of the characters . , ! ? ; : \" ' ( ) is removed from the start and end of a part."""
        for ch in '.,!?;:"\'()':
            with self.subTest(ch=ch):
                self.assertEqual(words(ch + 'a' + ch), ['a'])

    def test_words_keeps_interior_punctuation(self):
        """Punctuation inside a part is kept: words(\"don't, (e.g) ok.\") gives [\"don't\", 'e.g', 'ok']."""
        self.assertEqual(words("don't, (e.g) ok."), ["don't", 'e.g', 'ok'])

    def test_words_drops_parts_empty_after_strip(self):
        """A part that is only punctuation is dropped: words('a ... , ! b') gives ['a', 'b']."""
        self.assertEqual(words('a ... , ! b'), ['a', 'b'])

    def test_words_returns_list_of_str(self):
        """words() returns a list whose items are all str."""
        result = words('Merhaba, dünya!')
        self.assertIsInstance(result, list)
        for item in result:
            self.assertIsInstance(item, str)

    def test_words_keeps_original_order(self):
        """words() keeps the order of the parts in the input text: words('c. b! a?') gives ['c', 'b', 'a']."""
        self.assertEqual(words('c. b! a?'), ['c', 'b', 'a'])


class SentencesTests(unittest.TestCase):
    def test_sentences_splits_after_each_terminator(self):
        """sentences() splits after each '.', '!' or '?': 'Merhaba dünya. Nasılsın? İyiyim!' gives 3 sentences."""
        self.assertEqual(
            sentences('Merhaba dünya. Nasılsın? İyiyim!'),
            ['Merhaba dünya.', 'Nasılsın?', 'İyiyim!'],
        )

    def test_sentences_keeps_terminator(self):
        """Each sentence keeps its terminating '.', '!' or '?' at the end: 'Merhaba dünya.' stays with the dot."""
        self.assertEqual(sentences('Merhaba dünya.'), ['Merhaba dünya.'])
        self.assertEqual(sentences('Ne oldu?'), ['Ne oldu?'])

    def test_sentences_strips_surrounding_whitespace(self):
        """Leading and trailing whitespace of each sentence is removed: '  Bir.   İki!  ' gives ['Bir.', 'İki!']."""
        self.assertEqual(sentences('  Bir.   İki!  '), ['Bir.', 'İki!'])

    def test_sentences_drops_empty(self):
        """Empty sentences are dropped: 'Merhaba.   ' gives ['Merhaba.'] and '' gives []."""
        self.assertEqual(sentences('Merhaba.   '), ['Merhaba.'])
        self.assertEqual(sentences(''), [])

    def test_sentences_returns_list_of_str(self):
        """sentences() returns a list whose items are all str."""
        result = sentences('Bir. İki?')
        self.assertIsInstance(result, list)
        for item in result:
            self.assertIsInstance(item, str)


class SummaryTests(unittest.TestCase):
    def test_summary_has_exact_keys(self):
        """summary() returns a dict with exactly the keys 'words', 'sentences' and 'avg_word_length'."""
        result = summary('Merhaba dünya.')
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), {'words', 'sentences', 'avg_word_length'})

    def test_summary_words_count_matches_words(self):
        """summary()['words'] equals len(words(text)): 'Merhaba, dünya! ...' has 2 words."""
        text = 'Merhaba, dünya! ...'
        self.assertEqual(summary(text)['words'], len(words(text)))
        self.assertEqual(summary(text)['words'], 2)

    def test_summary_sentences_count_matches_sentences(self):
        """summary()['sentences'] equals len(sentences(text)): 'Merhaba dünya. Nasılsın?' has 2 sentences."""
        text = 'Merhaba dünya. Nasılsın?'
        self.assertEqual(summary(text)['sentences'], len(sentences(text)))
        self.assertEqual(summary(text)['sentences'], 2)

    def test_summary_avg_word_length_rounded_to_two_decimals(self):
        """summary()['avg_word_length'] is the mean word length rounded to 2 decimals: 'a bb bb' gives 1.67."""
        self.assertEqual(summary('a bb bb')['avg_word_length'], 1.67)
        self.assertEqual(summary('Merhaba dünya. Nasılsın?')['avg_word_length'], 6.67)

    def test_summary_avg_word_length_is_float(self):
        """summary()['avg_word_length'] is a float, also when the mean is whole: 'ab abc' gives 2.5."""
        value = summary('ab abc')['avg_word_length']
        self.assertIsInstance(value, float)
        self.assertEqual(value, 2.5)

    def test_summary_avg_is_zero_without_words(self):
        """summary()['avg_word_length'] is 0.0 when there are no words: '' and '...' both give 0.0 and 0 words."""
        for text in ['', '...']:
            with self.subTest(text=text):
                result = summary(text)
                self.assertEqual(result['avg_word_length'], 0.0)
                self.assertIsInstance(result['avg_word_length'], float)
                self.assertEqual(result['words'], 0)
