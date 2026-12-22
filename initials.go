package product

import (
	"strings"
	"unicode"
	"unicode/utf8"
)

// Initials returns the uppercased initials of the words in fullName,
// concatenated without separators. Turkish rules apply to the first rune of
// each word: i becomes İ and ı becomes I. Runs of whitespace, including
// leading and trailing whitespace, are ignored.
func Initials(fullName string) string {
	words := strings.Fields(fullName)
	if len(words) == 0 {
		return ""
	}
	var b strings.Builder
	for _, w := range words {
		r, size := utf8.DecodeRuneInString(w)
		if size == 0 || r == utf8.RuneError && size <= 1 {
			continue
		}
		b.WriteRune(turkishUpper(r))
	}
	return b.String()
}

// turkishUpper uppercases a single rune using Turkish casing for dotted and
// dotless i; other runes use the Unicode uppercase mapping.
func turkishUpper(r rune) rune {
	switch r {
	case 'i':
		return 'İ'
	case 'ı':
		return 'I'
	}
	return unicode.ToUpper(r)
}
