package product

import (
	"errors"
	"sort"
)

// ErrDivide is returned by DivMod when the division is not exact over the integers or the divisor is zero.
var ErrDivide = errors.New("division not exact over the integers")

// trim returns p without trailing zero coefficients (shares memory with p).
func trim(p Poly) Poly {
	n := len(p)
	for n > 0 && p[n-1] == 0 {
		n--
	}
	return p[:n]
}

// Degree returns the index of the highest nonzero coefficient, or -1 for the zero polynomial.
func (p Poly) Degree() int {
	return len(trim(p)) - 1
}

// Add returns the coefficient-wise sum of a and b.
func Add(a, b Poly) Poly {
	n := len(a)
	if len(b) > n {
		n = len(b)
	}
	r := make(Poly, n)
	for i, c := range a {
		r[i] += c
	}
	for i, c := range b {
		r[i] += c
	}
	return trim(r)
}

// Mul returns the product of a and b.
func Mul(a, b Poly) Poly {
	ta := trim(a)
	tb := trim(b)
	if len(ta) == 0 || len(tb) == 0 {
		return Poly{}
	}
	r := make(Poly, len(ta)+len(tb)-1)
	for i, x := range ta {
		for j, y := range tb {
			r[i+j] += x * y
		}
	}
	return trim(r)
}

// Eval evaluates the polynomial at x using Horner's rule.
func (p Poly) Eval(x int) int {
	r := 0
	for i := len(p) - 1; i >= 0; i-- {
		r = r*x + p[i]
	}
	return r
}

// Derivative returns the formal derivative of p.
func (p Poly) Derivative() Poly {
	t := trim(p)
	if len(t) <= 1 {
		return Poly{}
	}
	r := make(Poly, len(t)-1)
	for i := 1; i < len(t); i++ {
		r[i-1] = i * t[i]
	}
	return trim(r)
}

// DivMod returns q and r with a = q*b + r and deg r < deg b.
// It returns ErrDivide if b is zero or the quotient would need a fractional coefficient.
func DivMod(a, b Poly) (Poly, Poly, error) {
	tb := trim(b)
	if len(tb) == 0 {
		return nil, nil, ErrDivide
	}
	ta := trim(a)
	if len(ta) < len(tb) {
		r := make(Poly, len(ta))
		copy(r, ta)
		return Poly{}, r, nil
	}
	r := make(Poly, len(ta))
	copy(r, ta)
	q := make(Poly, len(ta)-len(tb)+1)
	degB := len(tb) - 1
	lead := tb[degB]
	for {
		rt := trim(r)
		degR := len(rt) - 1
		if degR < degB {
			break
		}
		c := rt[degR]
		if c%lead != 0 {
			return nil, nil, ErrDivide
		}
		f := c / lead
		k := degR - degB
		q[k] = f
		for j := 0; j <= degB; j++ {
			r[j+k] -= f * tb[j]
		}
	}
	return trim(q), trim(r), nil
}

// Roots returns the distinct integer roots of p in ascending order.
func Roots(p Poly) []int {
	t := trim(p)
	if len(t) <= 1 {
		return []int{}
	}
	roots := []int{}
	m := 0
	for t[m] == 0 {
		m++
	}
	if m > 0 {
		roots = append(roots, 0)
	}
	q := t[m:]
	if len(q) <= 1 {
		sort.Ints(roots)
		return roots
	}
	// q[0] != 0, so every nonzero integer root divides q[0].
	c0 := absInt(q[0])
	var cands []int
	for d := 1; d*d <= c0; d++ {
		if c0%d == 0 {
			cands = append(cands, d, -d)
			if e := c0 / d; e != d {
				cands = append(cands, e, -e)
			}
		}
	}
	for _, r := range cands {
		if q.Eval(r) == 0 {
			roots = append(roots, r)
		}
	}
	sort.Ints(roots)
	return roots
}
