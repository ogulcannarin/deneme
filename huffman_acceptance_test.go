package product_test

import (
	"errors"
	"sort"
	"strings"
	"testing"

	"product"
)

var sampleTexts = []string{
	"abracadabra",
	"aaaabbc",
	"the quick brown fox jumps over the lazy dog",
	"héllo wörld ✓✓",
	"aaaaaaaabbbccd",
}

func buildOrFatal(t *testing.T, text string) map[rune]string {
	t.Helper()
	codes, err := product.BuildCodes(text)
	if err != nil {
		t.Fatalf("BuildCodes(%q) returned error %v", text, err)
	}
	return codes
}

func prefixFree(codes map[rune]string) bool {
	for r1, c1 := range codes {
		if c1 == "" || strings.Trim(c1, "01") != "" {
			return false
		}
		for r2, c2 := range codes {
			if r1 != r2 && strings.HasPrefix(c2, c1) {
				return false
			}
		}
	}
	return true
}

// optimalCost computes the minimum Huffman encoded length by repeatedly merging the two lightest weights.
func optimalCost(text string) int {
	freq := map[rune]int{}
	for _, r := range text {
		freq[r]++
	}
	if len(freq) == 1 {
		return len([]rune(text))
	}
	var w []int
	for _, f := range freq {
		w = append(w, f)
	}
	cost := 0
	for len(w) > 1 {
		sort.Ints(w)
		s := w[0] + w[1]
		cost += s
		w = append([]int{s}, w[2:]...)
	}
	return cost
}

func TestBuildCodes(t *testing.T) {
	t.Run("BuildCodes counts runes not bytes so the text \"aé\" gets codes for both 'a' and 'é'", func(t *testing.T) {
		codes := buildOrFatal(t, "aé")
		if len(codes) != 2 {
			t.Errorf("got %d codes, want 2", len(codes))
		}
		if _, ok := codes['a']; !ok {
			t.Errorf("no code for 'a'")
		}
		if _, ok := codes['é']; !ok {
			t.Errorf("no code for 'é'")
		}
	})

	t.Run("BuildCodes returns exactly one code per distinct rune of the text abracadabra", func(t *testing.T) {
		codes := buildOrFatal(t, "abracadabra")
		if len(codes) != 5 {
			t.Fatalf("got %d codes, want 5", len(codes))
		}
		for _, r := range "abrcd" {
			if _, ok := codes[r]; !ok {
				t.Errorf("no code for %q", r)
			}
		}
	})

	t.Run("BuildCodes returns codes made only of '0' and '1' characters", func(t *testing.T) {
		for _, text := range sampleTexts {
			for r, c := range buildOrFatal(t, text) {
				if c == "" || strings.Trim(c, "01") != "" {
					t.Errorf("code %q for %q is not a nonempty bit string", c, r)
				}
			}
		}
	})

	t.Run("BuildCodes returns a prefix-free code where no code is a prefix of another", func(t *testing.T) {
		for _, text := range sampleTexts {
			if !prefixFree(buildOrFatal(t, text)) {
				t.Errorf("codes for %q are not prefix-free", text)
			}
		}
	})

	t.Run("BuildCodes returns a code whose encoded length for each sample text is the minimal Huffman length", func(t *testing.T) {
		for _, text := range sampleTexts {
			codes := buildOrFatal(t, text)
			n, err := product.CodeLength(text, codes)
			if err != nil {
				t.Fatalf("CodeLength(%q) returned error %v", text, err)
			}
			if want := optimalCost(text); n != want {
				t.Errorf("encoded length of %q is %d, want minimal %d", text, n, want)
			}
		}
	})

	t.Run("For the text abracadabra the encoded length is 23 bits", func(t *testing.T) {
		text := "abracadabra"
		n, err := product.CodeLength(text, buildOrFatal(t, text))
		if err != nil {
			t.Fatalf("CodeLength returned error %v", err)
		}
		if n != 23 {
			t.Errorf("encoded length is %d, want 23", n)
		}
	})

	t.Run("A text with only one distinct rune such as aaaa gets the code \"0\" for that rune", func(t *testing.T) {
		codes := buildOrFatal(t, "aaaa")
		if len(codes) != 1 || codes['a'] != "0" {
			t.Errorf("codes = %v, want map with 'a' -> \"0\"", codes)
		}
	})

	t.Run("BuildCodes on empty text returns ErrEmpty", func(t *testing.T) {
		_, err := product.BuildCodes("")
		if !errors.Is(err, product.ErrEmpty) {
			t.Errorf("error = %v, want ErrEmpty", err)
		}
	})
}

func TestEncode(t *testing.T) {
	t.Run("Encode concatenates the code of each rune of the text in order", func(t *testing.T) {
		codes := map[rune]string{'a': "0", 'b': "10", 'c': "11"}
		got, err := product.Encode("abca", codes)
		if err != nil {
			t.Fatalf("Encode returned error %v", err)
		}
		if got != "010110" {
			t.Errorf("Encode = %q, want \"010110\"", got)
		}
	})

	t.Run("Encode of empty text returns the empty string with no error", func(t *testing.T) {
		got, err := product.Encode("", map[rune]string{'a': "0"})
		if err != nil || got != "" {
			t.Errorf("Encode(\"\") = %q, %v; want \"\", nil", got, err)
		}
	})

	t.Run("Encode returns ErrUnknownSymbol when the text contains a rune without a code", func(t *testing.T) {
		codes := map[rune]string{'a': "0", 'b': "1"}
		_, err := product.Encode("abc", codes)
		if !errors.Is(err, product.ErrUnknownSymbol) {
			t.Errorf("error = %v, want ErrUnknownSymbol", err)
		}
	})

	t.Run("Encode counts a multi-byte rune as one symbol so Encode of éa with é->0 and a->1 is 01", func(t *testing.T) {
		codes := map[rune]string{'é': "0", 'a': "1"}
		got, err := product.Encode("éa", codes)
		if err != nil || got != "01" {
			t.Errorf("Encode = %q, %v; want \"01\", nil", got, err)
		}
	})
}

func TestDecode(t *testing.T) {
	t.Run("Decode turns the output of Encode back into the original text", func(t *testing.T) {
		for _, text := range sampleTexts {
			codes := buildOrFatal(t, text)
			bits, err := product.Encode(text, codes)
			if err != nil {
				t.Fatalf("Encode(%q) returned error %v", text, err)
			}
			back, err := product.Decode(bits, codes)
			if err != nil {
				t.Fatalf("Decode returned error %v", err)
			}
			if back != text {
				t.Errorf("round trip of %q gave %q", text, back)
			}
		}
	})

	t.Run("Decode of the empty bit string returns the empty text with no error", func(t *testing.T) {
		got, err := product.Decode("", map[rune]string{'a': "0", 'b': "1"})
		if err != nil || got != "" {
			t.Errorf("Decode(\"\") = %q, %v; want \"\", nil", got, err)
		}
	})

	t.Run("Decode with the single-rune table x->0 turns 000 into xxx", func(t *testing.T) {
		got, err := product.Decode("000", map[rune]string{'x': "0"})
		if err != nil || got != "xxx" {
			t.Errorf("Decode = %q, %v; want \"xxx\", nil", got, err)
		}
	})

	t.Run("Decode with the table a->00 b->01 c->10 turns 0010 into ac", func(t *testing.T) {
		codes := map[rune]string{'a': "00", 'b': "01", 'c': "10"}
		got, err := product.Decode("0010", codes)
		if err != nil || got != "ac" {
			t.Errorf("Decode = %q, %v; want \"ac\", nil", got, err)
		}
	})

	t.Run("Decode returns ErrInvalidBits for a character other than 0 or 1", func(t *testing.T) {
		codes := map[rune]string{'a': "0", 'b': "1"}
		_, err := product.Decode("012", codes)
		if !errors.Is(err, product.ErrInvalidBits) {
			t.Errorf("error = %v, want ErrInvalidBits", err)
		}
	})

	t.Run("Decode returns ErrInvalidBits when the bits end inside a code", func(t *testing.T) {
		codes := map[rune]string{'a': "00", 'b': "01", 'c': "10"}
		_, err := product.Decode("001", codes)
		if !errors.Is(err, product.ErrInvalidBits) {
			t.Errorf("error = %v, want ErrInvalidBits", err)
		}
	})

	t.Run("Decode returns ErrInvalidBits when a bit sequence matches no code", func(t *testing.T) {
		codes := map[rune]string{'a': "00", 'b': "01", 'c': "10"}
		_, err := product.Decode("0011", codes)
		if !errors.Is(err, product.ErrInvalidBits) {
			t.Errorf("error = %v, want ErrInvalidBits", err)
		}
	})

	t.Run("Decode returns ErrNotPrefixFree when a code is empty", func(t *testing.T) {
		_, err := product.Decode("1", map[rune]string{'a': "", 'b': "1"})
		if !errors.Is(err, product.ErrNotPrefixFree) {
			t.Errorf("error = %v, want ErrNotPrefixFree", err)
		}
	})

	t.Run("Decode returns ErrNotPrefixFree when one code is a prefix of another", func(t *testing.T) {
		_, err := product.Decode("01", map[rune]string{'a': "0", 'b': "01"})
		if !errors.Is(err, product.ErrNotPrefixFree) {
			t.Errorf("error = %v, want ErrNotPrefixFree", err)
		}
	})

	t.Run("Decode returns ErrNotPrefixFree when two runes share the same code", func(t *testing.T) {
		_, err := product.Decode("01", map[rune]string{'a': "01", 'b': "01", 'c': "1"})
		if !errors.Is(err, product.ErrNotPrefixFree) {
			t.Errorf("error = %v, want ErrNotPrefixFree", err)
		}
	})

	t.Run("Decode checks the table before the bits so a shared code with invalid bits 2 gives ErrNotPrefixFree", func(t *testing.T) {
		_, err := product.Decode("2", map[rune]string{'a': "0", 'b': "0"})
		if !errors.Is(err, product.ErrNotPrefixFree) {
			t.Errorf("error = %v, want ErrNotPrefixFree", err)
		}
	})
}

func TestCodeLength(t *testing.T) {
	t.Run("CodeLength equals the number of characters Encode produces for the same text and table", func(t *testing.T) {
		for _, text := range sampleTexts {
			codes := buildOrFatal(t, text)
			bits, err := product.Encode(text, codes)
			if err != nil {
				t.Fatalf("Encode(%q) returned error %v", text, err)
			}
			n, err := product.CodeLength(text, codes)
			if err != nil {
				t.Fatalf("CodeLength(%q) returned error %v", text, err)
			}
			if n != len(bits) {
				t.Errorf("CodeLength(%q) = %d, want %d", text, n, len(bits))
			}
		}
	})

	t.Run("CodeLength of the empty text is 0 with no error", func(t *testing.T) {
		n, err := product.CodeLength("", map[rune]string{'a': "0"})
		if err != nil || n != 0 {
			t.Errorf("CodeLength(\"\") = %d, %v; want 0, nil", n, err)
		}
	})

	t.Run("CodeLength returns ErrUnknownSymbol with length 0 when a rune has no code", func(t *testing.T) {
		n, err := product.CodeLength("ab", map[rune]string{'a': "0"})
		if !errors.Is(err, product.ErrUnknownSymbol) || n != 0 {
			t.Errorf("CodeLength = %d, %v; want 0, ErrUnknownSymbol", n, err)
		}
	})
}
