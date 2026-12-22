'''Turkish command-line body tracker: record weights and height, show BMI and change.'''

import argparse
import sqlite3

from weight_tracker import WeightTracker

DEFAULT_PATH = 'weights.json'

HELP_TEXT = (
    'Komutlar:\n'
    '  boy <metre>             boyunuzu girin (örn. boy 1.80)\n'
    '  ekle <YYYY-MM-DD> <kg>  kilo kaydı ekleyin (örn. ekle 2024-01-01 80)\n'
    '  liste                   kayıtları tarihe göre listeler\n'
    '  bmi                     son kilonuza göre vücut kitle indeksi\n'
    '  degisim                 ilk kayda göre kilo değişimi (kg)\n'
    '  yardim                  bu yardım metni'
)


def parse_number(token: str) -> float:
    '''Parse a number, accepting a decimal comma.'''
    try:
        return float(token.replace(',', '.'))
    except ValueError as exc:
        raise ValueError(f'Geçersiz sayı: {token}') from exc


def execute(tracker: WeightTracker, parts: list[str]) -> None:
    '''Run one typed command given as its whitespace-separated words.'''
    command = parts[0].lower()
    args = parts[1:]
    if command == 'boy':
        if len(args) != 1:
            raise ValueError('Kullanım: boy <metre>, örn. boy 1.80')
        tracker.set_height(parse_number(args[0]))
        print(f'Boy kaydedildi: {args[0]} m')
    elif command == 'ekle':
        if len(args) != 2:
            raise ValueError('Kullanım: ekle <YYYY-MM-DD> <kg>, örn. ekle 2024-01-01 80')
        tracker.add(args[0], parse_number(args[1]))
        print(f'Kayıt eklendi: {args[0]} {args[1]} kg')
    elif command == 'liste':
        entries = tracker.entries()
        if not entries:
            print('Henüz kayıt yok.')
        for day, weight in entries:
            print(f'{day}  {weight} kg')
    elif command == 'bmi':
        value = tracker.bmi()
        print(f'VKİ: {value:.1f}')
    elif command == 'degisim':
        change = tracker.change_since_start()
        print(f'Başlangıçtan bu yana değişim: {change:.1f} kg')
    elif command == 'yardim':
        print(HELP_TEXT)
    else:
        raise ValueError(f'Bilinmeyen komut: {parts[0]}. Yardım için yardim yazın.')


def run_loop(tracker: WeightTracker) -> None:
    '''Read typed lines until input ends; invalid lines never stop the loop.'''
    print(HELP_TEXT)
    while True:
        try:
            line = input()
        except EOFError:
            break
        parts = line.split()
        if not parts:
            continue
        try:
            execute(tracker, parts)
        except (ValueError, sqlite3.Error) as exc:
            print(f'Hata: {exc}')


def main() -> None:
    parser = argparse.ArgumentParser(description='Vücut kitle indeksi takip programı.')
    parser.add_argument(
        'path',
        nargs='?',
        default=DEFAULT_PATH,
        help='veri dosyasının yolu (varsayılan: weights.json)',
    )
    args = parser.parse_args()
    try:
        tracker = WeightTracker(args.path)
    except sqlite3.Error as exc:
        parser.error(f'Veri dosyası açılamadı: {exc}')
    try:
        run_loop(tracker)
    finally:
        tracker.close()


if __name__ == '__main__':
    main()
