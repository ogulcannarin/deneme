from fractions import Fraction
from typing import Optional

MAX_DEPTH = 100


def _tokenize(expr: str) -> list[str]:
    tokens: list[str] = []
    i = 0
    length = len(expr)
    while i < length:
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if "0" <= c <= "9":
            j = i
            while j < length and "0" <= expr[j] <= "9":
                j += 1
            tokens.append(expr[i:j])
            i = j
            continue
        if c in "+-*/()":
            tokens.append(c)
            i += 1
            continue
        raise ValueError(f"unknown character {c!r} at position {i}")
    return tokens


class _Parser:
    def __init__(self, tokens: list[str]) -> None:
        self._tokens = tokens
        self._pos = 0
        self._depth = 0

    def peek(self) -> Optional[str]:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def advance(self) -> str:
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def has_more(self) -> bool:
        return self._pos < len(self._tokens)

    def _enter(self) -> None:
        self._depth += 1
        if self._depth > MAX_DEPTH:
            raise ValueError("expression nesting is too deep")

    def _leave(self) -> None:
        self._depth -= 1

    def parse_expression(self) -> Fraction:
        value = self._term()
        while self.peek() in ("+", "-"):
            op = self.advance()
            rhs = self._term()
            if op == "+":
                value = value + rhs
            else:
                value = value - rhs
        return value

    def _term(self) -> Fraction:
        value = self._unary()
        while self.peek() in ("*", "/"):
            op = self.advance()
            rhs = self._unary()
            if op == "*":
                value = value * rhs
            else:
                if rhs == 0:
                    raise ZeroDivisionError("division by zero")
                value = value / rhs
        return value

    def _unary(self) -> Fraction:
        if self.peek() == "-":
            self.advance()
            self._enter()
            try:
                return -self._unary()
            finally:
                self._leave()
        return self._primary()

    def _primary(self) -> Fraction:
        tok = self.peek()
        if tok is None:
            raise ValueError("missing operand at end of expression")
        if "0" <= tok[0] <= "9":
            self.advance()
            return Fraction(int(tok))
        if tok == "(":
            self.advance()
            self._enter()
            try:
                value = self.parse_expression()
            finally:
                self._leave()
            if self.peek() != ")":
                raise ValueError("unbalanced parenthesis: missing ')'")
            self.advance()
            return value
        if tok == ")":
            raise ValueError("unbalanced parenthesis: unexpected ')'")
        raise ValueError(f"missing operand or unexpected token {tok!r}")


def evaluate(expr: str) -> Fraction:
    """Evaluate an integer arithmetic expression exactly as a Fraction."""
    if not isinstance(expr, str):
        raise TypeError("expression must be a str")
    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("empty expression")
    parser = _Parser(tokens)
    value = parser.parse_expression()
    if parser.has_more():
        tok = parser.peek()
        if tok == ")":
            raise ValueError("unbalanced parenthesis: unexpected ')'")
        raise ValueError(f"unexpected token {tok!r}")
    return value
