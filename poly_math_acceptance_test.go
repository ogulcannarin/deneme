package product_test

import (
"errors"
"testing"

"product"
)

func samePoly(a, b product.Poly) bool {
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

func sameInts(a, b []int) bool {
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

func wantPoly(t *testing.T, got, want product.Poly) {
t.Helper()
if !samePoly(got, want) {
t.Errorf(`got %v, want %v`, got, want)
}
}

func wantInts(t *testing.T, got, want []int) {
t.Helper()
if !sameInts(got, want) {
t.Errorf(`got %v, want %v`, got, want)
}
}

func wantString(t *testing.T, got, want string) {
t.Helper()
if got != want {
t.Errorf(`got %q, want %q`, got, want)
}
}

func wantInt(t *testing.T, got, want int) {
t.Helper()
if got != want {
t.Errorf(`got %d, want %d`, got, want)
}
}

func parseOK(t *testing.T, s string) product.Poly {
t.Helper()
p, err := product.Parse(s)
if err != nil {
t.Fatalf(`Parse(%q) returned error %v`, s, err)
}
return p
}

func wantSyntax(t *testing.T, s string) {
t.Helper()
_, err := product.Parse(s)
if !errors.Is(err, product.ErrSyntax) {
t.Errorf(`Parse(%q) gave error %v, want ErrSyntax`, s, err)
}
}

func divOK(t *testing.T, a, b product.Poly) (product.Poly, product.Poly) {
t.Helper()
q, r, err := product.DivMod(a, b)
if err != nil {
t.Fatalf(`DivMod returned error %v`, err)
}
return q, r
}

func TestParse(t *testing.T) {
t.Run("Parse reads 3x^2 - x + 4 as the coefficients [4 -1 3]", func(t *testing.T) {
wantPoly(t, parseOK(t, `3x^2 - x + 4`), product.Poly{4, -1, 3})
})
t.Run("Parse reads -x^3+2x as the coefficients [0 2 0 -1]", func(t *testing.T) {
wantPoly(t, parseOK(t, `-x^3+2x`), product.Poly{0, 2, 0, -1})
})
t.Run("Parse reads 7 as the constant polynomial [7]", func(t *testing.T) {
wantPoly(t, parseOK(t, `7`), product.Poly{7})
})
t.Run("Parse reads x as [0 1] and 2x as [0 2]", func(t *testing.T) {
wantPoly(t, parseOK(t, `x`), product.Poly{0, 1})
wantPoly(t, parseOK(t, `2x`), product.Poly{0, 2})
})
t.Run("Parse reads x^0 as the constant polynomial [1]", func(t *testing.T) {
wantPoly(t, parseOK(t, `x^0`), product.Poly{1})
})
t.Run("Parse accepts exponent 50 and gives length 51 with top coefficient 1 for x^50", func(t *testing.T) {
p := parseOK(t, `x^50`)
if len(p) != 51 || p[50] != 1 {
t.Errorf(`got %v, want length 51 with p[50] = 1`, p)
}
})
t.Run("Parse rejects exponent 51 with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `x^51`)
})
t.Run("Parse rejects empty text with ErrSyntax", func(t *testing.T) {
wantSyntax(t, ``)
})
t.Run("Parse accepts spaces around + and - and at both ends: '  3 - x + 2  ' gives [5 -1]", func(t *testing.T) {
wantPoly(t, parseOK(t, `  3 - x + 2  `), product.Poly{5, -1})
})
t.Run("Parse accepts a sign attached to a term with no spaces: '3-x' gives [3 -1]", func(t *testing.T) {
wantPoly(t, parseOK(t, `3-x`), product.Poly{3, -1})
})
t.Run("Parse rejects a space between a number and x, as in '3 x', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `3 x`)
})
t.Run("Parse rejects a space inside a power, as in 'x ^ 2', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `x ^ 2`)
})
t.Run("Parse rejects a space between the leading minus and the first term, as in '- 3' and '- x', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `- 3`)
wantSyntax(t, `- x`)
})
t.Run("Parse rejects a leading plus sign, as in '+x', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `+x`)
})
t.Run("Parse rejects a repeated sign before the first term, as in '--x', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `--x`)
})
t.Run("Parse rejects a repeated sign between terms, as in '3 - - x', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `3 - - x`)
})
t.Run("Parse rejects a dangling plus sign at the end, as in '3 +', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `3 +`)
})
t.Run("Parse rejects a character that is not part of a term, as in 'x**2', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `x**2`)
})
t.Run("Parse rejects a power with no digits, as in 'x^', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `x^`)
})
t.Run("Parse rejects a negative exponent, as in 'x^-1', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `x^-1`)
})
t.Run("Parse rejects a fractional coefficient, as in '1.5x', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `1.5x`)
})
t.Run("Parse rejects two terms without a sign between them, as in '3x^2x', with ErrSyntax", func(t *testing.T) {
wantSyntax(t, `3x^2x`)
})
t.Run("Parse adds repeated powers: 'x + 2x' gives [0 3]", func(t *testing.T) {
wantPoly(t, parseOK(t, `x + 2x`), product.Poly{0, 3})
})
t.Run("Parse adds repeated powers in any order: 'x^2 + 1 + x^2' gives [1 0 2]", func(t *testing.T) {
wantPoly(t, parseOK(t, `x^2 + 1 + x^2`), product.Poly{1, 0, 2})
})
t.Run("Parse gives the zero polynomial as an empty Poly for '0x^50 + 0'", func(t *testing.T) {
wantPoly(t, parseOK(t, `0x^50 + 0`), product.Poly{})
})
t.Run("Parse gives the zero polynomial as an empty Poly for '0'", func(t *testing.T) {
wantPoly(t, parseOK(t, `0`), product.Poly{})
})
t.Run("Parse drops cancelled terms: 'x - x + 3' gives [3]", func(t *testing.T) {
wantPoly(t, parseOK(t, `x - x + 3`), product.Poly{3})
})
t.Run("Parse reads leading zeros by value: 'x^05' is x^5, '007' is 7 and '2x^02' is 2x^2", func(t *testing.T) {
wantPoly(t, parseOK(t, `x^05`), product.Poly{0, 0, 0, 0, 0, 1})
wantPoly(t, parseOK(t, `007`), product.Poly{7})
wantPoly(t, parseOK(t, `2x^02`), product.Poly{0, 0, 2})
})
}

func TestString(t *testing.T) {
t.Run("String writes [4 -1 3] as '3x^2 - x + 4'", func(t *testing.T) {
wantString(t, product.Poly{4, -1, 3}.String(), `3x^2 - x + 4`)
})
t.Run("String writes [0 2 0 -1] as '-x^3 + 2x' with a leading minus and no space", func(t *testing.T) {
wantString(t, product.Poly{0, 2, 0, -1}.String(), `-x^3 + 2x`)
})
t.Run("String writes the zero polynomial as '0'", func(t *testing.T) {
wantString(t, product.Poly{}.String(), `0`)
})
t.Run("String omits coefficient 1 before x: [0 1] is 'x' and [1 1] is 'x + 1'", func(t *testing.T) {
wantString(t, product.Poly{0, 1}.String(), `x`)
wantString(t, product.Poly{1, 1}.String(), `x + 1`)
})
t.Run("String writes [-1 0 1] as 'x^2 - 1'", func(t *testing.T) {
wantString(t, product.Poly{-1, 0, 1}.String(), `x^2 - 1`)
})
t.Run("String writes [0 -1] as '-x'", func(t *testing.T) {
wantString(t, product.Poly{0, -1}.String(), `-x`)
})
t.Run("String writes x^2 for [0 0 1] using x^2 and x instead of x^1", func(t *testing.T) {
wantString(t, product.Poly{0, 0, 1}.String(), `x^2`)
})
t.Run("String writes constants: [5] as '5' and [-1] as '-1'", func(t *testing.T) {
wantString(t, product.Poly{5}.String(), `5`)
wantString(t, product.Poly{-1}.String(), `-1`)
})
t.Run("String keeps a coefficient other than 1 or -1: [1 0 -2] is '-2x^2 + 1'", func(t *testing.T) {
wantString(t, product.Poly{1, 0, -2}.String(), `-2x^2 + 1`)
})
t.Run("String writes a negative constant term after a sign: [-3 1] is 'x - 3'", func(t *testing.T) {
wantString(t, product.Poly{-3, 1}.String(), `x - 3`)
})
t.Run("String skips zero terms: [1 0 0 1] is 'x^3 + 1'", func(t *testing.T) {
wantString(t, product.Poly{1, 0, 0, 1}.String(), `x^3 + 1`)
})
t.Run("Parse of String gives back the same polynomial for several examples", func(t *testing.T) {
list := []product.Poly{{4, -1, 3}, {0, 2, 0, -1}, {-3, 1}, {5}, {0, 0, 0, 0, 0, 1}, {1, 0, -2}}
for _, p := range list {
s := p.String()
q, err := product.Parse(s)
if err != nil {
t.Errorf(`Parse(%q) returned error %v`, s, err)
continue
}
wantPoly(t, q, p)
}
})
}

func TestMath(t *testing.T) {
t.Run("Degree of 3x^2 - x + 4 is 2", func(t *testing.T) {
wantInt(t, product.Poly{4, -1, 3}.Degree(), 2)
})
t.Run("Degree of the zero polynomial Poly{} is -1", func(t *testing.T) {
wantInt(t, product.Poly{}.Degree(), -1)
})
t.Run("Degree of the constant 7 is 0", func(t *testing.T) {
wantInt(t, product.Poly{7}.Degree(), 0)
})
t.Run("Degree ignores trailing zero coefficients: [1 0 0] has degree 0", func(t *testing.T) {
wantInt(t, product.Poly{1, 0, 0}.Degree(), 0)
})
t.Run("Degree leaves its receiver unchanged", func(t *testing.T) {
p := product.Poly{1, 0, 3}
_ = p.Degree()
wantPoly(t, p, product.Poly{1, 0, 3})
})
t.Run("Add of [1 2] and [-1 -2] gives the empty zero polynomial with no trailing zeros", func(t *testing.T) {
wantPoly(t, product.Add(product.Poly{1, 2}, product.Poly{-1, -2}), product.Poly{})
})
t.Run("Add pads the shorter polynomial: [1] + [0 0 3] gives [1 0 3]", func(t *testing.T) {
wantPoly(t, product.Add(product.Poly{1}, product.Poly{0, 0, 3}), product.Poly{1, 0, 3})
})
t.Run("Add leaves both inputs unchanged", func(t *testing.T) {
a := product.Poly{1, 2}
b := product.Poly{-1, -2}
_ = product.Add(a, b)
wantPoly(t, a, product.Poly{1, 2})
wantPoly(t, b, product.Poly{-1, -2})
})
t.Run("Mul of x+1 and x-1 gives [-1 0 1]", func(t *testing.T) {
wantPoly(t, product.Mul(product.Poly{1, 1}, product.Poly{-1, 1}), product.Poly{-1, 0, 1})
})
t.Run("Mul with the zero polynomial gives the empty zero polynomial", func(t *testing.T) {
wantPoly(t, product.Mul(product.Poly{1, 2}, product.Poly{}), product.Poly{})
})
t.Run("Mul of [1 2] and [1 -2] gives [1 0 -4] with no trailing zeros", func(t *testing.T) {
wantPoly(t, product.Mul(product.Poly{1, 2}, product.Poly{1, -2}), product.Poly{1, 0, -4})
})
t.Run("Mul leaves both inputs unchanged", func(t *testing.T) {
a := product.Poly{1, 1}
b := product.Poly{-1, 1}
_ = product.Mul(a, b)
wantPoly(t, a, product.Poly{1, 1})
wantPoly(t, b, product.Poly{-1, 1})
})
t.Run("Eval of 3x^2 - x + 4 at x = 2 is 14", func(t *testing.T) {
wantInt(t, product.Poly{4, -1, 3}.Eval(2), 14)
})
t.Run("Eval of x^3 - 4x at x = -2 is 0", func(t *testing.T) {
wantInt(t, product.Poly{0, -4, 0, 1}.Eval(-2), 0)
})
t.Run("Eval of the zero polynomial is 0 at x = 100", func(t *testing.T) {
wantInt(t, product.Poly{}.Eval(100), 0)
})
t.Run("Eval leaves its receiver unchanged", func(t *testing.T) {
p := product.Poly{4, -1, 3}
_ = p.Eval(2)
wantPoly(t, p, product.Poly{4, -1, 3})
})
t.Run("Derivative of 3x^2 - x + 4 is [-1 6]", func(t *testing.T) {
wantPoly(t, product.Poly{4, -1, 3}.Derivative(), product.Poly{-1, 6})
})
t.Run("Derivative of a constant or of the zero polynomial is the empty zero polynomial", func(t *testing.T) {
wantPoly(t, product.Poly{7}.Derivative(), product.Poly{})
wantPoly(t, product.Poly{}.Derivative(), product.Poly{})
})
t.Run("Derivative of x^3 is [0 0 3]", func(t *testing.T) {
wantPoly(t, product.Poly{0, 0, 0, 1}.Derivative(), product.Poly{0, 0, 3})
})
t.Run("Derivative leaves its receiver unchanged", func(t *testing.T) {
p := product.Poly{4, -1, 3}
_ = p.Derivative()
wantPoly(t, p, product.Poly{4, -1, 3})
})
t.Run("DivMod of x^3 - 1 by x - 1 gives quotient x^2 + x + 1 and remainder 0", func(t *testing.T) {
q, r := divOK(t, product.Poly{-1, 0, 0, 1}, product.Poly{-1, 1})
wantPoly(t, q, product.Poly{1, 1, 1})
wantPoly(t, r, product.Poly{})
})
t.Run("DivMod of x^2 + 2 by x - 1 gives quotient x + 1 and remainder 3", func(t *testing.T) {
q, r := divOK(t, product.Poly{2, 0, 1}, product.Poly{-1, 1})
wantPoly(t, q, product.Poly{1, 1})
wantPoly(t, r, product.Poly{3})
})
t.Run("DivMod by the zero polynomial gives ErrDivide", func(t *testing.T) {
_, _, err := product.DivMod(product.Poly{1}, product.Poly{})
if !errors.Is(err, product.ErrDivide) {
t.Errorf(`error %v, want ErrDivide`, err)
}
})
t.Run("DivMod of x by 2x + 1 gives ErrDivide because the quotient would need a fraction", func(t *testing.T) {
_, _, err := product.DivMod(product.Poly{0, 1}, product.Poly{1, 2})
if !errors.Is(err, product.ErrDivide) {
t.Errorf(`error %v, want ErrDivide`, err)
}
})
t.Run("DivMod of 4x^2 + 1 by 2x gives quotient 2x and remainder 1", func(t *testing.T) {
q, r := divOK(t, product.Poly{1, 0, 4}, product.Poly{0, 2})
wantPoly(t, q, product.Poly{0, 2})
wantPoly(t, r, product.Poly{1})
})
t.Run("DivMod of 1 by 2x gives zero quotient and remainder 1 when the dividend has lower degree", func(t *testing.T) {
q, r := divOK(t, product.Poly{1}, product.Poly{0, 2})
wantPoly(t, q, product.Poly{})
wantPoly(t, r, product.Poly{1})
})
t.Run("DivMod of the zero polynomial by x - 1 gives zero quotient and zero remainder", func(t *testing.T) {
q, r := divOK(t, product.Poly{}, product.Poly{-1, 1})
wantPoly(t, q, product.Poly{})
wantPoly(t, r, product.Poly{})
})
t.Run("DivMod of x^3 + 2x^2 - x + 5 by x^2 + 1 gives quotient x + 2 and remainder 3 - 2x", func(t *testing.T) {
q, r := divOK(t, product.Poly{5, -1, 2, 1}, product.Poly{1, 0, 1})
wantPoly(t, q, product.Poly{2, 1})
wantPoly(t, r, product.Poly{3, -2})
})
t.Run("DivMod leaves both inputs unchanged", func(t *testing.T) {
a := product.Poly{-1, 0, 0, 1}
b := product.Poly{-1, 1}
_, _ = divOK(t, a, b)
wantPoly(t, a, product.Poly{-1, 0, 0, 1})
wantPoly(t, b, product.Poly{-1, 1})
})
t.Run("Roots of x^3 - 4x are [-2 0 2]", func(t *testing.T) {
wantInts(t, product.Roots(product.Poly{0, -4, 0, 1}), []int{-2, 0, 2})
})
t.Run("Roots of x^2 - 2x + 1 are [1] with the double root listed once", func(t *testing.T) {
wantInts(t, product.Roots(product.Poly{1, -2, 1}), []int{1})
})
t.Run("Roots of x^2 + 1 are empty", func(t *testing.T) {
wantInts(t, product.Roots(product.Poly{1, 0, 1}), []int{})
})
t.Run("Roots of the constant 7 and of the zero polynomial are empty", func(t *testing.T) {
wantInts(t, product.Roots(product.Poly{7}), []int{})
wantInts(t, product.Roots(product.Poly{}), []int{})
})
t.Run("Roots of 2x + 4 are [-2]", func(t *testing.T) {
wantInts(t, product.Roots(product.Poly{4, 2}), []int{-2})
})
t.Run("Roots of x^4 - x are [0 1]", func(t *testing.T) {
wantInts(t, product.Roots(product.Poly{0, -1, 0, 0, 1}), []int{0, 1})
})
t.Run("Roots of x^2 - 2 are empty because its roots are not integers", func(t *testing.T) {
wantInts(t, product.Roots(product.Poly{-2, 0, 1}), []int{})
})
t.Run("Roots leaves its receiver unchanged", func(t *testing.T) {
p := product.Poly{1, -2, 1}
_ = product.Roots(p)
wantPoly(t, p, product.Poly{1, -2, 1})
})
}
