package product

import (
	"errors"
	"fmt"
	"strings"
	"unicode"
)

// ErrPlate is returned for every plate string that does not follow the rules.
var ErrPlate = errors.New("invalid plate")

// Plate is a parsed vehicle plate.
type Plate struct {
	Province int
	Letters  string
	Number   string
}

// String returns the canonical form, for example "06 A 1234".
func (p Plate) String() string {
	return fmt.Sprintf("%02d %s %s", p.Province, p.Letters, p.Number)
}

// clean removes whitespace and hyphens and converts ASCII a-z to upper case.
// Every other character is kept so that later validation rejects it.
func clean(s string) string {
	var b strings.Builder
	for _, r := range s {
		if unicode.IsSpace(r) || r == '-' {
			continue
		}
		if r >= 'a' && r <= 'z' {
			r -= 'a' - 'A'
		}
		b.WriteRune(r)
	}
	return b.String()
}

func isDigit(c byte) bool {
	return c >= '0' && c <= '9'
}

func isLetter(c byte) bool {
	if c < 'A' || c > 'Z' {
		return false
	}
	return c != 'Q' && c != 'W' && c != 'X'
}

// ParsePlate validates and parses a plate written in any common spelling.
func ParsePlate(s string) (Plate, error) {
	c := clean(s)
	bad := func() (Plate, error) {
		return Plate{}, fmt.Errorf("%w: %q", ErrPlate, s)
	}
	if len(c) < 2 || !isDigit(c[0]) || !isDigit(c[1]) {
		return bad()
	}
	prov := int(c[0]-'0')*10 + int(c[1]-'0')
	if prov < 1 || prov > 81 {
		return bad()
	}

	i := 2
	j := i
	for j < len(c) && c[j] >= 'A' && c[j] <= 'Z' {
		if !isLetter(c[j]) {
			return bad()
		}
		j++
	}
	nl := j - i
	if nl < 1 || nl > 3 {
		return bad()
	}

	digits := c[j:]
	nd := len(digits)
	if nd == 0 {
		return bad()
	}
	for k := 0; k < nd; k++ {
		if !isDigit(digits[k]) {
			return bad()
		}
	}
	if digits[0] == '0' {
		return bad()
	}

	valid := false
	switch nl {
	case 1:
		valid = nd == 4
	case 2:
		valid = nd == 3 || nd == 4
	case 3:
		valid = nd == 2 || nd == 3
	}
	if !valid {
		return bad()
	}

	return Plate{Province: prov, Letters: c[i:j], Number: digits}, nil
}

// SameVehicle reports whether two spellings denote the same plate.
// It returns ErrPlate (wrapped) if either input is invalid.
func SameVehicle(a, b string) (bool, error) {
	pa, err := ParsePlate(a)
	if err != nil {
		return false, err
	}
	pb, err := ParsePlate(b)
	if err != nil {
		return false, err
	}
	return pa == pb, nil
}
