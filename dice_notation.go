package product

import (
	"errors"
	"math"
	"sort"
	"strconv"
	"strings"
)

// ErrSyntax is returned for malformed dice expressions.
var ErrSyntax = errors.New("dice: syntax error")

// ErrLimit is returned when a term exceeds the dice, sides or number limits.
var ErrLimit = errors.New("dice: limit exceeded")

const (
	maxDice   = 20
	maxSides  = 100
	maxNumber = 10000
	capValue  = 1 << 30
)

type term struct {
	neg     bool
	num     bool
	high    bool
	hasKeep bool
	value   int
	count   int
	sides   int
	keep    int
}

// Dice is a parsed dice expression.
type Dice struct {
	terms []term
}

func isSpace(c byte) bool {
	return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\v' || c == '\f'
}

func skipSpaces(s string, i int) int {
	for i < len(s) && isSpace(s[i]) {
		i++
	}
	return i
}

func parseDigits(s string, i int) (int, int, bool) {
	start := i
	v := 0
	for i < len(s) && s[i] >= '0' && s[i] <= '9' {
		if v < capValue {
			v = v*10 + int(s[i]-'0')
			if v > capValue {
				v = capValue
			}
		}
		i++
	}
	return v, i, i > start
}

// parseTerm parses one term starting at i. It returns the term, the index after
// it, whether it is syntactically valid, and whether a limit is violated.
func parseTerm(s string, i int) (term, int, bool, bool) {
	count, j, hasCount := parseDigits(s, i)
	if j < len(s) && (s[j] == 'd' || s[j] == 'D') {
		j++
		sides := 0
		if j < len(s) && s[j] == '%' {
			sides = 100
			j++
		} else {
			var ok bool
			sides, j, ok = parseDigits(s, j)
			if !ok {
				return term{}, 0, false, false
			}
		}
		if !hasCount {
			count = 1
		}
		if count == 0 || sides == 0 {
			return term{}, 0, false, false
		}
		t := term{count: count, sides: sides, keep: count, high: true}
		if j < len(s) && s[j] == 'k' {
			if j+1 >= len(s) || (s[j+1] != 'h' && s[j+1] != 'l') {
				return term{}, 0, false, false
			}
			t.high = s[j+1] == 'h'
			t.hasKeep = true
			var ok bool
			t.keep, j, ok = parseDigits(s, j+2)
			if !ok || t.keep == 0 || t.keep > count {
				return term{}, 0, false, false
			}
		}
		lim := count > maxDice || sides > maxSides
		return t, j, true, lim
	}
	if !hasCount {
		return term{}, 0, false, false
	}
	return term{num: true, value: count}, j, true, count > maxNumber
}

// Parse parses a dice notation expression such as "2d6+3" or "-d20".
func Parse(expr string) (*Dice, error) {
	s := strings.TrimSpace(expr)
	if s == "" {
		return nil, ErrSyntax
	}
	d := &Dice{}
	limit := false
	neg := false
	i := 0
	if s[0] == '-' {
		neg = true
		i = 1
	}
	for {
		i = skipSpaces(s, i)
		t, ni, ok, lim := parseTerm(s, i)
		if !ok {
			return nil, ErrSyntax
		}
		if lim {
			limit = true
		}
		t.neg = neg
		d.terms = append(d.terms, t)
		i = skipSpaces(s, ni)
		if i == len(s) {
			break
		}
		switch s[i] {
		case '+':
			neg = false
		case '-':
			neg = true
		default:
			return nil, ErrSyntax
		}
		i++
	}
	if limit {
		return nil, ErrLimit
	}
	return d, nil
}

// String returns the canonical form of the expression.
func (d *Dice) String() string {
	var b strings.Builder
	for i, t := range d.terms {
		if i == 0 {
			if t.neg {
				b.WriteByte('-')
			}
		} else if t.neg {
			b.WriteByte('-')
		} else {
			b.WriteByte('+')
		}
		if t.num {
			b.WriteString(strconv.Itoa(t.value))
			continue
		}
		b.WriteString(strconv.Itoa(t.count))
		b.WriteByte('d')
		b.WriteString(strconv.Itoa(t.sides))
		if t.hasKeep {
			if t.high {
				b.WriteString("kh")
			} else {
				b.WriteString("kl")
			}
			b.WriteString(strconv.Itoa(t.keep))
		}
	}
	return b.String()
}

// bounds returns the minimum and maximum contribution of a term.
func bounds(t term) (int, int) {
	var lo, hi int
	if t.num {
		lo, hi = t.value, t.value
	} else {
		lo = t.keep
		hi = t.keep * t.sides
	}
	if t.neg {
		lo, hi = -hi, -lo
	}
	return lo, hi
}

// Min returns the smallest possible total.
func (d *Dice) Min() int {
	sum := 0
	for _, t := range d.terms {
		lo, _ := bounds(t)
		sum += lo
	}
	return sum
}

// Max returns the largest possible total.
func (d *Dice) Max() int {
	sum := 0
	for _, t := range d.terms {
		_, hi := bounds(t)
		sum += hi
	}
	return sum
}

// Roll rolls every die from left to right using roll(sides).
func (d *Dice) Roll(roll func(sides int) int) (int, []int) {
	total := 0
	var faces []int
	for _, t := range d.terms {
		sign := 1
		if t.neg {
			sign = -1
		}
		if t.num {
			total += sign * t.value
			continue
		}
		vals := make([]int, t.count)
		for i := range vals {
			vals[i] = roll(t.sides)
		}
		faces = append(faces, vals...)
		sorted := append([]int(nil), vals...)
		sort.Ints(sorted)
		kept := 0
		if t.high {
			for _, v := range sorted[len(sorted)-t.keep:] {
				kept += v
			}
		} else {
			for _, v := range sorted[:t.keep] {
				kept += v
			}
		}
		total += sign * kept
	}
	return total, faces
}

// Chance returns the probability that the total is at least atLeast.
func (d *Dice) Chance(atLeast int) float64 {
	constant := 0
	lo := 0
	dist := []float64{1}
	for _, t := range d.terms {
		if t.num {
			if t.neg {
				constant -= t.value
			} else {
				constant += t.value
			}
			continue
		}
		kept := keptDist(t.count, t.sides, t.keep, t.high)
		tp := kept
		tl := 0
		if t.neg {
			K := len(kept) - 1
			tp = make([]float64, K+1)
			for i := range tp {
				tp[i] = kept[K-i]
			}
			tl = -K
		}
		dist = convolve(dist, tp)
		lo += tl
	}
	sum := 0.0
	for i, p := range dist {
		if lo+i+constant >= atLeast {
			sum += p
		}
	}
	if sum < 0 {
		sum = 0
	}
	if sum > 1 {
		sum = 1
	}
	return sum
}

func convolve(a, b []float64) []float64 {
	res := make([]float64, len(a)+len(b)-1)
	for i, x := range a {
		if x == 0 {
			continue
		}
		for j, y := range b {
			res[i+j] += x * y
		}
	}
	return res
}

// keptDist returns the exact distribution of the sum of the kept dice:
// p[x] is the probability that the kept sum equals x, for 0 <= x <= k*s.
// Values are processed from the extreme (highest or lowest) inwards, so the
// first dice assigned are the ones that are kept.
func keptDist(c, s, k int, high bool) []float64 {
	var bin [21][21]float64
	for n := 0; n <= 20; n++ {
		bin[n][0] = 1
		for r := 1; r <= n; r++ {
			bin[n][r] = bin[n-1][r-1] + bin[n-1][r]
		}
	}
	newGrid := func() [][][]float64 {
		g := make([][][]float64, c+1)
		for m := range g {
			g[m] = make([][]float64, k+1)
		}
		return g
	}
	dp := newGrid()
	dp[0][0] = []float64{1}
	step := func(v, avail int) {
		p := 1.0 / float64(avail)
		q := 1 - p
		ndp := newGrid()
		for m := 0; m <= c; m++ {
			for t := 0; t <= k; t++ {
				cur := dp[m][t]
				if cur == nil {
					continue
				}
				r := c - m
				for j := 0; j <= r; j++ {
					pr := bin[r][j] * math.Pow(p, float64(j)) * math.Pow(q, float64(r-j))
					if pr == 0 {
						continue
					}
					add := j
					if k-t < add {
						add = k - t
					}
					nm, nt := m+j, t+add
					if ndp[nm][nt] == nil {
						ndp[nm][nt] = make([]float64, nt*s+1)
					}
					dst := ndp[nm][nt]
					shift := add * v
					for x, pv := range cur {
						if pv != 0 {
							dst[x+shift] += pv * pr
						}
					}
				}
			}
		}
		dp = ndp
	}
	if high {
		for v := s; v >= 1; v-- {
			step(v, v)
		}
	} else {
		for v := 1; v <= s; v++ {
			step(v, s-v+1)
		}
	}
	res := dp[c][k]
	if res == nil {
		res = make([]float64, k*s+1)
	}
	return res
}
