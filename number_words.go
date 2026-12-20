package product

import "strings"

var turkishOnes = []string{"", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"}

var turkishTens = []string{"", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"}

// NumberWords returns the Turkish written form of n in lowercase, with words
// separated by single spaces. Negative numbers are prefixed with "eksi".
func NumberWords(n int) string {
	if n == 0 {
		return "sıfır"
	}
	if n < 0 {
		u := uint64(-(n + 1)) + 1
		return strings.Join(append([]string{"eksi"}, turkishWords(u)...), " ")
	}
	return strings.Join(turkishWords(uint64(n)), " ")
}

// turkishBelow1000 writes 0..999 as words (0 yields no words).
func turkishBelow1000(n uint64) []string {
	var out []string
	h := n / 100
	r := n % 100
	if h == 1 {
		out = append(out, "yüz")
	} else if h > 1 {
		out = append(out, turkishOnes[h], "yüz")
	}
	if r >= 10 {
		out = append(out, turkishTens[r/10])
	}
	if r%10 != 0 {
		out = append(out, turkishOnes[r%10])
	}
	return out
}

// turkishWords writes an unsigned number as words; zero yields no words.
func turkishWords(n uint64) []string {
	if n < 1000 {
		return turkishBelow1000(n)
	}
	var head []string
	var word string
	var rem uint64
	switch {
	case n >= 1000000000:
		head = turkishWords(n / 1000000000)
		word = "milyar"
		rem = n % 1000000000
	case n >= 1000000:
		head = turkishWords(n / 1000000)
		word = "milyon"
		rem = n % 1000000
	default:
		hq := n / 1000
		if hq != 1 {
			head = turkishWords(hq)
		}
		word = "bin"
		rem = n % 1000
	}
	out := append([]string{}, head...)
	out = append(out, word)
	if rem > 0 {
		out = append(out, turkishWords(rem)...)
	}
	return out
}
