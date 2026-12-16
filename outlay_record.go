package product

import "errors"

// ErrBadOutlay is returned when an outlay record or a recording request is invalid.
var ErrBadOutlay = errors.New("bad outlay")

// Outlay is a single expense record.
type Outlay struct {
	ID       int
	Day      string
	Category string
	Cents    int
	Note     string
}

// NewOutlay validates the fields and returns an Outlay.
func NewOutlay(id int, day, category string, cents int, note string) (Outlay, error) {
	if id < 1 {
		return Outlay{}, ErrBadOutlay
	}
	if !validDay(day) {
		return Outlay{}, ErrBadOutlay
	}
	if !validCategory(category) {
		return Outlay{}, ErrBadOutlay
	}
	if cents < 1 {
		return Outlay{}, ErrBadOutlay
	}
	if !validNote(note) {
		return Outlay{}, ErrBadOutlay
	}
	return Outlay{ID: id, Day: day, Category: category, Cents: cents, Note: note}, nil
}

// validNote rejects commas and any line end (LF or CR).
func validNote(n string) bool {
	for i := 0; i < len(n); i++ {
		switch n[i] {
		case ',', '\n', '\r':
			return false
		}
	}
	return true
}

// validDay checks the YYYY-AA-GG shape, month 01-12 and day 01-31 (no calendar check).
func validDay(day string) bool {
	if len(day) != 10 {
		return false
	}
	for i := 0; i < len(day); i++ {
		if i == 4 || i == 7 {
			if day[i] != '-' {
				return false
			}
			continue
		}
		if day[i] < '0' || day[i] > '9' {
			return false
		}
	}
	mm := int(day[5]-'0')*10 + int(day[6]-'0')
	dd := int(day[8]-'0')*10 + int(day[9]-'0')
	return mm >= 1 && mm <= 12 && dd >= 1 && dd <= 31
}

// validMonth checks the YYYY-AA shape with month 01-12.
func validMonth(month string) bool {
	if len(month) != 7 {
		return false
	}
	for i := 0; i < len(month); i++ {
		if i == 4 {
			if month[i] != '-' {
				return false
			}
			continue
		}
		if month[i] < '0' || month[i] > '9' {
			return false
		}
	}
	mm := int(month[5]-'0')*10 + int(month[6]-'0')
	return mm >= 1 && mm <= 12
}

// validCategory requires a non-empty string made only of a-z.
func validCategory(c string) bool {
	if len(c) == 0 {
		return false
	}
	for i := 0; i < len(c); i++ {
		if c[i] < 'a' || c[i] > 'z' {
			return false
		}
	}
	return true
}
