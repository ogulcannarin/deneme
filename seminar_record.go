package product

import (
	"errors"
	"strings"
)

// ErrBadSeminar is returned when a seminar does not satisfy the record rules.
var ErrBadSeminar = errors.New("bad seminar")

// Seminar is a seminar record.
type Seminar struct {
	Code  string
	Title string
	Seats int
}

// validCode reports whether code is three ASCII uppercase letters followed by three digits.
func validCode(code string) bool {
	if len(code) != 6 {
		return false
	}
	for i := 0; i < 3; i++ {
		c := code[i]
		if c < 'A' || c > 'Z' {
			return false
		}
	}
	for i := 3; i < 6; i++ {
		c := code[i]
		if c < '0' || c > '9' {
			return false
		}
	}
	return true
}

// NewSeminar validates the fields and builds a Seminar.
func NewSeminar(code, title string, seats int) (Seminar, error) {
	if !validCode(code) {
		return Seminar{}, ErrBadSeminar
	}
	if title == "" || strings.ContainsAny(title, "|\n\r") {
		return Seminar{}, ErrBadSeminar
	}
	if seats < 1 {
		return Seminar{}, ErrBadSeminar
	}
	return Seminar{Code: code, Title: title, Seats: seats}, nil
}
