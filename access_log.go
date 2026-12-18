package product

import (
	"errors"
	"sort"
	"strconv"
	"strings"
)

// ErrFormat is returned for any line that does not match the Common Log Format as specified.
var ErrFormat = errors.New("access log: line does not match Common Log Format")

// Entry is one parsed access log line.
type Entry struct {
	Host, Ident, User   string
	Unix                int64
	Method, Path, Proto string
	Status              int
	Bytes               int64
}

// PathCount is the number of hits for one path.
type PathCount struct {
	Path string
	Hits int
}

// Report summarizes a set of access log lines.
type Report struct {
	Total, Invalid int
	Bytes          int64
	Status         map[string]int
	TopPaths       []PathCount
	First, Last    int64
}

var monthNames = [12]string{"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"}

// ParseLine parses one Common Log Format line.
func ParseLine(line string) (Entry, error) {
	var e Entry
	var ok bool
	var host, ident, user string

	rest := line
	if host, rest, ok = cutField(rest); !ok {
		return Entry{}, ErrFormat
	}
	if ident, rest, ok = cutField(rest); !ok {
		return Entry{}, ErrFormat
	}
	if user, rest, ok = cutField(rest); !ok {
		return Entry{}, ErrFormat
	}
	if ident == "-" {
		ident = ""
	}
	if user == "-" {
		user = ""
	}

	if len(rest) == 0 || rest[0] != '[' {
		return Entry{}, ErrFormat
	}
	close := strings.IndexByte(rest, ']')
	if close < 0 {
		return Entry{}, ErrFormat
	}
	dateStr := rest[1:close]
	after := rest[close+1:]
	if !strings.HasPrefix(after, " \"") {
		return Entry{}, ErrFormat
	}
	after = after[2:]
	q := strings.IndexByte(after, '"')
	if q < 0 {
		return Entry{}, ErrFormat
	}
	reqStr := after[:q]
	after = after[q+1:]
	if !strings.HasPrefix(after, " ") {
		return Entry{}, ErrFormat
	}
	tail := after[1:]

	unix, err := parseDate(dateStr)
	if err != nil {
		return Entry{}, ErrFormat
	}

	req := strings.Split(reqStr, " ")
	if len(req) != 3 || req[0] == "" || req[1] == "" || req[2] == "" {
		return Entry{}, ErrFormat
	}

	parts := strings.Split(tail, " ")
	if len(parts) != 2 {
		return Entry{}, ErrFormat
	}
	statusStr, bytesStr := parts[0], parts[1]

	if len(statusStr) != 3 || !isDigits(statusStr) {
		return Entry{}, ErrFormat
	}
	status, _ := strconv.Atoi(statusStr)
	if status < 100 || status > 599 {
		return Entry{}, ErrFormat
	}

	var bytesVal int64
	if bytesStr != "-" {
		if !isDigits(bytesStr) {
			return Entry{}, ErrFormat
		}
		bytesVal, err = strconv.ParseInt(bytesStr, 10, 64)
		if err != nil {
			return Entry{}, ErrFormat
		}
	}

	e.Host = host
	e.Ident = ident
	e.User = user
	e.Unix = unix
	e.Method = req[0]
	e.Path = req[1]
	e.Proto = req[2]
	e.Status = status
	e.Bytes = bytesVal
	return e, nil
}

// Summarize parses all lines and produces a report.
func Summarize(lines []string, topN int) Report {
	r := Report{Total: len(lines), Status: map[string]int{}}
	counts := map[string]int{}
	haveTime := false

	for _, l := range lines {
		e, err := ParseLine(l)
		if err != nil {
			r.Invalid++
			continue
		}
		r.Bytes += e.Bytes
		r.Status[strconv.Itoa(e.Status/100)+"xx"]++
		if !haveTime {
			r.First = e.Unix
			r.Last = e.Unix
			haveTime = true
		} else {
			if e.Unix < r.First {
				r.First = e.Unix
			}
			if e.Unix > r.Last {
				r.Last = e.Unix
			}
		}
		p := e.Path
		if i := strings.IndexByte(p, '?'); i >= 0 {
			p = p[:i]
		}
		counts[p]++
	}

	paths := make([]PathCount, 0, len(counts))
	for p, h := range counts {
		paths = append(paths, PathCount{Path: p, Hits: h})
	}
	sort.Slice(paths, func(i, j int) bool {
		if paths[i].Hits != paths[j].Hits {
			return paths[i].Hits > paths[j].Hits
		}
		return paths[i].Path < paths[j].Path
	})

	if topN <= 0 {
		r.TopPaths = []PathCount{}
	} else {
		if len(paths) > topN {
			paths = paths[:topN]
		}
		r.TopPaths = paths
	}
	return r
}

// cutField splits off the first space-delimited field; the field must be non-empty.
func cutField(s string) (string, string, bool) {
	i := strings.IndexByte(s, ' ')
	if i <= 0 {
		return "", "", false
	}
	return s[:i], s[i+1:], true
}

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

func isLeap(y int) bool {
	return y%400 == 0 || (y%4 == 0 && y%100 != 0)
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

// daysFromCivil returns the number of days from 1970-01-01 to the given proleptic Gregorian date.
func daysFromCivil(y, m, d int) int64 {
	yy := int64(y)
	if m <= 2 {
		yy--
	}
	var era int64
	if yy >= 0 {
		era = yy / 400
	} else {
		era = (yy - 399) / 400
	}
	yoe := yy - era*400
	mm := int64(m)
	var mp int64
	if mm > 2 {
		mp = mm - 3
	} else {
		mp = mm + 9
	}
	doy := (153*mp+2)/5 + int64(d) - 1
	doe := yoe*365 + yoe/4 - yoe/100 + doy
	return era*146097 + doe - 719468
}

// parseDate parses "DD/Mon/YYYY:HH:MM:SS ±HHMM" and returns the Unix time in UTC.
func parseDate(s string) (int64, error) {
	if len(s) != 26 {
		return 0, ErrFormat
	}
	if s[2] != '/' || s[6] != '/' || s[11] != ':' || s[14] != ':' || s[17] != ':' || s[20] != ' ' {
		return 0, ErrFormat
	}
	dayS := s[0:2]
	monS := s[3:6]
	yearS := s[7:11]
	hhS := s[12:14]
	miS := s[15:17]
	ssS := s[18:20]
	sign := s[21]
	ohS := s[22:24]
	omS := s[24:26]

	for _, p := range []string{dayS, yearS, hhS, miS, ssS, ohS, omS} {
		if !isDigits(p) {
			return 0, ErrFormat
		}
	}
	month := 0
	for i, name := range monthNames {
		if name == monS {
			month = i + 1
			break
		}
	}
	if month == 0 {
		return 0, ErrFormat
	}

	day, _ := strconv.Atoi(dayS)
	year, _ := strconv.Atoi(yearS)
	hh, _ := strconv.Atoi(hhS)
	mi, _ := strconv.Atoi(miS)
	ss, _ := strconv.Atoi(ssS)
	oh, _ := strconv.Atoi(ohS)
	om, _ := strconv.Atoi(omS)

	if day < 1 || day > daysInMonth(year, month) {
		return 0, ErrFormat
	}
	if hh > 23 || mi > 59 || ss > 59 {
		return 0, ErrFormat
	}
	if sign != '+' && sign != '-' {
		return 0, ErrFormat
	}
	if oh > 23 || om > 59 {
		return 0, ErrFormat
	}

	offset := int64(oh*3600 + om*60)
	if sign == '-' {
		offset = -offset
	}
	days := daysFromCivil(year, month, day)
	local := days*86400 + int64(hh*3600+mi*60+ss)
	return local - offset, nil
}
