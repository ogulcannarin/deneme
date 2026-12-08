"""Arithmetic expression evaluator with a custom tokenizer and recursive-descent parser.

No eval, exec or other dynamic code execution is used. Supported features:
integer and decimal literals, + - * /, parentheses, unary minus, variables
(assignment with 'name = expression') and whole-number result normalisation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple, Union

Number = Union[int, float]

_MAX_DEPTH = 100

_NUMBER = 'NUMBER'
_IDENT = 'IDENT'
_OP = 'OP'
_LPAREN = 'LPAREN'
_RPAREN = 'RPAREN'
_ASSIGN = 'ASSIGN'
_EOF = 'EOF'


class CalcError(Exception):
    '''Common base class for all evaluator errors.'''


class ExpressionSyntaxError(CalcError, ValueError):
    '''Raised for malformed input. ``position`` is a 0-based character index.'''

    def __init__(self, message: str, position: int) -> None:
        super().__init__(f'{message} at position {position}')
        self.message = message
        self.position = position


class DivisionByZeroError(CalcError, ZeroDivisionError):
    '''Raised when a division has a zero divisor (int or float zero).'''


class UndefinedVariableError(CalcError, NameError):
    '''Raised when a variable is read before it has been assigned.'''

    def __init__(self, name: str) -> None:
        super().__init__(f'undefined variable {name!r}')
        self.name = name


@dataclass(frozen=True)
class Token:
    '''A lexical token together with its 0-based start index.'''

    kind: str
    text: str
    position: int
    value: Number = 0


def _is_digit(ch: str) -> bool:
    return '0' <= ch <= '9'


def _is_letter(ch: str) -> bool:
    return ('a' <= ch <= 'z') or ('A' <= ch <= 'Z')


def tokenize(text: str) -> List[Token]:
    '''Split ``text`` into tokens. Spaces and tabs are skipped.

    Raises ExpressionSyntaxError on any unknown character.
    '''
    tokens: List[Token] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == ' ' or ch == '\t':
            i += 1
        elif _is_digit(ch):
            start = i
            while i < n and _is_digit(text[i]):
                i += 1
            is_decimal = False
            if i + 1 < n and text[i] == '.' and _is_digit(text[i + 1]):
                is_decimal = True
                i += 1
                while i < n and _is_digit(text[i]):
                    i += 1
            literal = text[start:i]
            value: Number = float(literal) if is_decimal else int(literal)
            tokens.append(Token(_NUMBER, literal, start, value))
        elif _is_letter(ch):
            start = i
            i += 1
            while i < n and (_is_letter(text[i]) or _is_digit(text[i]) or text[i] == '_'):
                i += 1
            tokens.append(Token(_IDENT, text[start:i], start))
        elif ch in ('+', '-', '*', '/'):
            tokens.append(Token(_OP, ch, i))
            i += 1
        elif ch == '(':
            tokens.append(Token(_LPAREN, ch, i))
            i += 1
        elif ch == ')':
            tokens.append(Token(_RPAREN, ch, i))
            i += 1
        elif ch == '=':
            tokens.append(Token(_ASSIGN, ch, i))
            i += 1
        else:
            raise ExpressionSyntaxError(f'unexpected character {ch!r}', i)
    tokens.append(Token(_EOF, '', n))
    return tokens


@dataclass(frozen=True)
class Literal:
    '''A numeric literal.'''

    value: Number


@dataclass(frozen=True)
class VarRef:
    '''A variable lookup.'''

    name: str


@dataclass(frozen=True)
class Negate:
    '''Unary minus applied to an operand.'''

    operand: Node


@dataclass(frozen=True)
class Chain:
    '''A left-associative chain: first op1 step1 op2 step2 ...'''

    first: Node
    steps: Tuple[Tuple[str, Node], ...]


@dataclass(frozen=True)
class Assign:
    '''Assignment of an expression to a variable name.'''

    name: str
    expression: Node


Node = Union[Literal, VarRef, Negate, Chain, Assign]


class _Parser:
    '''Recursive-descent parser over a token list.

    Grammar:
        statement  := IDENT '=' expression | expression
        expression := term (('+' | '-') term)*
        term       := unary (('*' | '/') unary)*
        unary      := '-' unary | primary
        primary    := NUMBER | IDENT | '(' expression ')'
    '''

    def __init__(self, tokens: List[Token]) -> None:
        self._tokens = tokens
        self._index = 0
        self._depth = 0

    def _peek(self, offset: int = 0) -> Token:
        idx = self._index + offset
        if idx < len(self._tokens):
            return self._tokens[idx]
        return self._tokens[-1]

    def _advance(self) -> Token:
        tok = self._tokens[self._index]
        if tok.kind != _EOF:
            self._index += 1
        return tok

    def _enter(self) -> None:
        if self._depth >= _MAX_DEPTH:
            raise ExpressionSyntaxError('expression nested too deeply', self._peek().position)
        self._depth += 1

    def parse(self) -> Node:
        '''Parse the whole token stream into a single AST node.'''
        if self._peek().kind == _IDENT and self._peek(1).kind == _ASSIGN:
            name_tok = self._advance()
            self._advance()
            node: Node = Assign(name_tok.text, self._expression())
        else:
            node = self._expression()
        tok = self._peek()
        if tok.kind != _EOF:
            raise ExpressionSyntaxError(f'unexpected token {tok.text!r}', tok.position)
        return node

    def _expression(self) -> Node:
        self._enter()
        try:
            first = self._term()
            steps: List[Tuple[str, Node]] = []
            while self._peek().kind == _OP and self._peek().text in ('+', '-'):
                op = self._advance().text
                steps.append((op, self._term()))
            if not steps:
                return first
            return Chain(first, tuple(steps))
        finally:
            self._depth -= 1

    def _term(self) -> Node:
        first = self._unary()
        steps: List[Tuple[str, Node]] = []
        while self._peek().kind == _OP and self._peek().text in ('*', '/'):
            op = self._advance().text
            steps.append((op, self._unary()))
        if not steps:
            return first
        return Chain(first, tuple(steps))

    def _unary(self) -> Node:
        tok = self._peek()
        if tok.kind == _OP and tok.text == '-':
            self._enter()
            try:
                self._advance()
                return Negate(self._unary())
            finally:
                self._depth -= 1
        return self._primary()

    def _primary(self) -> Node:
        tok = self._peek()
        if tok.kind == _NUMBER:
            self._advance()
            return Literal(tok.value)
        if tok.kind == _IDENT:
            self._advance()
            return VarRef(tok.text)
        if tok.kind == _LPAREN:
            self._advance()
            inner = self._expression()
            close = self._peek()
            if close.kind != _RPAREN:
                raise ExpressionSyntaxError("expected ')'", close.position)
            self._advance()
            return inner
        if tok.kind == _EOF:
            raise ExpressionSyntaxError('unexpected end of input, expected a value', tok.position)
        raise ExpressionSyntaxError(f'unexpected token {tok.text!r}, expected a value', tok.position)


def _normalize(value: Number) -> Number:
    '''Return an int for whole-valued results, otherwise the float unchanged.'''
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def _apply(op: str, left: Number, right: Number) -> Number:
    if op == '+':
        return left + right
    if op == '-':
        return left - right
    if op == '*':
        return left * right
    if right == 0:
        raise DivisionByZeroError('division by zero')
    if isinstance(left, int) and isinstance(right, int) and left % right == 0:
        return left // right
    return left / right


def _evaluate_node(node: Node, env: Dict[str, Number]) -> Number:
    '''Evaluate an AST node against the variable environment ``env``.'''
    if isinstance(node, Literal):
        return node.value
    if isinstance(node, VarRef):
        if node.name not in env:
            raise UndefinedVariableError(node.name)
        return env[node.name]
    if isinstance(node, Negate):
        return -_evaluate_node(node.operand, env)
    if isinstance(node, Chain):
        acc = _evaluate_node(node.first, env)
        for op, step in node.steps:
            acc = _apply(op, acc, _evaluate_node(step, env))
        return acc
    if isinstance(node, Assign):
        value = _normalize(_evaluate_node(node.expression, env))
        env[node.name] = value
        return value
    raise TypeError(f'unknown AST node {node!r}')


class Evaluator:
    '''Stateful evaluator. Variables assigned in one call are visible in later calls.'''

    def __init__(self) -> None:
        self._variables: Dict[str, Number] = {}

    def evaluate(self, text: str) -> Number:
        '''Evaluate an expression or assignment and return the normalised result.

        Raises ExpressionSyntaxError (ValueError), DivisionByZeroError
        (ZeroDivisionError) or UndefinedVariableError (NameError).
        '''
        if not isinstance(text, str):
            raise TypeError('expression must be a str')
        tree = _Parser(tokenize(text)).parse()
        return _normalize(_evaluate_node(tree, self._variables))

    @property
    def variables(self) -> Dict[str, Number]:
        '''A copy of the currently defined variables.'''
        return dict(self._variables)


def evaluate(text: str) -> Number:
    '''Evaluate ``text`` with a fresh, empty environment.'''
    return Evaluator().evaluate(text)
