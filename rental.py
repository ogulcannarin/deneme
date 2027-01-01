'Komut satırı arayüzü: tiyatro kostümü kiralama programı.'

import argparse
import sqlite3
from datetime import date

from costume_store import DEFAULT_DB, Store


def parse_day(text: str) -> date:
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError('Geçersiz tarih: ' + text + ' (YYYY-MM-DD biçiminde olmalı)')


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='rental.py', description='Tiyatro kostümü kiralama programı.')
    parser.add_argument('--db', default=DEFAULT_DB, help='veritabanı dosyası (varsayılan: kostum.db)')
    commands = parser.add_subparsers(dest='command', metavar='komut')

    add_costume = commands.add_parser('add-costume', help='kostüm ekle')
    add_costume.add_argument('size', help='kostüm bedeni')
    add_costume.add_argument('fee', type=float, help='günlük ücret')
    add_costume.add_argument('deposit', type=float, help='depozito')

    add_customer = commands.add_parser('add-customer', help='müşteri ekle')
    add_customer.add_argument('name', nargs='+', help='müşteri adı')

    reserve = commands.add_parser('reserve', help='kostümü tarih aralığı için ayır')
    reserve.add_argument('costume', type=int, help='kostüm no')
    reserve.add_argument('customer', type=int, help='müşteri no')
    reserve.add_argument('first', type=parse_day, help='ilk gün (YYYY-MM-DD)')
    reserve.add_argument('last', type=parse_day, help='son gün (YYYY-MM-DD)')

    due = commands.add_parser('due', help='son günü verilen gün olan iade bekleyen rezervasyonlar')
    due.add_argument('day', nargs='?', default=None, type=parse_day, help='gün (YYYY-MM-DD), verilmezse bugün')

    hand_over = commands.add_parser('hand-over', help='rezervasyonu teslim et')
    hand_over.add_argument('reservation', type=int, help='rezervasyon no')

    give_back = commands.add_parser('return', help='kostümü iade al')
    give_back.add_argument('reservation', type=int, help='rezervasyon no')
    give_back.add_argument('day', type=parse_day, help='iade günü (YYYY-MM-DD)')
    give_back.add_argument('--repair', type=float, default=None, help='hasar onarım ücreti')

    repair_start = commands.add_parser('repair-start', help='kostümü tamira gönder')
    repair_start.add_argument('costume', type=int, help='kostüm no')

    repair_end = commands.add_parser('repair-end', help='kostümün tamirini bitir')
    repair_end.add_argument('costume', type=int, help='kostüm no')

    commands.add_parser('list-costumes', help='kostümleri listele')
    return parser


def run_command(store: Store, args: argparse.Namespace) -> None:
    command = args.command
    if command == 'add-costume':
        costume_id = store.add_costume(args.size, args.fee, args.deposit)
        print(f'Kostüm kaydedildi: no {costume_id}, beden {args.size}, günlük ücret {float(args.fee)}, depozito {float(args.deposit)}')
    elif command == 'add-customer':
        name = ' '.join(args.name)
        customer_id = store.add_customer(name)
        saved_name = store.customer_name(customer_id)
        print(f'Müşteri kaydedildi: no {customer_id}, ad {saved_name}')
    elif command == 'reserve':
        reservation_id = store.reserve(args.costume, args.customer, args.first, args.last)
        info = store.reservation_info(reservation_id)
        name = info['customer_name']
        size = info['size']
        first = info['first_day']
        last = info['last_day']
        print(f'Rezervasyon oluşturuldu: no {reservation_id}, müşteri {name}, tarihler {first} - {last}, beden {size}')
    elif command == 'due':
        day = args.day if args.day is not None else date.today()
        print(f'Son günü {day} olan rezervasyonlar:')
        rows = store.due_on(day)
        if not rows:
            print('Bu tarihte dönmesi gereken kiralama yok.')
        for reservation_id, costume_id, name, last in rows:
            print(f'Rezervasyon {reservation_id}: kostüm {costume_id}, müşteri {name}, son gün {last}')
    elif command == 'hand-over':
        store.hand_over(args.reservation)
        info = store.reservation_info(args.reservation)
        name = info['customer_name']
        size = info['size']
        print(f'Teslim edildi: rezervasyon {args.reservation}, müşteri {name}, beden {size}')
    elif command == 'return':
        damaged = args.repair is not None
        repair_fee = args.repair if damaged else 0.0
        settlement = store.return_costume(args.reservation, args.day, damaged, repair_fee)
        late_fee = settlement['late_fee']
        repair = settlement['repair_fee']
        deposit = settlement['deposit']
        refund = settlement['refund']
        print(f'İade alındı: rezervasyon {args.reservation}')
        print(f'Gecikme ücreti: {late_fee}')
        print(f'Onarım ücreti: {repair}')
        print(f'Depozito: {deposit}')
        if refund < 0:
            owed = -refund
            print(f'İade: {refund} (müşteri {owed} borçlu)')
        else:
            print(f'İade: {refund}')
    elif command == 'repair-start':
        store.send_to_repair(args.costume)
        print(f'Tamirde: kostüm {args.costume}')
        for reservation_id, name, first, last in store.open_reservations(args.costume):
            print(f'Çakışan rezervasyon {reservation_id}: müşteri {name}, tarihler {first} - {last}')
    elif command == 'repair-end':
        store.finish_repair(args.costume)
        print(f'Tamir tamamlandı: kostüm {args.costume}')
    elif command == 'list-costumes':
        rows = store.list_costumes()
        if not rows:
            print('Kayıtlı kostüm yok.')
        for costume_id, size, fee, deposit, in_repair, out in rows:
            if in_repair:
                status = 'Tamirde'
            elif out:
                status = 'Teslimde'
            else:
                status = 'Hazır'
            print(f'Kostüm {costume_id}: beden {size}, günlük ücret {fee}, depozito {deposit}, durum {status}')
    else:
        raise ValueError('Bilinmeyen komut.')


def error_text(error: Exception) -> str:
    if error.args:
        return str(error.args[0])
    return 'Bilinmeyen hata.'


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.command is None:
        parser.error('Bir komut belirtilmeli. Örnek: python rental.py list-costumes')
    try:
        store = Store(args.db)
    except sqlite3.Error as error:
        parser.error('Veritabanı açılamadı: ' + str(error))
    try:
        run_command(store, args)
    except (ValueError, KeyError) as error:
        parser.error(error_text(error))
    finally:
        store.close()


if __name__ == '__main__':
    main()
