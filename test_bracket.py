import unittest
from bracket import Bracket


def names(n):
    return ['P%d' % i for i in range(1, n + 1)]


class BracketTests(unittest.TestCase):

    def test_fewer_than_two_players_rejected(self):
        '''Bracket with 0 or 1 names raises ValueError.'''
        with self.assertRaises(ValueError):
            Bracket([])
        with self.assertRaises(ValueError):
            Bracket(['A'])

    def test_two_players_accepted(self):
        '''Bracket with exactly 2 distinct names is accepted, has 1 round and round 1 lists (A, B).'''
        b = Bracket(['A', 'B'])
        self.assertEqual(b.rounds(), 1)
        self.assertEqual(b.matches(1), [('A', 'B')])

    def test_duplicate_names_rejected(self):
        '''Bracket with a duplicate name raises ValueError.'''
        with self.assertRaises(ValueError):
            Bracket(['A', 'B', 'A'])

    def test_rounds_for_player_counts(self):
        '''rounds() is log2 of the smallest power of two that fits all players: 2->1, 3->2, 4->2, 5->3, 8->3, 9->4.'''
        for n, expected in [(2, 1), (3, 2), (4, 2), (5, 3), (8, 3), (9, 4)]:
            self.assertEqual(Bracket(names(n)).rounds(), expected)

    def test_seed_order_eight_players(self):
        '''With 8 players seeds are placed 1,8,4,5,2,7,3,6, so round 1 is (P1,P8),(P4,P5),(P2,P7),(P3,P6) in draw order.'''
        b = Bracket(names(8))
        self.assertEqual(b.matches(1), [('P1', 'P8'), ('P4', 'P5'), ('P2', 'P7'), ('P3', 'P6')])
        self.assertEqual(b.matches(2), [(None, None), (None, None)])

    def test_six_players_byes_not_listed(self):
        '''With 6 players seeds 7 and 8 are empty: round 1 lists only the matches (P4,P5) and (P3,P6), byes are omitted.'''
        b = Bracket(names(6))
        self.assertEqual(b.matches(1), [('P4', 'P5'), ('P3', 'P6')])

    def test_example_five_players_draw(self):
        '''With A-E round 1 lists only (D, E), and round 2 starts as [(A, None), (B, C)].'''
        b = Bracket(list('ABCDE'))
        self.assertEqual(b.matches(1), [('D', 'E')])
        self.assertEqual(b.matches(2), [('A', None), ('B', 'C')])
        self.assertEqual(b.matches(3), [(None, None)])

    def test_three_players_bye_gives_round_two_opponent(self):
        '''With A, B, C the top seed A has a bye: round 1 lists only (B, C) and the final starts as [(A, None)].'''
        b = Bracket(list('ABC'))
        self.assertEqual(b.matches(1), [('B', 'C')])
        self.assertEqual(b.matches(2), [('A', None)])

    def test_two_player_final_listed(self):
        '''With 2 players matches(1) returns the final [(A, B)] and matches(rounds()) is valid.'''
        b = Bracket(['A', 'B'])
        self.assertEqual(b.matches(b.rounds()), [('A', 'B')])

    def test_matches_invalid_round(self):
        '''matches() raises ValueError for round 0, negative rounds and rounds above rounds(); the last round is accepted.'''
        b = Bracket(list('ABCDE'))
        with self.assertRaises(ValueError):
            b.matches(0)
        with self.assertRaises(ValueError):
            b.matches(-1)
        with self.assertRaises(ValueError):
            b.matches(b.rounds() + 1)
        self.assertEqual(b.matches(b.rounds()), [(None, None)])

    def test_report_advances_winner(self):
        '''After report('D', 'E') round 1 still lists (D, E) as decided and round 2 shows (A, D) and (B, C).'''
        b = Bracket(list('ABCDE'))
        b.report('D', 'E')
        self.assertEqual(b.matches(1), [('D', 'E')])
        self.assertEqual(b.matches(2), [('A', 'D'), ('B', 'C')])

    def test_report_winner_can_be_second_name(self):
        '''report('E', 'D') records E as winner, so round 2 shows (A, E) and lost_in('D') is 1.'''
        b = Bracket(list('ABCDE'))
        b.report('E', 'D')
        self.assertEqual(b.matches(2), [('A', 'E'), ('B', 'C')])
        self.assertEqual(b.lost_in('D'), 1)

    def test_report_rejects_unpaired_or_decided(self):
        '''report() raises ValueError for players not paired in an open match: not paired, same name, unknown name, already decided.'''
        b = Bracket(list('ABCDE'))
        with self.assertRaises(ValueError):
            b.report('A', 'B')
        with self.assertRaises(ValueError):
            b.report('D', 'D')
        with self.assertRaises(ValueError):
            b.report('D', 'X')
        with self.assertRaises(ValueError):
            b.report('A', 'D')
        b.report('D', 'E')
        with self.assertRaises(ValueError):
            b.report('D', 'E')
        with self.assertRaises(ValueError):
            b.report('E', 'D')

    def test_undo_nothing_raises(self):
        '''undo() with no recorded result raises ValueError, including right after construction with byes.'''
        b = Bracket(list('ABCDE'))
        with self.assertRaises(ValueError):
            b.undo()

    def test_undo_reopens_match(self):
        '''undo() takes back the report: round 2 shows (A, None) again and the pair (D, E) can be reported once more.'''
        b = Bracket(list('ABCDE'))
        b.report('D', 'E')
        b.undo()
        self.assertEqual(b.matches(2), [('A', None), ('B', 'C')])
        self.assertIsNone(b.lost_in('E'))
        b.report('E', 'D')
        self.assertEqual(b.lost_in('D'), 1)

    def test_undo_repeatable_and_skips_byes(self):
        '''undo() can be repeated for each recorded result; byes are not results, so a third undo raises ValueError.'''
        b = Bracket(list('ABCDE'))
        b.report('D', 'E')
        b.report('B', 'C')
        b.undo()
        self.assertEqual(b.matches(2), [('A', 'D'), ('B', 'C')])
        b.undo()
        self.assertEqual(b.matches(1), [('D', 'E')])
        self.assertEqual(b.matches(2), [('A', None), ('B', 'C')])
        with self.assertRaises(ValueError):
            b.undo()

    def test_lost_in_round_of_knockout(self):
        '''lost_in gives the knockout round: E loses in round 1, D in round 2; players still in give None, including the bye player A.'''
        b = Bracket(list('ABCDE'))
        b.report('D', 'E')
        self.assertEqual(b.lost_in('E'), 1)
        self.assertIsNone(b.lost_in('D'))
        self.assertIsNone(b.lost_in('A'))
        b.report('A', 'D')
        self.assertEqual(b.lost_in('D'), 2)
        self.assertIsNone(b.lost_in('A'))
        self.assertIsNone(b.lost_in('B'))

    def test_lost_in_none_before_any_result(self):
        '''Before any result lost_in returns None for every player.'''
        b = Bracket(list('ABCDE'))
        for p in 'ABCDE':
            self.assertIsNone(b.lost_in(p))

    def test_lost_in_unknown_name(self):
        '''lost_in with a name not in the draw raises KeyError.'''
        b = Bracket(list('ABCDE'))
        with self.assertRaises(KeyError):
            b.lost_in('Z')

    def test_champion_none_until_final(self):
        '''champion() is None until the final has a result; undoing the final result makes it None again.'''
        b = Bracket(list('ABCD'))
        self.assertIsNone(b.champion())
        b.report('A', 'D')
        b.report('B', 'C')
        self.assertIsNone(b.champion())
        b.report('B', 'A')
        self.assertEqual(b.champion(), 'B')
        b.undo()
        self.assertIsNone(b.champion())

    def test_champion_full_run_eight(self):
        '''A full run of 8 players with favourites winning gives champion P1, and lost_in gives rounds 1, 2 and 3 correctly.'''
        b = Bracket(names(8))
        b.report('P1', 'P8')
        b.report('P4', 'P5')
        b.report('P2', 'P7')
        b.report('P3', 'P6')
        self.assertEqual(b.matches(2), [('P1', 'P4'), ('P2', 'P3')])
        b.report('P1', 'P4')
        b.report('P2', 'P3')
        self.assertEqual(b.matches(3), [('P1', 'P2')])
        b.report('P1', 'P2')
        self.assertEqual(b.champion(), 'P1')
        self.assertEqual(b.lost_in('P8'), 1)
        self.assertEqual(b.lost_in('P4'), 2)
        self.assertEqual(b.lost_in('P2'), 3)
        self.assertIsNone(b.lost_in('P1'))

    def test_names_are_case_sensitive(self):
        '''Names are compared exactly: 'ann' and 'Ann' are two different players who can be paired and reported.'''
        b = Bracket(['ann', 'Ann'])
        self.assertEqual(b.matches(1), [('ann', 'Ann')])
        b.report('Ann', 'ann')
        self.assertEqual(b.lost_in('ann'), 1)
        self.assertIsNone(b.lost_in('Ann'))
