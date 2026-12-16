package product

// normalize maps any int shift to the range 0..25.
func normalize(k int) int {
	m := k % 26
	if m < 0 {
		m += 26
	}
	return m
}

// rotate shifts ASCII letters by m (already in 0..25), preserving case.
// Every other byte is copied unchanged, so multi-byte UTF-8 sequences
// (whose bytes are all >= 0x80) pass through intact.
func rotate(text string, m int) string {
	if m == 0 || text == "" {
		return text
	}
	out := make([]byte, len(text))
	for i := 0; i < len(text); i++ {
		c := text[i]
		switch {
		case c >= 'A' && c <= 'Z':
			out[i] = 'A' + byte((int(c-'A')+m)%26)
		case c >= 'a' && c <= 'z':
			out[i] = 'a' + byte((int(c-'a')+m)%26)
		default:
			out[i] = c
		}
	}
	return string(out)
}

// Shift moves each ASCII letter k places forward in the alphabet, wrapping
// around, and preserves case. All other characters are left unchanged.
// k may be negative or greater than 26.
func Shift(text string, k int) string {
	return rotate(text, normalize(k))
}

// Unshift is the inverse of Shift: Unshift(Shift(t, k), k) == t.
func Unshift(text string, k int) string {
	m := normalize(k)
	return rotate(text, (26-m)%26)
}
