package product

import (
	"errors"
	"sort"
	"strconv"
	"strings"
)

var ErrBadAddress = errors.New("bad address")
var ErrBadPrefix = errors.New("bad prefix")
var ErrHostBits = errors.New("host bits set")
var ErrRange = errors.New("first greater than last")

// Prefix is an IPv4 network: Addr is the big-endian network address and Bits the prefix length.
type Prefix struct {
	Addr uint32
	Bits int
}

// parseOctet parses a decimal octet 0-255 with no sign, no spaces and no leading zeros.
func parseOctet(s string) (uint32, bool) {
	if len(s) < 1 || len(s) > 3 {
		return 0, false
	}
	for i := 0; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return 0, false
		}
	}
	if len(s) > 1 && s[0] == '0' {
		return 0, false
	}
	n, err := strconv.Atoi(s)
	if err != nil || n > 255 {
		return 0, false
	}
	return uint32(n), true
}

// ParseIPv4 parses a dotted-quad IPv4 address into a big-endian uint32.
func ParseIPv4(s string) (uint32, error) {
	parts := strings.Split(s, ".")
	if len(parts) != 4 {
		return 0, ErrBadAddress
	}
	var ip uint32
	for _, p := range parts {
		oct, ok := parseOctet(p)
		if !ok {
			return 0, ErrBadAddress
		}
		ip = ip<<8 | oct
	}
	return ip, nil
}

// FormatIPv4 renders a big-endian uint32 as a dotted-quad string.
func FormatIPv4(ip uint32) string {
	b0 := strconv.Itoa(int(ip >> 24))
	b1 := strconv.Itoa(int((ip >> 16) & 0xFF))
	b2 := strconv.Itoa(int((ip >> 8) & 0xFF))
	b3 := strconv.Itoa(int(ip & 0xFF))
	return b0 + "." + b1 + "." + b2 + "." + b3
}

// parseBits parses a prefix length 0-32 with no sign and no leading zeros.
func parseBits(s string) (int, bool) {
	if len(s) < 1 || len(s) > 2 {
		return 0, false
	}
	for i := 0; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return 0, false
		}
	}
	if len(s) > 1 && s[0] == '0' {
		return 0, false
	}
	n, err := strconv.Atoi(s)
	if err != nil || n > 32 {
		return 0, false
	}
	return n, true
}

// ParsePrefix parses "<address>/<bits>" and rejects set host bits.
func ParsePrefix(s string) (Prefix, error) {
	idx := strings.Index(s, "/")
	if idx < 0 {
		// still report a malformed address as such
		if _, err := ParseIPv4(s); err != nil {
			return Prefix{}, ErrBadAddress
		}
		return Prefix{}, ErrBadPrefix
	}
	addr, err := ParseIPv4(s[:idx])
	if err != nil {
		return Prefix{}, ErrBadAddress
	}
	bits, ok := parseBits(s[idx+1:])
	if !ok {
		return Prefix{}, ErrBadPrefix
	}
	p := Prefix{Addr: addr, Bits: bits}
	if addr&^p.mask() != 0 {
		return Prefix{}, ErrHostBits
	}
	return p, nil
}

// mask returns the network mask for the prefix length.
func (p Prefix) mask() uint32 {
	if p.Bits <= 0 {
		return 0
	}
	if p.Bits >= 32 {
		return 0xFFFFFFFF
	}
	return ^uint32(0) << uint(32-p.Bits)
}

// String returns the canonical text form "a.b.c.d/bits".
func (p Prefix) String() string {
	return FormatIPv4(p.Addr) + "/" + strconv.Itoa(p.Bits)
}

// Contains reports whether ip lies inside the prefix.
func (p Prefix) Contains(ip uint32) bool {
	m := p.mask()
	return ip&m == p.Addr&m
}

// Size returns the number of addresses in the prefix.
func (p Prefix) Size() uint64 {
	return uint64(1) << uint(32-p.Bits)
}

// rangeToPrefixes returns the minimal CIDR cover of the inclusive range [start, end].
func rangeToPrefixes(start, end uint64) []string {
	var out []string
	cur := start
	for cur <= end {
		k := 0
		for k < 32 {
			size := uint64(1) << uint(k+1)
			if cur%size != 0 {
				break
			}
			if cur+size-1 > end {
				break
			}
			k++
		}
		p := Prefix{Addr: uint32(cur), Bits: 32 - k}
		out = append(out, p.String())
		cur += uint64(1) << uint(k)
	}
	return out
}

// Summarize returns the shortest prefix list covering exactly first..last inclusive.
func Summarize(first, last string) ([]string, error) {
	f, err := ParseIPv4(first)
	if err != nil {
		return nil, ErrBadAddress
	}
	l, err := ParseIPv4(last)
	if err != nil {
		return nil, ErrBadAddress
	}
	if f > l {
		return nil, ErrRange
	}
	return rangeToPrefixes(uint64(f), uint64(l)), nil
}

type interval struct {
	start, end uint64
}

// Aggregate returns the shortest prefix list covering the union of the given prefixes.
func Aggregate(prefixes []string) ([]string, error) {
	ivs := make([]interval, 0, len(prefixes))
	for _, s := range prefixes {
		p, err := ParsePrefix(s)
		if err != nil {
			return nil, err
		}
		start := uint64(p.Addr)
		ivs = append(ivs, interval{start: start, end: start + p.Size() - 1})
	}
	if len(ivs) == 0 {
		return []string{}, nil
	}
	sort.Slice(ivs, func(i, j int) bool {
		if ivs[i].start != ivs[j].start {
			return ivs[i].start < ivs[j].start
		}
		return ivs[i].end < ivs[j].end
	})
	merged := []interval{ivs[0]}
	for _, iv := range ivs[1:] {
		last := &merged[len(merged)-1]
		if iv.start <= last.end+1 {
			if iv.end > last.end {
				last.end = iv.end
			}
		} else {
			merged = append(merged, iv)
		}
	}
	out := []string{}
	for _, m := range merged {
		out = append(out, rangeToPrefixes(m.start, m.end)...)
	}
	return out, nil
}
