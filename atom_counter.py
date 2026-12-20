from typing import Dict, List

_UPPER = frozenset('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
_LOWER = frozenset('abcdefghijklmnopqrstuvwxyz')
_DIGITS = frozenset('0123456789')


def _read_number(formula: str, pos: int) -> tuple[int, int]:
    '''Read an optional multi-digit number starting at pos.

    Returns the parsed value (1 when no digits are present) and the new position.
    '''
    start = pos
    length = len(formula)
    while pos < length and formula[pos] in _DIGITS:
        pos += 1
    if pos == start:
        return 1, pos
    value = int(formula[start:pos])
    if value == 0:
        raise ValueError('count must be a positive integer at position ' + str(start))
    return value, pos


def _merge(target: Dict[str, int], group: Dict[str, int], multiplier: int) -> None:
    for symbol, amount in group.items():
        target[symbol] = target.get(symbol, 0) + amount * multiplier


def count_atoms(formula: str) -> Dict[str, int]:
    '''Return a mapping of element symbol to atom count for a chemical formula.

    Supports element symbols (one uppercase letter optionally followed by one
    lowercase letter), multi-digit counts, and arbitrarily nested parentheses
    where each closing parenthesis may be followed by a multiplier.

    Raises:
        TypeError: if formula is not a str.
        ValueError: if formula is empty, contains unexpected characters,
            has unbalanced parentheses, or contains no atoms.
    '''
    if not isinstance(formula, str):
        raise TypeError('formula must be a str')
    if formula == '':
        raise ValueError('formula must not be empty')

    stack: List[Dict[str, int]] = [{}]
    pos = 0
    length = len(formula)

    while pos < length:
        ch = formula[pos]
        if ch in _UPPER:
            symbol = ch
            pos += 1
            if pos < length and formula[pos] in _LOWER:
                symbol += formula[pos]
                pos += 1
            count, pos = _read_number(formula, pos)
            top = stack[-1]
            top[symbol] = top.get(symbol, 0) + count
        elif ch == '(':
            stack.append({})
            pos += 1
        elif ch == ')':
            if len(stack) == 1:
                raise ValueError('unmatched closing parenthesis at position ' + str(pos))
            group = stack.pop()
            multiplier, pos = _read_number(formula, pos + 1)
            _merge(stack[-1], group, multiplier)
        else:
            raise ValueError('unexpected character ' + repr(ch) + ' at position ' + str(pos))

    if len(stack) != 1:
        raise ValueError('unmatched opening parenthesis')

    result = stack[0]
    if not result:
        raise ValueError('formula contains no atoms')
    return result
