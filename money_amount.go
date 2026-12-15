package product

import (
	"errors"
	"strconv"
	"strings"
)

// ErrBadAmount is returned for amount text that does not match the accepted format,
// and by Wallet for zero amounts.
var ErrBadAmount = errors.New("bad amount")

// Cents is a money amount expressed in hundredths.
type Cents int64

// ParseAmount parses "12", "12.3" or "12.34" (no sign, at most two fraction digits,
// dot separator) into Cents.
func ParseAmount(s string) (Cents, error) {
	if s == "" {
		return 0, ErrBadAmount
	}
	intPart := s
	fracPart := ""
	hasDot := false
	if i := strings.IndexByte(s, '.'); i >= 0 {
		hasDot = true
		intPart = s[:i]
		fracPart = s[i+1:]
	}
	if intPart == "" || !allDigits(intPart) {
		return 0, ErrBadAmount
	}
	if hasDot {
		if len(fracPart) < 1 || len(fracPart) > 2 || !allDigits(fracPart) {
			return 0, ErrBadAmount
		}
	}
	whole, err := strconv.ParseInt(intPart, 10, 64)
	if err != nil {
		return 0, ErrBadAmount
	}
	if whole > (1<<63-1)/100 {
		return 0, ErrBadAmount
	}
	var frac int64
	switch len(fracPart) {
	case 1:
		frac = int64(fracPart[0]-'0') * 10
	case 2:
		f, err := strconv.ParseInt(fracPart, 10, 64)
		if err != nil {
			return 0, ErrBadAmount
		}
		frac = f
	}
	return Cents(whole*100 + frac), nil
}

func allDigits(s string) bool {
	for i := 0; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return false
		}
	}
	return true
}

// String formats the amount with exactly two decimal places, e.g. 1234 -> "12.34".
func (c Cents) String() string {
	neg := c < 0
	v := int64(c)
	if neg {
		v = -v
	}
	s := strconv.FormatInt(v/100, 10) + "."
	f := strconv.FormatInt(v%100, 10)
	if len(f) < 2 {
		f = "0" + f
	}
	s += f
	if neg {
		s = "-" + s
	}
	return s
}
