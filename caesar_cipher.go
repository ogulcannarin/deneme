package product

import "strings"

// normalize maps any integer shift onto the range 0..25 without overflow.
func normalize(k int) int {
	n := k % 26
	if n < 0 {
		n += 26
	}
	return n
}

// rotate shifts ASCII letters by n (already normalized to 0..25), preserving case.
// Every other byte is copied unchanged. Multi-byte UTF-8 sequences contain only
// bytes >= 0x80, so byte-wise processing never touches them.
func rotate(text string, n int) string {
	if n == 0 || text == "" {
		return text
	}
	var b strings.Builder
	b.Grow(len(text))
	for i := 0; i < len(text); i++ {
		c := text[i]
		switch {
		case c >= 'a' && c <= 'z':
			b.WriteByte('a' + byte((int(c-'a')+n)%26))
		case c >= 'A' && c <= 'Z':
			b.WriteByte('A' + byte((int(c-'A')+n)%26))
		default:
			b.WriteByte(c)
		}
	}
	return b.String()
}

// Shift moves each ASCII letter k places forward in the alphabet, wrapping around
// and preserving case. Other characters are left unchanged. k may be negative or
// greater than 26.
func Shift(text string, k int) string {
	return rotate(text, normalize(k))
}

// Unshift is the inverse of Shift: Unshift(Shift(t, k), k) == t for every t and k.
func Unshift(text string, k int) string {
	return rotate(text, (26-normalize(k))%26)
}
