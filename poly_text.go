package product

import (
	"errors"
	"strconv"
	"strings"
)

// Poly is a polynomial with integer coefficients; Poly[i] is the coefficient of x^i.
type Poly []int

// ErrSyntax is returned by Parse for malformed text.
var ErrSyntax = errors.New("syntax error")

const maxExp = 50

func isDigit(c byte) bool {
	return c >= '0' && c <= '9'
}

func isBlank(c byte) bool {
	return c == ' ' || c == '\t' || c == '\n' || c == '\r'
}

func absInt(v int) int {
	if v < 0 {
		return -v
	}
	return v
}

// Parse reads a sum of terms such as "3x^2 - x + 4".
func Parse(text string) (Poly, error) {
	s := text
	n := len(s)
	i := 0
	skip := func() {
		for i < n && isBlank(s[i]) {
			i++
		}
	}
	coefs := make([]int, maxExp+1)

	skip()
	sign := 1
	if i < n && s[i] == '-' {
		sign = -1
		i++
		skip()
	}
	if i >= n {
		return nil, ErrSyntax
	}

	for {
		start := i
		for i < n && isDigit(s[i]) {
			i++
		}
		hasNum := i > start
		coef := 1
		if hasNum {
			v, err := strconv.Atoi(s[start:i])
			if err != nil {
				return nil, ErrSyntax
			}
			coef = v
		}
		exp := 0
		if i < n && s[i] == 'x' {
			i++
			exp = 1
			if i < n && s[i] == '^' {
				i++
				ds := i
				for i < n && isDigit(s[i]) {
					i++
				}
				if i == ds {
					return nil, ErrSyntax
				}
				e, err := strconv.Atoi(s[ds:i])
				if err != nil || e > maxExp {
					return nil, ErrSyntax
				}
				exp = e
			}
		} else if !hasNum {
			return nil, ErrSyntax
		}
		coefs[exp] += sign * coef

		skip()
		if i >= n {
			break
		}
		switch s[i] {
		case '+':
			sign = 1
		case '-':
			sign = -1
		default:
			return nil, ErrSyntax
		}
		i++
		skip()
	}

	m := len(coefs)
	for m > 0 && coefs[m-1] == 0 {
		m--
	}
	p := make(Poly, m)
	copy(p, coefs[:m])
	return p, nil
}

// String writes the polynomial highest power first, e.g. "3x^2 - x + 4".
func (p Poly) String() string {
	d := p.Degree()
	if d < 0 {
		return "0"
	}
	var b strings.Builder
	first := true
	for i := d; i >= 0; i-- {
		c := p[i]
		if c == 0 {
			continue
		}
		if first {
			if c < 0 {
				b.WriteString("-")
			}
		} else {
			if c < 0 {
				b.WriteString(" - ")
			} else {
				b.WriteString(" + ")
			}
		}
		first = false
		a := absInt(c)
		if i == 0 || a != 1 {
			b.WriteString(strconv.Itoa(a))
		}
		if i >= 1 {
			b.WriteString("x")
			if i >= 2 {
				b.WriteString("^" + strconv.Itoa(i))
			}
		}
	}
	return b.String()
}
