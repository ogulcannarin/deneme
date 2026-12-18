package product

import (
	"errors"
	"fmt"
	"strconv"
)

// ErrSyntax reports a malformed filter expression.
var ErrSyntax = errors.New("syntax error")

// ErrType reports a type mismatch while evaluating a filter.
var ErrType = errors.New("type error")

const (
	quoteByte     = 34
	backslashByte = 92
)

// Filter is a compiled filter expression.
type Filter struct {
	root filterNode
}

type filterNode interface {
	eval(rec map[string]any) (bool, error)
}

type orNode struct{ items []filterNode }
type andNode struct{ items []filterNode }
type notNode struct{ x filterNode }

type valKind int

const (
	vNum valKind = iota
	vStr
	vBool
	vMissing
	vBad
)

type val struct {
	kind valKind
	num  float64
	str  string
	b    bool
}

type opKind int

const (
	opLit opKind = iota
	opField
	opGroup
)

type operand struct {
	kind  opKind
	lit   val
	name  string
	group filterNode
}

type cmpNode struct {
	left  operand
	op    string
	right operand
}

type tokKind int

const (
	tEOF tokKind = iota
	tLParen
	tRParen
	tAnd
	tOr
	tNot
	tCmp
	tNum
	tStr
	tIdent
)

type token struct {
	kind tokKind
	text string
	num  float64
	pos  int
}

func synErr(pos int, msg string) error {
	return fmt.Errorf("%w: %s at %d", ErrSyntax, msg, pos)
}

func typeErr(msg string) error {
	return fmt.Errorf("%w: %s", ErrType, msg)
}

// Compile parses a filter expression.
func Compile(expr string) (*Filter, error) {
	toks, err := lexFilter(expr)
	if err != nil {
		return nil, err
	}
	if len(toks) == 1 {
		return nil, synErr(0, "empty expression")
	}
	p := &filterParser{toks: toks}
	root, err := p.parseOr()
	if err != nil {
		return nil, err
	}
	if t := p.peek(); t.kind != tEOF {
		return nil, synErr(t.pos, "unexpected token")
	}
	return &Filter{root: root}, nil
}

// Match evaluates the filter against a record.
func (f *Filter) Match(rec map[string]any) (bool, error) {
	if f == nil || f.root == nil {
		return false, synErr(0, "empty filter")
	}
	return f.root.eval(rec)
}

func isDigit(c byte) bool {
	return c >= '0' && c <= '9'
}

func isIdentStart(c byte) bool {
	return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_'
}

func isIdentPart(c byte) bool {
	return isIdentStart(c) || isDigit(c) || c == '.'
}

func lexString(s string, start int) (string, int, error) {
	buf := []byte{}
	i := start + 1
	for i < len(s) {
		c := s[i]
		if c == quoteByte {
			return string(buf), i + 1, nil
		}
		if c == backslashByte {
			if i+1 >= len(s) {
				break
			}
			n := s[i+1]
			if n == quoteByte || n == backslashByte {
				buf = append(buf, n)
				i += 2
				continue
			}
			return "", 0, synErr(i, "unknown escape")
		}
		buf = append(buf, c)
		i++
	}
	return "", 0, synErr(start, "unterminated string")
}

func lexFilter(s string) ([]token, error) {
	var toks []token
	i := 0
	for i < len(s) {
		c := s[i]
		start := i
		switch {
		case c == ' ' || c == '\t' || c == '\n' || c == '\r':
			i++
		case c == '(':
			toks = append(toks, token{kind: tLParen, pos: i})
			i++
		case c == ')':
			toks = append(toks, token{kind: tRParen, pos: i})
			i++
		case c == '&':
			if i+1 < len(s) && s[i+1] == '&' {
				toks = append(toks, token{kind: tAnd, pos: i})
				i += 2
			} else {
				return nil, synErr(i, "single &")
			}
		case c == '|':
			if i+1 < len(s) && s[i+1] == '|' {
				toks = append(toks, token{kind: tOr, pos: i})
				i += 2
			} else {
				return nil, synErr(i, "single |")
			}
		case c == '=':
			if i+1 < len(s) && s[i+1] == '=' {
				toks = append(toks, token{kind: tCmp, text: "==", pos: i})
				i += 2
			} else {
				return nil, synErr(i, "single =")
			}
		case c == '!':
			if i+1 < len(s) && s[i+1] == '=' {
				toks = append(toks, token{kind: tCmp, text: "!=", pos: i})
				i += 2
			} else {
				toks = append(toks, token{kind: tNot, pos: i})
				i++
			}
		case c == '<' || c == '>':
			var op string
			if i+1 < len(s) && s[i+1] == '=' {
				op = s[i : i+2]
				i += 2
			} else {
				op = s[i : i+1]
				i++
			}
			toks = append(toks, token{kind: tCmp, text: op, pos: start})
		case c == quoteByte:
			str, end, err := lexString(s, i)
			if err != nil {
				return nil, err
			}
			toks = append(toks, token{kind: tStr, text: str, pos: start})
			i = end
		case c == '-' || isDigit(c):
			j := i
			if c == '-' {
				j++
				if j >= len(s) || !isDigit(s[j]) {
					return nil, synErr(start, "bad number")
				}
			}
			for j < len(s) && isDigit(s[j]) {
				j++
			}
			if j+1 < len(s) && s[j] == '.' && isDigit(s[j+1]) {
				j++
				for j < len(s) && isDigit(s[j]) {
					j++
				}
			}
			f, err := strconv.ParseFloat(s[i:j], 64)
			if err != nil {
				return nil, synErr(start, "bad number")
			}
			toks = append(toks, token{kind: tNum, num: f, pos: start})
			i = j
		case isIdentStart(c):
			j := i + 1
			for j < len(s) && isIdentPart(s[j]) {
				j++
			}
			toks = append(toks, token{kind: tIdent, text: s[i:j], pos: start})
			i = j
		default:
			return nil, synErr(i, "unknown character")
		}
	}
	toks = append(toks, token{kind: tEOF, pos: len(s)})
	return toks, nil
}

type filterParser struct {
	toks []token
	i    int
}

func (p *filterParser) peek() token {
	return p.toks[p.i]
}

func (p *filterParser) next() token {
	t := p.toks[p.i]
	if t.kind != tEOF {
		p.i++
	}
	return t
}

func (p *filterParser) parseOr() (filterNode, error) {
	first, err := p.parseAnd()
	if err != nil {
		return nil, err
	}
	items := []filterNode{first}
	for p.peek().kind == tOr {
		p.next()
		n, err := p.parseAnd()
		if err != nil {
			return nil, err
		}
		items = append(items, n)
	}
	if len(items) == 1 {
		return first, nil
	}
	return &orNode{items: items}, nil
}

func (p *filterParser) parseAnd() (filterNode, error) {
	first, err := p.parseUnary()
	if err != nil {
		return nil, err
	}
	items := []filterNode{first}
	for p.peek().kind == tAnd {
		p.next()
		n, err := p.parseUnary()
		if err != nil {
			return nil, err
		}
		items = append(items, n)
	}
	if len(items) == 1 {
		return first, nil
	}
	return &andNode{items: items}, nil
}

func (p *filterParser) parseUnary() (filterNode, error) {
	if p.peek().kind == tNot {
		p.next()
		x, err := p.parseUnary()
		if err != nil {
			return nil, err
		}
		return &notNode{x: x}, nil
	}
	return p.parseCmp()
}

func (p *filterParser) parseCmp() (filterNode, error) {
	left, err := p.parseOperand()
	if err != nil {
		return nil, err
	}
	if p.peek().kind != tCmp {
		return &cmpNode{left: left}, nil
	}
	op := p.next()
	right, err := p.parseOperand()
	if err != nil {
		return nil, err
	}
	if p.peek().kind == tCmp {
		return nil, synErr(p.peek().pos, "chained comparison")
	}
	return &cmpNode{left: left, op: op.text, right: right}, nil
}

func (p *filterParser) parseOperand() (operand, error) {
	t := p.next()
	switch t.kind {
	case tLParen:
		e, err := p.parseOr()
		if err != nil {
			return operand{}, err
		}
		if p.peek().kind != tRParen {
			return operand{}, synErr(p.peek().pos, "unbalanced parenthesis")
		}
		p.next()
		return operand{kind: opGroup, group: e}, nil
	case tNum:
		return operand{kind: opLit, lit: val{kind: vNum, num: t.num}}, nil
	case tStr:
		return operand{kind: opLit, lit: val{kind: vStr, str: t.text}}, nil
	case tIdent:
		switch t.text {
		case "true":
			return operand{kind: opLit, lit: val{kind: vBool, b: true}}, nil
		case "false":
			return operand{kind: opLit, lit: val{kind: vBool, b: false}}, nil
		}
		return operand{kind: opField, name: t.text}, nil
	case tEOF:
		return operand{}, synErr(t.pos, "missing operand")
	default:
		return operand{}, synErr(t.pos, "unexpected token")
	}
}

func (o operand) value(rec map[string]any) (val, error) {
	switch o.kind {
	case opLit:
		return o.lit, nil
	case opGroup:
		b, err := o.group.eval(rec)
		if err != nil {
			return val{}, err
		}
		return val{kind: vBool, b: b}, nil
	default:
		raw, ok := rec[o.name]
		if !ok {
			return val{kind: vMissing}, nil
		}
		switch t := raw.(type) {
		case bool:
			return val{kind: vBool, b: t}, nil
		case string:
			return val{kind: vStr, str: t}, nil
		case int:
			return val{kind: vNum, num: float64(t)}, nil
		case int64:
			return val{kind: vNum, num: float64(t)}, nil
		case float64:
			return val{kind: vNum, num: t}, nil
		default:
			return val{kind: vBad}, nil
		}
	}
}

func (n *orNode) eval(rec map[string]any) (bool, error) {
	for _, it := range n.items {
		b, err := it.eval(rec)
		if err != nil {
			return false, err
		}
		if b {
			return true, nil
		}
	}
	return false, nil
}

func (n *andNode) eval(rec map[string]any) (bool, error) {
	for _, it := range n.items {
		b, err := it.eval(rec)
		if err != nil {
			return false, err
		}
		if !b {
			return false, nil
		}
	}
	return true, nil
}

func (n *notNode) eval(rec map[string]any) (bool, error) {
	b, err := n.x.eval(rec)
	if err != nil {
		return false, err
	}
	return !b, nil
}

func valEqual(l, r val) bool {
	if l.kind != r.kind {
		return false
	}
	switch l.kind {
	case vNum:
		return l.num == r.num
	case vStr:
		return l.str == r.str
	case vBool:
		return l.b == r.b
	}
	return false
}

func orderedResult(op string, c int) bool {
	switch op {
	case "<":
		return c < 0
	case "<=":
		return c <= 0
	case ">":
		return c > 0
	case ">=":
		return c >= 0
	}
	return false
}

func (c *cmpNode) eval(rec map[string]any) (bool, error) {
	if c.op == "" {
		v, err := c.left.value(rec)
		if err != nil {
			return false, err
		}
		switch v.kind {
		case vMissing:
			return false, nil
		case vBool:
			return v.b, nil
		}
		return false, typeErr("condition is not boolean")
	}
	l, err := c.left.value(rec)
	if err != nil {
		return false, err
	}
	r, err := c.right.value(rec)
	if err != nil {
		return false, err
	}
	if l.kind == vMissing || r.kind == vMissing {
		return false, nil
	}
	if l.kind == vBad || r.kind == vBad {
		return false, typeErr("unsupported record value")
	}
	switch c.op {
	case "==":
		return valEqual(l, r), nil
	case "!=":
		return !valEqual(l, r), nil
	}
	if l.kind == vNum && r.kind == vNum {
		cmp := 0
		if l.num < r.num {
			cmp = -1
		} else if l.num > r.num {
			cmp = 1
		}
		return orderedResult(c.op, cmp), nil
	}
	if l.kind == vStr && r.kind == vStr {
		cmp := 0
		if l.str < r.str {
			cmp = -1
		} else if l.str > r.str {
			cmp = 1
		}
		return orderedResult(c.op, cmp), nil
	}
	return false, typeErr("incomparable operands")
}
