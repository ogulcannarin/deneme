package product

import (
	"sort"
	"strings"
	"unicode"
)

// Distance returns the optimal-string-alignment edit distance between a and b,
// computed over runes. Insertion, deletion, substitution and transposition of
// two adjacent runes each cost 1, and no substring is edited more than once.
func Distance(a, b string) int {
	ra := []rune(a)
	rb := []rune(b)
	n, m := len(ra), len(rb)

	d := make([][]int, n+1)
	for i := range d {
		d[i] = make([]int, m+1)
		d[i][0] = i
	}
	for j := 0; j <= m; j++ {
		d[0][j] = j
	}

	for i := 1; i <= n; i++ {
		for j := 1; j <= m; j++ {
			cost := 1
			if ra[i-1] == rb[j-1] {
				cost = 0
			}
			v := minInt(d[i-1][j]+1, d[i][j-1]+1)
			v = minInt(v, d[i-1][j-1]+cost)
			if i > 1 && j > 1 && ra[i-1] == rb[j-2] && ra[i-2] == rb[j-1] {
				v = minInt(v, d[i-2][j-2]+1)
			}
			d[i][j] = v
		}
	}
	return d[n][m]
}

func minInt(a, b int) int {
	if a < b {
		return a
	}
	return b
}

// Dictionary holds lower-cased words with their frequencies.
type Dictionary struct {
	freq map[string]int
}

// NewDictionary builds a Dictionary from a word -> frequency map. The map is
// copied; keys are lower-cased and frequencies of equal keys are added.
func NewDictionary(freq map[string]int) *Dictionary {
	d := &Dictionary{freq: make(map[string]int, len(freq))}
	for w, f := range freq {
		d.freq[strings.ToLower(w)] += f
	}
	return d
}

type candidate struct {
	word string
	dist int
	freq int
}

// Suggest returns dictionary words within maxDist of word (after lower-casing),
// ordered by distance ascending, frequency descending, then alphabetically,
// keeping at most limit entries.
func (d *Dictionary) Suggest(word string, maxDist, limit int) []string {
	if limit <= 0 || maxDist < 0 || d == nil {
		return []string{}
	}
	q := strings.ToLower(word)
	cands := make([]candidate, 0)
	for w, f := range d.freq {
		dist := Distance(q, w)
		if dist <= maxDist {
			cands = append(cands, candidate{word: w, dist: dist, freq: f})
		}
	}
	sort.Slice(cands, func(i, j int) bool {
		if cands[i].dist != cands[j].dist {
			return cands[i].dist < cands[j].dist
		}
		if cands[i].freq != cands[j].freq {
			return cands[i].freq > cands[j].freq
		}
		return cands[i].word < cands[j].word
	})
	if len(cands) > limit {
		cands = cands[:limit]
	}
	out := make([]string, 0, len(cands))
	for _, c := range cands {
		out = append(out, c.word)
	}
	return out
}

// Correct replaces each misspelled letter run in text with its best suggestion
// within distance 2, preserving the original word's case style.
func (d *Dictionary) Correct(text string) string {
	runes := []rune(text)
	var b strings.Builder
	i := 0
	for i < len(runes) {
		if !unicode.IsLetter(runes[i]) {
			b.WriteRune(runes[i])
			i++
			continue
		}
		j := i
		for j < len(runes) && unicode.IsLetter(runes[j]) {
			j++
		}
		word := string(runes[i:j])
		b.WriteString(d.correctWord(word))
		i = j
	}
	return b.String()
}

func (d *Dictionary) correctWord(word string) string {
	lower := strings.ToLower(word)
	if _, ok := d.freq[lower]; ok {
		return word
	}
	sugg := d.Suggest(word, 2, 1)
	if len(sugg) == 0 {
		return word
	}
	best := sugg[0]

	wr := []rune(word)
	letters := 0
	allUpper := true
	for _, r := range wr {
		if unicode.IsLetter(r) {
			letters++
			if !unicode.IsUpper(r) {
				allUpper = false
			}
		}
	}
	if allUpper && letters > 1 {
		return strings.ToUpper(best)
	}
	if len(wr) > 0 && unicode.IsUpper(wr[0]) {
		sr := []rune(best)
		if len(sr) > 0 {
			sr[0] = unicode.ToUpper(sr[0])
		}
		return string(sr)
	}
	return best
}
