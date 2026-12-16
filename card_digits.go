package product

// Valid reports whether number passes the Luhn checksum.
// Spaces (and tabs, CR, LF) are ignored. The remaining text must be at least
// 2 characters long and contain only ASCII digits, otherwise Valid returns false.
func Valid(number string) bool {
	digits := make([]int, 0, len(number))
	for i := 0; i < len(number); i++ {
		c := number[i]
		switch {
		case c == ' ' || c == '\t' || c == '\n' || c == '\r':
			continue
		case c >= '0' && c <= '9':
			digits = append(digits, int(c-'0'))
		default:
			return false
		}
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
