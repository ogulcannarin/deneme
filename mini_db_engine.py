import json
import operator
import os
import re
import zlib
from typing import Any, Optional

# Mini Veritabani Motoru: disk-backed engine with a SQL text interface and a write-ahead log.

PRODUCT_TITLE = 'Mini Veritabanı Motoru'
LOG_FILE_NAME = 'minidb.log'
QUOTE = chr(39)
NEWLINE = bytes((10,))

_IDENT_RE = re.compile('[A-Za-z_][A-Za-z0-9_]*')
_NUMBER_RE = re.compile('-?[0-9]+')
_RECORD_RE = re.compile(rb'[0-9a-f]{8} ')
_COMPARATORS = {
    '=': operator.eq,
    '!=': operator.ne,
    '<': operator.lt,
    '<=': operator.le,
    '>': operator.gt,
    '>=': operator.ge,
}


def product_title() -> str:
    return PRODUCT_TITLE


def _check_identifier(name: Any) -> None:
    if not isinstance(name, str) or _IDENT_RE.fullmatch(name) is None or name.upper() == 'NULL':
        raise ValueError(f'invalid identifier {name!r}')


def _ensure_unique(names: list[str]) -> None:
    if len(set(names)) != len(names):
        raise ValueError('duplicate column name')


def _read_string(sql: str, start: int) -> tuple[int, str]:
    i = start + 1
    n = len(sql)
    parts: list[str] = []
    while True:
        if i >= n:
            raise ValueError('unterminated string literal')
        ch = sql[i]
        if ch == QUOTE:
            if i + 1 < n and sql[i + 1] == QUOTE:
                parts.append(QUOTE)
                i += 2
                continue
            return i + 1, ''.join(parts)
        parts.append(ch)
        i += 1


def _tokenize(sql: str) -> list[tuple[str, Any]]:
    tokens: list[tuple[str, Any]] = []
    i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        if ch.isspace():
            i += 1
        elif ch == QUOTE:
            i, text = _read_string(sql, i)
            tokens.append(('STR', text))
        elif ch in '<>!=':
            two = sql[i:i + 2]
            if two in ('<=', '>=', '!=', '<>'):
                tokens.append(('OP', '!=' if two == '<>' else two))
                i += 2
            elif ch in '<>=':
                tokens.append(('OP', ch))
                i += 1
            else:
                raise ValueError(f'unexpected character {ch!r}')
        elif ch in '(),*;':
            tokens.append(('PUNCT', ch))
            i += 1
        else:
            num = _NUMBER_RE.match(sql, i)
            word = _IDENT_RE.match(sql, i)
            if num is not None:
                tokens.append(('NUM', int(num.group())))
                i = num.end()
            elif word is not None:
                text = word.group()
                if text.upper() == 'NULL':
                    tokens.append(('NULL', None))
                else:
                    tokens.append(('WORD', text))
                i = word.end()
            else:
                raise ValueError(f'unexpected character {ch!r}')
    return tokens


class _Parser:
    def __init__(self, tokens: list[tuple[str, Any]]) -> None:
        self._tokens = tokens
        self._pos = 0

    def take(self) -> tuple[str, Any]:
        if self._pos >= len(self._tokens):
            raise ValueError('unexpected end of statement')
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def _peek(self) -> tuple[Optional[str], Any]:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return (None, None)

    def is_word(self, word: str) -> bool:
        kind, val = self._peek()
        return kind == 'WORD' and val.upper() == word

    def is_punct(self, punct: str) -> bool:
        kind, val = self._peek()
        return kind == 'PUNCT' and val == punct

    def expect_word(self, word: str) -> None:
        if not self.is_word(word):
            raise ValueError(f'expected keyword {word}')
        self._pos += 1

    def expect_punct(self, punct: str) -> None:
        if not self.is_punct(punct):
            raise ValueError(f'expected {punct!r}')
        self._pos += 1

    def expect_op(self, op: str) -> None:
        kind, val = self._peek()
        if kind != 'OP' or val != op:
            raise ValueError(f'expected operator {op!r}')
        self._pos += 1

    def ident(self) -> str:
        kind, val = self.take()
        if kind != 'WORD':
            raise ValueError('expected identifier')
        return val

    def literal(self) -> Any:
        kind, val = self.take()
        if kind in ('STR', 'NUM', 'NULL'):
            return val
        raise ValueError('expected literal value')

    def paren_list(self, item: Any) -> list[Any]:
        self.expect_punct('(')
        items = [item()]
        while self.is_punct(','):
            self._pos += 1
            items.append(item())
        self.expect_punct(')')
        return items

    def comparison(self) -> tuple[str, str, Any]:
        col = self.ident()
        kind, op = self.take()
        if kind != 'OP':
            raise ValueError('expected comparison operator')
        return (col, op, self.literal())

    def conditions(self) -> list[tuple[str, str, Any]]:
        conds = [self.comparison()]
        while self.is_word('AND'):
            self._pos += 1
            conds.append(self.comparison())
        return conds

    def where(self) -> list[tuple[str, str, Any]]:
        if not self.is_word('WHERE'):
            return []
        self._pos += 1
        return self.conditions()

    def finish(self) -> None:
        if self.is_punct(';'):
            self._pos += 1
        if self._pos != len(self._tokens):
            raise ValueError('unexpected text after statement')


def _parse(sql: Any) -> tuple:
    if not isinstance(sql, str):
        raise ValueError('SQL statement must be a string')
    parser = _Parser(_tokenize(sql))
    kind, head = parser.take()
    if kind != 'WORD':
        raise ValueError('unsupported statement')
    word = head.upper()
    if word == 'INSERT':
        parser.expect_word('INTO')
        table = parser.ident()
        cols: Optional[list[str]] = None
        if parser.is_punct('('):
            cols = parser.paren_list(parser.ident)
        parser.expect_word('VALUES')
        values = parser.paren_list(parser.literal)
        parser.finish()
        return ('insert', table, cols, values)
    if word == 'UPDATE':
        table = parser.ident()
        parser.expect_word('SET')
        assigns: list[tuple[str, Any]] = []
        while True:
            col = parser.ident()
            parser.expect_op('=')
            assigns.append((col, parser.literal()))
            if not parser.is_punct(','):
                break
            parser._pos += 1
        conds = parser.where()
        parser.finish()
        return ('update', table, assigns, conds)
    if word == 'DELETE':
        parser.expect_word('FROM')
        table = parser.ident()
        conds = parser.where()
        parser.finish()
        return ('delete', table, conds)
    if word == 'SELECT':
        cols_sel: Optional[list[str]] = None
        if parser.is_punct('*'):
            parser._pos += 1
        else:
            cols_sel = [parser.ident()]
            while parser.is_punct(','):
                parser._pos += 1
                cols_sel.append(parser.ident())
        parser.expect_word('FROM')
        table = parser.ident()
        conds = parser.where()
        parser.finish()
        return ('select', table, cols_sel, conds)
    if word == 'CREATE':
        if parser.is_word('INDEX'):
            parser._pos += 1
            if not parser.is_word('ON'):
                parser.ident()
            parser.expect_word('ON')
            table = parser.ident()
            idx_cols = parser.paren_list(parser.ident)
            if len(idx_cols) != 1:
                raise ValueError('CREATE INDEX supports exactly one column')
            parser.finish()
            return ('create_index', table, idx_cols[0])
        if parser.is_word('TABLE'):
            parser._pos += 1
            table = parser.ident()
            tbl_cols = parser.paren_list(parser.ident)
            parser.finish()
            return ('create_table', table, tbl_cols)
        raise ValueError('unsupported CREATE statement')
    raise ValueError(f'unsupported statement {head!r}')


def _compare(left: Any, op: str, right: Any) -> bool:
    if left is None or right is None:
        return False
    if isinstance(left, str) != isinstance(right, str):
        if op == '=':
            return False
        if op == '!=':
            return True
        raise ValueError(f'cannot compare text and number with {op!r}')
    return _COMPARATORS[op](left, right)


class _Table:
    def __init__(self, name: str, columns: tuple) -> None:
        self.name = name
        self.columns = columns
        self.positions: dict[str, int] = {col: i for i, col in enumerate(columns)}
        self.rows: dict[int, tuple] = {}
        self.next_id = 1
        self.indexes: dict[str, dict[Any, set]] = {}

    def position(self, column: str) -> int:
        pos = self.positions.get(column)
        if pos is None:
            raise ValueError(f'unknown column {column!r} in table {self.name!r}')
        return pos

    def check_conditions(self, conds: list[tuple[str, str, Any]]) -> None:
        for col, _op, _val in conds:
            self.position(col)

    def candidate_ids(self, conds: list[tuple[str, str, Any]]) -> list[int]:
        for col, op, value in conds:
            if op == '=' and value is not None and col in self.indexes:
                return sorted(self.indexes[col].get(value, ()))
        return list(self.rows)

    def matches(self, row: tuple, conds: list[tuple[str, str, Any]]) -> bool:
        for col, op, value in conds:
            if not _compare(row[self.positions[col]], op, value):
                return False
        return True

    def add_index(self, column: str) -> None:
        pos = self.position(column)
        index: dict[Any, set] = {}
        for rid, row in self.rows.items():
            index.setdefault(row[pos], set()).add(rid)
        self.indexes[column] = index

    def _index_add(self, rid: int, row: tuple) -> None:
        for col, index in self.indexes.items():
            index.setdefault(row[self.positions[col]], set()).add(rid)

    def _index_remove(self, rid: int, row: tuple) -> None:
        for col, index in self.indexes.items():
            key = row[self.positions[col]]
            bucket = index.get(key)
            if bucket is not None:
                bucket.discard(rid)
                if not bucket:
                    del index[key]

    def insert(self, rid: int, row: tuple) -> None:
        self.rows[rid] = row
        self.next_id = rid + 1
        self._index_add(rid, row)

    def replace(self, rid: int, row: tuple) -> None:
        old = self.rows[rid]
        self._index_remove(rid, old)
        self.rows[rid] = row
        self._index_add(rid, row)

    def delete_row(self, rid: int) -> None:
        old = self.rows.pop(rid)
        self._index_remove(rid, old)


def _decode_record(line: bytes) -> Optional[str]:
    if _RECORD_RE.match(line) is None:
        return None
    payload = line[9:]
    expected = int(line[:8].decode('ascii'), 16)
    if zlib.crc32(payload) & 0xFFFFFFFF != expected:
        return None
    try:
        value = json.loads(payload.decode('ascii'))
    except ValueError:
        return None
    if not isinstance(value, str):
        return None
    return value


class Database:
    def __init__(self, path: Any) -> None:
        raw = os.fspath(path)
        if os.path.isdir(raw):
            raw = os.path.join(raw, LOG_FILE_NAME)
        self._log_path = raw
        self._tables: dict[str, _Table] = {}
        self._fh: Any = None
        data = b''
        if os.path.exists(raw):
            with open(raw, 'rb') as fh:
                data = fh.read()
        good = self._replay(data)
        if good < len(data):
            with open(raw, 'r+b') as fh:
                fh.truncate(good)
        self._log_size = good
        self._fh = open(raw, 'ab')

    def __enter__(self) -> 'Database':
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def close(self) -> None:
        if self._fh is not None:
            self._fh.close()
            self._fh = None

    def create_table(self, name: str, columns: Any) -> None:
        _check_identifier(name)
        names: list[str] = []
        for item in columns:
            if isinstance(item, str):
                names.append(item)
            elif isinstance(item, (tuple, list)) and len(item) == 2 and isinstance(item[0], str):
                names.append(item[0])
            else:
                raise ValueError('invalid column definition')
        for col in names:
            _check_identifier(col)
        self.execute('CREATE TABLE ' + name + ' (' + ', '.join(names) + ')')

    def create_index(self, table: str, column: str) -> None:
        _check_identifier(table)
        _check_identifier(column)
        self.execute('CREATE INDEX ON ' + table + ' (' + column + ')')

    def execute(self, sql: str) -> Any:
        stmt = _parse(sql)
        return self._run(stmt, sql, True)

    def _run(self, stmt: tuple, text: str, log: bool) -> Any:
        if stmt[0] == 'select':
            return self._select(stmt)
        changes, result = self._plan(stmt)
        if log:
            self._append_log(text)
        self._apply(changes)
        return result

    def _table(self, name: str) -> _Table:
        table = self._tables.get(name)
        if table is None:
            raise ValueError(f'unknown table {name!r}')
        return table

    def _select(self, stmt: tuple) -> list[tuple]:
        _, tname, cols, conds = stmt
        table = self._table(tname)
        table.check_conditions(conds)
        if cols is None:
            positions = list(range(len(table.columns)))
        else:
            positions = [table.position(c) for c in cols]
        result: list[tuple] = []
        for rid in table.candidate_ids(conds):
            row = table.rows[rid]
            if table.matches(row, conds):
                result.append(tuple(row[p] for p in positions))
        return result

    def _plan(self, stmt: tuple) -> tuple[list[tuple], int]:
        kind = stmt[0]
        if kind == 'insert':
            return self._plan_insert(stmt)
        if kind == 'update':
            return self._plan_update(stmt)
        if kind == 'delete':
            return self._plan_delete(stmt)
        if kind == 'create_table':
            return self._plan_create_table(stmt)
        if kind == 'create_index':
            return self._plan_create_index(stmt)
        raise ValueError('unsupported statement')

    def _plan_insert(self, stmt: tuple) -> tuple[list[tuple], int]:
        _, tname, cols, values = stmt
        table = self._table(tname)
        if cols is None:
            if len(values) != len(table.columns):
                raise ValueError('column count does not match value count')
            row = tuple(values)
        else:
            if len(cols) != len(values):
                raise ValueError('column count does not match value count')
            _ensure_unique(cols)
            slots: list[Any] = [None] * len(table.columns)
            for col, value in zip(cols, values):
                slots[table.position(col)] = value
            row = tuple(slots)
        return [('insert', tname, table.next_id, row)], 1

    def _plan_update(self, stmt: tuple) -> tuple[list[tuple], int]:
        _, tname, assigns, conds = stmt
        table = self._table(tname)
        names = [col for col, _ in assigns]
        _ensure_unique(names)
        for col in names:
            table.position(col)
        table.check_conditions(conds)
        changes: list[tuple] = []
        for rid in table.candidate_ids(conds):
            row = table.rows[rid]
            if not table.matches(row, conds):
                continue
            new_row = list(row)
            for col, value in assigns:
                new_row[table.positions[col]] = value
            changes.append(('update', tname, rid, tuple(new_row)))
        return changes, len(changes)

    def _plan_delete(self, stmt: tuple) -> tuple[list[tuple], int]:
        _, tname, conds = stmt
        table = self._table(tname)
        table.check_conditions(conds)
        changes: list[tuple] = []
        for rid in table.candidate_ids(conds):
            if table.matches(table.rows[rid], conds):
                changes.append(('delete', tname, rid, None))
        return changes, len(changes)

    def _plan_create_table(self, stmt: tuple) -> tuple[list[tuple], int]:
        _, tname, cols = stmt
        if tname in self._tables:
            raise ValueError(f'table {tname!r} already exists')
        _ensure_unique(cols)
        return [('create_table', tname, tuple(cols), None)], 0

    def _plan_create_index(self, stmt: tuple) -> tuple[list[tuple], int]:
        _, tname, col = stmt
        table = self._table(tname)
        table.position(col)
        if col in table.indexes:
            return [], 0
        return [('create_index', tname, col, None)], 0

    def _apply(self, changes: list[tuple]) -> None:
        for kind, tname, a, b in changes:
            if kind == 'create_table':
                self._tables[tname] = _Table(tname, a)
            elif kind == 'create_index':
                self._tables[tname].add_index(a)
            elif kind == 'insert':
                self._tables[tname].insert(a, b)
            elif kind == 'update':
                self._tables[tname].replace(a, b)
            elif kind == 'delete':
                self._tables[tname].delete_row(a)

    def _append_log(self, text: str) -> None:
        if self._fh is None:
            raise ValueError('database is closed')
        payload = json.dumps(text, ensure_ascii=True).encode('ascii')
        checksum = zlib.crc32(payload) & 0xFFFFFFFF
        record = b'%08x ' % checksum + payload + NEWLINE
        try:
            self._fh.write(record)
            self._fh.flush()
            os.fsync(self._fh.fileno())
        except OSError:
            self._restore_log_size()
            raise
        self._log_size += len(record)

    def _restore_log_size(self) -> None:
        try:
            self._fh.close()
            with open(self._log_path, 'r+b') as fh:
                fh.truncate(self._log_size)
            self._fh = open(self._log_path, 'ab')
        except OSError:
            self._fh = None
            raise

    def _replay(self, data: bytes) -> int:
        offset = 0
        size = len(data)
        while offset < size:
            end = data.find(NEWLINE, offset)
            if end < 0:
                break
            text = _decode_record(data[offset:end])
            if text is None:
                break
            try:
                self._run(_parse(text), text, False)
            except ValueError:
                break
            offset = end + 1
        return offset
