'''Smart vehicle inventory domain, persistence, valuation and service layer.

Layers in this module:
  * domain constants and pure validation helpers,
  * pure deterministic valuation and similarity helpers,
  * VehicleRepository: sqlite3 access with parameterised SQL only,
  * VehicleService: all business rules (validation, price history,
    soft delete, restore, valuation, comparison and similarity search).
'''

import re
import sqlite3
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any, Callable, Dict, List, Optional, Tuple

FIELD_ORDER = ('brand', 'model', 'year', 'mileage_km', 'fuel_type', 'transmission', 'body_type', 'price')
FUEL_TYPES = frozenset(('petrol', 'diesel', 'lpg', 'hybrid', 'electric'))
TRANSMISSIONS = frozenset(('manual', 'automatic'))
BODY_TYPES = frozenset(('sedan', 'hatchback', 'suv', 'coupe', 'station_wagon', 'minivan'))
ENUM_VALUES = {'fuel_type': FUEL_TYPES, 'transmission': TRANSMISSIONS, 'body_type': BODY_TYPES}
MIN_YEAR = 1886
MAX_YEAR_OFFSET = 1
DEFAULT_LIST_LIMIT = 100
DEFAULT_SIMILAR_LIMIT = 5
MIN_COMPARE_IDS = 2
MAX_COMPARE_IDS = 5
CENT = Decimal('0.01')
MEMORY_DB = ':memory:'
PRICE_TEXT_PATTERN = re.compile(r'[+-]?[0-9]+(\.[0-9]+)?')

FUEL_MULTIPLIERS = {
    'petrol': Decimal('1.00'),
    'diesel': Decimal('1.03'),
    'lpg': Decimal('0.95'),
    'hybrid': Decimal('1.08'),
    'electric': Decimal('1.10'),
}
TRANSMISSION_MULTIPLIERS = {'manual': Decimal('0.95'), 'automatic': Decimal('1.00')}
AGE_RATE = Decimal('0.05')
KM_HALF_SCALE = Decimal('200000')

SIMILARITY_BRAND_WEIGHT = 100.0
SIMILARITY_BODY_WEIGHT = 50.0
SIMILARITY_FUEL_WEIGHT = 50.0
SIMILARITY_TRANSMISSION_WEIGHT = 30.0
SIMILARITY_YEAR_WEIGHT = 2.0
SIMILARITY_KM_DIVISOR = 1000.0

CREATE_VEHICLES_SQL = '''CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    brand TEXT NOT NULL,
    model TEXT NOT NULL,
    year INTEGER NOT NULL,
    mileage_km INTEGER NOT NULL CHECK (mileage_km >= 0),
    fuel_type TEXT NOT NULL,
    transmission TEXT NOT NULL,
    body_type TEXT NOT NULL,
    price TEXT NOT NULL,
    deleted INTEGER NOT NULL DEFAULT 0
)'''
CREATE_PRICE_HISTORY_SQL = '''CREATE TABLE IF NOT EXISTS price_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER NOT NULL REFERENCES vehicles (id),
    price TEXT NOT NULL,
    changed_at TEXT NOT NULL
)'''
CREATE_PRICE_INDEX_SQL = 'CREATE INDEX IF NOT EXISTS idx_price_history_vehicle ON price_history (vehicle_id)'


def _is_int(value: Any) -> bool:
    '''Return True for real integers, rejecting bool.'''
    return isinstance(value, int) and not isinstance(value, bool)


def calendar_year() -> int:
    '''Return the current UTC calendar year.'''
    return datetime.now(timezone.utc).year


def _utc_now_iso() -> str:
    '''Return the current UTC time as ISO-8601 text.'''
    return datetime.now(timezone.utc).isoformat()


def validate_text(field: str, value: Any) -> str:
    '''Validate a non-empty text field and return it stripped.'''
    if not isinstance(value, str):
        raise ValueError(field + ' must be a string')
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(field + ' must not be empty')
    return cleaned


def validate_year(value: Any, reference_year: int) -> int:
    '''Validate the production year against 1886 and the next calendar year.'''
    if not _is_int(value):
        raise ValueError('year must be an integer')
    upper = reference_year + MAX_YEAR_OFFSET
    if value < MIN_YEAR or value > upper:
        raise ValueError('year must be between ' + str(MIN_YEAR) + ' and ' + str(upper))
    return value


def validate_mileage(value: Any) -> int:
    '''Validate kilometres as a non-negative integer.'''
    if not _is_int(value):
        raise ValueError('mileage_km must be an integer')
    if value < 0:
        raise ValueError('mileage_km must not be negative')
    return value


def validate_enum(field: str, value: Any) -> str:
    '''Validate an enumerated field against its allowed lowercase values.'''
    allowed = ENUM_VALUES[field]
    if not isinstance(value, str) or value not in allowed:
        raise ValueError(field + ' must be one of: ' + ', '.join(sorted(allowed)))
    return value


def validate_price(value: Any) -> Decimal:
    '''Validate a price: Decimal or int, positive, at most 2 decimals. Floats are rejected.'''
    if isinstance(value, float):
        raise ValueError('price must be a Decimal or integer; floats are not accepted')
    if _is_int(value):
        amount = Decimal(value)
    elif isinstance(value, Decimal):
        amount = value
    else:
        raise ValueError('price must be a number')
    if not amount.is_finite():
        raise ValueError('price must be a finite number')
    try:
        quantized = amount.quantize(CENT)
    except InvalidOperation as exc:
        raise ValueError('price has too many digits') from exc
    if quantized != amount:
        raise ValueError('price must have at most 2 decimal places')
    if quantized <= 0:
        raise ValueError('price must be greater than zero')
    return quantized


def _normalize_price_bound(name: str, value: Any) -> Optional[Decimal]:
    '''Normalize an optional list price bound to a non-negative finite Decimal.

    None means no bound. Accepts Decimal, int and plain decimal text. Rejects bool,
    float, non-numeric or non-finite text, and negative values.
    '''
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError(name + ' must not be a boolean')
    if isinstance(value, float):
        raise ValueError(name + ' must be a Decimal, integer or numeric text; floats are not accepted')
    if _is_int(value):
        amount = Decimal(value)
    elif isinstance(value, Decimal):
        amount = value
    elif isinstance(value, str):
        text = value.strip()
        if not PRICE_TEXT_PATTERN.fullmatch(text):
            raise ValueError(name + ' must be a numeric text such as 1500.50')
        amount = Decimal(text)
    else:
        raise ValueError(name + ' must be a Decimal, integer or numeric text')
    if not amount.is_finite():
        raise ValueError(name + ' must be a finite number')
    if amount < 0:
        raise ValueError(name + ' must not be negative')
    return amount


def _parse_sort(sort: Any) -> Optional[Tuple[str, bool]]:
    '''Parse an optional sort value into (field, descending). None means no sort.'''
    if sort is None:
        return None
    if not isinstance(sort, str):
        raise ValueError('sort must be a string')
    descending = sort.startswith('-')
    field = sort[1:] if descending else sort
    if field not in SORT_KEYS:
        raise ValueError('sort must be one of price, year, mileage_km, optionally prefixed with a minus sign')
    return field, descending


def _ensure_mapping(data: Any) -> Mapping:
    '''Ensure the payload is a mapping.'''
    if not isinstance(data, Mapping):
        raise ValueError('vehicle data must be a JSON object')
    return data


def _check_keys(data: Mapping, required: bool) -> None:
    '''Reject unknown keys and, when required, missing keys.'''
    unknown = sorted(str(key) for key in data if key not in FIELD_ORDER)
    if unknown:
        raise ValueError('unknown fields: ' + ', '.join(unknown))
    if required:
        missing = [field for field in FIELD_ORDER if field not in data]
        if missing:
            raise ValueError('missing fields: ' + ', '.join(missing))


def validate_vehicle(data: Any, reference_year: int) -> Dict[str, Any]:
    '''Validate a complete vehicle record and return a clean copy.'''
    mapping = _ensure_mapping(data)
    _check_keys(mapping, required=True)
    return {
        'brand': validate_text('brand', mapping['brand']),
        'model': validate_text('model', mapping['model']),
        'year': validate_year(mapping['year'], reference_year),
        'mileage_km': validate_mileage(mapping['mileage_km']),
        'fuel_type': validate_enum('fuel_type', mapping['fuel_type']),
        'transmission': validate_enum('transmission', mapping['transmission']),
        'body_type': validate_enum('body_type', mapping['body_type']),
        'price': validate_price(mapping['price']),
    }


def compute_value(price: Decimal, year: int, mileage_km: int, fuel_type: str,
                  transmission: str, reference_year: int) -> Decimal:
    '''Deterministic fixed-coefficient valuation.

    base = stored price; age factor = 1 / (1 + 0.05 * age); mileage factor =
    1 / (1 + km / 200000); fuel and transmission multipliers from fixed tables.
    Age is clamped to zero for years at or after the reference year. The result
    is never negative and is rounded half-up to 2 decimals.
    '''
    age = max(0, reference_year - year)
    age_factor = Decimal(1) / (Decimal(1) + AGE_RATE * Decimal(age))
    km_factor = Decimal(1) / (Decimal(1) + Decimal(mileage_km) / KM_HALF_SCALE)
    raw = (price * age_factor * km_factor
           * FUEL_MULTIPLIERS[fuel_type]
           * TRANSMISSION_MULTIPLIERS[transmission])
    return max(Decimal('0'), raw).quantize(CENT, rounding=ROUND_HALF_UP)


def similarity_distance(base: Mapping, other: Mapping) -> float:
    '''Weighted distance between two vehicle records; smaller means more similar.'''
    distance = 0.0
    if base['brand'] != other['brand']:
        distance += SIMILARITY_BRAND_WEIGHT
    if base['body_type'] != other['body_type']:
        distance += SIMILARITY_BODY_WEIGHT
    if base['fuel_type'] != other['fuel_type']:
        distance += SIMILARITY_FUEL_WEIGHT
    if base['transmission'] != other['transmission']:
        distance += SIMILARITY_TRANSMISSION_WEIGHT
    distance += SIMILARITY_YEAR_WEIGHT * abs(base['year'] - other['year'])
    distance += abs(base['mileage_km'] - other['mileage_km']) / SIMILARITY_KM_DIVISOR
    return distance


def _record_from_row(row: sqlite3.Row) -> Dict[str, Any]:
    '''Convert a vehicles row to a domain record (without id).'''
    return {
        'brand': row['brand'],
        'model': row['model'],
        'year': int(row['year']),
        'mileage_km': int(row['mileage_km']),
        'fuel_type': row['fuel_type'],
        'transmission': row['transmission'],
        'body_type': row['body_type'],
        'price': Decimal(row['price']),
    }


def _view_from_row(row: sqlite3.Row) -> Dict[str, Any]:
    '''Convert a vehicles row to a public view including id.'''
    view: Dict[str, Any] = {'id': int(row['id'])}
    view.update(_record_from_row(row))
    return view


SORT_KEYS: Dict[str, Callable[[sqlite3.Row], Any]] = {
    'price': lambda row: Decimal(row['price']),
    'year': lambda row: int(row['year']),
    'mileage_km': lambda row: int(row['mileage_km']),
}


class VehicleRepository:
    '''SQLite persistence. Holds no business rules; all SQL is parameterised.'''

    def __init__(self, db_path: str) -> None:
        if not isinstance(db_path, str) or not db_path.strip():
            raise ValueError('db_path must be a non-empty string')
        try:
            conn = sqlite3.connect(db_path, check_same_thread=False, isolation_level=None)
        except sqlite3.Error as exc:
            raise ValueError('cannot open SQLite database: ' + str(exc)) from exc
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA foreign_keys = ON')
        conn.execute(CREATE_VEHICLES_SQL)
        conn.execute(CREATE_PRICE_HISTORY_SQL)
        conn.execute(CREATE_PRICE_INDEX_SQL)
        self._conn = conn

    def close(self) -> None:
        '''Close the underlying connection.'''
        self._conn.close()

    def begin(self) -> None:
        '''Start a write transaction.'''
        self._conn.execute('BEGIN')

    def commit(self) -> None:
        '''Commit the current transaction.'''
        self._conn.execute('COMMIT')

    def rollback(self) -> None:
        '''Roll back the current transaction.'''
        self._conn.execute('ROLLBACK')

    @staticmethod
    def _vehicle_params(rec: Mapping) -> tuple:
        return (
            rec['brand'], rec['model'], rec['year'], rec['mileage_km'],
            rec['fuel_type'], rec['transmission'], rec['body_type'], str(rec['price']),
        )

    def insert_vehicle(self, rec: Mapping) -> int:
        '''Insert a vehicle and return its new id.'''
        cursor = self._conn.execute(
            'INSERT INTO vehicles (brand, model, year, mileage_km, fuel_type, '
            'transmission, body_type, price, deleted) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)',
            self._vehicle_params(rec),
        )
        return int(cursor.lastrowid)

    def update_vehicle(self, vehicle_id: int, rec: Mapping) -> int:
        '''Update an active vehicle; return the number of affected rows.'''
        cursor = self._conn.execute(
            'UPDATE vehicles SET brand = ?, model = ?, year = ?, mileage_km = ?, '
            'fuel_type = ?, transmission = ?, body_type = ?, price = ? '
            'WHERE id = ? AND deleted = 0',
            self._vehicle_params(rec) + (vehicle_id,),
        )
        return cursor.rowcount

    def mark_deleted(self, vehicle_id: int) -> int:
        '''Soft delete an active vehicle; return the number of affected rows.'''
        cursor = self._conn.execute(
            'UPDATE vehicles SET deleted = 1 WHERE id = ? AND deleted = 0',
            (vehicle_id,),
        )
        return cursor.rowcount

    def restore_vehicle(self, vehicle_id: int) -> int:
        '''Clear the soft-delete marker of a deleted vehicle; return the number of affected rows.'''
        cursor = self._conn.execute(
            'UPDATE vehicles SET deleted = 0 WHERE id = ? AND deleted = 1',
            (vehicle_id,),
        )
        return cursor.rowcount

    def insert_price(self, vehicle_id: int, price: Decimal, changed_at: str) -> None:
        '''Append a price history entry.'''
        self._conn.execute(
            'INSERT INTO price_history (vehicle_id, price, changed_at) VALUES (?, ?, ?)',
            (vehicle_id, str(price), changed_at),
        )

    def fetch_vehicle(self, vehicle_id: int, include_deleted: bool = False) -> Optional[sqlite3.Row]:
        '''Fetch one vehicle row; soft-deleted rows are hidden unless requested.'''
        sql = 'SELECT * FROM vehicles WHERE id = ?'
        if not include_deleted:
            sql += ' AND deleted = 0'
        return self._conn.execute(sql, (vehicle_id,)).fetchone()

    def search_vehicles(self, filters: Mapping, limit: Optional[int], offset: int) -> List[sqlite3.Row]:
        '''Return active vehicles matching exact-match filters, ordered by id.

        Column names come only from the internal literal filter keys; values are bound parameters.
        When limit is None no LIMIT clause is applied and offset is ignored.
        '''
        conditions = ['deleted = 0']
        params: List[Any] = []
        for column in sorted(filters):
            conditions.append(column + ' = ?')
            params.append(filters[column])
        sql = 'SELECT * FROM vehicles WHERE ' + ' AND '.join(conditions) + ' ORDER BY id'
        if limit is not None:
            sql += ' LIMIT ? OFFSET ?'
            params.extend([limit, offset])
        return self._conn.execute(sql, params).fetchall()

    def fetch_active_rows(self) -> List[sqlite3.Row]:
        '''Return all active vehicles ordered by id.'''
        return self._conn.execute('SELECT * FROM vehicles WHERE deleted = 0 ORDER BY id').fetchall()

    def fetch_price_history(self, vehicle_id: int) -> List[sqlite3.Row]:
        '''Return price history rows for a vehicle in insertion (chronological) order.'''
        return self._conn.execute(
            'SELECT price, changed_at FROM price_history WHERE vehicle_id = ? ORDER BY id',
            (vehicle_id,),
        ).fetchall()


class VehicleService:
    '''Business rules for the vehicle inventory.'''

    def __init__(self, db_path: str) -> None:
        self._repo = VehicleRepository(db_path)

    def close(self) -> None:
        '''Release the database connection.'''
        self._repo.close()

    def _active_row(self, vehicle_id: Any) -> sqlite3.Row:
        '''Return the active row for an id or raise LookupError.'''
        if not _is_int(vehicle_id):
            raise LookupError('vehicle ' + repr(vehicle_id) + ' not found')
        row = self._repo.fetch_vehicle(vehicle_id)
        if row is None:
            raise LookupError('vehicle ' + str(vehicle_id) + ' not found')
        return row

    def create(self, data: Mapping) -> Dict[str, Any]:
        '''Validate and store a new vehicle; records the first price history entry.'''
        clean = validate_vehicle(data, calendar_year())
        now = _utc_now_iso()
        self._repo.begin()
        try:
            vehicle_id = self._repo.insert_vehicle(clean)
            self._repo.insert_price(vehicle_id, clean['price'], now)
            self._repo.commit()
        except Exception:
            self._repo.rollback()
            raise
        return _view_from_row(self._active_row(vehicle_id))

    def get(self, vehicle_id: int) -> Dict[str, Any]:
        '''Return one active vehicle.'''
        return _view_from_row(self._active_row(vehicle_id))

    def list_vehicles(self, *, brand: Optional[str] = None, fuel_type: Optional[str] = None,
                      body_type: Optional[str] = None, limit: int = DEFAULT_LIST_LIMIT,
                      offset: int = 0, transmission: Optional[str] = None,
                      min_price: Any = None, max_price: Any = None,
                      sort: Optional[str] = None) -> List[Dict[str, Any]]:
        '''List active vehicles with exact-match filters, an optional inclusive price range,
        an optional sort and limit/offset paging.

        Filters and price bounds are applied first, then the optional sort, then limit/offset.
        Without sort the result is ordered by id. Sort values are price, year or mileage_km,
        optionally prefixed with a minus sign for descending order. Ties keep id ascending order.
        '''
        if not _is_int(limit) or limit < 0:
            raise ValueError('limit must be a non-negative integer')
        if not _is_int(offset) or offset < 0:
            raise ValueError('offset must be a non-negative integer')
        sort_spec = _parse_sort(sort)
        low = _normalize_price_bound('min_price', min_price)
        high = _normalize_price_bound('max_price', max_price)
        if low is not None and high is not None and low > high:
            raise ValueError('min_price must not be greater than max_price')
        filters: Dict[str, str] = {}
        if brand is not None:
            filters['brand'] = validate_text('brand', brand)
        if fuel_type is not None:
            filters['fuel_type'] = validate_enum('fuel_type', fuel_type)
        if body_type is not None:
            filters['body_type'] = validate_enum('body_type', body_type)
        if transmission is not None:
            filters['transmission'] = validate_enum('transmission', transmission)
        if low is None and high is None and sort_spec is None:
            rows = self._repo.search_vehicles(filters, limit, offset)
            return [_view_from_row(row) for row in rows]
        matching = self._repo.search_vehicles(filters, None, 0)
        selected = []
        for row in matching:
            price = Decimal(row['price'])
            if low is not None and price < low:
                continue
            if high is not None and price > high:
                continue
            selected.append(row)
        if sort_spec is not None:
            field, descending = sort_spec
            key_func = SORT_KEYS[field]
            selected.sort(key=key_func, reverse=descending)
        page = selected[offset:offset + limit]
        return [_view_from_row(row) for row in page]

    def summary(self) -> Dict[str, Any]:
        '''Summarise active vehicles: count, exact average price (None when empty) and counts per brand.'''
        rows = self._repo.fetch_active_rows()
        by_brand: Dict[str, int] = {}
        total = Decimal(0)
        for row in rows:
            total += Decimal(row['price'])
            brand = row['brand']
            by_brand[brand] = by_brand.get(brand, 0) + 1
        count = len(rows)
        average: Optional[Decimal] = None if count == 0 else total / count
        return {'count': count, 'average_price': average, 'by_brand': by_brand}

    def restore(self, vehicle_id: Any) -> Dict[str, Any]:
        '''Restore a soft-deleted vehicle. Price history is left untouched.

        Raises LookupError for unknown, active or non-integer ids.
        '''
        if not _is_int(vehicle_id):
            raise LookupError('vehicle ' + repr(vehicle_id) + ' not found')
        row = self._repo.fetch_vehicle(vehicle_id, include_deleted=True)
        if row is None or int(row['deleted']) == 0:
            raise LookupError('vehicle ' + str(vehicle_id) + ' is not deleted or does not exist')
        self._repo.begin()
        try:
            if self._repo.restore_vehicle(vehicle_id) != 1:
                raise LookupError('vehicle ' + str(vehicle_id) + ' is not deleted or does not exist')
            self._repo.commit()
        except Exception:
            self._repo.rollback()
            raise
        return self.get(vehicle_id)

    def update(self, vehicle_id: int, data: Mapping) -> Dict[str, Any]:
        '''Partially update an active vehicle; only supplied keys change.

        The merged record is fully validated before any write. A price change adds a history entry.
        '''
        current_row = self._active_row(vehicle_id)
        vid = int(current_row['id'])
        partial = _ensure_mapping(data)
        _check_keys(partial, required=False)
        current = _record_from_row(current_row)
        merged = dict(current)
        merged.update(partial)
        clean = validate_vehicle(merged, calendar_year())
        now = _utc_now_iso()
        self._repo.begin()
        try:
            if self._repo.update_vehicle(vid, clean) != 1:
                raise LookupError('vehicle ' + str(vid) + ' not found')
            if clean['price'] != current['price']:
                self._repo.insert_price(vid, clean['price'], now)
            self._repo.commit()
        except Exception:
            self._repo.rollback()
            raise
        return _view_from_row(self._active_row(vid))

    def delete(self, vehicle_id: int) -> None:
        '''Soft delete a vehicle; its price history is retained.'''
        vid = int(self._active_row(vehicle_id)['id'])
        self._repo.begin()
        try:
            if self._repo.mark_deleted(vid) != 1:
                raise LookupError('vehicle ' + str(vid) + ' not found')
            self._repo.commit()
        except Exception:
            self._repo.rollback()
            raise

    def price_history(self, vehicle_id: int) -> List[Dict[str, Any]]:
        '''Return chronological price history, including for soft-deleted vehicles.'''
        if not _is_int(vehicle_id) or self._repo.fetch_vehicle(vehicle_id, include_deleted=True) is None:
            raise LookupError('vehicle ' + repr(vehicle_id) + ' not found')
        return [
            {'price': Decimal(row['price']), 'changed_at': row['changed_at']}
            for row in self._repo.fetch_price_history(vehicle_id)
        ]

    def estimate_value(self, vehicle_id: int, *, current_year: Optional[int] = None) -> Decimal:
        '''Return the deterministic estimated value of an active vehicle.'''
        reference = calendar_year() if current_year is None else current_year
        if not _is_int(reference) or reference < MIN_YEAR:
            raise ValueError('current_year must be an integer of at least ' + str(MIN_YEAR))
        record = _record_from_row(self._active_row(vehicle_id))
        return compute_value(
            record['price'], record['year'], record['mileage_km'],
            record['fuel_type'], record['transmission'], reference,
        )

    def compare(self, ids: Sequence) -> Dict[str, Any]:
        '''Compare 2 to 5 distinct active vehicles.

        Returns the vehicles in input order and the fields whose values differ, in FIELD_ORDER.
        '''
        if isinstance(ids, (str, bytes)) or not isinstance(ids, Sequence):
            raise ValueError('ids must be a list of vehicle ids')
        id_list = list(ids)
        if not MIN_COMPARE_IDS <= len(id_list) <= MAX_COMPARE_IDS:
            raise ValueError('compare requires between ' + str(MIN_COMPARE_IDS) + ' and ' + str(MAX_COMPARE_IDS) + ' ids')
        if not all(_is_int(item) for item in id_list):
            raise ValueError('vehicle ids must be integers')
        if len(set(id_list)) != len(id_list):
            raise ValueError('duplicate vehicle ids are not allowed')
        vehicles = [_view_from_row(self._active_row(item)) for item in id_list]
        differing = [field for field in FIELD_ORDER if len({view[field] for view in vehicles}) > 1]
        return {'vehicles': vehicles, 'differing_fields': differing}

    def find_similar(self, vehicle_id: int, *, limit: int = DEFAULT_SIMILAR_LIMIT) -> List[Dict[str, Any]]:
        '''Return up to limit active vehicles ranked by weighted similarity to the source.

        The source vehicle itself is excluded. Ties are broken by id.
        '''
        if not _is_int(limit) or limit < 1:
            raise ValueError('limit must be a positive integer')
        source_row = self._active_row(vehicle_id)
        source_id = int(source_row['id'])
        source = _record_from_row(source_row)
        candidates = []
        for row in self._repo.fetch_active_rows():
            candidate_id = int(row['id'])
            if candidate_id == source_id:
                continue
            distance = similarity_distance(source, _record_from_row(row))
            candidates.append((distance, candidate_id, row))
        candidates.sort(key=lambda item: (item[0], item[1]))
        return [_view_from_row(row) for _, _, row in candidates[:limit]]
