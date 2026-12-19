import itertools
import re
import unittest

from paragraph_breaker import break_lines, raggedness, justify


def brute_layout(words, width):
    n = len(words)

    def layouts(start):
        if start == n:
            yield []
            return
        for end in range(start + 1, n + 1):
            for rest in layouts(end):
                yield [words[start:end]] + rest

    best = None
    for layout in layouts(0):
        lines = [" ".join(group) for group in layout]
        if any(len(line) > width for line in lines):
            continue
        cost = 0
        for line in lines[:-1]:
            cost += (width - len(line)) ** 2
        key = (cost, len(lines), tuple(-len(group) for group in layout))
        if best is None or key < best[0]:
            best = (key, lines)
    return best[1]


def greedy(words, width):
    lines = []
    cur = ""
    for w in words:
        cand = w if not cur else cur + " " + w
        if len(cand) <= width:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


class BreakLinesTests(unittest.TestCase):
    def test_example_from_request(self):
        """break_lines(['aaa','bb','cc','ddddd'], 6) returns ['aaa', 'bb cc', 'ddddd']."""
        self.assertEqual(break_lines(['aaa', 'bb', 'cc', 'ddddd'], 6),
                         ['aaa', 'bb cc', 'ddddd'])

    def test_lines_within_width_and_keep_word_order(self):
        """Every returned line has at most width characters and the words, in order, are unchanged."""
        words = ['the', 'quick', 'brown', 'fox', 'jumps', 'over', 'lazy', 'dogs']
        lines = break_lines(words, 11)
        for line in lines:
            self.assertLessEqual(len(line), 11)
        self.assertEqual(' '.join(lines).split(' '), words)

    def test_empty_list_gives_empty_list(self):
        """An empty word list gives an empty list of lines."""
        self.assertEqual(break_lines([], 10), [])

    def test_single_word_line(self):
        """A single word shorter than width gives one line with that word."""
        self.assertEqual(break_lines(['hello'], 10), ['hello'])

    def test_line_exactly_width_is_allowed(self):
        """A line of exactly width characters is accepted, and a word of exactly width characters is accepted."""
        self.assertEqual(break_lines(['ab', 'cd'], 5), ['ab cd'])
        self.assertEqual(break_lines(['abcd'], 4), ['abcd'])

    def test_width_one_puts_each_word_alone(self):
        """With width 1 every one-letter word gets its own line."""
        self.assertEqual(break_lines(['a', 'b', 'c'], 1), ['a', 'b', 'c'])

    def test_matches_brute_force_optimum_with_tie_breaks(self):
        """For all small word lists the result equals the brute-force minimum cost layout, with fewer lines and then more words in the first differing line on ties."""
        vocabulary = ['a', 'bb', 'ccc', 'd']
        for k in range(1, 6):
            for combo in itertools.product(vocabulary, repeat=k):
                words = list(combo)
                for width in range(3, 7):
                    if any(len(w) > width for w in words):
                        continue
                    expected = brute_layout(words, width)
                    self.assertEqual(break_lines(words, width), expected,
                                     msg=repr((words, width)))

    def test_no_worse_than_greedy_on_long_paragraph(self):
        """On a 300-word paragraph the result keeps the word order, fits the width and costs no more than greedy wrapping."""
        words = ['w' * (1 + (i * 7) % 9) for i in range(300)]
        lines = break_lines(words, 30)
        for line in lines:
            self.assertLessEqual(len(line), 30)
        self.assertEqual(' '.join(lines).split(' '), words)
        self.assertLessEqual(raggedness(lines, 30),
                             raggedness(greedy(words, 30), 30))

    def test_width_below_one_raises(self):
        """width 0 and width -1 raise ValueError."""
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                break_lines(['a'], bad)

    def test_empty_list_with_bad_width_raises(self):
        """With an empty word list and width 0, break_lines raises ValueError."""
        with self.assertRaises(ValueError):
            break_lines([], 0)

    def test_word_longer_than_width_raises(self):
        """A word of width+1 characters raises ValueError."""
        with self.assertRaises(ValueError):
            break_lines(['abcde'], 4)
        with self.assertRaises(ValueError):
            break_lines(['ab', 'abcde'], 4)

    def test_empty_word_raises(self):
        """An empty string as a word raises ValueError."""
        with self.assertRaises(ValueError):
            break_lines(['a', ''], 5)

    def test_whitespace_word_raises(self):
        """A word containing any character for which str.isspace() is true raises ValueError."""
        for bad in [' ', 'a b', 'a\tb', 'a\nb', '\t']:
            with self.assertRaises(ValueError):
                break_lines(['x', bad], 20)


class RaggednessTests(unittest.TestCase):
    def test_example_cost_is_ten(self):
        """raggedness(['aaa','bb cc','ddddd'], 6) is 10."""
        self.assertEqual(raggedness(['aaa', 'bb cc', 'ddddd'], 6), 10)

    def test_empty_list_costs_zero(self):
        """raggedness of an empty list is 0."""
        self.assertEqual(raggedness([], 6), 0)

    def test_last_line_costs_nothing(self):
        """Only non-last lines count: raggedness(['ab','cd'], 5) is 9 and the short last line adds nothing."""
        self.assertEqual(raggedness(['ab', 'cd'], 5), 9)
        self.assertEqual(raggedness(['ab', 'cdefg'], 5), 9)

    def test_full_lines_cost_nothing(self):
        """A non-last line of exactly width characters costs 0."""
        self.assertEqual(raggedness(['abcde', 'x'], 5), 0)


class JustifyTests(unittest.TestCase):
    def test_example_gap_widening(self):
        """justify(['aaa','bb','cc','ddddd'], 6) returns ['aaa', 'bb  cc', 'ddddd']."""
        self.assertEqual(justify(['aaa', 'bb', 'cc', 'ddddd'], 6),
                         ['aaa', 'bb  cc', 'ddddd'])

    def test_non_last_lines_have_exact_width(self):
        """Every line except the last, when it has several words, has exactly width characters."""
        words = ['alpha', 'be', 'cat', 'dog', 'elephant', 'fig', 'go']
        lines = justify(words, 12)
        self.assertGreater(len(lines), 1)
        for line in lines[:-1]:
            if len(line.split(' ')) > 1:
                self.assertEqual(len(line), 12)

    def test_gaps_differ_by_at_most_one_wider_first(self):
        """In each justified line the gaps differ by at most one space and the wider gaps are leftmost."""
        for words, width in [(['a', 'b', 'c', 'd', 'e'], 6),
                             (['alpha', 'be', 'cat', 'dog', 'elephant', 'fig', 'go'], 12)]:
            for line in justify(words, width)[:-1]:
                gaps = [len(g) for g in re.findall(' +', line)]
                if gaps:
                    self.assertLessEqual(max(gaps) - min(gaps), 1)
                    self.assertEqual(gaps, sorted(gaps, reverse=True))

    def test_wider_gap_on_left_exact_output(self):
        """justify(['a','b','c','d','e'], 6) returns ['a  b c', 'd e']: the extra space goes to the leftmost gap."""
        self.assertEqual(justify(['a', 'b', 'c', 'd', 'e'], 6), ['a  b c', 'd e'])

    def test_single_word_and_last_line_unchanged(self):
        """A single-word line that is not last and the last line are returned without padding."""
        self.assertEqual(justify(['ab', 'cdef'], 5), ['ab', 'cdef'])
        self.assertEqual(justify(['abcd', 'ef'], 4), ['abcd', 'ef'])

    def test_same_breaks_as_break_lines(self):
        """justify puts the same words on the same lines as break_lines."""
        words = ['the', 'quick', 'brown', 'fox', 'jumps', 'over', 'lazy', 'dogs']
        justified = justify(words, 11)
        plain = break_lines(words, 11)
        self.assertEqual([' '.join(line.split()) for line in justified], plain)

    def test_empty_list_gives_empty_list(self):
        """An empty word list gives an empty list from justify."""
        self.assertEqual(justify([], 10), [])

    def test_justify_width_below_one_raises(self):
        """justify with width 0 raises ValueError, also for an empty word list."""
        with self.assertRaises(ValueError):
            justify(['a'], 0)
        with self.assertRaises(ValueError):
            justify([], 0)

    def test_justify_word_longer_than_width_raises(self):
        """justify raises ValueError for a word longer than width."""
        with self.assertRaises(ValueError):
            justify(['abcde'], 4)

    def test_justify_empty_word_raises(self):
        """justify raises ValueError for an empty word."""
        with self.assertRaises(ValueError):
            justify(['a', ''], 5)

    def test_justify_whitespace_word_raises(self):
        """justify raises ValueError for a word containing whitespace."""
        for bad in [' ', 'a b', 'a\tb', 'a\nb']:
            with self.assertRaises(ValueError):
                justify(['x', bad], 20)


if __name__ == '__main__':
    unittest.main()
