# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `poly_math_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsd8ccdb80b717).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 77 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestMath > Add leaves both inputs unchanged | passed |
| TestMath > Add of [1 2] and [-1 -2] gives the empty zero polynomial with no trailing zeros | passed |
| TestMath > Add pads the shorter polynomial: [1] + [0 0 3] gives [1 0 3] | passed |
| TestMath > Degree ignores trailing zero coefficients: [1 0 0] has degree 0 | passed |
| TestMath > Degree leaves its receiver unchanged | passed |
| TestMath > Degree of 3x^2 - x + 4 is 2 | passed |
| TestMath > Degree of the constant 7 is 0 | passed |
| TestMath > Degree of the zero polynomial Poly{} is -1 | passed |
| TestMath > Derivative leaves its receiver unchanged | passed |
| TestMath > Derivative of 3x^2 - x + 4 is [-1 6] | passed |
| TestMath > Derivative of a constant or of the zero polynomial is the empty zero polynomial | passed |
| TestMath > Derivative of x^3 is [0 0 3] | passed |
| TestMath > DivMod by the zero polynomial gives ErrDivide | passed |
| TestMath > DivMod leaves both inputs unchanged | passed |
| TestMath > DivMod of 1 by 2x gives zero quotient and remainder 1 when the dividend has lower degree | passed |
| TestMath > DivMod of 4x^2 + 1 by 2x gives quotient 2x and remainder 1 | passed |
| TestMath > DivMod of the zero polynomial by x - 1 gives zero quotient and zero remainder | passed |
| TestMath > DivMod of x by 2x + 1 gives ErrDivide because the quotient would need a fraction | passed |
| TestMath > DivMod of x^2 + 2 by x - 1 gives quotient x + 1 and remainder 3 | passed |
| TestMath > DivMod of x^3 + 2x^2 - x + 5 by x^2 + 1 gives quotient x + 2 and remainder 3 - 2x | passed |
| TestMath > DivMod of x^3 - 1 by x - 1 gives quotient x^2 + x + 1 and remainder 0 | passed |
| TestMath > Eval leaves its receiver unchanged | passed |
| TestMath > Eval of 3x^2 - x + 4 at x = 2 is 14 | passed |
| TestMath > Eval of the zero polynomial is 0 at x = 100 | passed |
| TestMath > Eval of x^3 - 4x at x = -2 is 0 | passed |
| TestMath > Mul leaves both inputs unchanged | passed |
| TestMath > Mul of [1 2] and [1 -2] gives [1 0 -4] with no trailing zeros | passed |
| TestMath > Mul of x+1 and x-1 gives [-1 0 1] | passed |
| TestMath > Mul with the zero polynomial gives the empty zero polynomial | passed |
| TestMath > Roots leaves its receiver unchanged | passed |
| TestMath > Roots of 2x + 4 are [-2] | passed |
| TestMath > Roots of the constant 7 and of the zero polynomial are empty | passed |
| TestMath > Roots of x^2 + 1 are empty | passed |
| TestMath > Roots of x^2 - 2 are empty because its roots are not integers | passed |
| TestMath > Roots of x^2 - 2x + 1 are [1] with the double root listed once | passed |
| TestMath > Roots of x^3 - 4x are [-2 0 2] | passed |
| TestMath > Roots of x^4 - x are [0 1] | passed |
| TestParse > Parse accepts a sign attached to a term with no spaces: '3-x' gives [3 -1] | passed |
| TestParse > Parse accepts exponent 50 and gives length 51 with top coefficient 1 for x^50 | passed |
| TestParse > Parse accepts spaces around + and - and at both ends: ' 3 - x + 2 ' gives [5 -1] | passed |
| TestParse > Parse adds repeated powers in any order: 'x^2 + 1 + x^2' gives [1 0 2] | passed |
| TestParse > Parse adds repeated powers: 'x + 2x' gives [0 3] | passed |
| TestParse > Parse drops cancelled terms: 'x - x + 3' gives [3] | passed |
| TestParse > Parse gives the zero polynomial as an empty Poly for '0' | passed |
| TestParse > Parse gives the zero polynomial as an empty Poly for '0x^50 + 0' | passed |
| TestParse > Parse reads -x^3+2x as the coefficients [0 2 0 -1] | passed |
| TestParse > Parse reads 3x^2 - x + 4 as the coefficients [4 -1 3] | passed |
| TestParse > Parse reads 7 as the constant polynomial [7] | passed |
| TestParse > Parse reads leading zeros by value: 'x^05' is x^5, '007' is 7 and '2x^02' is 2x^2 | passed |
| TestParse > Parse reads x as [0 1] and 2x as [0 2] | passed |
| TestParse > Parse reads x^0 as the constant polynomial [1] | passed |
| TestParse > Parse rejects a character that is not part of a term, as in 'x**2', with ErrSyntax | passed |
| TestParse > Parse rejects a dangling plus sign at the end, as in '3 +', with ErrSyntax | passed |
| TestParse > Parse rejects a fractional coefficient, as in '1.5x', with ErrSyntax | passed |
| TestParse > Parse rejects a leading plus sign, as in '+x', with ErrSyntax | passed |
| TestParse > Parse rejects a negative exponent, as in 'x^-1', with ErrSyntax | passed |
| TestParse > Parse rejects a power with no digits, as in 'x^', with ErrSyntax | passed |
| TestParse > Parse rejects a repeated sign before the first term, as in '--x', with ErrSyntax | passed |
| TestParse > Parse rejects a repeated sign between terms, as in '3 - - x', with ErrSyntax | passed |
| TestParse > Parse rejects a space between a number and x, as in '3 x', with ErrSyntax | passed |
| TestParse > Parse rejects a space between the leading minus and the first term, as in '- 3' and '- x', with ErrSyntax | passed |
| TestParse > Parse rejects a space inside a power, as in 'x ^ 2', with ErrSyntax | passed |
| TestParse > Parse rejects empty text with ErrSyntax | passed |
| TestParse > Parse rejects exponent 51 with ErrSyntax | passed |
| TestParse > Parse rejects two terms without a sign between them, as in '3x^2x', with ErrSyntax | passed |
| TestString > Parse of String gives back the same polynomial for several examples | passed |
| TestString > String keeps a coefficient other than 1 or -1: [1 0 -2] is '-2x^2 + 1' | passed |
| TestString > String omits coefficient 1 before x: [0 1] is 'x' and [1 1] is 'x + 1' | passed |
| TestString > String skips zero terms: [1 0 0 1] is 'x^3 + 1' | passed |
| TestString > String writes [-1 0 1] as 'x^2 - 1' | passed |
| TestString > String writes [0 -1] as '-x' | passed |
| TestString > String writes [0 2 0 -1] as '-x^3 + 2x' with a leading minus and no space | passed |
| TestString > String writes [4 -1 3] as '3x^2 - x + 4' | passed |
| TestString > String writes a negative constant term after a sign: [-3 1] is 'x - 3' | passed |
| TestString > String writes constants: [5] as '5' and [-1] as '-1' | passed |
| TestString > String writes the zero polynomial as '0' | passed |
| TestString > String writes x^2 for [0 0 1] using x^2 and x instead of x^1 | passed |
