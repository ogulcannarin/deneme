'''In-memory spreadsheet engine with eager recalculation and cycle rejection.

Cells hold numbers, text or formulas. Formulas may use numbers, cell references,
the operators + - * / with parentheses, and the aggregate functions SUM, AVERAGE,
MIN and MAX applied to a cell range such as A1:B2.
'''

import math
import re
from typing import Callable, Dict, FrozenSet, List, Optional, Set, Tuple, Union

Number = Union[int, float]
CellValue = Union[int, float, str, None]
Node = Tuple
Lookup = Callable[[str], CellValue]

_CELL_NAME_RE = re.compile(r'([A-Za-z]+)([0-9]+)')
_TOKEN_RE = re.compile(
    r'(?P<ws>[ \t\r\n]+)'
    r'|(?P<num>[0-9]+[.]?[0-9]*|[.][0-9]+)'
    r'|(?P<word>[A-Za-z]+[0-9]*)'
    r'|(?P<op>[-+*/():])'
)
_FUNCTIONS = frozenset(['SUM', 'AVERAGE', 'MIN', 'MAX'])


def _canonical_name(text: str) -> str:
    match = _CELL_NAME_RE.fullmatch(text)
    if match is None:
        raise ValueError('invalid cell name: ' + repr(text))
    return match.group(1).upper() + str(int(match.group(2)))


def _normalize_cell(cell: object) -> str:
    if not isinstance(cell, str):
        raise ValueError('cell name must be a string')
    return _canonical_name(cell)


def _column_index(letters: str) -> int:
    index = 0
    for char in letters.upper():
        index = index * 26 + (ord(char) - ord('A') + 1)
    return index


def _column_letters(index: int) -> str:
    chars: List[str] = []
    while index > 0:
        index, remainder = divmod(index - 1, 26)
        chars.append(chr(ord('A') + remainder))
    return ''.join(reversed(chars))


def _split_name(name: str) -> Tuple[int, int]:
    match = _CELL_NAME_RE.fullmatch(name)
    if match is None:
        raise ValueError('invalid cell name: ' + repr(name))
    return _column_index(match.group(1)), int(match.group(2))


def _range_names(first: str, second: str) -> List[str]:
    col_a, row_a = _split_name(first)
    col_b, row_b = _split_name(second)
    names: List[str] = []
    for col in range(min(col_a, col_b), max(col_a, col_b) + 1):
        letters = _column_letters(col)
        for row in range(min(row_a, row_b), max(row_a, row_b) + 1):
            names.append(letters + str(row))
    return names


def _tokenize(source: str) -> List[Tuple[str, str]]:
    tokens: List[Tuple[str, str]] = []
    pos = 0
    while pos < len(source):
        match = _TOKEN_RE.match(source, pos)
        if match is None:
            raise ValueError('unexpected character in formula at position ' + str(pos))
        pos = match.end()
        kind = match.lastgroup
        text = match.group()
        if kind == 'ws':
            continue
        if kind == 'word':
            if text[-1] in '0123456789':
                tokens.append(('CELL', _canonical_name(text)))
            else:
                tokens.append(('WORD', text.upper()))
        elif kind == 'num':
            tokens.append(('NUM', text))
        else:
            tokens.append(('OP', text))
    return tokens


class _Parser:
    def __init__(self, tokens: List[Tuple[str, str]]) -> None:
        self._tokens = tokens
        self._pos = 0
        self.refs: Set[str] = set()

    def parse(self) -> Node:
        node = self._expression()
        if self._pos != len(self._tokens):
            raise ValueError('unexpected token in formula')
        return node

    def _peek(self) -> Tuple[str, str]:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return ('END', '')

    def _advance(self) -> Tuple[str, str]:
        token = self._peek()
        if token[0] == 'END':
            raise ValueError('formula ends unexpectedly')
        self._pos += 1
        return token

    def _expect(self, op: str) -> None:
        if self._peek() != ('OP', op):
            raise ValueError('expected operator ' + op)
        self._pos += 1

    def _expression(self) -> Node:
        node = self._term()
        while self._peek() in (('OP', '+'), ('OP', '-')):
            op = self._advance()[1]
            node = ('bin', op, node, self._term())
        return node

    def _term(self) -> Node:
        node = self._unary()
        while self._peek() in (('OP', '*'), ('OP', '/')):
            op = self._advance()[1]
            node = ('bin', op, node, self._unary())
        return node

    def _unary(self) -> Node:
        token = self._peek()
        if token == ('OP', '-'):
            self._pos += 1
            return ('neg', self._unary())
        if token == ('OP', '+'):
            self._pos += 1
            return self._unary()
        return self._primary()

    def _primary(self) -> Node:
        kind, text = self._advance()
        if kind == 'NUM':
            return ('num', float(text) if '.' in text else int(text))
        if kind == 'CELL':
            if self._peek() == ('OP', ':'):
                raise ValueError('a range is only allowed inside a function')
            self.refs.add(text)
            return ('ref', text)
        if kind == 'WORD':
            return self._call(text)
        if (kind, text) == ('OP', '('):
            node = self._expression()
            self._expect(')')
            return node
        raise ValueError('unexpected token in formula: ' + text)

    def _call(self, name: str) -> Node:
        if name not in _FUNCTIONS:
            raise ValueError('unknown function: ' + name)
        self._expect('(')
        first_kind, first = self._advance()
        if first_kind != 'CELL':
            raise ValueError(name + ' expects a cell range')
        self._expect(':')
        second_kind, second = self._advance()
        if second_kind != 'CELL':
            raise ValueError(name + ' expects a cell range')
        self._expect(')')
        names = _range_names(first, second)
        self.refs.update(names)
        return ('func', name, names)


def _compile_formula(source: str) -> Tuple[Node, FrozenSet[str]]:
    tokens = _tokenize(source)
    if not tokens:
        raise ValueError('formula is empty')
    parser = _Parser(tokens)
    try:
        node = parser.parse()
    except RecursionError:
        raise ValueError('formula is nested too deeply')
    return node, frozenset(parser.refs)


def _numeric(value: CellValue) -> Number:
    if value is None:
        return 0
    if isinstance(value, str):
        raise ValueError('text cannot be used in arithmetic')
    return value


def _aggregate(name: str, values: List[Number]) -> Number:
    if name == 'SUM':
        return sum(values)
    if not values:
        raise ValueError(name + ' over a range without numeric values has no result')
    if name == 'AVERAGE':
        return sum(values) / len(values)
    if name == 'MIN':
        return min(values)
    return max(values)


def _evaluate(node: Node, lookup: Lookup) -> Number:
    kind = node[0]
    if kind == 'num':
        return node[1]
    if kind == 'ref':
        return _numeric(lookup(node[1]))
    if kind == 'neg':
        return -_evaluate(node[1], lookup)
    if kind == 'bin':
        op = node[1]
        left = _evaluate(node[2], lookup)
        right = _evaluate(node[3], lookup)
        if op == '+':
            return left + right
        if op == '-':
            return left - right
        if op == '*':
            return left * right
        if right == 0:
            raise ValueError('division by zero')
        return left / right
    if kind == 'func':
        values: List[Number] = []
        for ref in node[2]:
            value = lookup(ref)
            if value is None:
                continue
            if isinstance(value, str):
                raise ValueError('text cannot be used in a range aggregate')
            values.append(value)
        return _aggregate(node[1], values)
    raise ValueError('unknown formula node')


def _evaluate_top(node: Node, lookup: Lookup) -> CellValue:
    if node[0] == 'ref':
        value = lookup(node[1])
        return 0 if value is None else value
    return _evaluate(node, lookup)


class Sheet:
    def __init__(self) -> None:
        self._values: Dict[str, CellValue] = {}
        self._formulas: Dict[str, Tuple[Node, FrozenSet[str]]] = {}
        self._dependents: Dict[str, Set[str]] = {}

    def get(self, cell: str) -> CellValue:
        return self._values.get(_normalize_cell(cell))

    def set(self, cell: str, value: CellValue) -> None:
        name = _normalize_cell(cell)
        node: Optional[Node] = None
        refs: FrozenSet[str] = frozenset()
        constant: CellValue = None
        if value is None:
            pass
        elif isinstance(value, bool) or not isinstance(value, (int, float, str)):
            raise ValueError('unsupported cell value: ' + repr(value))
        elif isinstance(value, float) and not math.isfinite(value):
            raise ValueError('non-finite numbers are not allowed')
        elif isinstance(value, str) and value.startswith('='):
            node, refs = _compile_formula(value[1:])
        else:
            constant = value

        if node is not None and (name in refs or self._reaches_cell(refs, name)):
            raise ValueError('circular reference through ' + name)

        order = self._recalculation_order(name)
        computed: Dict[str, CellValue] = {}

        def lookup(ref: str) -> CellValue:
            if ref in computed:
                return computed[ref]
            return self._values.get(ref)

        try:
            for cell_name in order:
                if cell_name != name:
                    computed[cell_name] = _evaluate_top(self._formulas[cell_name][0], lookup)
                elif node is not None:
                    computed[cell_name] = _evaluate_top(node, lookup)
                else:
                    computed[cell_name] = constant
        except RecursionError:
            raise ValueError('formula evaluation is nested too deeply')

        previous = self._formulas.pop(name, None)
        if previous is not None:
            for ref in previous[1]:
                self._unlink(ref, name)
        if node is not None:
            self._formulas[name] = (node, refs)
            for ref in refs:
                self._dependents.setdefault(ref, set()).add(name)
        for cell_name, result in computed.items():
            if result is None:
                self._values.pop(cell_name, None)
            else:
                self._values[cell_name] = result

    def _unlink(self, ref: str, dependent: str) -> None:
        holders = self._dependents.get(ref)
        if holders is not None:
            holders.discard(dependent)
            if not holders:
                del self._dependents[ref]

    def _reaches_cell(self, refs: FrozenSet[str], name: str) -> bool:
        stack = list(refs)
        seen: Set[str] = set()
        while stack:
            current = stack.pop()
            if current == name:
                return True
            if current in seen:
                continue
            seen.add(current)
            formula = self._formulas.get(current)
            if formula is not None:
                stack.extend(formula[1])
        return False

    def _recalculation_order(self, name: str) -> List[str]:
        affected: Set[str] = {name}
        stack = [name]
        while stack:
            current = stack.pop()
            for dependent in self._dependents.get(current, set()):
                if dependent not in affected:
                    affected.add(dependent)
                    stack.append(dependent)

        pending: Dict[str, int] = {}
        for cell_name in affected:
            if cell_name != name:
                pending[cell_name] = sum(
                    1 for ref in self._formulas[cell_name][1] if ref in affected
                )

        ready = [name]
        order: List[str] = []
        while ready:
            current = ready.pop()
            order.append(current)
            for dependent in self._dependents.get(current, set()):
                if dependent in pending:
                    pending[dependent] -= 1
                    if pending[dependent] == 0:
                        ready.append(dependent)
        if len(order) != len(affected):
            raise ValueError('circular reference through ' + name)
        return order
