import argparse

from number_hint_core import CORRECT, HIGHER, LOWER, Game, new_secret


def main() -> None:
    parser = argparse.ArgumentParser(
        description='1 ile 100 arasinda bir sayi tutan tahmin oyunu.'
    )
    parser.parse_args()

    game = Game(new_secret())
    print('1 ile 100 arasinda bir sayi tuttum. Tahmin et!')

    while True:
        try:
            line = input()
        except EOFError:
            return

        text = line.strip()
        try:
            value = int(text)
        except ValueError:
            print('Gecersiz giris: ' + repr(text) + ' bir tam sayi degil. Lutfen tekrar deneyin.')
            continue

        result = game.guess(value)
        if result == HIGHER:
            print('Daha yüksek')
        elif result == LOWER:
            print('Daha düşük')
        elif result == CORRECT:
            print('Tebrikler! Sayıyı ' + str(value) + ' ' + str(game.attempts) + ' tahminde buldun.')
            return


if __name__ == '__main__':
    main()
