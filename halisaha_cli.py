'''Command-line front end for the halisaha rental store.'''
import argparse
import shlex
from datetime import date

from pitch_rental_store import Rental

DB_PATH = 'halisaha.db'
USAGE_BOOK = 'usage: book <pitch> <customer name> <YYYY-MM-DD> <hour> <price> <deposit>'
USAGE_SCHEDULE = 'usage: schedule <YYYY-MM-DD>'
USAGE_BALANCE = 'usage: balance <booking id>'
USAGE_CANCEL = 'usage: cancel <booking id>'


class CommandError(ValueError):
    '''An expected user mistake, shown as an Error line.'''


def _int_arg(text: str, label: str) -> int:
    try:
        return int(text)
    except ValueError as exc:
        raise CommandError(label + ' must be a whole number, got ' + repr(text)) from exc


def _day_arg(text: str) -> date:
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise CommandError('date must be YYYY-MM-DD, got ' + repr(text)) from exc


def _book(rental: Rental, args: list[str]) -> list[str]:
    if len(args) < 6:
        raise CommandError(USAGE_BOOK)
    pitch = _int_arg(args[0], 'pitch')
    name = ' '.join(args[1:-4])
    day = _day_arg(args[-4])
    hour = _int_arg(args[-3], 'hour')
    price = _int_arg(args[-2], 'price')
    deposit = _int_arg(args[-1], 'deposit')
    try:
        booking_id = rental.book(pitch, name, day, hour, price, deposit)
    except ValueError as exc:
        raise CommandError(str(exc)) from exc
    return ['Booked: id ' + str(booking_id)]


def _schedule(rental: Rental, args: list[str]) -> list[str]:
    if len(args) != 1:
        raise CommandError(USAGE_SCHEDULE)
    day = _day_arg(args[0])
    rows = rental.schedule(day)
    if not rows:
        return ['No bookings on ' + day.isoformat()]
    lines: list[str] = []
    for booking_id, pitch, hour, name, deposit, debt in rows:
        lines.append(f'id {booking_id} pitch {pitch} hour {hour} {name} deposit {deposit} debt {debt}')
    return lines


def _balance(rental: Rental, args: list[str]) -> list[str]:
    if len(args) != 1:
        raise CommandError(USAGE_BALANCE)
    booking_id = _int_arg(args[0], 'booking id')
    try:
        debt = rental.balance(booking_id)
    except KeyError:
        raise CommandError('no booking with id ' + str(booking_id)) from None
    return ['Remaining debt: ' + str(debt)]


def _cancel(rental: Rental, args: list[str]) -> list[str]:
    if len(args) != 1:
        raise CommandError(USAGE_CANCEL)
    booking_id = _int_arg(args[0], 'booking id')
    try:
        rental.cancel(booking_id)
    except KeyError:
        raise CommandError('no booking with id ' + str(booking_id)) from None
    return ['Cancelled: id ' + str(booking_id)]


def execute(rental: Rental, tokens: list[str]) -> list[str]:
    command = tokens[0].lower()
    args = tokens[1:]
    if command == 'book':
        return _book(rental, args)
    if command == 'schedule':
        return _schedule(rental, args)
    if command == 'balance':
        return _balance(rental, args)
    if command == 'cancel':
        return _cancel(rental, args)
    raise CommandError('unknown command: ' + tokens[0] + '. Use book, schedule, balance, cancel or quit')


def run_session(rental: Rental) -> None:
    while True:
        try:
            line = input()
        except EOFError:
            break
        try:
            tokens = shlex.split(line)
        except ValueError as exc:
            print('Error: ' + str(exc))
            continue
        if not tokens:
            continue
        if tokens[0].lower() == 'quit':
            break
        try:
            lines = execute(rental, tokens)
        except CommandError as exc:
            print('Error: ' + str(exc))
            continue
        for out in lines:
            print(out)


def main() -> None:
    parser = argparse.ArgumentParser(prog='halisaha_cli.py', description='Halı saha hourly rental manager.')
    parser.add_argument('words', nargs='*', metavar='COMMAND', help='one command; omit to start a line-based session')
    args = parser.parse_args()
    if args.words and args.words[0].lower() == 'quit':
        return
    with Rental(DB_PATH) as rental:
        if args.words:
            try:
                lines = execute(rental, args.words)
            except CommandError as exc:
                parser.error('Error: ' + str(exc))
            for out in lines:
                print(out)
            return
        run_session(rental)


if __name__ == '__main__':
    main()
