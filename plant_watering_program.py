'''Command-line program that tracks when each plant was last watered.'''

import argparse
from typing import Optional

from plant_watering_store import Plant, PlantTracker, normalize_name, parse_date

QUIT_WORDS = ('quit', 'cikis')


def parse_interval(text: Optional[str]) -> int:
    if text is None:
        raise ValueError('Kullanım: add <ad> <aralık-gün>')
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"Sulama aralığı tam sayı olmalı: '{text}'") from None


def format_plant(plant: Plant) -> str:
    last = plant.last_watered.isoformat() if plant.last_watered is not None else 'hiç sulanmadı'
    return f'{plant.name} | aralık: {plant.interval_days} gün | son sulama: {last}'


def perform(tracker: PlantTracker, command: str, name: Optional[str], value: Optional[str]) -> list[str]:
    '''Run one command and return the lines to show.'''
    if command == 'add':
        if name is None or value is None:
            raise ValueError('Kullanım: add <ad> <aralık-gün>')
        interval = parse_interval(value)
        tracker.add_plant(name, interval)
        return [f'Eklendi: {normalize_name(name)} (aralık: {interval} gün)']
    if command == 'water':
        if name is None or value is None:
            raise ValueError('Kullanım: water <ad> <YYYY-MM-DD>')
        when = parse_date(value)
        tracker.water(name, when)
        return [f'Sulandı: {normalize_name(name)} ({when.isoformat()})']
    if command == 'list':
        lines = [format_plant(p) for p in tracker.plants()]
        return lines or ['Kayıtlı bitki yok.']
    if command == 'due':
        if value is None:
            raise ValueError('Kullanım: due <YYYY-MM-DD>')
        when = parse_date(value)
        names = tracker.due(when)
        return names or ['Sulama zamanı gelen bitki yok.']
    raise ValueError(f'Bilinmeyen komut: {command}')


def split_line(line: str) -> tuple[str, Optional[str], Optional[str]]:
    '''Split a typed line; multi-word names are all tokens between the command and the last one.'''
    tokens = line.split()
    command = tokens[0].lower()
    if command in ('add', 'water'):
        if len(tokens) < 3:
            return command, None, None
        return command, ' '.join(tokens[1:-1]), tokens[-1]
    if command == 'due' and len(tokens) > 1:
        return command, None, tokens[1]
    return command, None, None


def describe_error(exc: Exception) -> str:
    if isinstance(exc, KeyError):
        missing = exc.args[0] if exc.args else ''
        return f'Bilinmeyen bitki: {missing}'
    return str(exc)


def run_interactive(tracker: PlantTracker) -> None:
    '''Read commands from typed input until the input ends or the user quits.'''
    while True:
        try:
            line = input()
        except EOFError:
            return
        if not line.strip():
            continue
        command, name, value = split_line(line)
        if command in QUIT_WORDS:
            return
        try:
            messages = perform(tracker, command, name, value)
        except (ValueError, KeyError, TypeError, OSError) as exc:
            print(describe_error(exc))
            continue
        for message in messages:
            print(message)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='plant_watering_program.py',
        description='Bitkilerin son sulama tarihini ve sulama zamanını takip eder.',
    )
    parser.add_argument('data_file', help='JSON veri dosyasının yolu')
    sub = parser.add_subparsers(dest='command', metavar='komut')
    add_p = sub.add_parser('add', help='bitki ekle')
    add_p.add_argument('name', help='bitki adı')
    add_p.add_argument('interval', help='sulama aralığı (gün)')
    water_p = sub.add_parser('water', help='bitkiyi sulandı olarak kaydet')
    water_p.add_argument('name', help='bitki adı')
    water_p.add_argument('date', help='sulama tarihi (YYYY-MM-DD)')
    sub.add_parser('list', help='tüm bitkileri göster')
    due_p = sub.add_parser('due', help='sulama zamanı gelen bitkileri göster')
    due_p.add_argument('date', help='kontrol tarihi (YYYY-MM-DD)')
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        tracker = PlantTracker(args.data_file)
    except ValueError as exc:
        parser.error(str(exc))
    except OSError as exc:
        parser.error(f'Veri dosyası okunamadı: {exc}')

    if args.command is None:
        run_interactive(tracker)
        return 0

    name: Optional[str] = None
    value: Optional[str] = None
    if args.command == 'add':
        name, value = args.name, args.interval
    elif args.command == 'water':
        name, value = args.name, args.date
    elif args.command == 'due':
        value = args.date

    try:
        messages = perform(tracker, args.command, name, value)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(describe_error(exc))
    for message in messages:
        print(message)
    return 0


if __name__ == '__main__':
    main()
