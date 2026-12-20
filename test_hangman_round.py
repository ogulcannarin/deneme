import unittest
from hangman_round import Hangman


class HangmanRoundTest(unittest.TestCase):
    def test_constructor_stores_word_and_lives(self):
        """Kurucu Hangman(word, lives) ile verilen can sayisini lives ozelliginde 5 olarak vermeli."""
        h = Hangman('kedi', 5)
        self.assertEqual(h.lives, 5)

    def test_new_game_starts_playing(self):
        """Yeni oyunun state degeri tam olarak playing olmali."""
        h = Hangman('kedi', 5)
        self.assertEqual(h.state, 'playing')

    def test_correct_guess_returns_true(self):
        """Kelimede bulunan bir harf icin guess True dondurmeli."""
        h = Hangman('kedi', 5)
        self.assertTrue(h.guess('k'))

    def test_correct_guess_returns_bool_true_object(self):
        """Kelimede bulunan harf icin guess donus degeri tam olarak True nesnesi olmali."""
        h = Hangman('kedi', 5)
        self.assertIs(h.guess('k'), True)

    def test_correct_guess_keeps_lives(self):
        """Dogru tahmin can sayisini degistirmemeli; 5 can 5 olarak kalmali."""
        h = Hangman('kedi', 5)
        h.guess('k')
        self.assertEqual(h.lives, 5)

    def test_wrong_guess_returns_false(self):
        """Kelimede olmayan bir harf icin guess False dondurmeli."""
        h = Hangman('kedi', 5)
        self.assertFalse(h.guess('z'))

    def test_wrong_guess_returns_bool_false_object(self):
        """Kelimede olmayan harf icin guess donus degeri tam olarak False nesnesi olmali."""
        h = Hangman('kedi', 5)
        self.assertIs(h.guess('z'), False)

    def test_wrong_guess_takes_exactly_one_life(self):
        """Kelimede olmayan bir harf tam bir can goturmeli: 5 candan sonra 4 kalmali."""
        h = Hangman('kedi', 5)
        h.guess('z')
        self.assertEqual(h.lives, 4)

    def test_repeated_wrong_letter_takes_another_life(self):
        """Ayni yanlis harfin her tahmini bir can goturmeli: 5 -> 4 -> 3."""
        h = Hangman('kedi', 5)
        h.guess('z')
        h.guess('z')
        self.assertEqual(h.lives, 3)

    def test_masked_all_underscores_before_guesses(self):
        """Hic tahmin yapilmadan masked() kelime uzunlugu kadar _ dondurmeli: ____."""
        h = Hangman('kedi', 5)
        self.assertEqual(h.masked(), '____')

    def test_masked_reveals_every_occurrence_of_guessed_letter(self):
        """Tahmin edilen harf kelimedeki tum tekrarlarda gorunmeli: kapak icin k tahmini sonrasi masked() k___k vermeli."""
        h = Hangman('kapak', 5)
        h.guess('k')
        self.assertEqual(h.masked(), 'k___k')

    def test_masked_wrong_guess_reveals_nothing(self):
        """Yanlis bir tahmin hicbir harfi acmamali; masked() ____ kalmali."""
        h = Hangman('kedi', 5)
        h.guess('z')
        self.assertEqual(h.masked(), '____')

    def test_masked_shows_k_t_p_pattern(self):
        """kitap kelimesinde k, t, p tahmin edilince masked() tam olarak k_t_p vermeli."""
        h = Hangman('kitap', 5)
        h.guess('k')
        h.guess('t')
        h.guess('p')
        self.assertEqual(h.masked(), 'k_t_p')

    def test_lives_is_readable_without_parentheses(self):
        """lives parantezsiz okunmali: h.lives dogrudan 5 ile esit olmali."""
        h = Hangman('kedi', 5)
        self.assertEqual(h.lives, 5)

    def test_lives_decreases_on_wrong_guess(self):
        """Yanlis tahminden sonra parantezsiz h.lives bir azalmis deger vermeli: 3 -> 2."""
        h = Hangman('kedi', 3)
        h.guess('z')
        self.assertEqual(h.lives, 2)

    def test_state_is_readable_without_parentheses(self):
        """state parantezsiz okunmali: h.state tam olarak playing ile esit olmali."""
        h = Hangman('kedi', 3)
        self.assertEqual(h.state, 'playing')

    def test_state_playing_mid_game(self):
        """Kelime tamamlanmadan ve canlar bitmeden state playing kalmali."""
        h = Hangman('kedi', 3)
        h.guess('k')
        h.guess('z')
        self.assertEqual(h.state, 'playing')

    def test_state_won_when_all_letters_guessed(self):
        "Hangman('kedi', 5) ile kedi'deki tum harfler tahmin edilince state tam olarak 'won' olmali ve masked() 'kedi' dondurmeli (Python, hangman_round.py, Hangman(word, lives))."
        h = Hangman('kedi', 5)
        for letter in 'kedi':
            h.guess(letter)
        self.assertEqual(h.state, 'won')
        self.assertEqual(h.masked(), 'kedi')

    def test_state_lost_when_lives_reach_zero(self):
        """Canlar 0a ulasinca state lost olmali; 2 candan sonra iki yanlis tahmin 0 can birakmali."""
        h = Hangman('kedi', 2)
        h.guess('z')
        self.assertEqual(h.state, 'playing')
        h.guess('y')
        self.assertEqual(h.lives, 0)
        self.assertEqual(h.state, 'lost')

    def test_single_life_wrong_guess_loses(self):
        """Tek canli oyunda bir yanlis tahmin state lost yapmali ve lives 0 olmali."""
        h = Hangman('kedi', 1)
        h.guess('z')
        self.assertEqual(h.lives, 0)
        self.assertEqual(h.state, 'lost')

    def test_state_won_with_last_life_still_left(self):
        """Dogru tahminler can harcamadigi icin 1 canli oyun kazanilinca state won ve lives 1 olmali."""
        h = Hangman('kedi', 1)
        for letter in 'kedi':
            h.guess(letter)
        self.assertEqual(h.lives, 1)
        self.assertEqual(h.state, 'won')
