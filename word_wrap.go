package product

import (
	"errors"
	"strings"
)

// ErrInvalidWidth is returned by Wrap when width is less than 1.
var ErrInvalidWidth = errors.New("invalid width")

// Wrap greedily wraps text into lines of at most width runes.
// Words are separated by any Unicode whitespace; words are joined with a single space.
// A word longer than width is split into width-rune chunks, each on its own line;
// the word following a split word always starts a new line.
// Width is validated before the text: width < 1 always yields ErrInvalidWidth.
func Wrap(text string, width int) ([]string, error) {
	if width < 1 {
		return nil, ErrInvalidWidth
	}

	lines := []string{}
	cur := ""
	curLen := 0

	flush := func() {
		if curLen > 0 {
			lines = append(lines, cur)
			cur = ""
			curLen = 0
		}
	}

	for _, w := range strings.Fields(text) {
		rs := []rune(w)
		n := len(rs)

		if n > width {
			flush()
			for i := 0; i < n; i += width {
				end := i + width
				if end > n {
					end = n
				}
				lines = append(lines, string(rs[i:end]))
			}
			continue
		}

		if curLen == 0 {
			cur = w
			curLen = n
			continue
		}

		if curLen+1+n <= width {
			cur += " " + w
			curLen += 1 + n
		} else {
			flush()
			cur = w
			curLen = n
		}
	}
	flush()

	return lines, nil
}
