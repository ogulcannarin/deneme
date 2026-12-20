# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `poly_math_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsb691cfe551bb).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 56 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestMath > Add leaves its input polynomials unchanged | passed |
| TestMath > Add of opposite leading terms returns a normalised result with no trailing zeros | passed |
| TestMath > Add returns the coefficient-wise sum of polynomials of different lengths | passed |
| TestMath > Degree returns -1 for the zero polynomial, empty or all zeros | passed |
| TestMath > Degree returns the index of the highest nonzero coefficient, ignoring trailing zeros | passed |
| TestMath > Derivative leaves its input unchanged | passed |
| TestMath > Derivative of 3x^2 - x + 4 is 6x - 1 | passed |
| TestMath > Derivative of a constant or of the zero polynomial is the zero polynomial | passed |
| TestMath > Derivative of x^50 is 50x^49 | passed |
| TestMath > Derivative returns a normalised result when the top coefficient becomes zero | passed |
| TestMath > DivMod accepts a divisor with negative leading coefficient: (x^2 - 1) by (1 - x) gives -x - 1 | passed |
| TestMath > DivMod leaves inputs unchanged and returns normalised quotient and remainder for inputs with trailing zeros | passed |
| TestMath > DivMod of 3x^2 - 6 by 3 gives quotient x^2 - 2 and remainder zero | passed |
| TestMath > DivMod of the zero dividend returns zero quotient and zero remainder | passed |
| TestMath > DivMod of x^2 + 3x + 5 by x + 1 gives quotient x + 2 and remainder 3 | passed |
| TestMath > DivMod returns ErrDivide when the quotient would need a fraction: x by 2 and x^2 + 1 by 2x | passed |
| TestMath > DivMod with a zero divisor returns ErrDivide | passed |
| TestMath > DivMod with dividend degree below divisor degree returns zero quotient and the dividend as remainder | passed |
| TestMath > DivMod(x^3 - 1, x - 1) gives quotient x^2 + x + 1 and remainder zero | passed |
| TestMath > Eval at x = 0 returns the constant term | passed |
| TestMath > Eval of 3x^2 - x + 4 gives 14 at x = 2 and 34 at x = -3 | passed |
| TestMath > Eval of the zero polynomial is 0 and of a constant is that constant at any x | passed |
| TestMath > Mul leaves its input polynomials unchanged | passed |
| TestMath > Mul of (x+1) and (x-1) returns x^2 - 1 | passed |
| TestMath > Mul of inputs with trailing zeros returns a normalised product | passed |
| TestMath > Mul with the zero polynomial returns the zero polynomial | passed |
| TestMath > Roots lists each distinct integer root once: (x-1)^2 (x+2) has roots -2 and 1 | passed |
| TestMath > Roots of 2x - 4 is [2] and of 2x + 1 is empty | passed |
| TestMath > Roots of constant polynomials, including zero, are empty | passed |
| TestMath > Roots of x^2 + 1 is empty because it has no integer root | passed |
| TestMath > Roots of x^2 is [0] and trailing zero coefficients do not add roots | passed |
| TestMath > Roots of x^3 - 4x are -2, 0 and 2 in ascending order | passed |
| TestParse > Parse accepts exponent 0 (x^0 is the constant 1) and exponent 50 | passed |
| TestParse > Parse accepts spaces around + and - and at both ends of the text | passed |
| TestParse > Parse adds coefficients of repeated powers in any order: x - x is zero, x + 2x is 3x | passed |
| TestParse > Parse allows a leading minus before the first term, as in -7 and -x | passed |
| TestParse > Parse reads -x^3+2x without spaces as coefficients [0 2 0 -1] | passed |
| TestParse > Parse reads 3x^2 - x + 4 as coefficients [4 -1 3] | passed |
| TestParse > Parse reads 7 as the constant polynomial with coefficient 7 | passed |
| TestParse > Parse reads a number directly followed by x or x^n as its coefficient, as in 3x^2 and 2x | passed |
| TestParse > Parse reads x and x^1 as the polynomial x | passed |
| TestParse > Parse reads x^2 and x^50 as a single coefficient 1 at that power | passed |
| TestParse > Parse rejects a leading plus with ErrSyntax | passed |
| TestParse > Parse rejects a space inside a term (3 x, x ^ 2, x^ 2) with ErrSyntax | passed |
| TestParse > Parse rejects exponent 51 with ErrSyntax | passed |
| TestParse > Parse returns ErrSyntax for empty text and whitespace-only text | passed |
| TestParse > Parse returns ErrSyntax for malformed text such as x+, 3*x, x^-1, x2, --x, x^2.5 | passed |
| TestParse > Parse returns a normalised polynomial: 0x^3 + 2 gives [2] and 0 gives the zero polynomial | passed |
| TestString > String ignores trailing zero coefficients: [0 0 5 0] gives 5x^2 | passed |
| TestString > String writes -x^2 - 3 for coefficients [-3 0 -1] | passed |
| TestString > String writes -x^3 + 2x for coefficients [0 2 0 -1] | passed |
| TestString > String writes 3x^2 - x + 4 for coefficients [4 -1 3] | passed |
| TestString > String writes a leading minus without a space: [-7] gives -7 and [0 -1] gives -x | passed |
| TestString > String writes no coefficient 1 in front of x: [0 1] gives x and [1 0 1] gives x^2 + 1 | passed |
| TestString > String writes the zero polynomial, empty or all zeros, as 0 | passed |
| TestString > String writes x^1 as x and omits zero terms: [1 0 0 2] gives 2x^3 + 1 | passed |
