import argparse
import sqlite3
from datetime import datetime
from typing import Iterator, Optional

from plant_store import Tracker

DEFAULT_DB = 'plant_tracker.db'
USAGE = 'Komutlar: add NAME DAYS | water NAME | due | quit'


def run_command(tracker: Tracker, line: str, now: Optional[datetime] = None) -> bool:
    # Runs one command line. Returns False when the loop should stop.
    parts = line.split()
    if not parts:
        return True
    command = parts[0].lower()
    args = parts[1:]
    if command == 'quit':
        return False
    try:
        if command == 'add':
            if len(args) != 2:
                print('Kullanım: add NAME DAYS')
                return True
            name, days_text = args
            try:
                days = int(days_text)
            except ValueError:
                print(f'Gün sayısı sayı olmalı: {days_text}')
                return True
            try:
                tracker.add_plant(name, days)
            except ValueError as exc:
                print(f'Eklenemedi: {exc}')
                return True
            print(f'Eklendi: {name} ({days} günde bir)')
        elif command == 'water':
            if len(args) != 1:
                print('Kullanım: water NAME')
                return True
            name = args[0]
            moment = now if now is not None else datetime.now()
            try:
                tracker.water(name, moment)
            except KeyError:
                print(f'Bilinmeyen bitki: {name}')
                return True
            print(f'Sulandı: {name}')
        elif command == 'due':
            moment = now if now is not None else datetime.now()
            names = tracker.due(moment)
            if not names:
                print('Sulama zamanı gelen bitki yok.')
            for item in names:
                print(item)
        else:
            print(f'Bilinmeyen komut: {command}')
    except sqlite3.Error as exc:
        print(f'Veritabanı hatası: {exc}')
    return True


def read_lines() -> Iterator[str]:
    while True:
        try:
            text = input()
        except EOFError:
            return
        yield text


def run_loop(tracker: Tracker, lines: Iterator[str]) -> None:
    for line in lines:
        if not run_command(tracker, line):
            return


def main() -> None:
    parser = argparse.ArgumentParser(description='Bitki sulama takip programı')
    parser.add_argument('--db', default=DEFAULT_DB, help='SQLite veritabanı dosyası')
    args = parser.parse_args()
    try:
        tracker = Tracker(args.db)
    except sqlite3.Error as exc:
        parser.error(f'veritabanı açılamadı: {exc}')
    print(USAGE)
    try:
        run_loop(tracker, read_lines())
    finally:
        tracker.close()


if __name__ == '__main__':
    main()
