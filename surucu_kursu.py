"""Command-line driving school manager backed by a SQLite file."""

import argparse
import sqlite3
from datetime import date

from store import Store

DEFAULT_DB = '/tmp/kurs.db'


def parse_date(text: str) -> date:
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f'invalid date {text}; expected YYYY-MM-DD'
        ) from None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='surucu_kursu.py', description='Driving school manager.'
    )
    parser.add_argument(
        '--db', default=DEFAULT_DB, help='path to the SQLite database file'
    )
    commands = parser.add_subparsers(dest='command', required=True)

    add_candidate = commands.add_parser(
        'add-candidate', aliases=['add_candidate'], help='register a candidate'
    )
    add_candidate.add_argument('name')
    add_candidate.add_argument('hours', type=int)

    add_instructor = commands.add_parser(
        'add-instructor', aliases=['add_instructor'], help='register an instructor'
    )
    add_instructor.add_argument('name')

    add_vehicle = commands.add_parser(
        'add-vehicle', aliases=['add_vehicle'], help='register a vehicle'
    )
    add_vehicle.add_argument('plate')

    schedule = commands.add_parser('schedule', help='schedule a lesson')
    schedule.add_argument('candidate_id', type=int)
    schedule.add_argument('instructor_id', type=int)
    schedule.add_argument('vehicle_id', type=int)
    schedule.add_argument('when', help='YYYY-MM-DD HH:MM')

    done = commands.add_parser('done', help='mark a lesson as done')
    done.add_argument('lesson_id', type=int)

    remaining = commands.add_parser('remaining', help='show remaining hours')
    remaining.add_argument('candidate_id', type=int)

    exam = commands.add_parser('exam', help='record an exam result')
    exam.add_argument('candidate_id', type=int)
    exam.add_argument('kind')
    exam.add_argument('result', choices=['pass', 'fail'])

    results = commands.add_parser('results', help='list exam results')
    results.add_argument('candidate_id', type=int)

    fee = commands.add_parser('fee', help='create installments for a fee')
    fee.add_argument('candidate_id', type=int)
    fee.add_argument('total', type=int)
    fee.add_argument('count', type=int)
    fee.add_argument('first_due', type=parse_date, help='YYYY-MM-DD')

    pay = commands.add_parser('pay', help='mark an installment as paid')
    pay.add_argument('installment_id', type=int)
    pay.add_argument('paid_on', type=parse_date, help='YYYY-MM-DD')

    overdue = commands.add_parser('overdue', help='list overdue installments')
    overdue.add_argument('on', type=parse_date, help='YYYY-MM-DD')

    commands.add_parser('list', help='list candidates, instructors and vehicles')
    return parser


def _error_text(error: Exception) -> str:
    if error.args:
        return str(error.args[0])
    return str(error)


def run_command(store: Store, args: argparse.Namespace) -> str:
    command = str(args.command).replace('_', '-')
    if command == 'add-candidate':
        candidate_id = store.add_candidate(args.name, args.hours)
        return f'added candidate {candidate_id}'
    if command == 'add-instructor':
        instructor_id = store.add_instructor(args.name)
        return f'added instructor {instructor_id}'
    if command == 'add-vehicle':
        vehicle_id = store.add_vehicle(args.plate)
        return f'added vehicle {vehicle_id}'
    if command == 'schedule':
        lesson_id = store.schedule_lesson(
            args.candidate_id, args.instructor_id, args.vehicle_id, args.when
        )
        return f'scheduled lesson {lesson_id}'
    if command == 'done':
        store.complete_lesson(args.lesson_id)
        return f'done lesson {args.lesson_id}'
    if command == 'remaining':
        hours = store.remaining_hours(args.candidate_id)
        return f'remaining: {hours}'
    if command == 'exam':
        passed = args.result == 'pass'
        exam_id = store.record_exam(args.candidate_id, args.kind, passed)
        return f'recorded exam {exam_id}'
    if command == 'results':
        lines = []
        for kind, passed in store.exam_results(args.candidate_id):
            status = 'passed' if passed else 'failed'
            lines.append(f'{kind}: {status}')
        return '\n'.join(lines) if lines else 'no exams recorded'
    if command == 'fee':
        ids = set(
            store.create_installments(
                args.candidate_id, args.total, args.count, args.first_due
            )
        )
        lines = []
        for installment_id, amount, due in store.installments_of(args.candidate_id):
            if installment_id in ids:
                lines.append(
                    f'installment {installment_id}: {amount} due {due.isoformat()}'
                )
        return '\n'.join(lines)
    if command == 'pay':
        store.pay_installment(args.installment_id, args.paid_on)
        return f'paid installment {args.installment_id}'
    if command == 'overdue':
        lines = []
        for candidate_id, installment_id, due, amount in store.overdue_installments(
            args.on
        ):
            lines.append(
                f'installment {installment_id} of candidate {candidate_id}: '
                f'{amount} due {due.isoformat()}'
            )
        return '\n'.join(lines) if lines else 'no overdue installments'
    if command == 'list':
        lines = []
        for candidate_id, name in store.list_candidates():
            lines.append(f'candidate {candidate_id}: {name}')
        for instructor_id, name in store.list_instructors():
            lines.append(f'instructor {instructor_id}: {name}')
        for vehicle_id, plate in store.list_vehicles():
            lines.append(f'vehicle {vehicle_id}: {plate}')
        return '\n'.join(lines) if lines else 'no records'
    raise ValueError(f'unknown command {command}')


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        store = Store(args.db)
    except sqlite3.Error as error:
        parser.error(f'cannot open database {args.db}: {error}')
    try:
        output = run_command(store, args)
    except (KeyError, ValueError, sqlite3.Error) as error:
        parser.error(f'refused: {_error_text(error)}')
    finally:
        store.close()
    print(output)


if __name__ == '__main__':
    main()
