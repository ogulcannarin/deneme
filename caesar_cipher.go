package product

// shiftByte rotates a single ASCII letter by r (already normalised to 0..25).
// Any other byte is returned unchanged, so multi-byte UTF-8 sequences pass through intact.
func shiftByte(b byte, r int) byte {
	switch {
	case b >= 'A' && b <= 'Z':
		return byte('A' + (int(b-'A')+r)%26)
	case b >= 'a' && b <= 'z':
		return byte('a' + (int(b-'a')+r)%26)
	default:
		return b
	}
}

// normalise maps any integer shift onto 0..25 without negating k,
// so math.MinInt and math.MaxInt are handled safely.
func normalise(k int) int {
	r := k % 26
	if r < 0 {
		r += 26
	}
	return r
}

// Shift moves each English letter k places forward in the alphabet,
// wrapping around, keeping letter case. Other characters are unchanged.
func Shift(text string, k int) string {
	r := normalise(k)
	if r == 0 {
		return text
	}
	buf := []byte(text)
	for i, b := range buf {
		buf[i] = shiftByte(b, r)
	}
	return string(buf)
}

// Unshift is the inverse of Shift: Unshift(Shift(t, k), k) == t.
func Unshift(text string, k int) string {
	r := normalise(k)
	return Shift(text, 26-r)
}
