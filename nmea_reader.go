package product

import (
	"errors"
	"fmt"
	"strconv"
	"strings"
)

var ErrFormat = errors.New("nmea: bad format")
var ErrChecksum = errors.New("nmea: bad checksum")
var ErrNoFix = errors.New("nmea: no fix")

// Sentence is one parsed NMEA 0183 sentence.
type Sentence struct {
	Talker string
	Type   string
	Fields []string
}

// Fix is a position read from a GGA or RMC sentence.
type Fix struct {
	Seconds int
	Lat     float64
	Lon     float64
}

// Checksum returns the XOR of all bytes of body as two upper-case hex digits.
func Checksum(body string) string {
	var x byte
	for i := 0; i < len(body); i++ {
		x ^= body[i]
	}
	return fmt.Sprintf("%02X", x)
}

func isHexByte(c byte) bool {
	return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F')
}

func isAddrByte(c byte) bool {
	return (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9')
}

func allDigits(s string) bool {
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

// Parse splits and validates one NMEA sentence line.
func Parse(line string) (Sentence, error) {
	line = strings.TrimSuffix(line, "\n")
	line = strings.TrimSuffix(line, "\r")
	if !strings.HasPrefix(line, "$") {
		return Sentence{}, ErrFormat
	}
	star := strings.IndexByte(line, '*')
	if star < 0 {
		return Sentence{}, ErrFormat
	}
	body := line[1:star]
	cs := line[star+1:]
	if len(cs) != 2 || !isHexByte(cs[0]) || !isHexByte(cs[1]) {
		return Sentence{}, ErrFormat
	}

	parts := strings.Split(body, ",")
	addr := parts[0]
	if len(addr) != 5 {
		return Sentence{}, ErrFormat
	}
	for i := 0; i < len(addr); i++ {
		if !isAddrByte(addr[i]) {
			return Sentence{}, ErrFormat
		}
	}

	if Checksum(body) != strings.ToUpper(cs) {
		return Sentence{}, ErrChecksum
	}

	fields := make([]string, 0, len(parts))
	fields = append(fields, parts[1:]...)
	return Sentence{Talker: addr[:2], Type: addr[2:], Fields: fields}, nil
}

// parseTime reads hhmmss with an optional ignored fraction and returns seconds from midnight.
func parseTime(s string) (int, error) {
	intPart, frac, hasDot := strings.Cut(s, ".")
	if hasDot && !allDigits(frac) {
		return 0, ErrFormat
	}
	if len(intPart) != 6 || !allDigits(intPart) {
		return 0, ErrFormat
	}
	hh, _ := strconv.Atoi(intPart[0:2])
	mm, _ := strconv.Atoi(intPart[2:4])
	ss, _ := strconv.Atoi(intPart[4:6])
	if hh >= 24 || mm >= 60 || ss >= 60 {
		return 0, ErrFormat
	}
	return hh*3600 + mm*60 + ss, nil
}

// parseCoord reads ddmm.mmm (degLen=2) or dddmm.mmm (degLen=3) and returns decimal degrees (unsigned).
func parseCoord(s string, degLen int, maxDeg int) (float64, error) {
	intPart, frac, hasDot := strings.Cut(s, ".")
	if !hasDot || !allDigits(frac) {
		return 0, ErrFormat
	}
	if len(intPart) != degLen+2 || !allDigits(intPart) {
		return 0, ErrFormat
	}
	deg, _ := strconv.Atoi(intPart[:degLen])
	mins, err := strconv.ParseFloat(intPart[degLen:]+"."+frac, 64)
	if err != nil || mins >= 60 || deg > maxDeg {
		return 0, ErrFormat
	}
	return float64(deg) + mins/60, nil
}

func parseLat(s, hemi string) (float64, error) {
	v, err := parseCoord(s, 2, 90)
	if err != nil {
		return 0, err
	}
	switch hemi {
	case "N":
		return v, nil
	case "S":
		return -v, nil
	}
	return 0, ErrFormat
}

func parseLon(s, hemi string) (float64, error) {
	v, err := parseCoord(s, 3, 180)
	if err != nil {
		return 0, err
	}
	switch hemi {
	case "E":
		return v, nil
	case "W":
		return -v, nil
	}
	return 0, ErrFormat
}

// Position extracts a fix from a GGA or RMC sentence.
func Position(s Sentence) (Fix, error) {
	f := s.Fields
	switch s.Type {
	case "GGA":
		if len(f) < 6 {
			return Fix{}, ErrFormat
		}
		q, err := strconv.Atoi(f[5])
		if err != nil {
			return Fix{}, ErrFormat
		}
		if q == 0 {
			return Fix{}, ErrNoFix
		}
		sec, err := parseTime(f[0])
		if err != nil {
			return Fix{}, ErrFormat
		}
		lat, err := parseLat(f[1], f[2])
		if err != nil {
			return Fix{}, ErrFormat
		}
		lon, err := parseLon(f[3], f[4])
		if err != nil {
			return Fix{}, ErrFormat
		}
		return Fix{Seconds: sec, Lat: lat, Lon: lon}, nil
	case "RMC":
		if len(f) < 6 {
			return Fix{}, ErrFormat
		}
		if f[1] != "A" {
			return Fix{}, ErrNoFix
		}
		sec, err := parseTime(f[0])
		if err != nil {
			return Fix{}, ErrFormat
		}
		lat, err := parseLat(f[2], f[3])
		if err != nil {
			return Fix{}, ErrFormat
		}
		lon, err := parseLon(f[4], f[5])
		if err != nil {
			return Fix{}, ErrFormat
		}
		return Fix{Seconds: sec, Lat: lat, Lon: lon}, nil
	}
	return Fix{}, ErrFormat
}

// ReadTrack reads sentences line by line and returns the fixes and the count of bad lines.
func ReadTrack(text string) (fixes []Fix, bad int) {
	for _, raw := range strings.Split(text, "\n") {
		line := strings.TrimSpace(raw)
		if line == "" {
			continue
		}
		s, err := Parse(line)
		if err != nil {
			bad++
			continue
		}
		if s.Type != "GGA" && s.Type != "RMC" {
			continue
		}
		fix, err := Position(s)
		if err != nil {
			if errors.Is(err, ErrFormat) {
				bad++
			}
			continue
		}
		if n := len(fixes); n > 0 && fixes[n-1].Seconds == fix.Seconds {
			continue
		}
		fixes = append(fixes, fix)
	}
	return fixes, bad
}
