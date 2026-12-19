import unittest
from tennis_match import TennisMatch, MatchOver

A = 'Ali'
B = 'Bora'


def win_game(m, p):
    for _ in range(4):
        m.point(p)


def play_games(m, winners):
    for w in winners:
        win_game(m, w)


def win_set_6_0(m, p):
    play_games(m, [p] * 6)


def to_6_6(m):
    play_games(m, [A if i % 2 == 0 else B for i in range(12)])


def win_tiebreak(m, p):
    for _ in range(7):
        m.point(p)


class TennisMatchTests(unittest.TestCase):
    def test_modul_sinif_tanimlari(self):
        """MatchOver sinifi tanimlidir; TennisMatch ornek olusturulabilir."""
        m = TennisMatch(A, B)
        self.assertIsInstance(m, TennisMatch)
        self.assertTrue(issubclass(MatchOver, Exception))

    def test_matchover_exception_turu(self):
        """MatchOver, Exception'in alt sinifidir ve Exception'in kendisi degildir."""
        self.assertTrue(issubclass(MatchOver, Exception))
        self.assertNotIn(MatchOver, (Exception, BaseException))

    def test_best_of_3_ve_5_kabul(self):
        """best_of 3 ve 5 kabul edilir; yeni mac sets() ile [(0, 0)] verir."""
        for v in (3, 5):
            m = TennisMatch(A, B, best_of=v)
            self.assertEqual(m.sets(), [(0, 0)])

    def test_best_of_gecersiz_degerler_valueerror(self):
        """best_of 1, 2, 4, 6 veya 7 ise ValueError verilir."""
        for v in (1, 2, 4, 6, 7):
            with self.assertRaises(ValueError):
                TennisMatch(A, B, best_of=v)

    def test_best_of_varsayilan_3(self):
        """best_of verilmezse 3 kabul edilir: iki seti kazanan oyuncu maci kazanir."""
        m = TennisMatch(A, B)
        win_set_6_0(m, A)
        win_set_6_0(m, A)
        self.assertEqual(m.winner(), A)

    def test_ayni_isimler_valueerror(self):
        """player_a ile player_b ayni isim ise ValueError verilir."""
        with self.assertRaises(ValueError):
            TennisMatch(A, A)

    def test_bilinmeyen_oyuncu_valueerror(self):
        """point, bilinmeyen bir oyuncu adiyla cagrilirsa ValueError verir."""
        m = TennisMatch(A, B)
        with self.assertRaises(ValueError):
            m.point('Cem')

    def test_skor_0_15_30_40(self):
        """Sayilar sirayla 0, 15, 30, 40 olarak gosterilir; game_score (A, B) doner."""
        m = TennisMatch(A, B)
        m.point(A)
        self.assertEqual(m.game_score(), ('15', '0'))
        m.point(B)
        self.assertEqual(m.game_score(), ('15', '15'))
        m.point(A)
        self.assertEqual(m.game_score(), ('30', '15'))
        m.point(A)
        self.assertEqual(m.game_score(), ('40', '15'))

    def test_oyun_4_sayi_ile_kazanilir(self):
        """Dort sayi alan oyunu kazanir; sonra game_score (0, 0) verir ve sets() [(1, 0)] doner."""
        m = TennisMatch(A, B)
        win_game(m, A)
        self.assertEqual(m.game_score(), ('0', '0'))
        self.assertEqual(m.sets(), [(1, 0)])

    def test_40_40_avantaj_gosterimi(self):
        """40-40 beraberliktir; sonraki sayiyi alan avantajli olur ve skor (Ad, 40) ya da (40, Ad) olur."""
        m = TennisMatch(A, B)
        for p in (A, B, A, B, A, B):
            m.point(p)
        self.assertEqual(m.game_score(), ('40', '40'))
        m.point(A)
        self.assertEqual(m.game_score(), ('Ad', '40'))
        m.point(B)
        self.assertEqual(m.game_score(), ('40', '40'))
        m.point(B)
        self.assertEqual(m.game_score(), ('40', 'Ad'))

    def test_avantajli_oyuncu_kaybederse_40_40(self):
        """Avantajli oyuncu sayiyi kaybederse skor yeniden 40-40 olur ve set kaydi [(0, 0)] kalir."""
        m = TennisMatch(A, B)
        for p in (A, B, A, B, A, B):
            m.point(p)
        m.point(A)
        m.point(B)
        self.assertEqual(m.game_score(), ('40', '40'))
        self.assertEqual(m.sets(), [(0, 0)])

    def test_avantajli_oyuncu_kazanir(self):
        """Avantajli oyuncu sayiyi alirsa oyunu kazanir: sets() [(0, 1)] olur ve skor (0, 0) doner."""
        m = TennisMatch(A, B)
        for p in (A, B, A, B, A, B):
            m.point(p)
        m.point(B)
        self.assertEqual(m.game_score(), ('40', 'Ad'))
        m.point(B)
        self.assertEqual(m.sets(), [(0, 1)])
        self.assertEqual(m.game_score(), ('0', '0'))

    def test_set_6_0_yeni_set_hemen_eklenir(self):
        """Set bitince mac surerse sets() hemen yeni (0, 0) girisi icerir: [(6, 0), (0, 0)], winner None."""
        m = TennisMatch(A, B)
        win_set_6_0(m, A)
        self.assertEqual(m.sets(), [(6, 0), (0, 0)])
        self.assertIsNone(m.winner())

    def test_set_6_4(self):
        """5-4 iken set bitmez; 6-4 olunca set biter ve kayit (6, 4) olur."""
        m = TennisMatch(A, B)
        play_games(m, [A, B, A, B, A, B, A, B, A])
        self.assertEqual(m.sets(), [(5, 4)])
        play_games(m, [A])
        self.assertEqual(m.sets(), [(6, 4), (0, 0)])

    def test_set_6_5_devam_eder_7_5_biter(self):
        """6-5 set bitirmez; 7-5 olunca set biter ve kayit (7, 5) olur."""
        m = TennisMatch(A, B)
        play_games(m, [A, B, A, B, A, B, A, B, A, B, A])
        self.assertEqual(m.sets(), [(6, 5)])
        play_games(m, [A])
        self.assertEqual(m.sets(), [(7, 5), (0, 0)])

    def test_tiebreak_baslar_6_6(self):
        """6-6 olunca tie-break baslar: sets() [(6, 6)] doner, skor (0, 0) olur, set henuz bitmez."""
        m = TennisMatch(A, B)
        to_6_6(m)
        self.assertEqual(m.sets(), [(6, 6)])
        self.assertEqual(m.game_score(), ('0', '0'))
        self.assertIsNone(m.winner())

    def test_tiebreak_7_6_kazanan(self):
        """Tie-break A tarafindan 7-0 kazanilirsa set (7, 6) olarak kaydedilir ve yeni (0, 0) seti eklenir."""
        m = TennisMatch(A, B)
        to_6_6(m)
        win_tiebreak(m, A)
        self.assertEqual(m.sets(), [(7, 6), (0, 0)])

    def test_tiebreak_kaybeden_6_7(self):
        """Tie-break B tarafindan 7-0 kazanilirsa set (6, 7) olarak kaydedilir."""
        m = TennisMatch(A, B)
        to_6_6(m)
        win_tiebreak(m, B)
        self.assertEqual(m.sets(), [(6, 7), (0, 0)])

    def test_tiebreak_iki_sayi_fark(self):
        """Tie-break 7-6 ve 7-7 sonrasi 8-7 bitmez; 9-7 olunca biter ve set (7, 6) olur."""
        m = TennisMatch(A, B)
        to_6_6(m)
        for p in (A, A, A, A, A, A, B, B, B, B, B, B):
            m.point(p)
        self.assertEqual(m.game_score(), ('6', '6'))
        m.point(A)
        self.assertEqual(m.game_score(), ('7', '6'))
        m.point(B)
        self.assertEqual(m.game_score(), ('7', '7'))
        m.point(A)
        self.assertEqual(m.game_score(), ('8', '7'))
        self.assertEqual(m.sets(), [(6, 6)])
        m.point(A)
        self.assertEqual(m.sets(), [(7, 6), (0, 0)])

    def test_tiebreak_ara_skor_ham_sayi(self):
        """Tie-break sirasinda skor ham sayi olarak gosterilir: 6 ve 5 icin (6, 5)."""
        m = TennisMatch(A, B)
        to_6_6(m)
        for p in (A, A, A, A, A, A, B, B, B, B, B):
            m.point(p)
        self.assertEqual(m.game_score(), ('6', '5'))
        self.assertEqual(m.sets(), [(6, 6)])

    def test_son_set_tiebreak_uygulanir(self):
        """Son set da tie-break ile biter; mac kazananini A verir ve sets() yeni giris eklemez."""
        m = TennisMatch(A, B)
        win_set_6_0(m, A)
        win_set_6_0(m, B)
        to_6_6(m)
        win_tiebreak(m, A)
        self.assertEqual(m.sets(), [(6, 0), (0, 6), (7, 6)])
        self.assertEqual(m.winner(), A)

    def test_mac_iki_set_ile_biter(self):
        """best_of 3 maci iki set kazanan oyuncuya verir; sets() yeni giris eklemez."""
        m = TennisMatch(A, B, best_of=3)
        win_set_6_0(m, A)
        win_set_6_0(m, A)
        self.assertEqual(m.winner(), A)
        self.assertEqual(m.sets(), [(6, 0), (6, 0)])

    def test_best_of_5_uc_set_gerekir(self):
        """best_of 5 maci ucuncu seti kazanan oyuncuya verir; iki set sonrasi kazanan None kalir."""
        m = TennisMatch(A, B, best_of=5)
        win_set_6_0(m, A)
        win_set_6_0(m, A)
        self.assertIsNone(m.winner())
        win_set_6_0(m, A)
        self.assertEqual(m.winner(), A)
        self.assertEqual(m.sets(), [(6, 0), (6, 0), (6, 0)])

    def test_winner_B_kazanir(self):
        """Iki set kazanan B ise winner() B adini doner."""
        m = TennisMatch(A, B)
        win_set_6_0(m, B)
        win_set_6_0(m, B)
        self.assertEqual(m.winner(), B)

    def test_winner_mac_surerken_None(self):
        """Mac surerken winner() None doner."""
        m = TennisMatch(A, B)
        self.assertIsNone(m.winner())
        win_set_6_0(m, A)
        self.assertIsNone(m.winner())

    def test_mac_bitince_point_MatchOver(self):
        """Mac bittikten sonra point MatchOver firlatir."""
        m = TennisMatch(A, B)
        win_set_6_0(m, A)
        win_set_6_0(m, A)
        with self.assertRaises(MatchOver):
            m.point(A)
        with self.assertRaises(MatchOver):
            m.point(B)

    def test_mac_bitince_server_MatchOver(self):
        """Mac bittikten sonra server MatchOver firlatir."""
        m = TennisMatch(A, B)
        win_set_6_0(m, A)
        win_set_6_0(m, A)
        with self.assertRaises(MatchOver):
            m.server()

    def test_mac_bitince_game_score_0_0(self):
        """Mac bittikten sonra game_score (0, 0) doner."""
        m = TennisMatch(A, B)
        win_set_6_0(m, A)
        win_set_6_0(m, A)
        self.assertEqual(m.game_score(), ('0', '0'))

    def test_bitmis_mac_bilinmeyen_isim_valueerror(self):
        """Mac bitmis olsa bile bilinmeyen isimle point cagrilirsa once ValueError verilir."""
        m = TennisMatch(A, B)
        win_set_6_0(m, A)
        win_set_6_0(m, A)
        with self.assertRaises(ValueError):
            m.point('Cem')

    def test_ilk_servis_A_ve_oyun_sonunda_degisir(self):
        """Ilk oyunu A servis eder; her oyun bitince servis diger oyuncuya gecer."""
        m = TennisMatch(A, B)
        self.assertEqual(m.server(), A)
        win_game(m, A)
        self.assertEqual(m.server(), B)
        win_game(m, B)
        self.assertEqual(m.server(), A)

    def test_servis_oyun_ortasinda_degismez(self):
        """Oyun ortasinda sayi alinsa da server ayni kalir; oyun bitince degisir."""
        m = TennisMatch(A, B)
        m.point(B)
        self.assertEqual(m.server(), A)
        m.point(A)
        m.point(A)
        self.assertEqual(m.server(), A)
        m.point(A)
        self.assertEqual(m.server(), A)
        m.point(A)
        self.assertEqual(m.server(), B)

    def test_servis_set_degisince_surer(self):
        """Set bittikten sonra servis sirasi bozulmaz: 8. oyunu A degil B servis eder."""
        m = TennisMatch(A, B)
        play_games(m, [B, A, A, A, A, A, A])
        self.assertEqual(m.sets(), [(6, 1), (0, 0)])
        self.assertEqual(m.server(), B)

    def test_tiebreak_servis_sirasi(self):
        """6-6 sonrasi tie-break'in ilk sayisini A atar; sonra servis A,B,B,A,A,B sirasiyla her iki sayida bir degisir."""
        m = TennisMatch(A, B)
        to_6_6(m)
        self.assertEqual(m.server(), A)
        m.point(A)
        self.assertEqual(m.server(), B)
        m.point(B)
        self.assertEqual(m.server(), B)
        m.point(B)
        self.assertEqual(m.server(), A)
        m.point(A)
        self.assertEqual(m.server(), A)
        m.point(A)
        self.assertEqual(m.server(), B)

    def test_sonraki_set_tiebreak_ilk_servis_olmayan(self):
        """Tie-break A ile baslamissa sonraki setin ilk oyununu B servis eder."""
        m = TennisMatch(A, B)
        to_6_6(m)
        win_tiebreak(m, A)
        self.assertEqual(m.sets(), [(7, 6), (0, 0)])
        self.assertEqual(m.server(), B)
