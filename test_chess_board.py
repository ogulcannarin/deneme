import unittest

from chess_board import Position
from chess_fen import START, parse_fen, to_fen
from chess_moves import legal_moves, is_check, apply_move, count_positions
from chess_san import to_san, from_san
from chess_game import Game

AFTER_E4 = 'rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1'
BASE = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR'
POS3 = '8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1'


def play_all(position, moves):
    for m in moves:
        position = apply_move(position, m)
    return position


class PositionTests(unittest.TestCase):
    def test_piece_at_letters_and_empty(self):
        """piece_at kareki FEN taş harfini (e1 'K', e8 'k', e2 'P') ve boş kareyi None olarak verir."""
        p = parse_fen(START)
        self.assertEqual(p.piece_at('e1'), 'K')
        self.assertEqual(p.piece_at('e8'), 'k')
        self.assertEqual(p.piece_at('e2'), 'P')
        self.assertIsNone(p.piece_at('e4'))

    def test_piece_at_invalid_square_raises(self):
        """Geçersiz kare ('i9', 'e0', '') piece_at için ValueError verir."""
        p = parse_fen(START)
        for sq in ('i9', 'e0', ''):
            with self.subTest(square=sq):
                with self.assertRaises(ValueError):
                    p.piece_at(sq)

    def test_start_position_fields(self):
        """parse_fen(START) bir Position verir: side 'w', castling 'KQkq', en_passant None, halfmove 0, fullmove 1."""
        p = parse_fen(START)
        self.assertIsInstance(p, Position)
        self.assertEqual(p.side, 'w')
        self.assertEqual(p.castling, 'KQkq')
        self.assertIsNone(p.en_passant)
        self.assertEqual(p.halfmove, 0)
        self.assertEqual(p.fullmove, 1)

    def test_apply_move_keeps_old_position(self):
        """apply_move yeni bir Position verir; eski konumun taşları, tarafı ve FEN metni değişmez."""
        old = parse_fen(START)
        new = apply_move(old, 'e2e4')
        self.assertEqual(to_fen(old), START)
        self.assertEqual(old.side, 'w')
        self.assertEqual(old.piece_at('e2'), 'P')
        self.assertIsNone(old.piece_at('e4'))
        self.assertEqual(new.piece_at('e4'), 'P')
        self.assertEqual(new.side, 'b')


class FenTests(unittest.TestCase):
    def test_start_constant_text(self):
        """START standart başlangıç konumunun FEN metnidir: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'."""
        self.assertEqual(START, BASE + ' w KQkq - 0 1')
        self.assertEqual(parse_fen(START).piece_at('a1'), 'R')
        self.assertEqual(parse_fen(START).piece_at('e2'), 'P')
        self.assertIsNone(parse_fen(START).piece_at('e4'))

    def test_fen_round_trip(self):
        """Geçerli FEN, parse_fen ve to_fen'den geçince aynı metni verir (altı alan dahil)."""
        for text in (START, AFTER_E4, '4k3/8/8/8/8/8/8/4K2R w K - 0 1', 'r3k2r/8/8/8/8/8/8/R3K2R b KQkq - 5 20'):
            with self.subTest(fen=text):
                self.assertEqual(to_fen(parse_fen(text)), text)

    def test_en_passant_after_double_push_and_cleared(self):
        """Çift kare piyon hamlesinden sonra en_passant 'e3' olur, tek kare hamlede ve başka hamlede None."""
        p = apply_move(parse_fen(START), 'e2e4')
        self.assertEqual(p.en_passant, 'e3')
        self.assertEqual(to_fen(p), AFTER_E4)
        self.assertIsNone(apply_move(parse_fen(START), 'e2e3').en_passant)
        self.assertIsNone(apply_move(p, 'g8f6').en_passant)

    def test_fen_needs_six_fields(self):
        """Altı alandan az ya da çok olan FEN metni ValueError verir."""
        with self.assertRaises(ValueError):
            parse_fen(BASE + ' w KQkq - 0')
        with self.assertRaises(ValueError):
            parse_fen(START + ' extra')

    def test_fen_malformed_fields_raise(self):
        """Bozuk alanlar ValueError verir: taş harfi 'x', taraf 'x', kale hakkı 'KX', en passant 'z9', halfmove 'x'."""
        bad = [
            'rnbqkbnx/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',
            BASE + ' x KQkq - 0 1',
            BASE + ' w KX - 0 1',
            BASE + ' w KQkq z9 0 1',
            BASE + ' w KQkq - x 1',
        ]
        for text in bad:
            with self.subTest(fen=text):
                with self.assertRaises(ValueError):
                    parse_fen(text)

    def test_fen_row_must_cover_eight_squares(self):
        """Her satır tam 8 kareyi kapsar; 7 kareli ya da 9 kareli satır ValueError verir."""
        with self.assertRaises(ValueError):
            parse_fen('rnbqkbn/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1')
        with self.assertRaises(ValueError):
            parse_fen('rnbqkbnrr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1')

    def test_fen_exactly_one_king_per_side(self):
        """Her tarafta tam bir şah olmalı: siyahta şah yoksa ya da beyazda iki şah varsa ValueError verir."""
        with self.assertRaises(ValueError):
            parse_fen('rnbq1bnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w - - 0 1')
        with self.assertRaises(ValueError):
            parse_fen('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBKKBNR w - - 0 1')

    def test_fen_no_pawn_on_first_or_last_rank(self):
        """Piyon ilk ya da son yatayda olamaz: 8. yatayda 'P' ya da 1. yatayda 'p' ValueError verir."""
        with self.assertRaises(ValueError):
            parse_fen('Pnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w - - 0 1')
        with self.assertRaises(ValueError):
            parse_fen('rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNp w - - 0 1')

    def test_fen_side_not_to_move_in_check(self):
        """Sırası olmayan tarafın şahı tehdit altındaysa ValueError; aynı tahta sırası beyazda ise geçerlidir."""
        with self.assertRaises(ValueError):
            parse_fen('4k3/8/8/8/8/8/8/r3K3 b - - 0 1')
        self.assertEqual(parse_fen('4k3/8/8/8/8/8/8/r3K3 w - - 0 1').side, 'w')

    def test_fen_castling_needs_king_and_rook(self):
        """Kale hakkı, ilgili şah ve kale başlangıç karelerinde değilse ValueError; 'K' ile h1'de kale geçerlidir."""
        with self.assertRaises(ValueError):
            parse_fen('4k3/8/8/8/8/8/8/4K3 w K - 0 1')
        with self.assertRaises(ValueError):
            parse_fen('4k3/8/8/8/8/8/8/3K3R w K - 0 1')
        self.assertEqual(parse_fen('4k3/8/8/8/8/8/8/4K2R w K - 0 1').castling, 'K')


class MoveTests(unittest.TestCase):
    def test_start_has_20_sorted_moves(self):
        """Başlangıçta 20 yasal hamle vardır, liste artan sıralıdır, 'e2e4' içerir, 'e2e5' içermez."""
        moves = legal_moves(parse_fen(START))
        self.assertEqual(len(moves), 20)
        self.assertEqual(moves, sorted(moves))
        self.assertIn('e2e4', moves)
        self.assertNotIn('e2e5', moves)

    def test_is_check_values(self):
        """is_check sıradaki tarafın şahı tehdit altındaysa True, değilse False verir."""
        self.assertTrue(is_check(parse_fen('4k3/8/8/8/8/8/8/r3K3 w - - 0 1')))
        self.assertFalse(is_check(parse_fen(START)))

    def test_promotions_listed(self):
        """Terfi hamleleri 'a7a8q', 'a7a8r', 'a7a8b', 'a7a8n' biçiminde listelenir; düz 'a7a8' listede yoktur."""
        moves = legal_moves(parse_fen('8/P6k/8/8/8/8/8/K7 w - - 0 1'))
        for m in ('a7a8q', 'a7a8r', 'a7a8b', 'a7a8n'):
            self.assertIn(m, moves)
        self.assertNotIn('a7a8', moves)

    def test_castling_listed_and_applied(self):
        """Rok 'e1g1' ve 'e1c1' olarak listelenir; e1g1 kaleyi f1'e taşır ve haklar 'kq' olur."""
        p = parse_fen('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1')
        moves = legal_moves(p)
        self.assertIn('e1g1', moves)
        self.assertIn('e1c1', moves)
        q = apply_move(p, 'e1g1')
        self.assertEqual(q.piece_at('g1'), 'K')
        self.assertEqual(q.piece_at('f1'), 'R')
        self.assertIsNone(q.piece_at('h1'))
        self.assertIsNone(q.piece_at('e1'))
        self.assertEqual(q.castling, 'kq')

    def test_castling_not_through_attacked_square(self):
        """Saldırı altındaki f1'den geçen rok yasak: '4kr2/.../R3K2R w KQ' konumunda 'e1g1' yok, 'e1c1' var."""
        moves = legal_moves(parse_fen('4kr2/8/8/8/8/8/8/R3K2R w KQ - 0 1'))
        self.assertNotIn('e1g1', moves)
        self.assertIn('e1c1', moves)

    def test_no_castling_out_of_check(self):
        """Şah çekilmişken rok yapılamaz: '4r3/6k1/.../R3K2R w KQ' konumunda 'e1g1' ve 'e1c1' yasal değildir."""
        moves = legal_moves(parse_fen('4r3/6k1/8/8/8/8/8/R3K2R w KQ - 0 1'))
        self.assertNotIn('e1g1', moves)
        self.assertNotIn('e1c1', moves)

    def test_en_passant_capture_listed_and_applied(self):
        """Geçerken alma 'e5d6' olarak listelenir; uygulanınca geçilen piyon 'd5' kaldırılır ve 'd6' piyonu olur."""
        p = parse_fen('rnbqkbnr/ppp1pppp/8/3pP3/8/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 2')
        self.assertIn('e5d6', legal_moves(p))
        q = apply_move(p, 'e5d6')
        self.assertIsNone(q.piece_at('d5'))
        self.assertIsNone(q.piece_at('e5'))
        self.assertEqual(q.piece_at('d6'), 'P')

    def test_apply_illegal_move_raises(self):
        """Yasal olmayan hamle ('e2e5' ya da sırası olmayan tarafın 'e7e5') apply_move içinde ValueError verir."""
        for m in ('e2e5', 'e7e5'):
            with self.subTest(move=m):
                with self.assertRaises(ValueError):
                    apply_move(parse_fen(START), m)

    def test_castling_rights_after_king_move(self):
        """Şah hareket edince o tarafın iki hakkı düşer: 'r3k2r/.../R3K2R w KQkq' konumunda 'e1e2' sonrası 'kq'."""
        p = parse_fen('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1')
        self.assertEqual(apply_move(p, 'e1e2').castling, 'kq')

    def test_castling_rights_after_rook_move(self):
        """Kale kendi karesinden oynayınca ilgili hak düşer: 'h1h2' sonrası haklar 'Qkq'."""
        p = parse_fen('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1')
        self.assertEqual(apply_move(p, 'h1h2').castling, 'Qkq')

    def test_castling_rights_after_rook_captured(self):
        """Kale alınınca o karedeki kalenin hakkı da düşer: 'h1h8' sonrası haklar 'Qq'."""
        p = parse_fen('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1')
        self.assertEqual(apply_move(p, 'h1h8').castling, 'Qq')

    def test_halfmove_and_fullmove_quiet_moves(self):
        """Sessiz hamlede halfmove 1 artar; fullmove yalnız siyah hamlesinden sonra artar ('4k3/.../4K2R w - - 5 10')."""
        p = parse_fen('4k3/8/8/8/8/8/8/4K2R w - - 5 10')
        q = apply_move(p, 'h1h2')
        self.assertEqual((q.halfmove, q.fullmove), (6, 10))
        r = apply_move(q, 'e8e7')
        self.assertEqual((r.halfmove, r.fullmove), (7, 11))

    def test_halfmove_reset_by_pawn_move(self):
        """Piyon hamlesi halfmove'u 0 yapar: '4k3/8/8/8/8/8/4P3/4K3 w - - 5 10' ile e2e3 sonrası 0."""
        q = apply_move(parse_fen('4k3/8/8/8/8/8/4P3/4K3 w - - 5 10'), 'e2e3')
        self.assertEqual(q.halfmove, 0)

    def test_halfmove_reset_by_capture(self):
        """Taş alma halfmove'u 0 yapar: '4k3/8/8/8/8/8/3n4/4K3 w - - 5 10' ile e1d2 sonrası 0."""
        q = apply_move(parse_fen('4k3/8/8/8/8/8/3n4/4K3 w - - 5 10'), 'e1d2')
        self.assertEqual(q.halfmove, 0)

    def test_count_depth_zero_is_one(self):
        """count_positions derinlik 0 için 1 verir."""
        self.assertEqual(count_positions(parse_fen(START), 0), 1)

    def test_count_start_depth_two_is_400(self):
        """Başlangıç konumunda derinlik 2 için count_positions 400 verir."""
        self.assertEqual(count_positions(parse_fen(START), 2), 400)

    def test_count_start_depth_three_is_8902(self):
        """Başlangıç konumunda derinlik 3 için count_positions 8902 verir."""
        self.assertEqual(count_positions(parse_fen(START), 3), 8902)

    def test_count_position3_depth_one_is_14(self):
        """'8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1' konumunda derinlik 1 için 14 verir."""
        self.assertEqual(count_positions(parse_fen(POS3), 1), 14)

    def test_count_position3_depth_two_is_191(self):
        """'8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1' konumunda derinlik 2 için 191 verir."""
        self.assertEqual(count_positions(parse_fen(POS3), 2), 191)


class SanTests(unittest.TestCase):
    def test_to_san_piece_pawn_and_capture(self):
        """to_san: 'g1f3' -> 'Nf3', 'e2e4' -> 'e4', piyon alması 'e4d5' -> 'exd5'."""
        self.assertEqual(to_san(parse_fen(START), 'g1f3'), 'Nf3')
        self.assertEqual(to_san(parse_fen(START), 'e2e4'), 'e4')
        p = parse_fen('rnbqkbnr/ppp1pppp/8/3p4/4P3/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 2')
        self.assertEqual(to_san(p, 'e4d5'), 'exd5')

    def test_to_san_castling(self):
        """Rok 'e1g1' -> 'O-O' ve 'e1c1' -> 'O-O-O' olarak yazılır."""
        p = parse_fen('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1')
        self.assertEqual(to_san(p, 'e1g1'), 'O-O')
        self.assertEqual(to_san(p, 'e1c1'), 'O-O-O')

    def test_to_san_promotion(self):
        """Terfi 'a7a8q' -> 'a8=Q', 'a7a8n' -> 'a8=N' olarak yazılır."""
        p = parse_fen('8/P6k/8/8/8/8/8/K7 w - - 0 1')
        self.assertEqual(to_san(p, 'a7a8q'), 'a8=Q')
        self.assertEqual(to_san(p, 'a7a8n'), 'a8=N')

    def test_to_san_check_suffix(self):
        """Şah veren hamle '+' ile biter: '4k3/8/8/8/8/8/8/R3K3 w' konumunda 'a1a8' -> 'Ra8+'."""
        self.assertEqual(to_san(parse_fen('4k3/8/8/8/8/8/8/R3K3 w - - 0 1'), 'a1a8'), 'Ra8+')

    def test_to_san_checkmate_suffix(self):
        """Mat veren hamle '#' ile biter: f3, e5, g4 sonrası 'd8h4' -> 'Qh4#'."""
        p = play_all(parse_fen(START), ['f2f3', 'e7e5', 'g2g4'])
        self.assertEqual(to_san(p, 'd8h4'), 'Qh4#')

    def test_to_san_file_disambiguation(self):
        """Atlar a1 ve c1 ikisi de b3'e gider; sütun yeter: 'a1b3' -> 'Nab3', 'c1b3' -> 'Ncb3'."""
        p = parse_fen('4k3/8/8/8/8/8/8/N1N1K3 w - - 0 1')
        self.assertEqual(to_san(p, 'a1b3'), 'Nab3')
        self.assertEqual(to_san(p, 'c1b3'), 'Ncb3')

    def test_to_san_rank_disambiguation(self):
        """Atlar b1 ve b5 c3'e gider, sütun yetmez, satır yeter: 'b1c3' -> 'N1c3', 'b5c3' -> 'N5c3'."""
        p = parse_fen('4k3/8/8/1N6/8/8/8/1N2K3 w - - 0 1')
        self.assertEqual(to_san(p, 'b1c3'), 'N1c3')
        self.assertEqual(to_san(p, 'b5c3'), 'N5c3')

    def test_to_san_full_disambiguation(self):
        """Sütun da satır da yetmezse ikisi yazılır: b1, b5, d1 atları c3'e gider; 'b1c3' -> 'Nb1c3'."""
        p = parse_fen('4k3/8/8/1N6/8/8/8/1N1NK3 w - - 0 1')
        self.assertEqual(to_san(p, 'b1c3'), 'Nb1c3')

    def test_to_san_ignores_pinned_piece(self):
        """Yalnız yasal hamleler sayılır: e2 atı iğneli olduğundan c3'e tek a4 atı gider; 'a4c3' -> 'Nc3'."""
        p = parse_fen('4r2k/8/8/8/N7/8/4N3/4K3 w - - 0 1')
        self.assertEqual(to_san(p, 'a4c3'), 'Nc3')

    def test_from_san_short_and_long_forms(self):
        """from_san kısa yazımı uzun biçime çevirir: 'Nf3' -> 'g1f3', 'e4' -> 'e2e4'."""
        self.assertEqual(from_san(parse_fen(START), 'Nf3'), 'g1f3')
        self.assertEqual(from_san(parse_fen(START), 'e4'), 'e2e4')

    def test_from_san_ignores_trailing_marks(self):
        """Sondaki '+', '#', '!', '?' işaretleri var ya da yanlış olsa da okunur: 'Nf3+', 'Nf3#', 'Nf3!', 'Nf3?!' -> 'g1f3'."""
        for text in ('Nf3+', 'Nf3#', 'Nf3!', 'Nf3?!'):
            with self.subTest(text=text):
                self.assertEqual(from_san(parse_fen(START), text), 'g1f3')

    def test_from_san_zero_castling(self):
        """'O-O' ve '0-0' -> 'e1g1'; 'O-O-O' ve '0-0-0' -> 'e1c1'."""
        p = parse_fen('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1')
        self.assertEqual(from_san(p, 'O-O'), 'e1g1')
        self.assertEqual(from_san(p, '0-0'), 'e1g1')
        self.assertEqual(from_san(p, 'O-O-O'), 'e1c1')
        self.assertEqual(from_san(p, '0-0-0'), 'e1c1')

    def test_from_san_promotion(self):
        """'a8=Q' -> 'a7a8q' (terfi harfi küçük harfle)."""
        self.assertEqual(from_san(parse_fen('8/P6k/8/8/8/8/8/K7 w - - 0 1'), 'a8=Q'), 'a7a8q')

    def test_from_san_no_match_raises(self):
        """Hiçbir yasal hamleye uymayan yazım ('Nf6' ve 'Qd4' başlangıçta) ValueError verir."""
        with self.assertRaises(ValueError):
            from_san(parse_fen(START), 'Nf6')
        with self.assertRaises(ValueError):
            from_san(parse_fen(START), 'Qd4')

    def test_from_san_ambiguous_raises(self):
        "from_san(position, 'Nb3') raises ValueError when knights on a1 and c1 both reach b3; from_san(p, 'Nab3') returns 'a1b3' and from_san(p, 'Ncb3') returns 'c1b3'."
        p = parse_fen('4k3/8/8/8/8/8/8/N1N1K3 w - - 0 1')
        with self.assertRaises(ValueError):
            from_san(p, 'Nb3')
        self.assertEqual(from_san(p, 'Nab3'), 'a1b3')
        self.assertEqual(from_san(p, 'Ncb3'), 'c1b3')

    def test_san_round_trip_all_legal_moves(self):
        """Her yasal hamle için from_san(to_san(m)) == m; başlangıç ve POS3 konumlarında."""
        for fen in (START, POS3):
            p = parse_fen(fen)
            for m in legal_moves(p):
                with self.subTest(fen=fen, move=m):
                    self.assertEqual(from_san(p, to_san(p, m)), m)


class GameTests(unittest.TestCase):
    def test_default_start(self):
        """Game() varsayılan olarak START konumuyla başlar; position özelliği o konumu verir."""
        self.assertEqual(to_fen(Game().position), START)

    def test_play_returns_short_notation(self):
        """play uzun ('e2e4') ya da kısa ('Nc6', 'g1f3') yazımı kabul eder ve oynanan hamlenin kısa yazımını döndürür."""
        g = Game()
        self.assertEqual(g.play('e2e4'), 'e4')
        self.assertEqual(g.play('Nc6'), 'Nc6')
        self.assertEqual(g.play('g1f3'), 'Nf3')

    def test_play_illegal_leaves_game(self):
        """Yasal olmayan hamle ValueError verir ve oyun değişmez: FEN ve history aynı kalır."""
        g = Game()
        with self.assertRaises(ValueError):
            g.play('e2e5')
        with self.assertRaises(ValueError):
            g.play('Nf6')
        self.assertEqual(to_fen(g.position), START)
        self.assertEqual(g.history(), [])

    def test_play_after_game_over_raises(self):
        """Oyun mat ile bittikten sonra play ValueError verir ve hamle listesi değişmez."""
        g = Game()
        for m in ('f3', 'e5', 'g4', 'Qh4'):
            g.play(m)
        with self.assertRaises(ValueError):
            g.play('a3')
        self.assertEqual(len(g.history()), 4)

    def test_history_in_order(self):
        """history oynanan hamlelerin kısa yazımını sırayla verir: e4, e5, Nf3."""
        g = Game()
        for m in ('e2e4', 'e7e5', 'g1f3'):
            g.play(m)
        self.assertEqual(g.history(), ['e4', 'e5', 'Nf3'])

    def test_undo_takes_back_move(self):
        """undo son hamleyi geri alır: e4, e5 sonrası undo ile history ['e4'] ve konum AFTER_E4 olur."""
        g = Game()
        g.play('e2e4')
        g.play('e7e5')
        g.undo()
        self.assertEqual(g.history(), ['e4'])
        self.assertEqual(to_fen(g.position), AFTER_E4)

    def test_undo_without_moves_raises(self):
        """Hiç hamle yokken undo ValueError verir."""
        with self.assertRaises(ValueError):
            Game().undo()

    def test_position_snapshot_unchanged_by_play(self):
        """play öncesi alınan position nesnesi değişmez: FEN hâlâ START'tır."""
        g = Game()
        before = g.position
        g.play('e4')
        self.assertEqual(to_fen(before), START)

    def test_checkmate_black_mates_result_0_1(self):
        """Fool's mate f3 e5 g4 Qh4: son hamle 'Qh4#', status 'checkmate', result '0-1'."""
        g = Game()
        g.play('f3')
        g.play('e5')
        g.play('g4')
        self.assertEqual(g.play('Qh4'), 'Qh4#')
        self.assertEqual(g.status(), 'checkmate')
        self.assertEqual(g.result(), '0-1')

    def test_checkmate_white_mates_result_1_0(self):
        """Scholar's mate e4 e5 Qh5 Nc6 Bc4 Nf6 Qxf7: son hamle 'Qxf7#', status 'checkmate', result '1-0'."""
        g = Game()
        for m in ('e4', 'e5', 'Qh5', 'Nc6', 'Bc4', 'Nf6'):
            g.play(m)
        self.assertEqual(g.play('Qxf7'), 'Qxf7#')
        self.assertEqual(g.status(), 'checkmate')
        self.assertEqual(g.result(), '1-0')

    def test_stalemate_result_draw(self):
        """'7k/5Q2/6K1/8/8/8/8/8 b - - 0 1' konumu pat: status 'stalemate', result '1/2-1/2'."""
        g = Game('7k/5Q2/6K1/8/8/8/8/8 b - - 0 1')
        self.assertEqual(g.status(), 'stalemate')
        self.assertEqual(g.result(), '1/2-1/2')

    def test_insufficient_minor_piece_alone(self):
        """Yalnız şahlar ve bir tarafta tek at ya da tek fil kalırsa status 'insufficient_material', result '1/2-1/2'."""
        for fen in ('4k3/8/8/8/8/8/8/4K1N1 w - - 0 1', '4k3/8/8/8/8/8/8/2B1K3 w - - 0 1'):
            with self.subTest(fen=fen):
                g = Game(fen)
                self.assertEqual(g.status(), 'insufficient_material')
                self.assertEqual(g.result(), '1/2-1/2')

    def test_insufficient_same_colour_bishops(self):
        """Yalnız şahlar ve tüm filler aynı renk karede (b2 ve c1 koyu): status 'insufficient_material'."""
        g = Game('4k3/8/8/8/8/8/1B6/2B1K3 w - - 0 1')
        self.assertEqual(g.status(), 'insufficient_material')

    def test_opposite_colour_bishops_not_insufficient(self):
        """Her iki tarafta birer fil farklı renk karelerdeyse (c1 beyaz, c8 siyah) oyun 'active' kalır."""
        g = Game('2b1k3/8/8/8/8/8/8/2B1K3 w - - 0 1')
        self.assertEqual(g.status(), 'active')
        self.assertEqual(g.result(), '*')

    def test_fivefold_repetition_at_fifth_occurrence(self):
        """Aynı konum beşinci kez oluşunca status 'fivefold_repetition'; dördüncü kezde hâlâ 'active'."""
        g = Game()
        cycle = ['Nf3', 'Nf6', 'Ng1', 'Ng8']
        for _ in range(3):
            for m in cycle:
                g.play(m)
        self.assertEqual(g.status(), 'active')
        for m in cycle:
            g.play(m)
        self.assertEqual(g.status(), 'fivefold_repetition')
        self.assertEqual(g.result(), '1/2-1/2')

    def test_can_claim_draw_threefold(self):
        """can_claim_draw: aynı konum ikinci kezde False, üçüncü kezde True verir."""
        g = Game()
        cycle = ['Nf3', 'Nf6', 'Ng1', 'Ng8']
        for m in cycle:
            g.play(m)
        self.assertFalse(g.can_claim_draw())
        for m in cycle:
            g.play(m)
        self.assertTrue(g.can_claim_draw())

    def test_can_claim_draw_fifty_moves(self):
        """halfmove 99 iken can_claim_draw False; bir hamleden sonra halfmove 100 olunca True."""
        g = Game('4k3/8/8/8/8/8/8/4K2R w - - 99 80')
        self.assertFalse(g.can_claim_draw())
        g.play('Rh2')
        self.assertTrue(g.can_claim_draw())

    def test_seventyfive_moves_at_150(self):
        """halfmove 150 olunca status 'seventyfive_moves' ve result '1/2-1/2'."""
        g = Game('4k3/8/8/8/8/8/8/4K2R w - - 150 100')
        self.assertEqual(g.status(), 'seventyfive_moves')
        self.assertEqual(g.result(), '1/2-1/2')

    def test_no_seventyfive_before_150(self):
        """halfmove 149 iken status 'active' ve result '*' (75 hamle kuralı henüz yok)."""
        g = Game('4k3/8/8/8/8/8/8/4K2R w - - 149 100')
        self.assertEqual(g.status(), 'active')
        self.assertEqual(g.result(), '*')

    def test_status_priority_insufficient_first(self):
        """Birden çok koşul varsa ilk olan döner: yetersiz taş ve halfmove 150 -> 'insufficient_material'."""
        g = Game('4k3/8/8/8/8/8/8/4K3 w - - 150 100')
        self.assertEqual(g.status(), 'insufficient_material')

    def test_game_accepts_start_fen(self):
        """Game(START) START metniyle başlar: position FEN'i START, history boş, status 'active'."""
        g = Game(START)
        self.assertEqual(to_fen(g.position), START)
        self.assertEqual(g.history(), [])
        self.assertEqual(g.status(), 'active')

    def test_active_status_and_result(self):
        """Başlangıç konumunda status 'active' ve result '*'."""
        g = Game()
        self.assertEqual(g.status(), 'active')
        self.assertEqual(g.result(), '*')

    def test_to_pgn_tags_and_movetext(self):
        """to_pgn: White, Black, Result etiketleri, boş satır, sonra tek satır hamle metni '1. e4 e5 2. Nf3 Nc6 *'."""
        g = Game()
        for m in ('e2e4', 'e7e5', 'g1f3', 'b8c6'):
            g.play(m)
        expected = '[White "Alice"]\n[Black "Bob"]\n[Result "*"]\n\n1. e4 e5 2. Nf3 Nc6 *'
        self.assertEqual(g.to_pgn('Alice', 'Bob').strip(), expected)

    def test_to_pgn_black_ending_result(self):
        """Fool's mate sonrası to_pgn: [Result "0-1"] ve hamle metni '1. f3 e5 2. g4 Qh4# 0-1'."""
        g = Game()
        for m in ('f3', 'e5', 'g4', 'Qh4'):
            g.play(m)
        expected = '[White "W"]\n[Black "B"]\n[Result "0-1"]\n\n1. f3 e5 2. g4 Qh4# 0-1'
        self.assertEqual(g.to_pgn('W', 'B').strip(), expected)

    def test_to_pgn_fen_tag_and_black_start(self):
        """Başlangıç START'tan farklıysa [FEN "..."] satırı eklenir; siyahla başlayan oyun '7... Ke7 8. Rh2 *' yazılır."""
        g = Game('4k3/8/8/8/8/8/8/4K2R b - - 0 7')
        g.play('Ke7')
        g.play('Rh2')
        lines = g.to_pgn('A', 'B').strip().split('\n')
        self.assertIn('[FEN "4k3/8/8/8/8/8/8/4K2R b - - 0 7"]', lines)
        self.assertEqual(lines[-1], '7... Ke7 8. Rh2 *')

    def test_to_pgn_no_fen_tag_for_standard_start(self):
        """Başlangıç standart START ise çıktıda [FEN ...] satırı yoktur."""
        g = Game()
        g.play('e2e4')
        self.assertNotIn('FEN', g.to_pgn('A', 'B'))


if __name__ == '__main__':
    unittest.main()
