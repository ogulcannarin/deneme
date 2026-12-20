package product

import (
	"errors"
	"strings"
	"unicode/utf8"
)

// ErrFormat is returned for malformed vCard input.
var ErrFormat = errors.New("vcard format error")

// Phone is a telephone entry of a card.
type Phone struct {
	Kind, Number string
}

// Card is a single vCard contact.
type Card struct {
	Name     string
	Phones   []Phone
	Emails   []string
	Birthday string
	Note     string
}

// ReadCards parses all vCards in text (CRLF or LF line endings).
func ReadCards(text string) ([]Card, error) {
	logical, err := unfold(text)
	if err != nil {
		return nil, err
	}

	var cards []Card
	var cur Card
	inCard := false

	for _, l := range logical {
		name, kind, value, err := parseLine(l)
		if err != nil {
			return nil, err
		}
		if !inCard {
			if name == "BEGIN" && strings.EqualFold(value, "VCARD") {
				inCard = true
				cur = Card{}
				continue
			}
			return nil, ErrFormat
		}
		switch name {
		case "BEGIN":
			return nil, ErrFormat
		case "END":
			if !strings.EqualFold(value, "VCARD") {
				return nil, ErrFormat
			}
			if cur.Name == "" {
				return nil, ErrFormat
			}
			cards = append(cards, cur)
			cur = Card{}
			inCard = false
		case "FN":
			cur.Name = unescape(value)
		case "TEL":
			cur.Phones = append(cur.Phones, Phone{Kind: kind, Number: value})
		case "EMAIL":
			cur.Emails = append(cur.Emails, value)
		case "BDAY":
			cur.Birthday = value
		case "NOTE":
			cur.Note = unescape(value)
		default:
			// ignored property (VERSION, ADR, ...)
		}
	}
	if inCard {
		return nil, ErrFormat
	}
	return cards, nil
}

// WriteCard renders a card as vCard text with CRLF line endings and folding.
func WriteCard(c Card) string {
	var lines []string
	lines = append(lines, "BEGIN:VCARD", "VERSION:3.0", "FN:"+escape(c.Name))
	for _, p := range c.Phones {
		if p.Number == "" {
			continue
		}
		if p.Kind == "" {
			lines = append(lines, "TEL:"+p.Number)
		} else {
			lines = append(lines, "TEL;TYPE="+p.Kind+":"+p.Number)
		}
	}
	for _, e := range c.Emails {
		if e == "" {
			continue
		}
		lines = append(lines, "EMAIL:"+e)
	}
	if c.Birthday != "" {
		lines = append(lines, "BDAY:"+c.Birthday)
	}
	if c.Note != "" {
		lines = append(lines, "NOTE:"+escape(c.Note))
	}
	lines = append(lines, "END:VCARD")

	var b strings.Builder
	for _, l := range lines {
		b.WriteString(fold(l))
		b.WriteString("\r\n")
	}
	return b.String()
}

// unfold splits text into logical lines: strips line endings, skips empty
// lines and joins continuation lines (starting with space or tab).
func unfold(text string) ([]string, error) {
	var logical []string
	for _, raw := range strings.Split(text, "\n") {
		raw = strings.TrimSuffix(raw, "\r")
		if raw == "" {
			continue
		}
		if raw[0] == ' ' || raw[0] == '\t' {
			if len(logical) == 0 {
				return nil, ErrFormat
			}
			logical[len(logical)-1] += raw[1:]
			continue
		}
		logical = append(logical, raw)
	}
	return logical, nil
}

// splitUnquoted splits s on sep bytes that are outside double quotes.
func splitUnquoted(s string, sep byte) []string {
	var parts []string
	inQ := false
	start := 0
	for i := 0; i < len(s); i++ {
		c := s[i]
		if c == '"' {
			inQ = !inQ
		} else if c == sep && !inQ {
			parts = append(parts, s[start:i])
			start = i + 1
		}
	}
	parts = append(parts, s[start:])
	return parts
}

// parseLine returns the upper-cased property name, the lower-cased first TYPE
// value, and the raw value.
func parseLine(s string) (string, string, string, error) {
	idx := -1
	inQ := false
	for i := 0; i < len(s); i++ {
		c := s[i]
		if c == '"' {
			inQ = !inQ
		} else if c == ':' && !inQ {
			idx = i
			break
		}
	}
	if idx < 0 {
		return "", "", "", ErrFormat
	}
	head := s[:idx]
	value := s[idx+1:]

	parts := splitUnquoted(head, ';')
	nm := parts[0]
	if dot := strings.LastIndexByte(nm, '.'); dot >= 0 {
		nm = nm[dot+1:]
	}
	name := strings.ToUpper(strings.TrimSpace(nm))
	if name == "" {
		return "", "", "", ErrFormat
	}

	kind := ""
	seenType := false
	for _, p := range parts[1:] {
		kv := strings.SplitN(p, "=", 2)
		key := strings.ToUpper(strings.TrimSpace(kv[0]))
		if key != "TYPE" || seenType {
			continue
		}
		seenType = true
		if len(kv) == 2 {
			first := strings.SplitN(kv[1], ",", 2)[0]
			kind = strings.ToLower(strings.TrimSpace(first))
		}
	}
	return name, kind, value, nil
}

// unescape decodes \n, \N, \, \; and \\ in FN and NOTE values.
func unescape(s string) string {
	var b strings.Builder
	for i := 0; i < len(s); i++ {
		c := s[i]
		if c == '\\' && i+1 < len(s) {
			n := s[i+1]
			switch n {
			case 'n', 'N':
				b.WriteByte('\n')
				i++
			case ',', ';', '\\':
				b.WriteByte(n)
				i++
			default:
				b.WriteByte('\\')
			}
			continue
		}
		b.WriteByte(c)
	}
	return b.String()
}

// escape encodes a value for FN and NOTE.
func escape(s string) string {
	var b strings.Builder
	for i := 0; i < len(s); i++ {
		c := s[i]
		switch c {
		case '\\':
			b.WriteString(`\\`)
		case ',':
			b.WriteString(`\,`)
		case ';':
			b.WriteString(`\;`)
		case '\n':
			b.WriteString(`\n`)
		case '\r':
			// dropped
		default:
			b.WriteByte(c)
		}
	}
	return b.String()
}

// fold splits a content line into physical lines of at most 75 bytes, joined
// by CRLF and a single space. The result has no trailing line ending.
func fold(line string) string {
	const limit = 75
	var b strings.Builder
	used := 0
	lim := limit
	for i := 0; i < len(line); {
		_, size := utf8.DecodeRuneInString(line[i:])
		seg := line[i : i+size]
		if used+size > lim {
			b.WriteString("\r\n ")
			used = 1
			lim = limit
		}
		b.WriteString(seg)
		used += size
		i += size
	}
	return b.String()
}
