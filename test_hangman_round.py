import unittest
from hangman_round import Hangman


class HangmanStartTest(unittest.TestCase):
    def test_new_game_has_given_lives_and_playing_state(self):
        '''Hangman('kitap', 3) has lives 3 read as a property and state 'playing'.'''
        h = Hangman('kitap', 3)
        self.assertEqual(h.lives, 3)
        self.assertEqual(h.state, 'playing')

    def test_new_game_masks_every_letter(self):
        '''A new Hangman('kitap', 3) has masked() equal to '_____' (five underscores).'''
        self.assertEqual(Hangman('kitap', 3).masked(), '_____')


class HangmanGuessTest(unittest.TestCase):
    def test_correct_guess_returns_true(self):
        '''guess('k') on 'kitap' returns True.'''
        self.assertIs(Hangman('kitap', 3).guess('k'), True)

    def test_correct_guess_keeps_lives(self):
        '''After a correct guess('k') on 'kitap' with 3 lives, lives is still 3.'''
        h = Hangman('kitap', 3)
        h.guess('k')
        self.assertEqual(h.lives, 3)

    def test_wrong_guess_returns_false(self):
        '''guess('z') on 'kitap' returns False.'''
        self.assertIs(Hangman('kitap', 3).guess('z'), False)

    def test_wrong_guess_takes_one_life(self):
        '''After one wrong guess('z') on 'kitap' with 3 lives, lives is 2.'''
        h = Hangman('kitap', 3)
        h.guess('z')
        self.assertEqual(h.lives, 2)

    def test_each_wrong_guess_takes_a_life(self):
        '''guess('z') then guess('y') on 'kitap' with 3 lives return False, False and leave lives 1.'''
        h = Hangman('kitap', 3)
        self.assertIs(h.guess('z'), False)
        self.assertIs(h.guess('y'), False)
        self.assertEqual(h.lives, 1)


class HangmanMaskedTest(unittest.TestCase):
    def test_masked_shows_guessed_letters(self):
        '''After guessing k, t, p on 'kitap', masked() returns 'k_t_p'.'''
        h = Hangman('kitap', 3)
        for letter in ['k', 't', 'p']:
            h.guess(letter)
        self.assertEqual(h.masked(), 'k_t_p')

    def test_masked_shows_all_occurrences(self):
        '''After guess('a') on 'banana', masked() returns '_a_a_a' showing every a.'''
        h = Hangman('banana', 3)
        h.guess('a')
        self.assertEqual(h.masked(), '_a_a_a')

    def test_wrong_guess_reveals_nothing(self):
        '''After a wrong guess('z') on 'kitap', masked() is still '_____'.'''
        h = Hangman('kitap', 3)
        h.guess('z')
        self.assertEqual(h.masked(), '_____')


class HangmanOutcomeTest(unittest.TestCase):
    def test_lost_when_lives_reach_zero(self):
        '''Hangman('kitap', 1) after one wrong guess('z') has lives 0 and state 'lost'.'''
        h = Hangman('kitap', 1)
        h.guess('z')
        self.assertEqual(h.lives, 0)
        self.assertEqual(h.state, 'lost')

    def test_lost_after_two_wrong_with_two_lives(self):
        '''Hangman('kitap', 2) after wrong guesses z and y has state 'lost'.'''
        h = Hangman('kitap', 2)
        h.guess('z')
        h.guess('y')
        self.assertEqual(h.state, 'lost')

    def test_one_life_left_is_still_playing(self):
        '''Hangman('kitap', 2) after one wrong guess('z') has state 'playing' and lives 1.'''
        h = Hangman('kitap', 2)
        h.guess('z')
        self.assertEqual(h.state, 'playing')
        self.assertEqual(h.lives, 1)

    def test_won_when_all_letters_guessed(self):
        '''Guessing k, i, t, a, p on 'kitap' gives state 'won'.'''
        h = Hangman('kitap', 3)
        for letter in ['k', 'i', 't', 'a', 'p']:
            h.guess(letter)
        self.assertEqual(h.state, 'won')
        self.assertEqual(h.masked(), 'kitap')

    def test_won_with_duplicate_letters(self):
        '''Guessing b, a, n on 'banana' gives state 'won'.'''
        h = Hangman('banana', 3)
        for letter in ['b', 'a', 'n']:
            h.guess(letter)
        self.assertEqual(h.state, 'won')

    def test_won_keeps_lives(self):
        '''Winning 'kitap' with 3 lives and no wrong guess leaves lives at 3.'''
        h = Hangman('kitap', 3)
        for letter in ['k', 'i', 't', 'a', 'p']:
            h.guess(letter)
        self.assertEqual(h.lives, 3)

    def test_state_stays_playing_while_letters_missing(self):
        '''After guessing k, i, t, a on 'kitap' the state is 'playing' and masked() is 'kita_'.'''
        h = Hangman('kitap', 3)
        for letter in ['k', 'i', 't', 'a']:
            h.guess(letter)
        self.assertEqual(h.state, 'playing')
        self.assertEqual(h.masked(), 'kita_')


if __name__ == '__main__':
    unittest.main()
