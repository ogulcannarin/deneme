import unittest
from tictactoe import Board, winner, is_draw
from program_runner import run_program


def fill(board, moves):
    for mark, row, column in moves:
        board.place(row, column, mark)
    return board


class BoardTests(unittest.TestCase):
    def test_new_board_cells_are_empty(self):
        '''A new Board has all nine cells empty: cell(row, column) returns None for every row and column from 1 to 3.'''
        board = Board()
        for row in (1, 2, 3):
            for column in (1, 2, 3):
                self.assertIsNone(board.cell(row, column))

    def test_place_sets_mark_in_chosen_cell(self):
        '''place(2, 3, 'O') puts 'O' in cell (2, 3) and leaves the other cells empty.'''
        board = Board()
        board.place(2, 3, 'O')
        self.assertEqual(board.cell(2, 3), 'O')
        self.assertIsNone(board.cell(2, 2))
        self.assertIsNone(board.cell(3, 3))

    def test_place_accepts_edge_rows_and_columns(self):
        '''place accepts row and column 1 and 3 (the edges of 1-3) without raising an error.'''
        board = Board()
        board.place(1, 1, 'X')
        board.place(3, 3, 'O')
        board.place(1, 3, 'X')
        board.place(3, 1, 'O')
        self.assertEqual(board.cell(3, 3), 'O')
        self.assertEqual(board.cell(3, 1), 'O')

    def test_place_row_zero_raises_value_error(self):
        '''place with row 0 raises ValueError.'''
        with self.assertRaises(ValueError):
            Board().place(0, 1, 'X')

    def test_place_row_four_raises_value_error(self):
        '''place with row 4 raises ValueError.'''
        with self.assertRaises(ValueError):
            Board().place(4, 1, 'X')

    def test_place_column_zero_raises_value_error(self):
        '''place with column 0 raises ValueError.'''
        with self.assertRaises(ValueError):
            Board().place(1, 0, 'X')

    def test_place_column_four_raises_value_error(self):
        '''place with column 4 raises ValueError.'''
        with self.assertRaises(ValueError):
            Board().place(1, 4, 'X')

    def test_mark_stays_after_later_moves(self):
        '''After X is placed at (1, 1) and O at (2, 2), cell (1, 1) still holds 'X'.'''
        board = Board()
        board.place(1, 1, 'X')
        board.place(2, 2, 'O')
        self.assertEqual(board.cell(1, 1), 'X')
        self.assertEqual(board.cell(2, 2), 'O')

    def test_winner_none_on_empty_board(self):
        '''winner returns None for an empty board.'''
        self.assertIsNone(winner(Board()))

    def test_winner_row_for_x(self):
        '''winner returns 'X' when X fills row 2.'''
        board = fill(Board(), [('X', 2, 1), ('X', 2, 2), ('X', 2, 3)])
        self.assertEqual(winner(board), 'X')

    def test_winner_column_for_o(self):
        '''winner returns 'O' when O fills column 3.'''
        board = fill(Board(), [('O', 1, 3), ('O', 2, 3), ('O', 3, 3)])
        self.assertEqual(winner(board), 'O')

    def test_winner_diagonal_for_x(self):
        '''winner returns 'X' when X fills the main diagonal (1,1), (2,2), (3,3).'''
        board = fill(Board(), [('X', 1, 1), ('X', 2, 2), ('X', 3, 3)])
        self.assertEqual(winner(board), 'X')

    def test_winner_anti_diagonal_for_o(self):
        '''winner returns 'O' when O fills the anti-diagonal (1,3), (2,2), (3,1).'''
        board = fill(Board(), [('O', 1, 3), ('O', 2, 2), ('O', 3, 1)])
        self.assertEqual(winner(board), 'O')

    def test_winner_none_with_two_in_a_line(self):
        '''winner returns None when a line has only two equal marks and the third cell is empty.'''
        board = fill(Board(), [('X', 1, 1), ('X', 1, 2)])
        self.assertIsNone(winner(board))

    def test_is_draw_true_for_full_board_without_line(self):
        '''is_draw returns True for a full board with no line of three equal marks.'''
        board = fill(Board(), [('X', 1, 1), ('O', 1, 2), ('X', 1, 3), ('O', 2, 3), ('X', 2, 1), ('O', 3, 1), ('X', 2, 2), ('O', 3, 3), ('X', 3, 2)])
        self.assertTrue(is_draw(board))

    def test_is_draw_false_for_partial_board(self):
        '''is_draw returns False when some cells are still empty and there is no winner.'''
        board = fill(Board(), [('X', 1, 1), ('O', 1, 2)])
        self.assertFalse(is_draw(board))

    def test_is_draw_false_when_full_board_has_winner(self):
        '''is_draw returns False for a full board where X fills row 1.'''
        board = fill(Board(), [('X', 1, 1), ('X', 1, 2), ('X', 1, 3), ('O', 2, 1), ('O', 2, 2), ('X', 2, 3), ('O', 3, 1), ('X', 3, 2), ('O', 3, 3)])
        self.assertFalse(is_draw(board))


class ProgramTests(unittest.TestCase):
    def test_program_shows_empty_board_before_first_move(self):
        '''Before the first move the program shows an empty board line '. . .' and exits with code 0 when input ends.'''
        run_program(self, 'xox.py', stdin='1 1\n', shows=['. . .'], exit_code=0)

    def test_x_moves_first_and_players_alternate(self):
        '''Typing '2 2' then '1 1' puts X in the middle row, then O in the top-left cell: the board lines 'O . .' and '. X .' are shown.'''
        run_program(self, 'xox.py', stdin='2 2\n1 1\n', shows=['. X .', 'O . .'])

    def test_board_is_shown_after_each_move(self):
        '''After moves '1 1', '2 2', '3 3' the program shows the rows 'X . .', '. O .' and '. . X' in turn.'''
        run_program(self, 'xox.py', stdin='1 1\n2 2\n3 3\n', shows=['X . .', '. O .', '. . X'])

    def test_row_win_shows_winner_x(self):
        '''X filling row 1 ends the game and the program shows 'Winner: X'.'''
        run_program(self, 'xox.py', stdin='1 1\n2 1\n1 2\n2 2\n1 3\n', shows=['Winner: X'], exit_code=0)

    def test_column_win_shows_winner_o(self):
        '''O filling column 2 ends the game and the program shows 'Winner: O'.'''
        run_program(self, 'xox.py', stdin='1 1\n1 2\n1 3\n2 2\n3 3\n3 2\n', shows=['Winner: O'], exit_code=0)

    def test_diagonal_win_shows_winner_x(self):
        '''X filling the main diagonal ends the game and the program shows 'Winner: X'.'''
        run_program(self, 'xox.py', stdin='1 1\n1 2\n2 2\n1 3\n3 3\n', shows=['Winner: X'], exit_code=0)

    def test_draw_message_when_board_is_full(self):
        '''A full board with no line ends the game: the program shows 'Draw' and the last row 'O X O'.'''
        run_program(self, 'xox.py', stdin='1 1\n1 2\n1 3\n2 3\n2 1\n3 1\n2 2\n3 3\n3 2\n', shows=['Draw', 'O X O'], exit_code=0)
