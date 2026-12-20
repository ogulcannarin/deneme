package product_test

import (
	"errors"
	"testing"

	"product"
)

func same(a, b product.Poly) bool {
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		if a[i] != b[i] {
			return false
		}
	}
	return true
}

func checkPoly(t *testing.T, what string, got, want product.Poly) {
	t.Helper()
	if !same(got, want) {
		t.Errorf(`%s = %v, want %v`, what, got, want)
	}
}

func checkString(t *testing.T, got, want string) {
	t.Helper()
	if got != want {
		t.Errorf(`String() = %q, want %q`, got, want)
	}
}

func TestParse(t *testing.T) {
	t.Run(`Parse reads 7 as the constant polynomial with coefficient 7`, func(t *testing.T) {
		got, err := product.Parse(`7`)
		if err != nil {
			t.Fatalf(`Parse(7) returned error %v`, err)
		}
		checkPoly(t, `Parse(7)`, got, product.Poly{7})
	})
	t.Run(`Parse reads x and x^1 as the polynomial x`, func(t *testing.T) {
		got, err := product.Parse(`x`)
		if err != nil {
			t.Fatalf(`Parse(x) returned error %v`, err)
		}
		checkPoly(t, `Parse(x)`, got, product.Poly{0, 1})
		got, err = product.Parse(`x^1`)
		if err != nil {
			t.Fatalf(`Parse(x^1) returned error %v`, err)
		}
		checkPoly(t, `Parse(x^1)`, got, product.Poly{0, 1})
	})
	t.Run(`Parse reads x^2 and x^50 as a single coefficient 1 at that power`, func(t *testing.T) {
		got, err := product.Parse(`x^2`)
		if err != nil {
			t.Fatalf(`Parse(x^2) returned error %v`, err)
		}
		checkPoly(t, `Parse(x^2)`, got, product.Poly{0, 0, 1})
		got, err = product.Parse(`x^50`)
		if err != nil {
			t.Fatalf(`Parse(x^50) returned error %v`, err)
		}
		want := make(product.Poly, 51)
		want[50] = 1
		checkPoly(t, `Parse(x^50)`, got, want)
	})
	t.Run(`Parse accepts exponent 0 (x^0 is the constant 1) and exponent 50`, func(t *testing.T) {
		got, err := product.Parse(`x^0`)
		if err != nil {
			t.Fatalf(`Parse(x^0) returned error %v`, err)
		}
		checkPoly(t, `Parse(x^0)`, got, product.Poly{1})
		got, err = product.Parse(`x^50`)
		if err != nil {
			t.Fatalf(`Parse(x^50) returned error %v`, err)
		}
		want := make(product.Poly, 51)
		want[50] = 1
		checkPoly(t, `Parse(x^50)`, got, want)
	})
	t.Run(`Parse rejects exponent 51 with ErrSyntax`, func(t *testing.T) {
		_, err := product.Parse(`x^51`)
		if !errors.Is(err, product.ErrSyntax) {
			t.Errorf(`Parse(x^51) error = %v, want ErrSyntax`, err)
		}
		_, err = product.Parse(`3x^51 + 1`)
		if !errors.Is(err, product.ErrSyntax) {
			t.Errorf(`Parse(3x^51 + 1) error = %v, want ErrSyntax`, err)
		}
	})
	t.Run(`Parse reads a number directly followed by x or x^n as its coefficient, as in 3x^2 and 2x`, func(t *testing.T) {
		got, err := product.Parse(`3x^2`)
		if err != nil {
			t.Fatalf(`Parse(3x^2) returned error %v`, err)
		}
		checkPoly(t, `Parse(3x^2)`, got, product.Poly{0, 0, 3})
		got, err = product.Parse(`2x`)
		if err != nil {
			t.Fatalf(`Parse(2x) returned error %v`, err)
		}
		checkPoly(t, `Parse(2x)`, got, product.Poly{0, 2})
		got, err = product.Parse(`-4x^3`)
		if err != nil {
			t.Fatalf(`Parse(-4x^3) returned error %v`, err)
		}
		checkPoly(t, `Parse(-4x^3)`, got, product.Poly{0, 0, 0, -4})
	})
	t.Run(`Parse reads 3x^2 - x + 4 as coefficients [4 -1 3]`, func(t *testing.T) {
		got, err := product.Parse(`3x^2 - x + 4`)
		if err != nil {
			t.Fatalf(`Parse(3x^2 - x + 4) returned error %v`, err)
		}
		checkPoly(t, `Parse(3x^2 - x + 4)`, got, product.Poly{4, -1, 3})
	})
	t.Run(`Parse reads -x^3+2x without spaces as coefficients [0 2 0 -1]`, func(t *testing.T) {
		got, err := product.Parse(`-x^3+2x`)
		if err != nil {
			t.Fatalf(`Parse(-x^3+2x) returned error %v`, err)
		}
		checkPoly(t, `Parse(-x^3+2x)`, got, product.Poly{0, 2, 0, -1})
	})
	t.Run(`Parse accepts spaces around + and - and at both ends of the text`, func(t *testing.T) {
		got, err := product.Parse(`  3x^2 - x + 4  `)
		if err != nil {
			t.Fatalf(`Parse with surrounding spaces returned error %v`, err)
		}
		checkPoly(t, `Parse(  3x^2 - x + 4  )`, got, product.Poly{4, -1, 3})
		got, err = product.Parse(`3x^2-x+4`)
		if err != nil {
			t.Fatalf(`Parse(3x^2-x+4) returned error %v`, err)
		}
		checkPoly(t, `Parse(3x^2-x+4)`, got, product.Poly{4, -1, 3})
		got, err = product.Parse(`7 `)
		if err != nil {
			t.Fatalf(`Parse(7 ) returned error %v`, err)
		}
		checkPoly(t, `Parse(7 )`, got, product.Poly{7})
		got, err = product.Parse(`- x^2 + 1`)
		if err != nil {
			t.Fatalf(`Parse(- x^2 + 1) returned error %v`, err)
		}
		checkPoly(t, `Parse(- x^2 + 1)`, got, product.Poly{1, 0, -1})
	})
	t.Run(`Parse rejects a space inside a term (3 x, x ^ 2, x^ 2) with ErrSyntax`, func(t *testing.T) {
		_, err := product.Parse(`3 x`)
		if !errors.Is(err, product.ErrSyntax) {
			t.Errorf(`Parse(3 x) error = %v, want ErrSyntax`, err)
		}
		_, err = product.Parse(`x ^ 2`)
		if !errors.Is(err, product.ErrSyntax) {
			t.Errorf(`Parse(x ^ 2) error = %v, want ErrSyntax`, err)
		}
		_, err = product.Parse(`x^ 2`)
		if !errors.Is(err, product.ErrSyntax) {
			t.Errorf(`Parse(x^ 2) error = %v, want ErrSyntax`, err)
		}
	})
	t.Run(`Parse allows a leading minus before the first term, as in -7 and -x`, func(t *testing.T) {
		got, err := product.Parse(`-7`)
		if err != nil {
			t.Fatalf(`Parse(-7) returned error %v`, err)
		}
		checkPoly(t, `Parse(-7)`, got, product.Poly{-7})
		got, err = product.Parse(`-x`)
		if err != nil {
			t.Fatalf(`Parse(-x) returned error %v`, err)
		}
		checkPoly(t, `Parse(-x)`, got, product.Poly{0, -1})
	})
	t.Run(`Parse rejects a leading plus with ErrSyntax`, func(t *testing.T) {
		_, err := product.Parse(`+x`)
		if !errors.Is(err, product.ErrSyntax) {
			t.Errorf(`Parse(+x) error = %v, want ErrSyntax`, err)
		}
		_, err = product.Parse(`+1`)
		if !errors.Is(err, product.ErrSyntax) {
			t.Errorf(`Parse(+1) error = %v, want ErrSyntax`, err)
		}
	})
	t.Run(`Parse adds coefficients of repeated powers in any order: x - x is zero, x + 2x is 3x`, func(t *testing.T) {
		got, err := product.Parse(`x - x`)
		if err != nil {
			t.Fatalf(`Parse(x - x) returned error %v`, err)
		}
		checkPoly(t, `Parse(x - x)`, got, product.Poly{})
		got, err = product.Parse(`x + 2x`)
		if err != nil {
			t.Fatalf(`Parse(x + 2x) returned error %v`, err)
		}
		checkPoly(t, `Parse(x + 2x)`, got, product.Poly{0, 3})
		got, err = product.Parse(`x^2 + 1 + 2x^2 - 4`)
		if err != nil {
			t.Fatalf(`Parse(x^2 + 1 + 2x^2 - 4) returned error %v`, err)
		}
		checkPoly(t, `Parse(x^2 + 1 + 2x^2 - 4)`, got, product.Poly{-3, 0, 3})
	})
	t.Run(`Parse returns ErrSyntax for empty text and whitespace-only text`, func(t *testing.T) {
		_, err := product.Parse(``)
		if !errors.Is(err, product.ErrSyntax) {
			t.Errorf(`Parse(empty) error = %v, want ErrSyntax`, err)
		}
		_, err = product.Parse(`   `)
		if !errors.Is(err, product.ErrSyntax) {
			t.Errorf(`Parse(spaces) error = %v, want ErrSyntax`, err)
		}
	})
	t.Run(`Parse returns ErrSyntax for malformed text such as x+, 3*x, x^-1, x2, --x, x^2.5`, func(t *testing.T) {
		for _, s := range []string{`x+`, `3*x`, `x^-1`, `x2`, `--x`, `x^2.5`, `2 +`, `+`, `3x^`, `1 + + 2`, `- -x`} {
			_, err := product.Parse(s)
			if !errors.Is(err, product.ErrSyntax) {
				t.Errorf(`Parse(%s) error = %v, want ErrSyntax`, s, err)
			}
		}
	})
	t.Run(`Parse returns a normalised polynomial: 0x^3 + 2 gives [2] and 0 gives the zero polynomial`, func(t *testing.T) {
		got, err := product.Parse(`0x^3 + 2`)
		if err != nil {
			t.Fatalf(`Parse(0x^3 + 2) returned error %v`, err)
		}
		checkPoly(t, `Parse(0x^3 + 2)`, got, product.Poly{2})
		got, err = product.Parse(`0`)
		if err != nil {
			t.Fatalf(`Parse(0) returned error %v`, err)
		}
		checkPoly(t, `Parse(0)`, got, product.Poly{})
	})
}

func TestString(t *testing.T) {
	t.Run(`String writes 3x^2 - x + 4 for coefficients [4 -1 3]`, func(t *testing.T) {
		checkString(t, product.Poly{4, -1, 3}.String(), `3x^2 - x + 4`)
	})
	t.Run(`String writes -x^3 + 2x for coefficients [0 2 0 -1]`, func(t *testing.T) {
		checkString(t, product.Poly{0, 2, 0, -1}.String(), `-x^3 + 2x`)
	})
	t.Run(`String writes no coefficient 1 in front of x: [0 1] gives x and [1 0 1] gives x^2 + 1`, func(t *testing.T) {
		checkString(t, product.Poly{0, 1}.String(), `x`)
		checkString(t, product.Poly{1, 0, 1}.String(), `x^2 + 1`)
	})
	t.Run(`String writes x^1 as x and omits zero terms: [1 0 0 2] gives 2x^3 + 1`, func(t *testing.T) {
		checkString(t, product.Poly{1, 0, 0, 2}.String(), `2x^3 + 1`)
	})
	t.Run(`String writes the zero polynomial, empty or all zeros, as 0`, func(t *testing.T) {
		checkString(t, product.Poly{}.String(), `0`)
		checkString(t, product.Poly{0, 0}.String(), `0`)
	})
	t.Run(`String writes a leading minus without a space: [-7] gives -7 and [0 -1] gives -x`, func(t *testing.T) {
		checkString(t, product.Poly{-7}.String(), `-7`)
		checkString(t, product.Poly{0, -1}.String(), `-x`)
	})
	t.Run(`String writes -x^2 - 3 for coefficients [-3 0 -1]`, func(t *testing.T) {
		checkString(t, product.Poly{-3, 0, -1}.String(), `-x^2 - 3`)
	})
	t.Run(`String ignores trailing zero coefficients: [0 0 5 0] gives 5x^2`, func(t *testing.T) {
		checkString(t, product.Poly{0, 0, 5, 0}.String(), `5x^2`)
	})
}

func TestMath(t *testing.T) {
	t.Run(`Degree returns -1 for the zero polynomial, empty or all zeros`, func(t *testing.T) {
		for _, p := range []product.Poly{nil, {}, {0, 0}} {
			if d := p.Degree(); d != -1 {
				t.Errorf(`Degree of %v = %d, want -1`, p, d)
			}
		}
	})
	t.Run(`Degree returns the index of the highest nonzero coefficient, ignoring trailing zeros`, func(t *testing.T) {
		if d := (product.Poly{4, 0, -3}).Degree(); d != 2 {
			t.Errorf(`Degree = %d, want 2`, d)
		}
		if d := (product.Poly{0, 0, 5, 0}).Degree(); d != 2 {
			t.Errorf(`Degree of 5x^2 with trailing zero = %d, want 2`, d)
		}
		if d := (product.Poly{5}).Degree(); d != 0 {
			t.Errorf(`Degree of 5 = %d, want 0`, d)
		}
	})
	t.Run(`Add returns the coefficient-wise sum of polynomials of different lengths`, func(t *testing.T) {
		checkPoly(t, `Add`, product.Add(product.Poly{1, 2}, product.Poly{0, 0, 3}), product.Poly{1, 2, 3})
	})
	t.Run(`Add of opposite leading terms returns a normalised result with no trailing zeros`, func(t *testing.T) {
		checkPoly(t, `Add`, product.Add(product.Poly{0, 0, 1}, product.Poly{0, 0, -1}), product.Poly{})
	})
	t.Run(`Add leaves its input polynomials unchanged`, func(t *testing.T) {
		a := product.Poly{1, 2, 0}
		b := product.Poly{3}
		_ = product.Add(a, b)
		checkPoly(t, `input a after Add`, a, product.Poly{1, 2, 0})
		checkPoly(t, `input b after Add`, b, product.Poly{3})
	})
	t.Run(`Mul of (x+1) and (x-1) returns x^2 - 1`, func(t *testing.T) {
		checkPoly(t, `Mul`, product.Mul(product.Poly{1, 1}, product.Poly{-1, 1}), product.Poly{-1, 0, 1})
	})
	t.Run(`Mul with the zero polynomial returns the zero polynomial`, func(t *testing.T) {
		checkPoly(t, `Mul`, product.Mul(product.Poly{1, 2}, product.Poly{}), product.Poly{})
		checkPoly(t, `Mul`, product.Mul(product.Poly{0, 0}, product.Poly{1}), product.Poly{})
	})
	t.Run(`Mul of inputs with trailing zeros returns a normalised product`, func(t *testing.T) {
		checkPoly(t, `Mul`, product.Mul(product.Poly{1, 0, 0}, product.Poly{2, 0}), product.Poly{2})
	})
	t.Run(`Mul leaves its input polynomials unchanged`, func(t *testing.T) {
		a := product.Poly{1, 2}
		b := product.Poly{3, 4}
		_ = product.Mul(a, b)
		checkPoly(t, `input a after Mul`, a, product.Poly{1, 2})
		checkPoly(t, `input b after Mul`, b, product.Poly{3, 4})
	})
	t.Run(`Eval of 3x^2 - x + 4 gives 14 at x = 2 and 34 at x = -3`, func(t *testing.T) {
		p := product.Poly{4, -1, 3}
		if v := p.Eval(2); v != 14 {
			t.Errorf(`Eval(2) = %d, want 14`, v)
		}
		if v := p.Eval(-3); v != 34 {
			t.Errorf(`Eval(-3) = %d, want 34`, v)
		}
	})
	t.Run(`Eval of the zero polynomial is 0 and of a constant is that constant at any x`, func(t *testing.T) {
		if v := (product.Poly{}).Eval(5); v != 0 {
			t.Errorf(`Eval of zero polynomial = %d, want 0`, v)
		}
		if v := (product.Poly{-7}).Eval(100); v != -7 {
			t.Errorf(`Eval of -7 at 100 = %d, want -7`, v)
		}
	})
	t.Run(`Eval at x = 0 returns the constant term`, func(t *testing.T) {
		if v := (product.Poly{4, 1}).Eval(0); v != 4 {
			t.Errorf(`Eval(0) = %d, want 4`, v)
		}
	})
	t.Run(`Derivative of 3x^2 - x + 4 is 6x - 1`, func(t *testing.T) {
		p := product.Poly{4, -1, 3}
		checkPoly(t, `Derivative`, p.Derivative(), product.Poly{-1, 6})
	})
	t.Run(`Derivative of a constant or of the zero polynomial is the zero polynomial`, func(t *testing.T) {
		checkPoly(t, `Derivative of 7`, product.Poly{7}.Derivative(), product.Poly{})
		checkPoly(t, `Derivative of zero`, product.Poly{}.Derivative(), product.Poly{})
	})
	t.Run(`Derivative of x^50 is 50x^49`, func(t *testing.T) {
		p := make(product.Poly, 51)
		p[50] = 1
		want := make(product.Poly, 50)
		want[49] = 50
		checkPoly(t, `Derivative of x^50`, p.Derivative(), want)
	})
	t.Run(`Derivative returns a normalised result when the top coefficient becomes zero`, func(t *testing.T) {
		checkPoly(t, `Derivative of 3x + 0x^2`, product.Poly{0, 3, 0}.Derivative(), product.Poly{3})
	})
	t.Run(`Derivative leaves its input unchanged`, func(t *testing.T) {
		p := product.Poly{4, -1, 3}
		_ = p.Derivative()
		checkPoly(t, `input after Derivative`, p, product.Poly{4, -1, 3})
	})
	t.Run(`DivMod(x^3 - 1, x - 1) gives quotient x^2 + x + 1 and remainder zero`, func(t *testing.T) {
		q, r, err := product.DivMod(product.Poly{-1, 0, 0, 1}, product.Poly{-1, 1})
		if err != nil {
			t.Fatalf(`DivMod returned error %v`, err)
		}
		checkPoly(t, `DivMod quotient`, q, product.Poly{1, 1, 1})
		checkPoly(t, `DivMod remainder`, r, product.Poly{})
	})
	t.Run(`DivMod of x^2 + 3x + 5 by x + 1 gives quotient x + 2 and remainder 3`, func(t *testing.T) {
		q, r, err := product.DivMod(product.Poly{5, 3, 1}, product.Poly{1, 1})
		if err != nil {
			t.Fatalf(`DivMod returned error %v`, err)
		}
		checkPoly(t, `DivMod quotient`, q, product.Poly{2, 1})
		checkPoly(t, `DivMod remainder`, r, product.Poly{3})
	})
	t.Run(`DivMod of 3x^2 - 6 by 3 gives quotient x^2 - 2 and remainder zero`, func(t *testing.T) {
		q, r, err := product.DivMod(product.Poly{-6, 0, 3}, product.Poly{3})
		if err != nil {
			t.Fatalf(`DivMod returned error %v`, err)
		}
		checkPoly(t, `DivMod quotient`, q, product.Poly{-2, 0, 1})
		checkPoly(t, `DivMod remainder`, r, product.Poly{})
	})
	t.Run(`DivMod with a zero divisor returns ErrDivide`, func(t *testing.T) {
		_, _, err := product.DivMod(product.Poly{1, 1}, product.Poly{})
		if !errors.Is(err, product.ErrDivide) {
			t.Errorf(`DivMod by empty error = %v, want ErrDivide`, err)
		}
		_, _, err = product.DivMod(product.Poly{1, 1}, product.Poly{0, 0})
		if !errors.Is(err, product.ErrDivide) {
			t.Errorf(`DivMod by zeros error = %v, want ErrDivide`, err)
		}
	})
	t.Run(`DivMod returns ErrDivide when the quotient would need a fraction: x by 2 and x^2 + 1 by 2x`, func(t *testing.T) {
		_, _, err := product.DivMod(product.Poly{0, 1}, product.Poly{2})
		if !errors.Is(err, product.ErrDivide) {
			t.Errorf(`DivMod(x, 2) error = %v, want ErrDivide`, err)
		}
		_, _, err = product.DivMod(product.Poly{1, 0, 1}, product.Poly{0, 2})
		if !errors.Is(err, product.ErrDivide) {
			t.Errorf(`DivMod(x^2 + 1, 2x) error = %v, want ErrDivide`, err)
		}
	})
	t.Run(`DivMod with dividend degree below divisor degree returns zero quotient and the dividend as remainder`, func(t *testing.T) {
		q, r, err := product.DivMod(product.Poly{1, 2}, product.Poly{0, 0, 1})
		if err != nil {
			t.Fatalf(`DivMod returned error %v`, err)
		}
		checkPoly(t, `DivMod quotient`, q, product.Poly{})
		checkPoly(t, `DivMod remainder`, r, product.Poly{1, 2})
	})
	t.Run(`DivMod of the zero dividend returns zero quotient and zero remainder`, func(t *testing.T) {
		q, r, err := product.DivMod(product.Poly{}, product.Poly{1, 1})
		if err != nil {
			t.Fatalf(`DivMod returned error %v`, err)
		}
		checkPoly(t, `DivMod quotient`, q, product.Poly{})
		checkPoly(t, `DivMod remainder`, r, product.Poly{})
	})
	t.Run(`DivMod accepts a divisor with negative leading coefficient: (x^2 - 1) by (1 - x) gives -x - 1`, func(t *testing.T) {
		q, r, err := product.DivMod(product.Poly{-1, 0, 1}, product.Poly{1, -1})
		if err != nil {
			t.Fatalf(`DivMod returned error %v`, err)
		}
		checkPoly(t, `DivMod quotient`, q, product.Poly{-1, -1})
		checkPoly(t, `DivMod remainder`, r, product.Poly{})
	})
	t.Run(`DivMod leaves inputs unchanged and returns normalised quotient and remainder for inputs with trailing zeros`, func(t *testing.T) {
		a := product.Poly{-1, 0, 1, 0, 0}
		b := product.Poly{-1, 1, 0}
		q, r, err := product.DivMod(a, b)
		if err != nil {
			t.Fatalf(`DivMod returned error %v`, err)
		}
		checkPoly(t, `DivMod quotient`, q, product.Poly{1, 1})
		checkPoly(t, `DivMod remainder`, r, product.Poly{})
		checkPoly(t, `input a after DivMod`, a, product.Poly{-1, 0, 1, 0, 0})
		checkPoly(t, `input b after DivMod`, b, product.Poly{-1, 1, 0})
	})
	t.Run(`Roots of x^3 - 4x are -2, 0 and 2 in ascending order`, func(t *testing.T) {
		got := product.Roots(product.Poly{0, -4, 0, 1})
		if len(got) != 3 || got[0] != -2 || got[1] != 0 || got[2] != 2 {
			t.Errorf(`Roots(x^3 - 4x) = %v, want [-2 0 2]`, got)
		}
	})
	t.Run(`Roots of constant polynomials, including zero, are empty`, func(t *testing.T) {
		for _, p := range []product.Poly{{}, {5}, {-3}, {0, 0}} {
			if got := product.Roots(p); len(got) != 0 {
				t.Errorf(`Roots(%v) = %v, want none`, p, got)
			}
		}
	})
	t.Run(`Roots lists each distinct integer root once: (x-1)^2 (x+2) has roots -2 and 1`, func(t *testing.T) {
		got := product.Roots(product.Poly{2, -3, 0, 1})
		if len(got) != 2 || got[0] != -2 || got[1] != 1 {
			t.Errorf(`Roots = %v, want [-2 1]`, got)
		}
	})
	t.Run(`Roots of x^2 + 1 is empty because it has no integer root`, func(t *testing.T) {
		if got := product.Roots(product.Poly{1, 0, 1}); len(got) != 0 {
			t.Errorf(`Roots(x^2 + 1) = %v, want none`, got)
		}
	})
	t.Run(`Roots of x^2 is [0] and trailing zero coefficients do not add roots`, func(t *testing.T) {
		got := product.Roots(product.Poly{0, 0, 1})
		if len(got) != 1 || got[0] != 0 {
			t.Errorf(`Roots(x^2) = %v, want [0]`, got)
		}
		got = product.Roots(product.Poly{-4, 2, 0, 0})
		if len(got) != 1 || got[0] != 2 {
			t.Errorf(`Roots(2x - 4 with trailing zeros) = %v, want [2]`, got)
		}
	})
	t.Run(`Roots of 2x - 4 is [2] and of 2x + 1 is empty`, func(t *testing.T) {
		got := product.Roots(product.Poly{-4, 2})
		if len(got) != 1 || got[0] != 2 {
			t.Errorf(`Roots(2x - 4) = %v, want [2]`, got)
		}
		if got := product.Roots(product.Poly{1, 2}); len(got) != 0 {
			t.Errorf(`Roots(2x + 1) = %v, want none`, got)
		}
	})
}
