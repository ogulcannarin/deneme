package product

import "errors"

// ErrInvalid is returned for an empty departures list or for any time that is not in HH:MM form.
var ErrInvalid = errors.New("invalid input")

const minutesPerDay = 24 * 60

// parseHHMM converts a strict HH:MM (24-hour) string into minutes since midnight.
func parseHHMM(s string) (int, error) {
	if len(s) != 5 || s[2] != ':' {
		return 0, ErrInvalid
	}
	for _, i := range []int{0, 1, 3, 4} {
		if s[i] < '0' || s[i] > '9' {
			return 0, ErrInvalid
		}
	}
	hour := int(s[0]-'0')*10 + int(s[1]-'0')
	minute := int(s[3]-'0')*10 + int(s[4]-'0')
	if hour > 23 || minute > 59 {
		return 0, ErrInvalid
	}
	return hour*60 + minute, nil
}

// NextBus returns the first departure after now (strictly later than now, wrapping
// past midnight to the next day), together with the number of minutes until it.
// A departure at exactly the current minute counts as a full day (1440 minutes) away.
func NextBus(departures []string, now string) (string, int, error) {
	if len(departures) == 0 {
		return "", 0, ErrInvalid
	}
	nowMin, err := parseHHMM(now)
	if err != nil {
		return "", 0, err
	}

	bestDep := ""
	bestDiff := -1
	for _, d := range departures {
		m, err := parseHHMM(d)
		if err != nil {
			return "", 0, err
		}
		diff := (m - nowMin + minutesPerDay) % minutesPerDay
		if diff == 0 {
			diff = minutesPerDay
		}
		if bestDiff < 0 || diff < bestDiff {
			bestDiff = diff
			bestDep = d
		}
	}
	return bestDep, bestDiff, nil
}
