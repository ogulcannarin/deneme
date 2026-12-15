package product

import (
	"errors"
	"strconv"
	"strings"
)

// ErrDivByZero is returned when an expression divides by zero.
var ErrDivByZero = errors.New("division by zero")

// ErrSyntax is returned for empty input, unbalanced parentheses,
// unknown characters and missing operands.
var ErrSyntax = errors.New("syntax error")

// node is an expression tree node. op is '+', '-', '*', '/', 'n' (unary minus)
// or 'v' (literal value).
type node struct {
	op  byte
	val int64
	l   *node
	r   *node
}

// parser is a recursive-descent parser over the whitespace-free expression.
//
// Grammar:
//
//	expr    := term (('+' | '-') term)*
//	term    := unary (('*' | '/') unary)*
//	unary   := '-' unary | primary
//	primary := number | '(' expr ')'
type parser struct {
	s   string
	pos int
}

// Eval computes the value of an integer arithmetic expression using +, -, *,
// /, parentheses and unary minus. Division truncates toward zero. Whitespace
// is ignored. The whole expression is parsed before anything is evaluated, so
// a syntax error is reported even when a division by zero also appears.
func Eval(expr string) (int64, error) {
	s := strings.Map(func(r rune) rune {
		if r == ' ' || r == '\t' || r == '\n' || r == '\r' {
			return -1
		}
		return r
	}, expr)
	if s == "" {
		return 0, ErrSyntax
	}
	p := &parser{s: s}
	n, err := p.parseExpr()
	if err != nil {
		return 0, err
	}
	if p.pos != len(p.s) {
		return 0, ErrSyntax
	}
	return evalNode(n)
}

func (p *parser) parseExpr() (*node, error) {
	left, err := p.parseTerm()
	if err != nil {
		return nil, err
	}
	for p.pos < len(p.s) && (p.s[p.pos] == '+' || p.s[p.pos] == '-') {
		op := p.s[p.pos]
		p.pos++
		right, err := p.parseTerm()
		if err != nil {
			return nil, err
		}
		left = &node{op: op, l: left, r: right}
	}
	return left, nil
}

func (p *parser) parseTerm() (*node, error) {
	left, err := p.parseUnary()
	if err != nil {
		return nil, err
	}
	for p.pos < len(p.s) && (p.s[p.pos] == '*' || p.s[p.pos] == '/') {
		op := p.s[p.pos]
		p.pos++
		right, err := p.parseUnary()
		if err != nil {
			return nil, err
		}
		left = &node{op: op, l: left, r: right}
	}
	return left, nil
}

func (p *parser) parseUnary() (*node, error) {
	if p.pos < len(p.s) && p.s[p.pos] == '-' {
		p.pos++
		x, err := p.parseUnary()
		if err != nil {
			return nil, err
		}
		return &node{op: 'n', l: x}, nil
	}
	return p.parsePrimary()
}

func (p *parser) parsePrimary() (*node, error) {
	if p.pos >= len(p.s) {
		return nil, ErrSyntax
	}
	c := p.s[p.pos]
	switch {
	case c == '(':
		p.pos++
		n, err := p.parseExpr()
		if err != nil {
			return nil, err
		}
		if p.pos >= len(p.s) || p.s[p.pos] != ')' {
			return nil, ErrSyntax
		}
		p.pos++
		return n, nil
	case c >= '0' && c <= '9':
		start := p.pos
		for p.pos < len(p.s) && p.s[p.pos] >= '0' && p.s[p.pos] <= '9' {
			p.pos++
		}
		v, err := strconv.ParseInt(p.s[start:p.pos], 10, 64)
		if err != nil {
			return nil, ErrSyntax
		}
		return &node{op: 'v', val: v}, nil
	default:
		return nil, ErrSyntax
	}
}

func evalNode(n *node) (int64, error) {
	switch n.op {
	case 'v':
		return n.val, nil
	case 'n':
		v, err := evalNode(n.l)
		if err != nil {
			return 0, err
		}
		return -v, nil
	}
	l, err := evalNode(n.l)
	if err != nil {
		return 0, err
	}
	r, err := evalNode(n.r)
	if err != nil {
		return 0, err
	}
	switch n.op {
	case '+':
		return l + r, nil
	case '-':
		return l - r, nil
	case '*':
		return l * r, nil
	case '/':
		if r == 0 {
			return 0, ErrDivByZero
		}
		return l / r, nil
	}
	return 0, ErrSyntax
}
