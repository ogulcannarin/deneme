import argparse
import math
from datetime import date
from typing import Callable, Optional

from billing import bill
from marina_model import Berth, Boat, Marina

DEFAULT_FILE = 'marina.json'
MUTATING_COMMANDS = {'addberth', 'addboat', 'checkin', 'usage', 'checkout', 'pay', 'rates'}


def _message(exc: Exception) -> str:
    if isinstance(exc, KeyError) and exc.args:
        return str(exc.args[0])
    return str(exc)


def _number(text: str, label: str) -> float:
    try:
        number = float(text)
    except ValueError:
        raise ValueError(f'{label} sayı olmalı: {text}') from None
    if not math.isfinite(number):
        raise ValueError(f'{label} sonlu bir sayı olmalı: {text}')
    return number


def _is_number(text: str) -> bool:
    try:
        _number(text, 'Sayı')
    except ValueError:
        return False
    return True


def _date(text: str, label: str) -> date:
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise ValueError(f'{label} geçersiz tarih, YYYY-AA-GG biçiminde olmalı: {text}') from None


def _is_date(text: str) -> bool:
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


def _stay_index(text: str) -> int:
    try:
        number = int(text)
    except ValueError:
        raise ValueError(f'Konaklama numarası tam sayı olmalı: {text}') from None
    return number - 1


def _expect(fields: list, low: int, high: int, usage: str) -> None:
    if len(fields) < low or len(fields) > high:
        raise ValueError(f'Eksik veya fazla bilgi. Kullanım: {usage}')


def _total(marina: Marina, index: int) -> float:
    stay = marina.get_stay(index)
    boat = marina.get_boat(stay.boat_name)
    result = bill(stay, boat, marina.meter_fee, marina.kwh_price, marina.m3_price)
    return result['total']


def _add_berth(marina: Marina, fields: list) -> None:
    _expect(fields, 2, 2, 'addberth <yer no>, <en fazla boy>')
    berth = Berth(fields[0], _number(fields[1], 'En fazla boy'))
    marina.add_berth(berth)
    print(f'Yer eklendi: {berth.number}')


def _add_boat(marina: Marina, fields: list) -> None:
    _expect(fields, 4, 4, 'addboat <ad>, <boy>, <sahip>, <iletişim>')
    boat = Boat(fields[0], _number(fields[1], 'Tekne boyu'), fields[2], fields[3])
    marina.add_boat(boat)
    print(f'Tekne eklendi: {boat.name}')


def _berths(marina: Marina, fields: list) -> None:
    if not marina.berths:
        print('Kayıtlı yer yok')
    for berth in marina.berths.values():
        print(f'{berth.number} en fazla {berth.max_length:.2f} m')


def _boats(marina: Marina, fields: list) -> None:
    if not marina.boats:
        print('Kayıtlı tekne yok')
    for boat in marina.boats.values():
        print(f'{boat.name}, {boat.length:.2f} m, {boat.owner}, {boat.contact}')


def _check_in(marina: Marina, fields: list) -> None:
    _expect(fields, 3, 4, 'checkin <tekne>, <yer>, <giriş>, [<çıkış>]')
    arrival = _date(fields[2], 'Giriş tarihi')
    departure = _date(fields[3], 'Çıkış tarihi') if len(fields) == 4 else None
    marina.check_in(fields[0], fields[1], arrival, departure)
    print(f'Konaklama kaydedildi: {len(marina.stays)}')


def _suggest(marina: Marina, fields: list) -> None:
    _expect(fields, 3, 3, 'suggest <tekne>, <giriş>, <çıkış>')
    arrival = _date(fields[1], 'Giriş tarihi')
    departure = _date(fields[2], 'Çıkış tarihi')
    berth = marina.suggest_berth(fields[0], arrival, departure)
    if berth is None:
        print('Uygun boş yer yok')
    else:
        print(f'Önerilen yer: {berth.number}')


def _usage(marina: Marina, fields: list) -> None:
    _expect(fields, 3, 3, 'usage <konaklama no>, <kWh>, <m3>')
    index = _stay_index(fields[0])
    electricity = _number(fields[1], 'Elektrik')
    water = _number(fields[2], 'Su')
    marina.record_usage(index, electricity, water)
    print('Kullanım kaydedildi')


def _checkout(marina: Marina, fields: list) -> None:
    _expect(fields, 2, 2, 'checkout <konaklama no>, <çıkış>')
    index = _stay_index(fields[0])
    departure = _date(fields[1], 'Çıkış tarihi')
    marina.checkout(index, departure)
    stay = marina.get_stay(index)
    boat = marina.get_boat(stay.boat_name)
    result = bill(stay, boat, marina.meter_fee, marina.kwh_price, marina.m3_price)
    days = result['days']
    per_meter = result['per_meter']
    electricity = result['electricity']
    water = result['water']
    total = result['total']
    print(f'Gün: {days}')
    print(f'Metre: {per_meter:.2f}')
    print(f'Elektrik: {electricity:.2f}')
    print(f'Su: {water:.2f}')
    print(f'Toplam: {total:.2f}')


def _pay(marina: Marina, fields: list) -> None:
    _expect(fields, 1, 1, 'pay <konaklama no>')
    marina.mark_paid(_stay_index(fields[0]))
    print('Ödeme kaydedildi')


def _stays(marina: Marina, fields: list) -> None:
    if not marina.stays:
        print('Konaklama yok')
    for number, stay in enumerate(marina.stays, 1):
        departure_text = 'açık' if stay.departure is None else stay.departure.isoformat()
        status = 'odendi' if stay.paid else 'odenmedi'
        print(f'{number} {stay.boat_name} {stay.berth_number} {stay.arrival.isoformat()} {departure_text} {status}')


def _unpaid(marina: Marina, fields: list) -> None:
    found = False
    for number, stay in enumerate(marina.stays, 1):
        if stay.paid:
            continue
        found = True
        boat = marina.get_boat(stay.boat_name)
        if stay.departure is None:
            amount = 'hesaplanamadı'
        else:
            amount = f'{_total(marina, number - 1):.2f}'
        print(f'{number} {boat.name} {boat.owner} {amount}')
    if not found:
        print('Ödenmemiş konaklama yok')


def _rates(marina: Marina, fields: list) -> None:
    if not fields:
        print(f'Ücretler: metre {marina.meter_fee:.2f}, kWh {marina.kwh_price:.2f}, m3 {marina.m3_price:.2f}')
        return
    _expect(fields, 3, 3, 'rates <metre>, <kWh>, <m3>')
    meter = _number(fields[0], 'Metre ücreti')
    kwh = _number(fields[1], 'Elektrik birim ücreti')
    m3 = _number(fields[2], 'Su birim ücreti')
    marina.set_rates(meter, kwh, m3)
    print('Ücretler kaydedildi')


HANDLERS: dict[str, Callable[[Marina, list], None]] = {
    'addberth': _add_berth,
    'berths': _berths,
    'addboat': _add_boat,
    'boats': _boats,
    'checkin': _check_in,
    'suggest': _suggest,
    'usage': _usage,
    'checkout': _checkout,
    'pay': _pay,
    'stays': _stays,
    'unpaid': _unpaid,
    'rates': _rates,
}


def execute(marina: Marina, path: str, command: str, fields: list) -> bool:
    if command == 'quit':
        return False
    handler: Optional[Callable[[Marina, list], None]] = HANDLERS.get(command)
    if handler is None:
        raise ValueError(f'Bilinmeyen komut: {command}')
    handler(marina, fields)
    if command in MUTATING_COMMANDS:
        marina.save(path)
    return True


def fields_from_argv(args: list) -> list:
    if any(',' in item for item in args):
        return [part.strip() for part in ' '.join(args).split(',')]
    return [item.strip() for item in args]


def _split_boat(tokens: list) -> list:
    number_at = None
    for index in range(1, len(tokens)):
        if _is_number(tokens[index]):
            number_at = index
            break
    if number_at is None:
        return tokens
    name = ' '.join(tokens[:number_at])
    after = tokens[number_at + 1:]
    contact_at = None
    for index in range(1, len(after)):
        first_char = after[index][:1]
        if first_char.isdigit() or first_char == '+':
            contact_at = index
            break
    if contact_at is None:
        return [name, tokens[number_at], ' '.join(after)]
    owner = ' '.join(after[:contact_at])
    contact = ' '.join(after[contact_at:])
    return [name, tokens[number_at], owner, contact]


def _split_dates(tokens: list) -> tuple[list, list]:
    trailing = 0
    while trailing < 2 and trailing < len(tokens) and _is_date(tokens[-1 - trailing]):
        trailing += 1
    head = tokens[:len(tokens) - trailing]
    dates = tokens[len(tokens) - trailing:]
    return head, dates


def split_typed(command: str, rest: str) -> list:
    if ',' in rest:
        return [part.strip() for part in rest.split(',')]
    tokens = rest.split()
    if command == 'addberth':
        if len(tokens) >= 2:
            return [' '.join(tokens[:-1]), tokens[-1]]
        return tokens
    if command == 'addboat':
        return _split_boat(tokens)
    if command == 'checkin':
        head, dates = _split_dates(tokens)
        if len(head) < 2:
            return tokens
        return [' '.join(head[:-1]), head[-1]] + dates
    if command == 'suggest':
        head, dates = _split_dates(tokens)
        if not head:
            return tokens
        return [' '.join(head)] + dates
    return tokens


def run_interactive(marina: Marina, path: str) -> None:
    while True:
        try:
            line = input()
        except EOFError:
            return
        line = line.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        command = parts[0].lower()
        rest = parts[1] if len(parts) > 1 else ''
        try:
            fields = split_typed(command, rest)
            keep_going = execute(marina, path, command, fields)
        except (ValueError, KeyError, OSError) as exc:
            print(f'Hata: {_message(exc)}')
            continue
        if not keep_going:
            return


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='marina.py',
        description='Marina bağlama yönetimi. Komut verilmezse etkileşimli çalışır.',
    )
    parser.add_argument('--file', default=DEFAULT_FILE, help='veri dosyası (varsayılan: marina.json)')
    parser.add_argument('command', nargs='*', help='komut ve argümanları')
    return parser


def main(argv: Optional[list] = None) -> None:
    parser = build_parser()
    args = parser.parse_intermixed_args(argv)
    try:
        marina = Marina.load(args.file)
    except (ValueError, OSError) as exc:
        parser.error(f'Hata: {_message(exc)}')
    if not args.command:
        run_interactive(marina, args.file)
        return
    command = args.command[0].lower()
    fields = fields_from_argv(args.command[1:])
    try:
        execute(marina, args.file, command, fields)
    except (ValueError, KeyError, OSError) as exc:
        parser.error(f'Hata: {_message(exc)}')


if __name__ == '__main__':
    main()
