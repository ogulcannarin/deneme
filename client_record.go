package product

import (
	"errors"
	"strings"
)

// ErrBadClient is returned when a client's fields are invalid.
var ErrBadClient = errors.New("bad client")

// Client is a customer record.
type Client struct {
	ID    int
	Name  string
	Phone string
}

// validName reports whether name is non-blank and contains no '|' or line breaks.
func validName(name string) bool {
	if strings.TrimSpace(name) == "" {
		return false
	}
	if strings.ContainsAny(name, "|\n\r") {
		return false
	}
	return true
}

// validPhone reports whether phone is an optional leading '+' followed by 7 to 15 ASCII digits.
func validPhone(phone string) bool {
	digits := phone
	if strings.HasPrefix(digits, "+") {
		digits = digits[1:]
	}
	if len(digits) < 7 || len(digits) > 15 {
		return false
	}
	for i := 0; i < len(digits); i++ {
		c := digits[i]
		if c < '0' || c > '9' {
			return false
		}
	}
	return true
}

// NewClient builds a validated Client.
func NewClient(id int, name, phone string) (Client, error) {
	if id < 1 {
		return Client{}, ErrBadClient
	}
	if !validName(name) {
		return Client{}, ErrBadClient
	}
	if !validPhone(phone) {
		return Client{}, ErrBadClient
	}
	return Client{ID: id, Name: name, Phone: phone}, nil
}
