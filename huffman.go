package product

import (
	"errors"
	"sort"
	"strings"
)

var ErrEmpty = errors.New("empty text")
var ErrUnknownSymbol = errors.New("unknown symbol")
var ErrInvalidBits = errors.New("invalid bits")
var ErrNotPrefixFree = errors.New("codes are not prefix-free")

type hnode struct {
	weight  int
	minRune rune
	r       rune
	leaf    bool
	left    *hnode
	right   *hnode
}

func sortNodes(nodes []*hnode) {
	sort.Slice(nodes, func(i, j int) bool {
		if nodes[i].weight != nodes[j].weight {
			return nodes[i].weight < nodes[j].weight
		}
		return nodes[i].minRune < nodes[j].minRune
	})
}

func walkCodes(n *hnode, prefix string, codes map[rune]string) {
	if n.leaf {
		codes[n.r] = prefix
		return
	}
	walkCodes(n.left, prefix+"0", codes)
	walkCodes(n.right, prefix+"1", codes)
}

// BuildCodes returns an optimal prefix-free Huffman code for the runes of text.
func BuildCodes(text string) (map[rune]string, error) {
	if text == "" {
		return nil, ErrEmpty
	}
	counts := map[rune]int{}
	for _, r := range text {
		counts[r]++
	}
	if len(counts) == 1 {
		for r := range counts {
			return map[rune]string{r: "0"}, nil
		}
	}
	nodes := make([]*hnode, 0, len(counts))
	for r, c := range counts {
		nodes = append(nodes, &hnode{weight: c, minRune: r, r: r, leaf: true})
	}
	for len(nodes) > 1 {
		sortNodes(nodes)
		a, b := nodes[0], nodes[1]
		m := a.minRune
		if b.minRune < m {
			m = b.minRune
		}
		parent := &hnode{weight: a.weight + b.weight, minRune: m, left: a, right: b}
		rest := make([]*hnode, 0, len(nodes)-1)
		rest = append(rest, parent)
		rest = append(rest, nodes[2:]...)
		nodes = rest
	}
	codes := make(map[rune]string, len(counts))
	walkCodes(nodes[0], "", codes)
	return codes, nil
}

// Encode concatenates the code of each rune of text.
func Encode(text string, codes map[rune]string) (string, error) {
	var sb strings.Builder
	for _, r := range text {
		c, ok := codes[r]
		if !ok {
			return "", ErrUnknownSymbol
		}
		sb.WriteString(c)
	}
	return sb.String(), nil
}

func checkTable(codes map[rune]string) error {
	seen := make(map[string]rune, len(codes))
	for r, c := range codes {
		if c == "" {
			return ErrNotPrefixFree
		}
		if _, dup := seen[c]; dup {
			return ErrNotPrefixFree
		}
		seen[c] = r
	}
	for a := range seen {
		for b := range seen {
			if a != b && strings.HasPrefix(b, a) {
				return ErrNotPrefixFree
			}
		}
	}
	return nil
}

// Decode turns a bit string back into text using the given code table.
func Decode(bits string, codes map[rune]string) (string, error) {
	if err := checkTable(codes); err != nil {
		return "", err
	}
	for i := 0; i < len(bits); i++ {
		if bits[i] != '0' && bits[i] != '1' {
			return "", ErrInvalidBits
		}
	}
	lookup := make(map[string]rune, len(codes))
	for r, c := range codes {
		lookup[c] = r
	}
	var sb strings.Builder
	start := 0
	for i := start + 1; i <= len(bits); i++ {
		if r, ok := lookup[bits[start:i]]; ok {
			sb.WriteRune(r)
			start = i
		}
	}
	if start != len(bits) {
		return "", ErrInvalidBits
	}
	return sb.String(), nil
}

// CodeLength returns the number of bits Encode would produce for text.
func CodeLength(text string, codes map[rune]string) (int, error) {
	n := 0
	for _, r := range text {
		c, ok := codes[r]
		if !ok {
			return 0, ErrUnknownSymbol
		}
		n += len(c)
	}
	return n, nil
}
