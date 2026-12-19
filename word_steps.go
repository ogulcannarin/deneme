package product

import (
	"errors"
)

// ErrWord is returned for invalid dictionary words or unknown query words.
var ErrWord = errors.New("invalid word")

// ErrNoPath is returned when no chain connects the two words.
var ErrNoPath = errors.New("no path between words")

// Puzzle holds a word dictionary and its one-letter-change graph.
type Puzzle struct {
	words []string
	index map[string]int
	adj   [][]int
}

// NewPuzzle validates the dictionary and builds the neighbour graph.
// Words must be non-empty and consist only of a-z. Duplicates count once.
func NewPuzzle(words []string) (*Puzzle, error) {
	p := &Puzzle{index: make(map[string]int)}
	for _, w := range words {
		if !validWord(w) {
			return nil, ErrWord
		}
		if _, ok := p.index[w]; ok {
			continue
		}
		p.index[w] = len(p.words)
		p.words = append(p.words, w)
	}
	n := len(p.words)
	p.adj = make([][]int, n)

	// Words differing in exactly one position share a wildcard pattern.
	buckets := make(map[string][]int)
	for i, w := range p.words {
		for pos := 0; pos < len(w); pos++ {
			key := w[:pos] + "*" + w[pos+1:]
			buckets[key] = append(buckets[key], i)
		}
	}
	for _, members := range buckets {
		for a := 0; a < len(members); a++ {
			for b := a + 1; b < len(members); b++ {
				x, y := members[a], members[b]
				p.adj[x] = append(p.adj[x], y)
				p.adj[y] = append(p.adj[y], x)
			}
		}
	}
	return p, nil
}

func validWord(w string) bool {
	if len(w) == 0 {
		return false
	}
	for i := 0; i < len(w); i++ {
		if w[i] < 'a' || w[i] > 'z' {
			return false
		}
	}
	return true
}

// lookup returns the index of a dictionary word or ErrWord.
func (p *Puzzle) lookup(w string) (int, error) {
	id, ok := p.index[w]
	if !ok {
		return 0, ErrWord
	}
	return id, nil
}

// bfs returns the distance of every node from src (-1 if unreachable)
// and the visited nodes in BFS order.
func (p *Puzzle) bfs(src int) ([]int, []int) {
	dist := make([]int, len(p.words))
	for i := range dist {
		dist[i] = -1
	}
	dist[src] = 0
	order := []int{src}
	for h := 0; h < len(order); h++ {
		v := order[h]
		for _, u := range p.adj[v] {
			if dist[u] < 0 {
				dist[u] = dist[v] + 1
				order = append(order, u)
			}
		}
	}
	return dist, order
}

// Solve returns the shortest chain from one word to another, choosing the
// alphabetically smallest chain when several shortest chains exist.
func (p *Puzzle) Solve(from, to string) ([]string, error) {
	f, err := p.lookup(from)
	if err != nil {
		return nil, err
	}
	t, err := p.lookup(to)
	if err != nil {
		return nil, err
	}
	if f == t {
		return []string{from}, nil
	}
	distT, _ := p.bfs(t)
	if distT[f] < 0 {
		return nil, ErrNoPath
	}
	chain := []string{p.words[f]}
	cur := f
	for distT[cur] > 0 {
		best := -1
		for _, v := range p.adj[cur] {
			if distT[v] == distT[cur]-1 && (best < 0 || p.words[v] < p.words[best]) {
				best = v
			}
		}
		chain = append(chain, p.words[best])
		cur = best
	}
	return chain, nil
}

// CountSolutions returns the number of distinct shortest chains between two words.
func (p *Puzzle) CountSolutions(from, to string) (int, error) {
	f, err := p.lookup(from)
	if err != nil {
		return 0, err
	}
	t, err := p.lookup(to)
	if err != nil {
		return 0, err
	}
	if f == t {
		return 1, nil
	}
	dist, order := p.bfs(f)
	if dist[t] < 0 {
		return 0, ErrNoPath
	}
	cnt := make([]int, len(p.words))
	cnt[f] = 1
	for _, v := range order {
		for _, u := range p.adj[v] {
			if dist[u] == dist[v]+1 {
				cnt[u] += cnt[v]
			}
		}
	}
	return cnt[t], nil
}

// Hardest returns the reachable word needing the most steps from `from`,
// with that step count. Ties go to the alphabetically smallest word.
func (p *Puzzle) Hardest(from string) (string, int, error) {
	f, err := p.lookup(from)
	if err != nil {
		return "", 0, err
	}
	dist, order := p.bfs(f)
	maxD := dist[order[len(order)-1]]
	if maxD == 0 {
		return from, 0, nil
	}
	best := -1
	for _, v := range order {
		if dist[v] == maxD && (best < 0 || p.words[v] < p.words[best]) {
			best = v
		}
	}
	return p.words[best], maxD, nil
}
