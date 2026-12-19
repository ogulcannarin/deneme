package product

import (
	"errors"
	"slices"
)

// ErrDivide is returned by DivMod for a zero divisor or a fractional quotient.
var ErrDivide = errors.New("polynomial division error")

// trimPoly removes trailing zero coefficients (shares memory with p).
func trimPoly(p Poly) Poly {
	n := len(p)
	for n > 0 && p[n-1] == 0 {
		n--
	}
	return p[:n]
}

// Degree returns the degree, or -1 for the zero polynomial.
func (p Poly) Degree() int {
	return len(trimPoly(p)) - 1
}

// Add returns a + b.
func Add(a, b Poly) Poly {
	n := max(len(a), len(b))
	out := make(Poly, n)
	for i, c := range a {
		out[i] += c
	}
	for i, c := range b {
		out[i] += c
	}
	return trimPoly(out)
}

// Mul returns a * b.
func Mul(a, b Poly) Poly {
	a = trimPoly(a)
	b = trimPoly(b)
	if len(a) == 0 || len(b) == 0 {
		return Poly{}
	}
	out := make(Poly, len(a)+len(b)-1)
	for i, x := range a {
		for j, y := range b {
			out[i+j] += x * y
		}
	}
	return trimPoly(out)
}

// Eval evaluates p at x (Horner's rule).
func (p Poly) Eval(x int) int {
	r := 0
	for i := len(p) - 1; i >= 0; i-- {
		r = r*x + p[i]
	}
	return r
}

// Derivative returns the derivative of p.
func (p Poly) Derivative() Poly {
	if len(p) <= 1 {
		return Poly{}
	}
	out := make(Poly, len(p)-1)
	for i := 1; i < len(p); i++ {
		out[i-1] = i * p[i]
	}
	return trimPoly(out)
}

// DivMod returns q and r with a = q*b + r and deg r < deg b.
func DivMod(a, b Poly) (Poly, Poly, error) {
	b = trimPoly(b)
	if len(b) == 0 {
		return nil, nil, ErrDivide
	}
	r := make(Poly, len(a))
	copy(r, a)
	r = trimPoly(r)
	qlen := len(r) - len(b) + 1
	if qlen < 0 {
		qlen = 0
	}
	q := make(Poly, qlen)
	for len(r) >= len(b) {
		d := len(r) - len(b)
		lr := r[len(r)-1]
		lb := b[len(b)-1]
		if lr%lb != 0 {
			return nil, nil, ErrDivide
		}
		f := lr / lb
		q[d] = f
		for i, c := range b {
			r[i+d] -= f * c
		}
		r = trimPoly(r)
	}
	return trimPoly(q), r, nil
}

// Roots returns the distinct integer roots of p in ascending order.
func Roots(p Poly) []int {
	roots := []int{}
	p = trimPoly(p)
	if len(p) < 2 {
		return roots
	}
	k := 0
	for p[k] == 0 {
		k++
	}
	if k > 0 {
		roots = append(roots, 0)
	}
	ac := p[k]
	if ac < 0 {
		ac = -ac
	}
	for d := 1; d*d <= ac; d++ {
		if ac%d == 0 {
			e := ac / d
			for _, r := range []int{d, -d, e, -e} {
				if p.Eval(r) == 0 {
					roots = append(roots, r)
				}
			}
		}
	}
	slices.Sort(roots)
	roots = slices.Compact(roots)
	return roots
}
