package product

// Valid reports whether number passes the Luhn checksum.
//
// Only ASCII spaces (' ') are ignored. Any other character that is not an
// ASCII digit (tabs, letters, dashes, non-ASCII digits) makes the result
// false. After removing spaces, at least 2 digits must remain.
func Valid(number string) bool {
	digits := make([]int, 0, len(number))
	for i := 0; i < len(number); i++ {
		c := number[i]
		if c == ' ' {
			continue
		}
		if c < '0' || c > '9' {
			return false
		}
		digits = append(digits, int(c-'0'))
	}
	if len(digits) < 2 {
		return false
	}

	sum := 0
	double := false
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
	return sum%10 == 0
}
