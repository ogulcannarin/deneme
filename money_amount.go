package product

import (
	"errors"
	"fmt"
	"math"
	"strconv"
	"strings"
)

// ErrBadAmount is returned for malformed amounts, and for zero amounts in wallet operations.
var ErrBadAmount = errors.New("bad amount")

// Cents is a monetary amount in hundredths of the currency unit.
type Cents int64

func isDigits(s string) bool {
	if s == "" {
		return false
	}
	for i := 0; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return false
		}
	}
	return true
}

// ParseAmount parses "12", "12.3" or "12.34" (no sign, at most two decimals).
func ParseAmount(s string) (Cents, error) {
	parts := strings.Split(s, ".")
	if len(parts) > 2 {
		return 0, ErrBadAmount
	}
	intPart := parts[0]
	if !isDigits(intPart) {
		return 0, ErrBadAmount
	}
	intVal, err := strconv.ParseInt(intPart, 10, 64)
	if err != nil {
		return 0, ErrBadAmount
	}
	if intVal > (math.MaxInt64-99)/100 {
		return 0, ErrBadAmount
	}
	var frac int64
	if len(parts) == 2 {
		f := parts[1]
		if !isDigits(f) || len(f) > 2 {
			return 0, ErrBadAmount
		}
		if len(f) == 1 {
			f += "0"
		}
		frac, err = strconv.ParseInt(f, 10, 64)
		if err != nil {
			return 0, ErrBadAmount
		}
	}
	return Cents(intVal*100 + frac), nil
}

// String formats the amount with exactly two decimal digits.
func (c Cents) String() string {
	neg := c < 0
	var u uint64
	if neg {
		u = uint64(-(c + 1)) + 1
	} else {
		u = uint64(c)
	}
	s := fmt.Sprintf("%d.%02d", u/100, u%100)
	if neg {
		return "-" + s
	}
	return s
}
