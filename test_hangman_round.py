import unittest

from hangman_round import Hangman


class HangmanTests(unittest.TestCase):
    def test_yeni_oyun_playing_ve_gizli_kelime(self):
        """Yeni Hangman('kitap', 3) durumu 'playing', lives 3 ve masked '_____' olmali."""
        h = Hangman('kitap', 3)
        self.assertEqual(h.state, 'playing')
        self.assertEqual(h.lives, 3)
        self.assertEqual(h.masked(), '_____')

    def test_dogru_harf_true_dondurur(self):
        """guess, kelimede olan harf icin tam olarak True dondurmeli."""
        h = Hangman('kitap', 3)
        self.assertIs(h.guess('k'), True)

    def test_yanlis_harf_false_dondurur(self):
        """guess, kelimede olmayan harf icin tam olarak False dondurmeli."""
        h = Hangman('kitap', 3)
        self.assertIs(h.guess('z'), False)

    def test_yanlis_harf_bir_can_goturur(self):
        """Kelimede olmayan bir harf lives degerini tam bir azaltmali (3 -> 2)."""
        h = Hangman('kitap', 3)
        h.guess('z')
        self.assertEqual(h.lives, 2)

    def test_dogru_harf_can_goturmez(self):
        "Hangman('kitap', 3): guess('k') kelimede varsa True döner ve lives 3 kalır; masked() 'k____' olmalı; tekrar guess('k') da True döner, lives değişmez."
        h = Hangman('kitap', 3)
        h.guess('k')
        self.assertEqual(h.lives, 3)
        self.assertIs(h.guess('k'), True)
        self.assertEqual(h.lives, 3)
        self.assertEqual(h.masked(), 'k____')

    def test_ayni_yanlis_harf_her_seferinde_can_goturur(self):
        """Ayni yanlis harf iki kez tahmin edilirse her cagri icin bir can gitmeli (3 -> 1)."""
        h = Hangman('kitap', 3)
        h.guess('z')
        h.guess('z')
        self.assertEqual(h.lives, 1)

    def test_masked_tahmin_edilen_harfleri_gosterir(self):
        """masked, tahmin edilen harfleri kendileriyle, digerlerini _ ile gostermeli: 'k_t_p'."""
        h = Hangman('kitap', 3)
        h.guess('k')
        h.guess('t')
        h.guess('p')
        self.assertEqual(h.masked(), 'k_t_p')

    def test_masked_yanlis_harfi_gostermez(self):
        "Hangman('kitap', 3) için guess('z') sonrası masked() tam olarak '_____' (5 alt çizgi) dönmeli; yanlış harf görünmemeli."
        h = Hangman('kitap', 3)
        h.guess('z')
        self.assertEqual(h.masked(), '_____')

    def test_lives_parantezsiz_okunur(self):
        """lives bir ozellik olarak parantezsiz okunmali ve kalan can sayisini int olarak vermeli."""
        h = Hangman('kitap', 3)
        self.assertEqual(h.lives, 3)
        self.assertIsInstance(h.lives, int)

    def test_state_parantezsiz_okunur(self):
        """state parantezsiz okunmali ve 'playing' degerini str olarak vermeli."""
        h = Hangman('kitap', 3)
        self.assertEqual(h.state, 'playing')
        self.assertIsInstance(h.state, str)

    def test_tum_harfler_tahmin_edilince_won(self):
        "Hangman('kitap', 3)'te 'k','i','t','a','p' harfleri tahmin edilince state 'won', masked() 'kitap', lives 3 olmalı; state değerleri 'playing', 'won', 'lost' string olarak."
        h = Hangman('kitap', 3)
        for harf in 'kitap':
            h.guess(harf)
        self.assertEqual(h.state, 'won')
        self.assertEqual(h.masked(), 'kitap')
        self.assertEqual(h.lives, 3)

    def test_son_harf_olmadan_won_degil(self):
        """Kelimedeki harflerden biri eksikken state 'won' olmamali."""
        h = Hangman('kitap', 3)
        for harf in 'kitp':
            h.guess(harf)
        self.assertEqual(h.state, 'playing')

    def test_can_sifira_inince_lost(self):
        """Iki canli oyunda iki yanlis tahmin sonrasi lives 0 ve state 'lost' olmali."""
        h = Hangman('kitap', 2)
        h.guess('z')
        h.guess('y')
        self.assertEqual(h.lives, 0)
        self.assertEqual(h.state, 'lost')

    def test_bir_can_kalinca_hala_playing(self):
        """Iki canli oyunda bir yanlis tahmin sonrasi state hala 'playing' olmali (lives 1)."""
        h = Hangman('kitap', 2)
        h.guess('z')
        self.assertEqual(h.lives, 1)
        self.assertEqual(h.state, 'playing')

    def test_tek_canla_tek_yanlis_tahmin_lost(self):
        """Tek canli oyunda bir yanlis tahmin state'i 'lost' yapmali."""
        h = Hangman('kitap', 1)
        h.guess('z')
        self.assertEqual(h.state, 'lost')

    def test_kazanma_kalan_canla_won(self):
        """Tek canli oyunda tum harfler dogru tahmin edilirse state 'won' olmali ve lives 1 kalmali."""
        h = Hangman('ab', 1)
        self.assertIs(h.guess('a'), True)
        self.assertIs(h.guess('b'), True)
        self.assertEqual(h.state, 'won')
        self.assertEqual(h.lives, 1)


if __name__ == '__main__':
    unittest.main()
