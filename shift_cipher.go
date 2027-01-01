package product

// normalizeMod maps any int shift to the range 0..n-1.
func normalizeMod(k, n int) int {
	m := k % n
	if m < 0 {
		m += n
	}
	return m
}

// rotate shifts ASCII letters by mL (already in 0..25) and ASCII digits by
// mD (already in 0..9), preserving letter case. Every other byte is copied
// unchanged, so multi-byte UTF-8 sequences (whose bytes are all >= 0x80)
// pass through intact.
func rotate(text string, mL, mD int) string {
	if text == "" || (mL == 0 && mD == 0) {
		return text
	}
	out := make([]byte, len(text))
	for i := 0; i < len(text); i++ {
		c := text[i]
		switch {
		case c >= 'A' && c <= 'Z':
			out[i] = 'A' + byte((int(c-'A')+mL)%26)
		case c >= 'a' && c <= 'z':
			out[i] = 'a' + byte((int(c-'a')+mL)%26)
		case c >= '0' && c <= '9':
			out[i] = '0' + byte((int(c-'0')+mD)%10)
		default:
			out[i] = c
		}
	}
	return string(out)
}

// Shift moves each ASCII letter k places forward in the alphabet (wrapping
// modulo 26, preserving case) and each ASCII digit k places forward modulo 10.
// All other characters are left unchanged. k may be negative or large.
func Shift(text string, k int) string {
	return rotate(text, normalizeMod(k, 26), normalizeMod(k, 10))
}

// Unshift is the inverse of Shift: Unshift(Shift(t, k), k) == t.
func Unshift(text string, k int) string {
	mL := normalizeMod(k, 26)
	mD := normalizeMod(k, 10)
	return rotate(text, (26-mL)%26, (10-mD)%10)
}
