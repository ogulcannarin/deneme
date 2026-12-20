package product

import (
	"errors"
	"strings"
)

// ErrPattern is returned for malformed glob patterns.
var ErrPattern = errors.New("invalid glob pattern")

// ---------- character classes ----------

type runeRange struct{ lo, hi rune }

type charClass struct {
	neg    bool
	ranges []runeRange
}

func (c *charClass) matches(r rune) bool {
	in := false
	for _, rg := range c.ranges {
		if r >= rg.lo && r <= rg.hi {
			in = true
			break
		}
	}
	if c.neg {
		return !in && r != '/'
	}
	return in
}

func readClassChar(s []rune, j int) (rune, int, error) {
	if j >= len(s) {
		return 0, 0, ErrPattern
	}
	if s[j] == '\\' {
		if j+1 >= len(s) {
			return 0, 0, ErrPattern
		}
		return s[j+1], j + 2, nil
	}
	return s[j], j + 1, nil
}

// parseClass parses the class starting at s[i] == '['. It returns the class
// and the index just after the closing ']'.
func parseClass(s []rune, i int) (*charClass, int, error) {
	n := len(s)
	j := i + 1
	c := &charClass{}
	if j < n && s[j] == '!' {
		c.neg = true
		j++
	}
	start := j
	for {
		if j >= n {
			return nil, 0, ErrPattern
		}
		if s[j] == ']' {
			if j == start {
				return nil, 0, ErrPattern
			}
			return c, j + 1, nil
		}
		lo, nj, err := readClassChar(s, j)
		if err != nil {
			return nil, 0, err
		}
		j = nj
		if j+1 < n && s[j] == '-' && s[j+1] != ']' {
			hi, nj2, err2 := readClassChar(s, j+1)
			if err2 != nil {
				return nil, 0, err2
			}
			if hi < lo {
				return nil, 0, ErrPattern
			}
			c.ranges = append(c.ranges, runeRange{lo, hi})
			j = nj2
		} else {
			c.ranges = append(c.ranges, runeRange{lo, lo})
		}
	}
}

// ---------- brace expansion ----------

// splitBrace parses the brace group starting at s[i] == '{'. It returns the
// raw alternatives and the index just after the matching '}'.
func splitBrace(s []rune, i int) ([][]rune, int, error) {
	n := len(s)
	depth := 0
	start := i + 1
	var alts [][]rune
	for j := i + 1; j < n; {
		c := s[j]
		switch c {
		case '\\':
			if j+1 >= n {
				return nil, 0, ErrPattern
			}
			j += 2
			continue
		case '[':
			_, e, err := parseClass(s, j)
			if err != nil {
				return nil, 0, err
			}
			j = e
			continue
		case '{':
			depth++
		case '}':
			if depth == 0 {
				alts = append(alts, s[start:j])
				return alts, j + 1, nil
			}
			depth--
		case ',':
			if depth == 0 {
				alts = append(alts, s[start:j])
				start = j + 1
			}
		}
		j++
	}
	return nil, 0, ErrPattern
}

// expandRunes expands braces left to right. Escapes and classes are kept as written.
func expandRunes(s []rune) ([]string, error) {
	var prefix []rune
	n := len(s)
	for i := 0; i < n; {
		c := s[i]
		switch c {
		case '\\':
			if i+1 >= n {
				return nil, ErrPattern
			}
			prefix = append(prefix, c, s[i+1])
			i += 2
		case '[':
			_, end, err := parseClass(s, i)
			if err != nil {
				return nil, err
			}
			prefix = append(prefix, s[i:end]...)
			i = end
		case '{':
			alts, end, err := splitBrace(s, i)
			if err != nil {
				return nil, err
			}
			rest, err2 := expandRunes(s[end:])
			if err2 != nil {
				return nil, err2
			}
			var mids []string
			for _, a := range alts {
				ae, err3 := expandRunes(a)
				if err3 != nil {
					return nil, err3
				}
				mids = append(mids, ae...)
			}
			head := string(prefix)
			out := make([]string, 0, len(mids)*len(rest))
			for _, m := range mids {
				for _, r := range rest {
					out = append(out, head+m+r)
				}
			}
			return out, nil
		default:
			prefix = append(prefix, c)
			i++
		}
	}
	return []string{string(prefix)}, nil
}

// Expand opens the curly-brace groups of pattern, left to right.
func Expand(pattern string) ([]string, error) {
	return expandRunes([]rune(pattern))
}

// ---------- compilation to tokens ----------

type tokKind int

const (
	tkLit tokKind = iota
	tkAny
	tkClass
	tkStar
	tkGSAll
	tkGSPrefix
	tkGSMid
	tkGSEnd
)

type token struct {
	kind tokKind
	r    rune
	cls  *charClass
}

// compile turns a brace-free pattern into tokens.
func compile(s []rune) ([]token, error) {
	n := len(s)
	var toks []token
	for i := 0; i < n; {
		c := s[i]
		switch c {
		case '\\':
			if i+1 >= n {
				return nil, ErrPattern
			}
			toks = append(toks, token{kind: tkLit, r: s[i+1]})
			i += 2
		case '[':
			cl, end, err := parseClass(s, i)
			if err != nil {
				return nil, err
			}
			toks = append(toks, token{kind: tkClass, cls: cl})
			i = end
		case '?':
			toks = append(toks, token{kind: tkAny})
			i++
		case '*':
			if i+1 < n && s[i+1] == '*' {
				if i == 0 && i+2 == n {
					toks = append(toks, token{kind: tkGSAll})
					i += 2
					continue
				}
				if i == 0 && i+2 < n && s[i+2] == '/' {
					toks = append(toks, token{kind: tkGSPrefix})
					i += 3
					continue
				}
				toks = append(toks, token{kind: tkStar}, token{kind: tkStar})
				i += 2
				continue
			}
			toks = append(toks, token{kind: tkStar})
			i++
		case '/':
			if i+2 < n && s[i+1] == '*' && s[i+2] == '*' {
				if i+3 == n {
					toks = append(toks, token{kind: tkGSEnd})
					i += 3
					continue
				}
				if s[i+3] == '/' {
					toks = append(toks, token{kind: tkGSMid})
					i += 4
					continue
				}
			}
			toks = append(toks, token{kind: tkLit, r: '/'})
			i++
		default:
			toks = append(toks, token{kind: tkLit, r: c})
			i++
		}
	}
	return toks, nil
}

// ---------- matching ----------

type matcher struct {
	toks   []token
	p      []rune
	failed []bool
}

func (m *matcher) rec(ti, pos int) bool {
	key := ti*(len(m.p)+1) + pos
	if m.failed[key] {
		return false
	}
	ok := m.step(ti, pos)
	if !ok {
		m.failed[key] = true
	}
	return ok
}

func (m *matcher) step(ti, pos int) bool {
	n := len(m.p)
	if ti == len(m.toks) {
		return pos == n
	}
	t := m.toks[ti]
	switch t.kind {
	case tkLit:
		return pos < n && m.p[pos] == t.r && m.rec(ti+1, pos+1)
	case tkAny:
		return pos < n && m.p[pos] != '/' && m.rec(ti+1, pos+1)
	case tkClass:
		return pos < n && t.cls.matches(m.p[pos]) && m.rec(ti+1, pos+1)
	case tkStar:
		for k := pos; ; k++ {
			if m.rec(ti+1, k) {
				return true
			}
			if k >= n || m.p[k] == '/' {
				break
			}
		}
		return false
	case tkGSAll:
		for k := pos; k <= n; k++ {
			if m.rec(ti+1, k) {
				return true
			}
		}
		return false
	case tkGSPrefix:
		if m.rec(ti+1, pos) {
			return true
		}
		for k := pos; k < n; k++ {
			if m.p[k] == '/' && m.rec(ti+1, k+1) {
				return true
			}
		}
		return false
	case tkGSMid:
		if pos >= n || m.p[pos] != '/' {
			return false
		}
		if m.rec(ti+1, pos+1) {
			return true
		}
		for k := pos + 1; k < n; k++ {
			if m.p[k] == '/' && m.rec(ti+1, k+1) {
				return true
			}
		}
		return false
	case tkGSEnd:
		if m.rec(ti+1, pos) {
			return true
		}
		if pos < n && m.p[pos] == '/' {
			for k := pos + 1; k <= n; k++ {
				if m.rec(ti+1, k) {
					return true
				}
			}
		}
		return false
	}
	return false
}

func matchTokens(toks []token, p []rune) bool {
	m := &matcher{
		toks:   toks,
		p:      p,
		failed: make([]bool, (len(toks)+1)*(len(p)+1)),
	}
	return m.rec(0, 0)
}

func matchAny(alts [][]token, p []rune) bool {
	for _, toks := range alts {
		if matchTokens(toks, p) {
			return true
		}
	}
	return false
}

// Match reports whether the whole path matches pattern.
func Match(pattern, path string) (bool, error) {
	exps, err := Expand(pattern)
	if err != nil {
		return false, err
	}
	pr := []rune(path)
	for _, e := range exps {
		toks, err2 := compile([]rune(e))
		if err2 != nil {
			return false, err2
		}
		if matchTokens(toks, pr) {
			return true, nil
		}
	}
	return false, nil
}

// Select applies the patterns in order to paths. A pattern starting with '!'
// removes matching paths; any other pattern adds them. For each path the last
// matching pattern decides. The result keeps paths order and duplicates.
func Select(patterns, paths []string) ([]string, error) {
	type compiled struct {
		neg  bool
		alts [][]token
	}
	cs := make([]compiled, 0, len(patterns))
	for _, pat := range patterns {
		neg := strings.HasPrefix(pat, "!")
		body := pat
		if neg {
			body = pat[1:]
		}
		exps, err := Expand(body)
		if err != nil {
			return nil, err
		}
		var alts [][]token
		for _, e := range exps {
			toks, err2 := compile([]rune(e))
			if err2 != nil {
				return nil, err2
			}
			alts = append(alts, toks)
		}
		cs = append(cs, compiled{neg: neg, alts: alts})
	}
	out := []string{}
	for _, p := range paths {
		pr := []rune(p)
		sel := false
		for _, c := range cs {
			if matchAny(c.alts, pr) {
				sel = !c.neg
			}
		}
		if sel {
			out = append(out, p)
		}
	}
	return out, nil
}
