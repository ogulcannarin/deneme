package product

import (
	"errors"
	"fmt"
)

// ErrInvalidDate is returned for malformed, non-existent or otherwise invalid
// dates in YYYY-MM-DD form.
var ErrInvalidDate = errors.New("invalid date")

// AddBusinessDays returns the date that is n business days after start
// (n < 0 steps backwards). Weekends and the listed holidays are skipped.
// The start date itself is not counted.
func AddBusinessDays(start string, n int, holidays []string) (string, error) {
	s, err := parseDate(start)
	if err != nil {
		return "", err
	}
	hol, err := holidaySet(holidays)
	if err != nil {
		return "", err
	}
	step := 1
	k := n
	if n < 0 {
		step = -1
		k = -n
	}
	cur := s
	for i := 0; i < k; i++ {
		cur += step
		for !isBusinessDay(cur, hol) {
			cur += step
		}
	}
	return formatDate(cur), nil
}

// BusinessDaysBetween counts business days in (start, end]. Weekends and the
// listed holidays are not counted. If end is before start, the negated count
// of business days in (end, start] is returned.
func BusinessDaysBetween(start, end string, holidays []string) (int, error) {
	s, err := parseDate(start)
	if err != nil {
		return 0, err
	}
	e, err := parseDate(end)
	if err != nil {
		return 0, err
	}
	hol, err := holidaySet(holidays)
	if err != nil {
		return 0, err
	}
	sign := 1
	lo, hi := s, e
	if e < s {
		sign = -1
		lo, hi = e, s
	}
	count := 0
	for d := lo + 1; d <= hi; d++ {
		if isBusinessDay(d, hol) {
			count++
		}
	}
	return sign * count, nil
}

func holidaySet(holidays []string) (map[int]bool, error) {
	hol := make(map[int]bool, len(holidays))
	for _, h := range holidays {
		serial, err := parseDate(h)
		if err != nil {
			return nil, err
		}
		hol[serial] = true
	}
	return hol, nil
}

// isBusinessDay reports whether the day number is a Monday-Friday that is not a holiday.
func isBusinessDay(serial int, hol map[int]bool) bool {
	// 1970-01-01 was a Thursday; with Monday=0 that is index 3.
	wd := ((serial+3)%7 + 7) % 7
	return wd < 5 && !hol[serial]
}

func invalidDate(s string) error {
	return fmt.Errorf("%w: %q", ErrInvalidDate, s)
}

// parseDate parses a strict YYYY-MM-DD string and returns the day number
// relative to 1970-01-01.
func parseDate(s string) (int, error) {
	if len(s) != 10 || s[4] != '-' || s[7] != '-' {
		return 0, invalidDate(s)
	}
	for i := 0; i < len(s); i++ {
		if i == 4 || i == 7 {
			continue
		}
		if s[i] < '0' || s[i] > '9' {
			return 0, invalidDate(s)
		}
	}
	y := digits(s[0:4])
	m := digits(s[5:7])
	d := digits(s[8:10])
	if m < 1 || m > 12 {
		return 0, invalidDate(s)
	}
	if d < 1 || d > daysInMonth(y, m) {
		return 0, invalidDate(s)
	}
	return daysFromCivil(y, m, d), nil
}

func digits(s string) int {
	n := 0
	for i := 0; i < len(s); i++ {
		n = n*10 + int(s[i]-'0')
	}
	return n
}

func isLeap(y int) bool {
	return (y%4 == 0 && y%100 != 0) || y%400 == 0
}

func daysInMonth(y, m int) int {
	switch m {
	case 2:
		if isLeap(y) {
			return 29
		}
		return 28
	case 4, 6, 9, 11:
		return 30
	default:
		return 31
	}
}

// daysFromCivil converts a proleptic Gregorian date to a day number since 1970-01-01.
func daysFromCivil(y, m, d int) int {
	if m <= 2 {
		y--
	}
	era := y / 400
	if y < 0 && y%400 != 0 {
		era = (y - 399) / 400
	}
	yoe := y - era*400
	mp := m - 3
	if m <= 2 {
		mp = m + 9
	}
	doy := (153*mp+2)/5 + d - 1
	doe := yoe*365 + yoe/4 - yoe/100 + doy
	return era*146097 + doe - 719468
}

// civilFromDays converts a day number since 1970-01-01 to y, m, d.
func civilFromDays(z int) (int, int, int) {
	z += 719468
	era := z / 146097
	if z < 0 && z%146097 != 0 {
		era = (z - 146096) / 146097
	}
	doe := z - era*146097
	yoe := (doe - doe/1460 + doe/36524 - doe/146096) / 365
	y := yoe + era*400
	doy := doe - (365*yoe + yoe/4 - yoe/100)
	mp := (5*doy + 2) / 153
	d := doy - (153*mp+2)/5 + 1
	m := mp + 3
	if mp >= 10 {
		m = mp - 9
	}
	if m <= 2 {
		y++
	}
	return y, m, d
}

func formatDate(serial int) string {
	y, m, d := civilFromDays(serial)
	return fmt.Sprintf("%04d-%02d-%02d", y, m, d)
}
