import calendar
import os
import sqlite3
import datetime as dt
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Optional

SCHEMA = (
    'CREATE TABLE IF NOT EXISTS animals (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, species TEXT NOT NULL, birth_date TEXT NOT NULL, owner TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS vaccinations (id INTEGER PRIMARY KEY AUTOINCREMENT, animal_id INTEGER NOT NULL REFERENCES animals (id), vaccine TEXT NOT NULL, given_on TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS exams (id INTEGER PRIMARY KEY AUTOINCREMENT, animal_id INTEGER NOT NULL REFERENCES animals (id), exam_date TEXT NOT NULL, note TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS appointments (id INTEGER PRIMARY KEY AUTOINCREMENT, vet TEXT NOT NULL, start_at TEXT NOT NULL, minutes INTEGER NOT NULL, animal_id INTEGER REFERENCES animals (id))',
)


# One age band of the clinic interval table: from min_months upward.
@dataclass(frozen=True)
class IntervalBand:
    min_months: int
    interval_months: int


def _as_int(value: Any, field: str) -> int:
    """Return value if it is a real int (not bool); otherwise raise ValueError naming the field."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f'{field} must be an integer, got {value!r}')
    return value


def _parse_field(text: str, field: str, line_no: int) -> int:
    """Parse one numeric field of an intervals.txt line; raise ValueError with the line number on failure."""
    try:
        return int(text)
    except ValueError:
        raise ValueError(f'intervals line {line_no}: {field} is not an integer: {text!r}') from None


def _load_table(source: Any) -> dict[str, list[IntervalBand]]:
    """Build the species -> sorted age bands table from a file path, a species mapping, or a sequence of rows.

    Accepted forms: a path to intervals.txt; a mapping {species: [(min_months, interval_months), ...]},
    {species: {min_months: interval_months}}, or {species: interval_months}; or a sequence of
    (species, min_months, interval_months) rows. All forms are normalised into the same rows and validated alike.
    """
    rows: list[tuple[Any, Any, Any]] = []
    if isinstance(source, (str, os.PathLike)):
        with open(source, encoding='utf-8') as handle:
            text_lines = handle.read().splitlines()
        for line_no, raw in enumerate(text_lines, start=1):
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            fields = line.split()
            if len(fields) != 3:
                raise ValueError(f'intervals line {line_no}: expected 3 fields, got {len(fields)}')
            low = _parse_field(fields[1], 'min age', line_no)
            interval = _parse_field(fields[2], 'interval', line_no)
            rows.append((fields[0], low, interval))
    elif isinstance(source, Mapping):
        for species, spec in source.items():
            if not isinstance(species, str) or not species.strip():
                raise ValueError('interval species must be a non-empty text')
            if isinstance(spec, Mapping):
                pairs: list[Any] = list(spec.items())
            elif isinstance(spec, int) and not isinstance(spec, bool):
                pairs = [(0, spec)]
            else:
                try:
                    pairs = list(spec)
                except TypeError:
                    raise ValueError(
                        f'interval for {species!r} must be a list of (min_months, interval_months) pairs'
                    ) from None
            for pair in pairs:
                if not isinstance(pair, (tuple, list)) or len(pair) != 2:
                    raise ValueError(f'interval row for {species!r}: expected (min_months, interval_months)')
                rows.append((species, pair[0], pair[1]))
    else:
        try:
            items = list(source)
        except TypeError:
            raise ValueError('intervals must be a file path, a mapping, or a sequence of rows') from None
        for index, item in enumerate(items, start=1):
            if not isinstance(item, (tuple, list)) or len(item) != 3:
                raise ValueError(f'interval row {index}: expected (species, min_months, interval_months)')
            rows.append((item[0], item[1], item[2]))

    table: dict[str, list[IntervalBand]] = {}
    for species, low, interval in rows:
        if not isinstance(species, str) or not species.strip():
            raise ValueError('interval species must be a non-empty text')
        low_value = _as_int(low, 'min age')
        interval_value = _as_int(interval, 'interval')
        if low_value < 0 or interval_value < 0:
            raise ValueError(f'interval row for {species!r} has a negative value')
        key = species.strip().lower()
        table.setdefault(key, []).append(IntervalBand(low_value, interval_value))
    if not table:
        raise ValueError('interval table has no rows')
    for key, bands in table.items():
        bands.sort(key=lambda band: band.min_months)
        mins = [band.min_months for band in bands]
        if len(set(mins)) != len(mins):
            raise ValueError(f'duplicate age band for species {key!r}')
    return table


def _add_months(start: dt.date, months: int) -> dt.date:
    """Add whole months to a date, clamping the day to the last day of the target month."""
    index = start.year * 12 + (start.month - 1) + months
    year, month_index = divmod(index, 12)
    month = month_index + 1
    last_day = calendar.monthrange(year, month)[1]
    return dt.date(year, month, min(start.day, last_day))


def _full_months(birth: dt.date, on: dt.date) -> int:
    """Return the number of complete months from birth to the given date."""
    months = (on.year - birth.year) * 12 + (on.month - birth.month)
    while months > 0 and _add_months(birth, months) > on:
        months -= 1
    return months


def _text(value: Any, field: str) -> str:
    """Return the stripped text value, or raise ValueError if it is not a non-empty string."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{field} must be a non-empty text')
    return value.strip()


def _to_date(value: Any, field: str) -> dt.date:
    """Convert a date, datetime, or ISO text into a date; raise ValueError otherwise."""
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value.strip())
        except ValueError:
            pass
    raise ValueError(f'{field} is not a valid date: {value!r}')


def _to_datetime(value: Any) -> dt.datetime:
    """Convert an ISO text or naive datetime into a naive datetime; raise ValueError otherwise."""
    if isinstance(value, str):
        try:
            parsed = dt.datetime.fromisoformat(value.strip())
        except ValueError:
            raise ValueError(f'start is not a valid date and time: {value!r}') from None
    elif isinstance(value, dt.datetime):
        parsed = value
    else:
        raise ValueError('start must be a date and time')
    if parsed.tzinfo is not None:
        raise ValueError('start must be a naive local date and time')
    return parsed


class Clinic:
    """Veterinary clinic store backed by SQLite: animals, vaccinations, exams and appointments."""

    def __init__(self, intervals: Any, db_path: Any = ':memory:') -> None:
        """Load the interval table (path, mapping, or rows) and open or create the database at db_path."""
        self._bands = _load_table(intervals)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        for statement in SCHEMA:
            self._conn.execute(statement)
        self._conn.commit()

    def close(self) -> None:
        """Close the database connection."""
        self._conn.close()

    def species(self) -> list[str]:
        """Return the sorted list of species that have interval bands."""
        return sorted(self._bands)

    def _animal_row(self, animal_id: Any) -> tuple[Any, ...]:
        """Fetch an animal row (id, name, species, birth_date, owner) or raise ValueError if unknown."""
        number = _as_int(animal_id, 'animal id')
        row = self._conn.execute(
            'SELECT id, name, species, birth_date, owner FROM animals WHERE id = ?',
            (number,),
        ).fetchone()
        if row is None:
            raise ValueError(f'unknown animal id: {number}')
        return tuple(row)

    def _governing_vaccine(self, animal_id: int) -> Optional[tuple[str, dt.date]]:
        """Return the latest-dated vaccination (name, date) for an animal, or None if none recorded."""
        row = self._conn.execute(
            'SELECT vaccine, given_on FROM vaccinations WHERE animal_id = ? ORDER BY given_on DESC, id DESC LIMIT 1',
            (animal_id,),
        ).fetchone()
        if row is None:
            return None
        return (row[0], dt.date.fromisoformat(row[1]))

    def _next_date(self, species: str, birth: dt.date, given: dt.date) -> dt.date:
        """Compute the next due date from the band matching the age in full months on the given date."""
        age = _full_months(birth, given)
        chosen: Optional[IntervalBand] = None
        for band in self._bands.get(species, []):
            if band.min_months <= age:
                chosen = band
            else:
                break
        if chosen is None:
            raise ValueError(f'no interval band for {species} at age {age} months')
        return _add_months(given, chosen.interval_months)

    def add_animal(self, name: Any, species: Any, birth_date: Any, owner: Any) -> int:
        """Store a new animal and return its distinct integer id."""
        clean_name = _text(name, 'name')
        clean_owner = _text(owner, 'owner')
        key = _text(species, 'species').lower()
        if key not in self._bands:
            raise ValueError(f'unknown species: {species}')
        birth = _to_date(birth_date, 'birth date')
        cursor = self._conn.execute(
            'INSERT INTO animals (name, species, birth_date, owner) VALUES (?, ?, ?, ?)',
            (clean_name, key, birth.isoformat(), clean_owner),
        )
        self._conn.commit()
        return int(cursor.lastrowid)

    def record_vaccine(self, animal_id: Any, vaccine: Any, date: Any) -> int:
        """Record a vaccination for an animal on a date not before its birth date; return the record id."""
        row = self._animal_row(animal_id)
        clean_vaccine = _text(vaccine, 'vaccine')
        given = _to_date(date, 'vaccination date')
        if given < dt.date.fromisoformat(row[3]):
            raise ValueError('vaccination date is before the birth date')
        cursor = self._conn.execute(
            'INSERT INTO vaccinations (animal_id, vaccine, given_on) VALUES (?, ?, ?)',
            (row[0], clean_vaccine, given.isoformat()),
        )
        self._conn.commit()
        return int(cursor.lastrowid)

    def record_exam(self, animal_id: Any, exam_date: Any, note: Any) -> int:
        """Record an exam for an animal on a date not before its birth date; return the record id."""
        row = self._animal_row(animal_id)
        clean_note = _text(note, 'note')
        day = _to_date(exam_date, 'exam date')
        if day < dt.date.fromisoformat(row[3]):
            raise ValueError('exam date is before the birth date')
        cursor = self._conn.execute(
            'INSERT INTO exams (animal_id, exam_date, note) VALUES (?, ?, ?)',
            (row[0], day.isoformat(), clean_note),
        )
        self._conn.commit()
        return int(cursor.lastrowid)

    def next_vaccine_date(self, animal_id: Any) -> Optional[dt.date]:
        """Return the next vaccination date from the latest vaccination, or None if none is recorded."""
        row = self._animal_row(animal_id)
        governing = self._governing_vaccine(row[0])
        if governing is None:
            return None
        return self._next_date(row[2], dt.date.fromisoformat(row[3]), governing[1])

    def vaccinations(self, animal_id: Any) -> list[tuple[str, dt.date]]:
        """Return the animal's vaccinations as (vaccine, date) pairs in date order."""
        row = self._animal_row(animal_id)
        rows = self._conn.execute(
            'SELECT vaccine, given_on FROM vaccinations WHERE animal_id = ? ORDER BY given_on, id',
            (row[0],),
        ).fetchall()
        return [(item[0], dt.date.fromisoformat(item[1])) for item in rows]

    def exams(self, animal_id: Any) -> list[tuple[dt.date, str]]:
        """Return the animal's exams as (date, note) pairs in date order."""
        row = self._animal_row(animal_id)
        rows = self._conn.execute(
            'SELECT exam_date, note FROM exams WHERE animal_id = ? ORDER BY exam_date, id',
            (row[0],),
        ).fetchall()
        return [(dt.date.fromisoformat(item[0]), item[1]) for item in rows]

    def overdue(self, today: Any) -> list[tuple[str, str, str, dt.date]]:
        """Return (name, owner, vaccine, due date) for animals whose next due date is before the reference date, by id."""
        reference = _to_date(today, 'reference date')
        result: list[tuple[str, str, str, dt.date]] = []
        animals = self._conn.execute(
            'SELECT id, name, species, birth_date, owner FROM animals ORDER BY id',
        ).fetchall()
        for row in animals:
            governing = self._governing_vaccine(row[0])
            if governing is None:
                continue
            due = self._next_date(row[2], dt.date.fromisoformat(row[3]), governing[1])
            if due < reference:
                result.append((row[1], row[4], governing[0], due))
        return result

    def book(self, vet: Any, start: Any, minutes: Any, animal_id: Any = None) -> int:
        """Book a half-open time range for a vet; raise ValueError on invalid input or an overlap with the same vet."""
        clean_vet = _text(vet, 'vet')
        begin = _to_datetime(start)
        duration = _as_int(minutes, 'minutes')
        if duration <= 0:
            raise ValueError('minutes must be positive')
        link: Optional[int] = None
        if animal_id is not None:
            link = int(self._animal_row(animal_id)[0])
        end = begin + dt.timedelta(minutes=duration)
        existing = self._conn.execute(
            'SELECT start_at, minutes FROM appointments WHERE vet = ?',
            (clean_vet,),
        ).fetchall()
        for other_start, other_minutes in existing:
            other_begin = dt.datetime.fromisoformat(other_start)
            other_end = other_begin + dt.timedelta(minutes=other_minutes)
            if begin < other_end and other_begin < end:
                raise ValueError('appointment overlaps an existing appointment of this vet')
        cursor = self._conn.execute(
            'INSERT INTO appointments (vet, start_at, minutes, animal_id) VALUES (?, ?, ?, ?)',
            (clean_vet, begin.isoformat(), duration, link),
        )
        self._conn.commit()
        return int(cursor.lastrowid)
