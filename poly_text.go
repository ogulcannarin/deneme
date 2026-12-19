package product

import (
	"errors"
	"strconv"
	"strings"
)

// Poly[i] is the coefficient of x^i.
type Poly []int

// ErrSyntax is returned by Parse for text that is not a valid polynomial.
var ErrSyntax = errors.New("invalid polynomial syntax")

const maxExp = 50

// Parse reads a sum of terms such as "3x^2 - x + 4" into a Poly.
func Parse(text string) (Poly, error) {
	s := strings.Trim(text, " ")
	if s == "" {
		return nil, ErrSyntax
	}
	n := len(s)
	coefs := make([]int, maxExp+1)
	pos := 0
	sign := 1
	if s[0] == '-' {
		sign = -1
		pos = 1
	}
	for {
		coef, exp, next, err := parseTerm(s, pos)
		if err != nil {
			return nil, err
		}
		coefs[exp] += sign * coef
		pos = next
		for pos < n && s[pos] == ' ' {
			pos++
		}
		if pos == n {
			break
		}
		switch s[pos] {
		case '+':
			sign = 1
		case '-':
			sign = -1
		default:
			return nil, ErrSyntax
		}
		pos++
		for pos < n && s[pos] == ' ' {
			pos++
		}
	}
	return trimPoly(coefs), nil
}

func isDigit(c byte) bool {
	return c >= '0' && c <= '9'
}

// parseTerm reads one term starting at pos and returns its coefficient
// (unsigned), exponent, and the position after it.
func parseTerm(s string, pos int) (int, int, int, error) {
	n := len(s)
	start := pos
	for pos < n && isDigit(s[pos]) {
		pos++
	}
	numStr := s[start:pos]
	hasNum := pos > start
	if pos < n && s[pos] == 'x' {
		pos++
		coef := 1
		if hasNum {
			v, err := strconv.Atoi(numStr)
			if err != nil {
				return 0, 0, 0, ErrSyntax
			}
			coef = v
		}
		exp := 1
		if pos < n && s[pos] == '^' {
			pos++
			ds := pos
			for pos < n && isDigit(s[pos]) {
				pos++
			}
			if pos == ds {
				return 0, 0, 0, ErrSyntax
			}
			v, err := parseExp(s[ds:pos])
			if err != nil {
				return 0, 0, 0, err
			}
			exp = v
		}
		return coef, exp, pos, nil
	}
	if !hasNum {
		return 0, 0, 0, ErrSyntax
	}
	v, err := strconv.Atoi(numStr)
	if err != nil {
		return 0, 0, 0, ErrSyntax
	}
	return v, 0, pos, nil
}

func parseExp(digits string) (int, error) {
	v := 0
	for i := 0; i < len(digits); i++ {
		v = v*10 + int(digits[i]-'0')
		if v > maxExp {
			return 0, ErrSyntax
		}
	}
	return v, nil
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
				b.WriteByte('-')
			}
		} else if c < 0 {
			b.WriteString(" - ")
		} else {
			b.WriteString(" + ")
		}
		first = false
		a := c
		if a < 0 {
			a = -a
		}
		if i == 0 {
			b.WriteString(strconv.Itoa(a))
			continue
		}
		if a != 1 {
			b.WriteString(strconv.Itoa(a))
		}
		b.WriteByte('x')
		if i > 1 {
			b.WriteString("^" + strconv.Itoa(i))
		}
	}
	return b.String()
}
