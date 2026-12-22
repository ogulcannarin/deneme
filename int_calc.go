package product

import (
	"errors"
	"strconv"
)

var ErrSyntax = errors.New("syntax error")
var ErrDivZero = errors.New("division by zero")
var ErrUnknown = errors.New("unknown name")

// Calc is an integer calculator that keeps its own variables and last result.
type Calc struct {
	vars   map[string]int64
	ans    int64
	hasAns bool
}

// NewCalc returns a calculator with no variables and no previous result.
func NewCalc() *Calc {
	return &Calc{vars: make(map[string]int64)}
}

type tokKind int

const (
	tNum tokKind = iota
	tIdent
	tOp
	tEOF
)

type token struct {
	kind tokKind
	text string
	op   byte
}

func isLetter(b byte) bool {
	return (b >= 'a' && b <= 'z') || (b >= 'A' && b <= 'Z')
}

func isDigit(b byte) bool {
	return b >= '0' && b <= '9'
}

func tokenize(line string) ([]token, error) {
	var toks []token
	i := 0
	for i < len(line) {
		b := line[i]
		switch {
		case b == ' ' || b == '\t' || b == '\n' || b == '\r':
			i++
		case isDigit(b):
			start := i
			for i < len(line) && isDigit(line[i]) {
				i++
			}
			toks = append(toks, token{kind: tNum, text: line[start:i]})
		case isLetter(b):
			start := i
			for i < len(line) && (isLetter(line[i]) || isDigit(line[i]) || line[i] == '_') {
				i++
			}
			toks = append(toks, token{kind: tIdent, text: line[start:i]})
		case b == '+' || b == '-' || b == '*' || b == '/' || b == '%' || b == '(' || b == ')' || b == '=':
			toks = append(toks, token{kind: tOp, op: b, text: string(b)})
			i++
		default:
			return nil, ErrSyntax
		}
	}
	toks = append(toks, token{kind: tEOF})
	return toks, nil
}

// AST nodes
type node interface{}

type numNode struct{ v int64 }
type varNode struct{ name string }
type unaryNode struct{ x node }
type binNode struct {
	op   byte
	l, r node
}

type parser struct {
	toks []token
	pos  int
}

func (p *parser) peek() token {
	return p.toks[p.pos]
}

func (p *parser) isOp(b byte) bool {
	t := p.peek()
	return t.kind == tOp && t.op == b
}

func (p *parser) parseExpr() (node, error) {
	l, err := p.parseTerm()
	if err != nil {
		return nil, err
	}
	for p.isOp('+') || p.isOp('-') {
		op := p.peek().op
		p.pos++
		r, err := p.parseTerm()
		if err != nil {
			return nil, err
		}
		l = binNode{op: op, l: l, r: r}
	}
	return l, nil
}

func (p *parser) parseTerm() (node, error) {
	l, err := p.parseUnary()
	if err != nil {
		return nil, err
	}
	for p.isOp('*') || p.isOp('/') || p.isOp('%') {
		op := p.peek().op
		p.pos++
		r, err := p.parseUnary()
		if err != nil {
			return nil, err
		}
		l = binNode{op: op, l: l, r: r}
	}
	return l, nil
}

func (p *parser) parseUnary() (node, error) {
	if p.isOp('-') {
		p.pos++
		x, err := p.parseUnary()
		if err != nil {
			return nil, err
		}
		return unaryNode{x: x}, nil
	}
	return p.parsePrimary()
}

func (p *parser) parsePrimary() (node, error) {
	t := p.peek()
	switch {
	case t.kind == tNum:
		p.pos++
		v, err := strconv.ParseInt(t.text, 10, 64)
		if err != nil {
			return nil, ErrSyntax
		}
		return numNode{v: v}, nil
	case t.kind == tIdent:
		p.pos++
		return varNode{name: t.text}, nil
	case p.isOp('('):
		p.pos++
		x, err := p.parseExpr()
		if err != nil {
			return nil, err
		}
		if !p.isOp(')') {
			return nil, ErrSyntax
		}
		p.pos++
		return x, nil
	}
	return nil, ErrSyntax
}

func (c *Calc) evalNode(n node) (int64, error) {
	switch x := n.(type) {
	case numNode:
		return x.v, nil
	case varNode:
		if x.name == "ans" {
			if !c.hasAns {
				return 0, ErrUnknown
			}
			return c.ans, nil
		}
		v, ok := c.vars[x.name]
		if !ok {
			return 0, ErrUnknown
		}
		return v, nil
	case unaryNode:
		v, err := c.evalNode(x.x)
		if err != nil {
			return 0, err
		}
		return -v, nil
	case binNode:
		l, err := c.evalNode(x.l)
		if err != nil {
			return 0, err
		}
		r, err := c.evalNode(x.r)
		if err != nil {
			return 0, err
		}
		switch x.op {
		case '+':
			return l + r, nil
		case '-':
			return l - r, nil
		case '*':
			return l * r, nil
		case '/':
			if r == 0 {
				return 0, ErrDivZero
			}
			return l / r, nil
		case '%':
			if r == 0 {
				return 0, ErrDivZero
			}
			return l % r, nil
		}
	}
	return 0, ErrSyntax
}

// Eval parses and evaluates one line. Syntax is checked for the whole line
// before evaluation; evaluation returns the first runtime error from left to right.
// A failing line changes neither variables nor ans.
func (c *Calc) Eval(line string) (int64, error) {
	toks, err := tokenize(line)
	if err != nil {
		return 0, ErrSyntax
	}
	p := &parser{toks: toks}
	isAssign := false
	target := ""
	if len(toks) >= 3 && toks[0].kind == tIdent && toks[1].kind == tOp && toks[1].op == '=' {
		if toks[0].text == "ans" {
			return 0, ErrSyntax
		}
		isAssign = true
		target = toks[0].text
		p.pos = 2
	}
	root, err := p.parseExpr()
	if err != nil {
		return 0, ErrSyntax
	}
	if p.peek().kind != tEOF {
		return 0, ErrSyntax
	}
	v, err := c.evalNode(root)
	if err != nil {
		return 0, err
	}
	if isAssign {
		if c.vars == nil {
			c.vars = make(map[string]int64)
		}
		c.vars[target] = v
	}
	c.ans = v
	c.hasAns = true
	return v, nil
}
