package product

import (
	"errors"
	"fmt"
	"sort"
	"strconv"
	"strings"
)

// ErrSyntax reports a malformed Range header.
var ErrSyntax = errors.New("invalid Range header syntax")

// ErrUnsatisfiable reports a syntactically valid Range header that selects no byte of the file.
var ErrUnsatisfiable = errors.New("range not satisfiable")

// Span is an inclusive byte range: Start and End are both included.
type Span struct {
	Start, End int64
}

// ParseRange parses an HTTP Range header value (for example "bytes=0-99,200-,-50")
// for a file of size bytes. Elements are returned in header order, unmerged.
func ParseRange(header string, size int64) ([]Span, error) {
	header = strings.Trim(header, " \t")
	eq := strings.IndexByte(header, '=')
	if eq < 0 {
		return nil, ErrSyntax
	}
	if !strings.EqualFold(header[:eq], "bytes") {
		return nil, ErrSyntax
	}

	var spans []Span
	for _, raw := range strings.Split(header[eq+1:], ",") {
		el := strings.Trim(raw, " \t")
		if el == "" {
			continue
		}
		if strings.Count(el, "-") != 1 {
			return nil, ErrSyntax
		}
		idx := strings.IndexByte(el, '-')
		left, right := el[:idx], el[idx+1:]
		if left == "" && right == "" {
			return nil, ErrSyntax
		}

		if left == "" {
			// suffix range: last n bytes
			n, err := parseNum(right)
			if err != nil {
				return nil, err
			}
			if n == 0 || size == 0 {
				continue
			}
			if n >= size {
				spans = append(spans, Span{0, size - 1})
			} else {
				spans = append(spans, Span{size - n, size - 1})
			}
			continue
		}

		a, err := parseNum(left)
		if err != nil {
			return nil, err
		}
		if right == "" {
			// open-ended: from a to the end
			if a >= size {
				continue
			}
			spans = append(spans, Span{a, size - 1})
			continue
		}

		b, err := parseNum(right)
		if err != nil {
			return nil, err
		}
		if a > b {
			return nil, ErrSyntax
		}
		if a >= size {
			continue
		}
		if b > size-1 {
			b = size - 1
		}
		spans = append(spans, Span{a, b})
	}

	if len(spans) == 0 {
		if !hasRealElement(header[eq+1:]) {
			return nil, ErrSyntax
		}
		return nil, ErrUnsatisfiable
	}
	return spans, nil
}

// hasRealElement reports whether the list contains at least one non-empty element.
func hasRealElement(list string) bool {
	for _, raw := range strings.Split(list, ",") {
		if strings.Trim(raw, " \t") != "" {
			return true
		}
	}
	return false
}

func parseNum(s string) (int64, error) {
	if s == "" {
		return 0, ErrSyntax
	}
	for i := 0; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return 0, ErrSyntax
		}
	}
	v, err := strconv.ParseInt(s, 10, 64)
	if err != nil {
		return 0, ErrSyntax
	}
	return v, nil
}

// Coalesce sorts spans by start and merges those that overlap, touch, or are
// separated by at most gap bytes. The input slice is not modified.
func Coalesce(spans []Span, gap int64) []Span {
	if gap < 0 {
		gap = 0
	}
	cp := make([]Span, len(spans))
	copy(cp, spans)
	sort.SliceStable(cp, func(i, j int) bool { return cp[i].Start < cp[j].Start })

	out := make([]Span, 0, len(cp))
	for _, s := range cp {
		if len(out) == 0 {
			out = append(out, s)
			continue
		}
		last := &out[len(out)-1]
		// merge when s.Start - 1 - gap <= last.End (written without overflow)
		if s.Start-1-gap <= last.End {
			if s.End > last.End {
				last.End = s.End
			}
		} else {
			out = append(out, s)
		}
	}
	return out
}

// ContentRange returns the Content-Range value for span s in a file of size bytes.
func ContentRange(s Span, size int64) string {
	return fmt.Sprintf("bytes %d-%d/%d", s.Start, s.End, size)
}

// Slice serves in-memory data for a Range header. An empty or syntactically
// invalid header yields the whole data with status 200; an unsatisfiable one
// yields no parts with status 416; otherwise the coalesced spans are returned
// as parts with status 206.
func Slice(data []byte, header string) (parts [][]byte, status int) {
	if strings.Trim(header, " \t") == "" {
		return [][]byte{data}, 200
	}
	spans, err := ParseRange(header, int64(len(data)))
	if errors.Is(err, ErrSyntax) {
		return [][]byte{data}, 200
	}
	if errors.Is(err, ErrUnsatisfiable) {
		return nil, 416
	}
	if err != nil {
		return [][]byte{data}, 200
	}
	for _, s := range Coalesce(spans, 0) {
		parts = append(parts, data[s.Start:s.End+1])
	}
	return parts, 206
}
