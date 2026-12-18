package product

import (
	"errors"
	"sort"
	"strconv"
	"strings"
	"unicode/utf8"
)

var ErrEscape = errors.New("query: bad escape")
var ErrEmptyKey = errors.New("query: empty key")
var ErrMissing = errors.New("query: missing key")
var ErrNotInt = errors.New("query: not an integer")
var ErrNotBool = errors.New("query: not a boolean")

// Values maps a query key to its values in arrival order.
type Values map[string][]string

// ParseQuery parses a URL query string. A single leading '?' is removed.
func ParseQuery(q string) (Values, error) {
	q = strings.TrimPrefix(q, "?")
	v := Values{}
	if q == "" {
		return v, nil
	}
	for _, part := range strings.Split(q, "&") {
		if part == "" {
			continue
		}
		rawKey, rawVal := part, ""
		if i := strings.IndexByte(part, '='); i >= 0 {
			rawKey, rawVal = part[:i], part[i+1:]
		}
		key, err := unescape(rawKey)
		if err != nil {
			return nil, err
		}
		val, err := unescape(rawVal)
		if err != nil {
			return nil, err
		}
		if strings.HasSuffix(key, "[]") {
			key = key[:len(key)-2]
		}
		if key == "" {
			return nil, ErrEmptyKey
		}
		v[key] = append(v[key], val)
	}
	return v, nil
}

// unescape decodes '+' as space and %XX sequences, validating UTF-8.
func unescape(s string) (string, error) {
	var b strings.Builder
	b.Grow(len(s))
	for i := 0; i < len(s); i++ {
		c := s[i]
		switch c {
		case '+':
			b.WriteByte(' ')
		case '%':
			if i+2 >= len(s) {
				return "", ErrEscape
			}
			hi, ok1 := unhex(s[i+1])
			lo, ok2 := unhex(s[i+2])
			if !ok1 || !ok2 {
				return "", ErrEscape
			}
			b.WriteByte(hi<<4 | lo)
			i += 2
		default:
			b.WriteByte(c)
		}
	}
	out := b.String()
	if !utf8.ValidString(out) {
		return "", ErrEscape
	}
	return out, nil
}

func unhex(c byte) (byte, bool) {
	switch {
	case c >= '0' && c <= '9':
		return c - '0', true
	case c >= 'a' && c <= 'f':
		return c - 'a' + 10, true
	case c >= 'A' && c <= 'F':
		return c - 'A' + 10, true
	}
	return 0, false
}

// Get returns the first value for key, or "" if absent.
func (v Values) Get(key string) string {
	vals := v[key]
	if len(vals) > 0 {
		return vals[0]
	}
	return ""
}

// Int returns the first value for key as an integer.
func (v Values) Int(key string) (int, error) {
	vals := v[key]
	if len(vals) == 0 {
		return 0, ErrMissing
	}
	s := vals[0]
	digits := s
	if strings.HasPrefix(s, "-") {
		digits = s[1:]
	}
	if digits == "" {
		return 0, ErrNotInt
	}
	for i := 0; i < len(digits); i++ {
		if digits[i] < '0' || digits[i] > '9' {
			return 0, ErrNotInt
		}
	}
	n, err := strconv.Atoi(s)
	if err != nil {
		return 0, ErrNotInt
	}
	return n, nil
}

// Bool returns the first value for key as a boolean.
func (v Values) Bool(key string) (bool, error) {
	vals := v[key]
	if len(vals) == 0 {
		return false, ErrMissing
	}
	switch strings.ToLower(vals[0]) {
	case "1", "true", "yes", "on":
		return true, nil
	case "0", "false", "no", "off":
		return false, nil
	}
	return false, ErrNotBool
}

const hexUpper = "0123456789ABCDEF"

// Encode serializes Values with sorted keys and percent-encoding.
func Encode(v Values) string {
	keys := make([]string, 0, len(v))
	for k := range v {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	var parts []string
	for _, k := range keys {
		ek := escapeQuery(k)
		for _, val := range v[k] {
			parts = append(parts, ek+"="+escapeQuery(val))
		}
	}
	return strings.Join(parts, "&")
}

func escapeQuery(s string) string {
	var b strings.Builder
	for i := 0; i < len(s); i++ {
		c := s[i]
		switch {
		case c >= 'A' && c <= 'Z', c >= 'a' && c <= 'z', c >= '0' && c <= '9',
			c == '-', c == '_', c == '.', c == '~':
			b.WriteByte(c)
		case c == ' ':
			b.WriteByte('+')
		default:
			b.WriteByte('%')
			b.WriteByte(hexUpper[c>>4])
			b.WriteByte(hexUpper[c&15])
		}
	}
	return b.String()
}
