import unittest

from number_hint_core import Game, new_secret
from program_runner import run_program


class SecretTest(unittest.TestCase):
    def test_new_secret_in_range(self):
        """Bilgisayarin sectigi gizli sayi her seferinde 1 ile 100 arasinda (iki uc dahil) bir tam sayidir."""
        for _ in range(300):
            value = new_secret()
            self.assertIsInstance(value, int)
            self.assertTrue(1 <= value <= 100)


class GameTest(unittest.TestCase):
    def test_new_game_has_zero_attempts(self):
        """Yeni bir oyunda tahmin sayisi (attempts) 0'dir."""
        self.assertEqual(Game(42).attempts, 0)

    def test_guess_below_gives_higher(self):
        """Tahmin gizli sayidan kucukse guess 'higher' dondurur."""
        self.assertEqual(Game(50).guess(30), "higher")

    def test_guess_above_gives_lower(self):
        """Tahmin gizli sayidan buyukse guess 'lower' dondurur."""
        self.assertEqual(Game(50).guess(70), "lower")

    def test_guess_equal_gives_correct(self):
        """Tahmin gizli sayiya esitse guess 'correct' dondurur."""
        self.assertEqual(Game(50).guess(50), "correct")

    def test_edge_values_one_and_hundred(self):
        "Game(secret) sinifi; guess(n) sirasiyla 'correct', 'higher' (tahmin gizli sayidan kucukse) veya 'lower' (buyukse) dondurur; Game(1) ve Game(100) gecerli olmali."
        self.assertEqual(Game(1).guess(1), "correct")
        self.assertEqual(Game(100).guess(100), "correct")
        self.assertEqual(Game(100).guess(99), "higher")
        self.assertEqual(Game(1).guess(2), "lower")

    def test_attempts_count_every_guess(self):
        """Her guess cagrisi attempts degerini 1 artirir; ayni tahmin tekrarlansa da sayilir (10, 10, 50 sonrasi attempts 3)."""
        game = Game(50)
        game.guess(10)
        game.guess(10)
        game.guess(50)
        self.assertEqual(game.attempts, 3)

    def test_correct_guess_counts_as_attempt(self):
        """Dogru tahmin de bir tahmin sayilir: Game(7) icin tek guess(7) sonrasi attempts 1'dir."""
        game = Game(7)
        game.guess(7)
        self.assertEqual(game.attempts, 1)

    def test_secret_stays_the_same(self):
        """Gizli sayi bir oyun boyunca degismez: Game(50) icin 10, 20, 49 'higher', 51 'lower', sonra 50 'correct'."""
        game = Game(50)
        self.assertEqual(game.guess(10), "higher")
        self.assertEqual(game.guess(20), "higher")
        self.assertEqual(game.guess(49), "higher")
        self.assertEqual(game.guess(51), "lower")
        self.assertEqual(game.guess(50), "correct")


class GameProgramTest(unittest.TestCase):
    def test_program_ends_on_correct_guess(self):
        """Kullanici 1'den 100'e kadar sayilari yazarsa program dogru tahminde durur ve 'Tebrikler! Sayıyı' gosterir, cikis kodu 0."""
        run_program(self, "hint_game_cli.py", stdin="1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n11\n12\n13\n14\n15\n16\n17\n18\n19\n20\n21\n22\n23\n24\n25\n26\n27\n28\n29\n30\n31\n32\n33\n34\n35\n36\n37\n38\n39\n40\n41\n42\n43\n44\n45\n46\n47\n48\n49\n50\n51\n52\n53\n54\n55\n56\n57\n58\n59\n60\n61\n62\n63\n64\n65\n66\n67\n68\n69\n70\n71\n72\n73\n74\n75\n76\n77\n78\n79\n80\n81\n82\n83\n84\n85\n86\n87\n88\n89\n90\n91\n92\n93\n94\n95\n96\n97\n98\n99\n100\n", shows=["Tebrikler! Sayıyı"], exit_code=0)

    def test_program_congratulates_with_count(self):
        """Dogru tahminde program 'tahminde buldun.' metnini de gosterir ve cikis kodu 0'dir."""
        run_program(self, "hint_game_cli.py", stdin="1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n11\n12\n13\n14\n15\n16\n17\n18\n19\n20\n21\n22\n23\n24\n25\n26\n27\n28\n29\n30\n31\n32\n33\n34\n35\n36\n37\n38\n39\n40\n41\n42\n43\n44\n45\n46\n47\n48\n49\n50\n51\n52\n53\n54\n55\n56\n57\n58\n59\n60\n61\n62\n63\n64\n65\n66\n67\n68\n69\n70\n71\n72\n73\n74\n75\n76\n77\n78\n79\n80\n81\n82\n83\n84\n85\n86\n87\n88\n89\n90\n91\n92\n93\n94\n95\n96\n97\n98\n99\n100\n", shows=["tahminde buldun."], exit_code=0)

    def test_program_says_higher_and_lower(self):
        """Yanlis tahminden sonra program 0 icin 'Daha yüksek', 101 icin 'Daha düşük' gosterir ve girdi bitince cikis kodu 0'dir."""
        run_program(self, "hint_game_cli.py", stdin="0\n101\n", shows=["Daha yüksek", "Daha düşük"], exit_code=0)
