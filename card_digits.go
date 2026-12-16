package product

import "errors"

// ErrBadDigits is returned by CheckDigit when the partial number is empty or
// contains characters other than digits (after ignoring spaces, tabs, CR, LF and '-').
var ErrBadDigits = errors.New("bad digits")

// isIgnored reports whether c is a separator that is skipped when reading a number.
func isIgnored(c byte) bool {
	return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '-'
}

// collectDigits returns the digit values of s, skipping ignored separators.
// ok is false if s contains any other character.
func collectDigits(s string) (digits []int, ok bool) {
	digits = make([]int, 0, len(s))
	for i := 0; i < len(s); i++ {
		c := s[i]
		switch {
		case isIgnored(c):
			continue
		case c >= '0' && c <= '9':
			digits = append(digits, int(c-'0'))
		default:
			return nil, false
		}
	}
	return digits, true
}

// luhnSum computes the Luhn sum where the rightmost digit is doubled when
// doubleRightmost is true, and not doubled otherwise.
func luhnSum(digits []int, doubleRightmost bool) int {
	sum := 0
	double := doubleRightmost
	for i := len(digits) - 1; i >= 0; i-- {
		d := digits[i]
		if double {
			d *= 2
			if d > 9 {
				d -= 9
			}
		}
		sum += d
		double = !double
	}
	return sum
}

// Valid reports whether number passes the Luhn checksum.
// Spaces, tabs, CR, LF and '-' are ignored. The remaining text must be at
// least 2 characters long and contain only ASCII digits, otherwise Valid
// returns false.
func Valid(number string) bool {
	digits, ok := collectDigits(number)
	if !ok || len(digits) < 2 {
		return false
	}
	return luhnSum(digits, false)%10 == 0
}

// CheckDigit returns the digit (0-9) that, appended to partial, makes the
// number pass the Luhn checksum. Spaces, tabs, CR, LF and '-' are ignored.
// If the remaining text is empty or contains non-digit characters,
// CheckDigit returns ErrBadDigits.
func CheckDigit(partial string) (int, error) {
	digits, ok := collectDigits(partial)
	if !ok || len(digits) == 0 {
		return 0, ErrBadDigits
	}
	// The check digit will occupy the rightmost position (not doubled), so the
	// existing rightmost digit is doubled.
	sum := luhnSum(digits, true)
	return (10 - sum%10) % 10, nil
}
