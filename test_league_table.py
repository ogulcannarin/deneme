import unittest
from league_table import League


def _row(table, team):
    return next((r for r in table if r['team'] == team), None)


def _six_match_league():
    lg = League(['Ankara', 'Bursa', 'Cankiri', 'Dinar', 'Erzurum', 'Fethiye', 'Giresun'])
    lg.record('Ankara', 'Bursa', 0, 1)
    lg.record('Ankara', 'Cankiri', 2, 0)
    lg.record('Dinar', 'Ankara', 1, 3)
    lg.record('Ankara', 'Erzurum', 1, 1)
    lg.record('Fethiye', 'Ankara', 2, 0)
    lg.record('Ankara', 'Giresun', 3, 1)
    return lg


class TestConstruction(unittest.TestCase):
    def test_new_league_lists_every_team_with_zero_counters(self):
        'Yeni ligde her takım, sıfır sayaçlı ve team, played, won, drawn, lost, gf, ga, points anahtarlı bir satır olarak listelenir.'
        table = League(['Ankara', 'Bursa']).standings()
        self.assertEqual(len(table), 2)
        self.assertEqual(set(r['team'] for r in table), {'Ankara', 'Bursa'})
        for r in table:
            self.assertEqual(set(r.keys()), {'team', 'played', 'won', 'drawn', 'lost', 'gf', 'ga', 'points'})
            for key in ('played', 'won', 'drawn', 'lost', 'gf', 'ga', 'points'):
                self.assertEqual(r[key], 0)

    def test_duplicate_team_name_raises_value_error(self):
        'Aynı takım adı iki kez verilirse League ValueError fırlatır.'
        with self.assertRaises(ValueError):
            League(['Ankara', 'Bursa', 'Ankara'])


class TestRecord(unittest.TestCase):
    def test_win_gives_three_points_and_counts_goals(self):
        'Galibiyet 3 puan verir; played, won, gf ve ga doğru sayılır, mağlubiyet 0 puandır.'
        lg = League(['Ankara', 'Bursa'])
        lg.record('Ankara', 'Bursa', 2, 1)
        table = lg.standings()
        a = _row(table, 'Ankara')
        b = _row(table, 'Bursa')
        self.assertEqual((a['played'], a['won'], a['drawn'], a['lost'], a['gf'], a['ga'], a['points']), (1, 1, 0, 0, 2, 1, 3))
        self.assertEqual((b['played'], b['won'], b['drawn'], b['lost'], b['gf'], b['ga'], b['points']), (1, 0, 0, 1, 1, 2, 0))

    def test_draw_gives_one_point_to_each_team(self):
        'Beraberlik iki takıma da 1 puan verir ve drawn sayacını artırır.'
        lg = League(['Ankara', 'Bursa'])
        lg.record('Ankara', 'Bursa', 1, 1)
        for team in ('Ankara', 'Bursa'):
            r = _row(lg.standings(), team)
            self.assertEqual((r['drawn'], r['won'], r['lost'], r['points']), (1, 0, 0, 1))

    def test_counters_sum_over_several_matches(self):
        'gf, ga, played ve points bir takımın tüm kayıtlı maçlarında toplanır.'
        lg = League(['Ankara', 'Bursa', 'Cankiri', 'Dinar'])
        lg.record('Ankara', 'Bursa', 3, 0)
        lg.record('Cankiri', 'Ankara', 1, 2)
        lg.record('Ankara', 'Dinar', 1, 1)
        a = _row(lg.standings(), 'Ankara')
        self.assertEqual((a['played'], a['won'], a['drawn'], a['lost'], a['gf'], a['ga'], a['points']), (3, 2, 1, 0, 6, 2, 7))

    def test_unknown_home_team_raises_key_error(self):
        'Bilinmeyen ev sahibi takım KeyError fırlatır.'
        lg = League(['Ankara', 'Bursa'])
        with self.assertRaises(KeyError):
            lg.record('Zeta', 'Bursa', 1, 0)

    def test_unknown_away_team_raises_key_error(self):
        'Bilinmeyen deplasman takımı KeyError fırlatır.'
        lg = League(['Ankara', 'Bursa'])
        with self.assertRaises(KeyError):
            lg.record('Ankara', 'Zeta', 1, 0)

    def test_same_team_raises_value_error(self):
        'Bir takım kendisiyle maç yapamaz; ValueError fırlatılır.'
        lg = League(['Ankara', 'Bursa'])
        with self.assertRaises(ValueError):
            lg.record('Ankara', 'Ankara', 1, 0)

    def test_negative_home_goals_raise_value_error(self):
        'Negatif ev sahibi gol sayısı ValueError fırlatır.'
        lg = League(['Ankara', 'Bursa'])
        with self.assertRaises(ValueError):
            lg.record('Ankara', 'Bursa', -1, 0)

    def test_negative_away_goals_raise_value_error(self):
        'Negatif deplasman gol sayısı ValueError fırlatır.'
        lg = League(['Ankara', 'Bursa'])
        with self.assertRaises(ValueError):
            lg.record('Ankara', 'Bursa', 0, -1)

    def test_zero_goals_are_accepted(self):
        'Sıfır gol kabul edilir: 0-0 maç played sayacını artırır ve beraberlik sayılır.'
        lg = League(['Ankara', 'Bursa'])
        lg.record('Ankara', 'Bursa', 0, 0)
        a = _row(lg.standings(), 'Ankara')
        self.assertEqual((a['played'], a['drawn'], a['points']), (1, 1, 1))

    def test_repeated_ordered_pair_raises_value_error(self):
        'Aynı (ev sahibi, deplasman) sırasıyla ikinci maç kaydedilirse ValueError fırlatılır.'
        lg = League(['Ankara', 'Bursa'])
        lg.record('Ankara', 'Bursa', 1, 0)
        with self.assertRaises(ValueError):
            lg.record('Ankara', 'Bursa', 2, 2)

    def test_reversed_pair_is_a_separate_match(self):
        '(A, B) ve (B, A) ayrı maçlardır; ikisi de kabul edilir ve played her takım için 2 olur.'
        lg = League(['Ankara', 'Bursa'])
        lg.record('Ankara', 'Bursa', 1, 0)
        lg.record('Bursa', 'Ankara', 1, 0)
        for team in ('Ankara', 'Bursa'):
            self.assertEqual(_row(lg.standings(), team)['played'], 2)

    def test_failed_record_stores_nothing(self):
        'Hatalı bir record çağrısı hiçbir şey kaydetmez; puan durumu ve form değişmez.'
        lg = League(['Ankara', 'Bursa'])
        lg.record('Ankara', 'Bursa', 1, 0)
        for args in (('Ankara', 'Zeta', 1, 0), ('Ankara', 'Ankara', 1, 0), ('Bursa', 'Ankara', -1, 0), ('Ankara', 'Bursa', 2, 2)):
            with self.assertRaises((KeyError, ValueError)):
                lg.record(*args)
        a = _row(lg.standings(), 'Ankara')
        b = _row(lg.standings(), 'Bursa')
        self.assertEqual((a['played'], a['won'], a['gf'], a['ga'], a['points']), (1, 1, 1, 0, 3))
        self.assertEqual((b['played'], b['lost'], b['points']), (1, 1, 0))
        self.assertEqual(lg.form('Ankara'), 'W')
        self.assertEqual(lg.form('Bursa'), 'L')

    def test_unknown_team_error_takes_precedence_over_same_team(self):
        'Hem bilinmeyen hem aynı takım varsa önce bilinmeyen takım kontrol edilir: KeyError.'
        lg = League(['Ankara', 'Bursa'])
        with self.assertRaises(KeyError):
            lg.record('Zeta', 'Zeta', 1, 1)


class TestStandingsOrder(unittest.TestCase):
    def test_higher_points_listed_first(self):
        'Puan sıralaması: çoktan aza.'
        lg = League(['Ankara', 'Bursa', 'Cankiri'])
        lg.record('Cankiri', 'Ankara', 1, 0)
        lg.record('Bursa', 'Ankara', 0, 0)
        names = [r['team'] for r in lg.standings()]
        self.assertEqual(names[0], 'Cankiri')
        self.assertEqual(names[1], 'Bursa')
        self.assertEqual(names[2], 'Ankara')

    def test_equal_points_ordered_by_goal_difference(self):
        "League(['Ankara','Bursa','Cankiri','Dinar']) ile Ankara-Cankiri 1-0 ve Bursa-Dinar 3-0 kaydet; standings() 'team' anahtarlı sözlükler içersin, puan eşitken averaj (gf-ga) büyük olan üstte olsun."
        lg = League(['Ankara', 'Bursa', 'Cankiri', 'Dinar'])
        lg.record('Ankara', 'Cankiri', 1, 0)
        lg.record('Bursa', 'Dinar', 3, 0)
        names = [r['team'] for r in lg.standings()]
        self.assertEqual(names[0], 'Bursa')
        self.assertEqual(names[1], 'Ankara')

    def test_equal_points_and_difference_ordered_by_goals_for(self):
        'Puan ve averaj eşitse atılan gol çok olan üstte; alfabetik sıra bunu geçersiz kılar.'
        lg = League(['Ankara', 'Bursa', 'Cankiri', 'Dinar'])
        lg.record('Ankara', 'Cankiri', 1, 0)
        lg.record('Bursa', 'Dinar', 2, 1)
        names = [r['team'] for r in lg.standings()]
        self.assertEqual(names[0], 'Bursa')
        self.assertEqual(names[1], 'Ankara')

    def test_head_to_head_points_break_full_tie(self):
        "Puan, averaj ve gf eşitse aralarındaki maçların puanı belirler: Bursa, Ankara'nın yenildiği maçtan üstte olur."
        lg = League(['Ankara', 'Bursa', 'Cankiri', 'Dinar', 'Erzurum'])
        lg.record('Bursa', 'Ankara', 1, 0)
        lg.record('Ankara', 'Cankiri', 2, 0)
        lg.record('Ankara', 'Dinar', 0, 0)
        lg.record('Bursa', 'Erzurum', 1, 1)
        a = _row(lg.standings(), 'Ankara')
        b = _row(lg.standings(), 'Bursa')
        self.assertEqual((a['points'], a['gf'] - a['ga']), (4, 1))
        self.assertEqual((b['points'], b['gf'] - b['ga']), (4, 1))
        names = [r['team'] for r in lg.standings()]
        self.assertEqual(names[0], 'Bursa')
        self.assertEqual(names[1], 'Ankara')

    def test_remaining_tie_ordered_by_name_after_head_to_head(self):
        'Üç takım da eşitse ve aralarındaki maçların puanı eşitse takım adına göre alfabetik sıralanır.'
        lg = League(['Zeta', 'Alfa', 'Mavi'])
        lg.record('Zeta', 'Alfa', 1, 0)
        lg.record('Alfa', 'Mavi', 1, 0)
        lg.record('Mavi', 'Zeta', 1, 0)
        names = [r['team'] for r in lg.standings()]
        self.assertEqual(names, ['Alfa', 'Mavi', 'Zeta'])

    def test_turkish_order_puts_c_cedilla_between_c_and_d(self):
        'Türk alfabesi sırası: Ç, C ile D arasındadır; eşit takımlarda Cumhuriyet, Çaykur, Dinamo sırasıyla listelenir.'
        lg = League(['Dinamo', 'Çaykur', 'Cumhuriyet'])
        names = [r['team'] for r in lg.standings()]
        self.assertEqual(names, ['Cumhuriyet', 'Çaykur', 'Dinamo'])

    def test_turkish_order_puts_c_cedilla_before_z(self):
        "Türk alfabesi sırası: Ç, Z'den önce gelir; Çaykur, Zonguldak'tan üstte listelenir."
        lg = League(['Zonguldak', 'Çaykur'])
        names = [r['team'] for r in lg.standings()]
        self.assertEqual(names, ['Çaykur', 'Zonguldak'])


class TestForm(unittest.TestCase):
    def test_form_lists_results_oldest_left_newest_right(self):
        'form kayıt sırasına göre W, D, L harflerini en eskisi solda, en yenisi sağda verir.'
        lg = League(['Ankara', 'Bursa', 'Cankiri', 'Dinar'])
        lg.record('Ankara', 'Bursa', 1, 0)
        lg.record('Cankiri', 'Ankara', 2, 2)
        lg.record('Ankara', 'Dinar', 0, 1)
        self.assertEqual(lg.form('Ankara'), 'WDL')

    def test_form_counts_results_from_away_side(self):
        'Deplasman takımı için sonuç kendi açısından hesaplanır: deplasmanda kazanan W alır.'
        lg = League(['Ankara', 'Bursa'])
        lg.record('Ankara', 'Bursa', 0, 2)
        self.assertEqual(lg.form('Bursa'), 'W')
        self.assertEqual(lg.form('Ankara'), 'L')

    def test_form_default_length_is_five(self):
        "Altı maç kaydedilmiş bir ligde form(team) n verilmeden çağrılsın; dönen string yalnızca son 5 maçın 'W','D','L' harflerinden oluşsun ve 'WWDLW' olsun."
        lg = _six_match_league()
        self.assertEqual(lg.form('Ankara'), 'WWDLW')

    def test_form_n_selects_last_n_matches(self):
        "Altı maç kaydedilmiş ligde 'Ankara' için form('Ankara', n) n=2,3,6 ile çağrılsın; her çıktı 'W','D','L' harflerinden string olsun, sırasıyla 'LW', 'DLW', 'LWWDLW' olmalı."
        lg = _six_match_league()
        self.assertEqual(lg.form('Ankara', 2), 'LW')
        self.assertEqual(lg.form('Ankara', 3), 'DLW')
        self.assertEqual(lg.form('Ankara', 6), 'LWWDLW')

    def test_form_with_fewer_matches_returns_all_results(self):
        "League(['Ankara','Bursa']) ile Ankara-Bursa 1-0 ve Bursa-Ankara 2-2 kaydet; form('Ankara', 5) yalnızca mevcut sonuçları 'W','D','L' harfli string olarak döndürsün, 'WD' olmalı."
        lg = League(['Ankara', 'Bursa'])
        lg.record('Ankara', 'Bursa', 1, 0)
        lg.record('Bursa', 'Ankara', 2, 2)
        self.assertEqual(lg.form('Ankara', 5), 'WD')

    def test_form_with_no_matches_is_empty_string(self):
        'Hiç maç oynamamış takımın formu boş metindir.'
        lg = League(['Ankara', 'Bursa'])
        self.assertEqual(lg.form('Ankara'), '')

    def test_form_unknown_team_raises_key_error(self):
        'Bilinmeyen takım için form KeyError fırlatır.'
        lg = League(['Ankara', 'Bursa'])
        with self.assertRaises(KeyError):
            lg.form('Zeta')


if __name__ == '__main__':
    unittest.main()
