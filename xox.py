import argparse
from typing import Optional

from tictactoe import MARKS, Board, is_draw, render_lines, winner


def parse_move(text: str) -> Optional[tuple[int, int]]:
    parts = text.split()
    if len(parts) != 2:
        return None
    try:
        row = int(parts[0])
        column = int(parts[1])
    except ValueError:
        return None
    return row, column


def main() -> None:
    parser = argparse.ArgumentParser(description='Two-player tic-tac-toe (XOX) on one terminal.')
    parser.parse_args()

    board = Board()
    mark = MARKS[0]
    for line in render_lines(board):
        print(line)

    while True:
        try:
            text = input(f'{mark} sirasi (satir sutun): ')
        except EOFError:
            return

        move = parse_move(text)
        if move is None:
            print('Gecersiz giris. Satir ve sutun 1-3 arasinda iki sayi girin, ornek: 2 2')
            continue

        try:
            board.place(move[0], move[1], mark)
        except ValueError as exc:
            print(f'Hata: {exc}')
            continue

        win = winner(board)
        if win is not None:
            print(f'Winner: {win}')
            for line in render_lines(board):
                print(line)
            return

        if is_draw(board):
            print('Draw')
            for line in render_lines(board):
                print(line)
            return

        for line in render_lines(board):
            print(line)
        mark = MARKS[1] if mark == MARKS[0] else MARKS[0]


if __name__ == '__main__':
    main()
