import argparse
import datetime as dt
import sqlite3

from clinic import Clinic

INTERVALS_FILE = 'intervals.txt'
DATABASE_FILE = 'clinic.db'
DURATION_WORDS = ('dk', 'dakika', 'min')


def _number(word: str) -> int:
    try:
        return int(word)
    except ValueError:
        raise ValueError(f'not a number: {word}') from None


def _is_date(word: str) -> bool:
    try:
        dt.date.fromisoformat(word)
    except ValueError:
        return False
    return True


def _history_lines(clinic: Clinic, animal_id: int) -> list[str]:
    lines = [f'vaccine {name} {given.isoformat()}' for name, given in clinic.vaccinations(animal_id)]
    lines.extend(f'exam {day.isoformat()} {note}' for day, note in clinic.exams(animal_id))
    return lines


def _book(clinic: Clinic, words: list[str], index: int) -> list[str]:
    if index + 1 >= len(words):
        raise ValueError('usage: <vet> <date> <time> <minutes> [animal number]')
    vet = ' '.join(words[:index])
    start = words[index] + ' ' + words[index + 1]
    rest = words[index + 2:]
    if not rest:
        raise ValueError('missing duration in minutes')
    minutes = _number(rest[0])
    tail = [word for word in rest[1:] if word.lower() not in DURATION_WORDS]
    animal_id = _number(tail[0]) if tail else None
    booking = clinic.book(vet, start, minutes, animal_id)
    return [f'booked appointment {booking}']


def _register_or_book(clinic: Clinic, words: list[str]) -> list[str]:
    species = clinic.species()
    for index in range(1, len(words)):
        if words[index].lower() in species:
            name = ' '.join(words[:index])
            rest = words[index + 1:]
            if len(rest) < 2:
                raise ValueError('usage: <name> <species> <birth date> <owner>')
            animal_id = clinic.add_animal(name, words[index].lower(), rest[0], ' '.join(rest[1:]))
            return [f'added animal {animal_id}']
    for index in range(1, len(words)):
        if _is_date(words[index]):
            return _book(clinic, words, index)
    raise ValueError('unknown command or input: ' + ' '.join(words))


def run_command(clinic: Clinic, words: list[str]) -> list[str]:
    command = words[0].lower()
    if command == 'vaccine':
        if len(words) < 4:
            raise ValueError('usage: vaccine <animal number> <vaccine name> <date>')
        clinic.record_vaccine(_number(words[1]), ' '.join(words[2:-1]), words[-1])
        return ['recorded']
    if command == 'exam':
        if len(words) < 4:
            raise ValueError('usage: exam <animal number> <date> <text>')
        clinic.record_exam(_number(words[1]), words[2], ' '.join(words[3:]))
        return ['recorded']
    if command == 'history':
        if len(words) != 2:
            raise ValueError('usage: history <animal number>')
        return _history_lines(clinic, _number(words[1]))
    if command == 'next':
        if len(words) != 2:
            raise ValueError('usage: next <animal number>')
        due = clinic.next_vaccine_date(_number(words[1]))
        if due is None:
            return ['no vaccination recorded']
        return [f'next vaccine: {due.isoformat()}']
    if command == 'overdue':
        if len(words) != 2:
            raise ValueError('usage: overdue <date>')
        rows = clinic.overdue(words[1])
        if not rows:
            return ['no overdue vaccinations']
        return [f'{name} | {owner} | {vaccine} | {due.isoformat()}' for name, owner, vaccine, due in rows]
    return _register_or_book(clinic, words)


def _execute(parser: argparse.ArgumentParser, clinic: Clinic, words: list[str]) -> None:
    try:
        lines = run_command(clinic, words)
    except (ValueError, sqlite3.Error) as exc:
        parser.error(str(exc))
    for line in lines:
        print(line)


def main() -> None:
    parser = argparse.ArgumentParser(prog='klinik.py', description='Veterinary clinic tracker.')
    parser.add_argument('words', nargs='*', help='a command and its values; omit to type commands line by line')
    args = parser.parse_args()
    try:
        clinic = Clinic(INTERVALS_FILE, db_path=DATABASE_FILE)
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.error(f'cannot start clinic: {exc}')
    try:
        if args.words:
            words = ' '.join(args.words).split()
            if not words:
                parser.error('no command given')
            _execute(parser, clinic, words)
        else:
            while True:
                try:
                    line = input()
                except EOFError:
                    break
                words = line.split()
                if words:
                    _execute(parser, clinic, words)
    finally:
        clinic.close()


if __name__ == '__main__':
    main()
