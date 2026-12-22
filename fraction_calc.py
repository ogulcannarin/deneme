"""Exact fraction calculator: evaluates integer arithmetic expressions into fractions.Fraction."""

from fractions import Fraction
from typing import Optional

_DIGITS = '0123456789'
_OPERATORS = '+-*/'
_PARENS = '()'
_INT = 'INT'

Token = tuple[str, str]


def _tokenize(expr: str) -> list[Token]:
    tokens: list[Token] = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif ch in _DIGITS:
            start = i
            while i < n and expr[i] in _DIGITS:
                i += 1
            tokens.append((_INT, expr[start:i]))
        elif ch in _OPERATORS or ch in _PARENS:
            tokens.append((ch, ch))
            i += 1
        else:
            raise ValueError(f'unsupported character {ch!r} at position {i}')
    if not tokens:
        raise ValueError('empty expression')
    return tokens


class _Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self._tokens = tokens
        self._pos = 0

    def _peek(self) -> Optional[str]:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos][0]
        return None

    def _advance(self) -> Token:
        token = self._tokens[self._pos]
        self._pos += 1
        return token

    def parse(self) -> Fraction:
        value = self._expr()
        if self._pos != len(self._tokens):
            kind, text = self._tokens[self._pos]
            if kind == ')':
                raise ValueError('unbalanced parentheses: unexpected )')
            raise ValueError(f'unexpected token {text!r}')
        return value

    def _expr(self) -> Fraction:
        value = self._term()
        while self._peek() in ('+', '-'):
            op = self._advance()[0]
            rhs = self._term()
            if op == '+':
                value = value + rhs
            else:
                value = value - rhs
        return value

    def _term(self) -> Fraction:
        value = self._unary()
        while self._peek() in ('*', '/'):
            op = self._advance()[0]
            rhs = self._unary()
            if op == '*':
                value = value * rhs
            else:
                if rhs == 0:
                    raise ZeroDivisionError('division by zero')
                value = value / rhs
        return value

    def _unary(self) -> Fraction:
        if self._peek() == '-':
            self._advance()
            return -self._unary()
        return self._primary()

    def _primary(self) -> Fraction:
        kind = self._peek()
        if kind is None:
            raise ValueError('missing operand at end of expression')
        if kind == _INT:
            _, text = self._advance()
            return Fraction(int(text))
        if kind == '(':
            self._advance()
            value = self._expr()
            if self._peek() != ')':
                raise ValueError('unbalanced parentheses: missing )')
            self._advance()
            return value
        raise ValueError(f'missing operand before {kind!r}')


def evaluate(expr: str) -> Fraction:
    """Evaluate an integer expression with + - * / parentheses and unary minus exactly."""
    if not isinstance(expr, str):
        raise TypeError('expression must be a str')
    tokens = _tokenize(expr)
    try:
        return _Parser(tokens).parse()
    except RecursionError as exc:
        raise ValueError('expression is nested too deeply') from exc
