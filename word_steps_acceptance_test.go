package product_test

import (
	"errors"
	"testing"

	"product"
)

func mustPuzzle(t *testing.T, words []string) *product.Puzzle {
	t.Helper()
	p, err := product.NewPuzzle(words)
	if err != nil {
		t.Fatalf("NewPuzzle returned error %v", err)
	}
	return p
}

func exampleWords() []string {
	return []string{"cold", "cord", "card", "ward", "warm", "word", "worm", "wold"}
}

func gridWords() []string {
	var ws []string
	for x := 0; x < 26; x++ {
		for y := 0; y < 26; y++ {
			for z := 0; z < 4; z++ {
				ws = append(ws, string([]byte{byte('a' + x), byte('a' + y), byte('a' + z)}))
			}
		}
	}
	return ws
}

func sameChain(a, b []string) bool {
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		if a[i] != b[i] {
			return false
		}
	}
	return true
}

func wantChain(t *testing.T, got []string, err error, want ...string) {
	t.Helper()
	if err != nil {
		t.Fatalf("unexpected error %v", err)
	}
	if !sameChain(got, want) {
		t.Errorf("got chain %q, want %q", got, want)
	}
}

func wantErr(t *testing.T, err, target error) {
	t.Helper()
	if !errors.Is(err, target) {
		t.Errorf("got error %v, want %v", err, target)
	}
}

func checkHardest(t *testing.T, p *product.Puzzle, from, wantWord string, wantSteps int) {
	t.Helper()
	word, steps, err := p.Hardest(from)
	if err != nil {
		t.Fatalf("Hardest(%q) returned error %v", from, err)
	}
	if word != wantWord || steps != wantSteps {
		t.Errorf("Hardest(%q) = %q, %d; want %q, %d", from, word, steps, wantWord, wantSteps)
	}
}

func TestNewPuzzle(t *testing.T) {
	t.Run("NewPuzzle rejects a word containing an upper-case letter with ErrWord", func(t *testing.T) {
		_, err := product.NewPuzzle([]string{"cold", "Warm"})
		wantErr(t, err, product.ErrWord)
	})
	t.Run("NewPuzzle rejects an empty word with ErrWord", func(t *testing.T) {
		_, err := product.NewPuzzle([]string{"cold", ""})
		wantErr(t, err, product.ErrWord)
	})
	t.Run("NewPuzzle rejects a word containing a digit with ErrWord", func(t *testing.T) {
		_, err := product.NewPuzzle([]string{"co1d"})
		wantErr(t, err, product.ErrWord)
	})
	t.Run("NewPuzzle rejects a word containing a space with ErrWord", func(t *testing.T) {
		_, err := product.NewPuzzle([]string{"co ld"})
		wantErr(t, err, product.ErrWord)
	})
	t.Run("NewPuzzle rejects a non-ASCII letter with ErrWord", func(t *testing.T) {
		_, err := product.NewPuzzle([]string{"caf\u00e9"})
		wantErr(t, err, product.ErrWord)
	})
	t.Run("NewPuzzle rejects the characters just below a and just above z with ErrWord", func(t *testing.T) {
		for _, w := range []string{"`", "{", "a{", "`z"} {
			_, err := product.NewPuzzle([]string{w})
			wantErr(t, err, product.ErrWord)
		}
	})
	t.Run("NewPuzzle accepts the letters a and z and words of different lengths", func(t *testing.T) {
		_, err := product.NewPuzzle([]string{"a", "z", "az", "zzz"})
		if err != nil {
			t.Errorf("unexpected error %v", err)
		}
	})
	t.Run("NewPuzzle accepts the example dictionary without error", func(t *testing.T) {
		_, err := product.NewPuzzle(exampleWords())
		if err != nil {
			t.Errorf("unexpected error %v", err)
		}
	})
	t.Run("Duplicate dictionary words count once: CountSolutions from aa to bb with aa listed twice still gives 2", func(t *testing.T) {
		p := mustPuzzle(t, []string{"aa", "aa", "ab", "ba", "bb", "bb"})
		n, err := p.CountSolutions("aa", "bb")
		if err != nil {
			t.Fatalf("unexpected error %v", err)
		}
		if n != 2 {
			t.Errorf("CountSolutions = %d, want 2", n)
		}
	})
}

func TestSolve(t *testing.T) {
	t.Run("Solve returns the example chain cold cord card ward warm", func(t *testing.T) {
		p := mustPuzzle(t, exampleWords())
		got, err := p.Solve("cold", "warm")
		wantChain(t, got, err, "cold", "cord", "card", "ward", "warm")
	})
	t.Run("Solve from a word to itself returns the one-word chain", func(t *testing.T) {
		p := mustPuzzle(t, exampleWords())
		got, err := p.Solve("cold", "cold")
		wantChain(t, got, err, "cold")
	})
	t.Run("Solve with an unknown start word returns ErrWord", func(t *testing.T) {
		p := mustPuzzle(t, exampleWords())
		_, err := p.Solve("dold", "warm")
		wantErr(t, err, product.ErrWord)
	})
	t.Run("Solve with an unknown end word returns ErrWord", func(t *testing.T) {
		p := mustPuzzle(t, exampleWords())
		_, err := p.Solve("cold", "zorm")
		wantErr(t, err, product.ErrWord)
	})
	t.Run("Solve returns ErrNoPath when the two words are not connected", func(t *testing.T) {
		p := mustPuzzle(t, []string{"cat", "dog"})
		_, err := p.Solve("cat", "dog")
		wantErr(t, err, product.ErrNoPath)
	})
	t.Run("Solve returns ErrNoPath when the words have different lengths", func(t *testing.T) {
		p := mustPuzzle(t, []string{"a", "ab"})
		_, err := p.Solve("a", "ab")
		wantErr(t, err, product.ErrNoPath)
	})
	t.Run("Solve returns only dictionary words with one-letter steps: cat cot cog dog", func(t *testing.T) {
		p := mustPuzzle(t, []string{"cat", "cot", "cog", "dog"})
		got, err := p.Solve("cat", "dog")
		wantChain(t, got, err, "cat", "cot", "cog", "dog")
	})
	t.Run("Solve prefers a shorter chain over a longer one: aa ac cc", func(t *testing.T) {
		p := mustPuzzle(t, []string{"aa", "ab", "bb", "bc", "cc", "ac"})
		got, err := p.Solve("aa", "cc")
		wantChain(t, got, err, "aa", "ac", "cc")
	})
	t.Run("Solve breaks ties by the second word: aa ab bb rather than aa ba bb", func(t *testing.T) {
		p := mustPuzzle(t, []string{"aa", "ab", "ba", "bb"})
		got, err := p.Solve("aa", "bb")
		wantChain(t, got, err, "aa", "ab", "bb")
	})
	t.Run("Solve on the three-letter grid dictionary from aaa to zzd returns aaa aad azd zzd", func(t *testing.T) {
		p := mustPuzzle(t, gridWords())
		got, err := p.Solve("aaa", "zzd")
		wantChain(t, got, err, "aaa", "aad", "azd", "zzd")
	})
	t.Run("Solve from a one-letter word to another returns both ends: a z", func(t *testing.T) {
		p := mustPuzzle(t, []string{"a", "z"})
		got, err := p.Solve("a", "z")
		wantChain(t, got, err, "a", "z")
	})
}

func TestCountSolutions(t *testing.T) {
	t.Run("CountSolutions from a word to itself is 1", func(t *testing.T) {
		p := mustPuzzle(t, exampleWords())
		n, err := p.CountSolutions("cold", "cold")
		if err != nil {
			t.Fatalf("unexpected error %v", err)
		}
		if n != 1 {
			t.Errorf("CountSolutions = %d, want 1", n)
		}
	})
	t.Run("CountSolutions counts the two shortest chains from aa to bb as 2", func(t *testing.T) {
		p := mustPuzzle(t, []string{"aa", "ab", "ba", "bb"})
		n, err := p.CountSolutions("aa", "bb")
		if err != nil {
			t.Fatalf("unexpected error %v", err)
		}
		if n != 2 {
			t.Errorf("CountSolutions = %d, want 2", n)
		}
	})
	t.Run("CountSolutions is 1 when there is one shortest chain from cat to dog", func(t *testing.T) {
		p := mustPuzzle(t, []string{"cat", "cot", "cog", "dog"})
		n, err := p.CountSolutions("cat", "dog")
		if err != nil {
			t.Fatalf("unexpected error %v", err)
		}
		if n != 1 {
			t.Errorf("CountSolutions = %d, want 1", n)
		}
	})
	t.Run("CountSolutions on the three-letter grid from aaa to zzd is 6", func(t *testing.T) {
		p := mustPuzzle(t, gridWords())
		n, err := p.CountSolutions("aaa", "zzd")
		if err != nil {
			t.Fatalf("unexpected error %v", err)
		}
		if n != 6 {
			t.Errorf("CountSolutions = %d, want 6", n)
		}
	})
	t.Run("CountSolutions returns ErrNoPath when no chain exists", func(t *testing.T) {
		p := mustPuzzle(t, []string{"cat", "dog"})
		_, err := p.CountSolutions("cat", "dog")
		wantErr(t, err, product.ErrNoPath)
	})
	t.Run("CountSolutions with an unknown start or end word returns ErrWord", func(t *testing.T) {
		p := mustPuzzle(t, exampleWords())
		_, err := p.CountSolutions("dold", "warm")
		wantErr(t, err, product.ErrWord)
		_, err = p.CountSolutions("cold", "zorm")
		wantErr(t, err, product.ErrWord)
	})
	t.Run("CountSolutions on the example from cold to warm is 5", func(t *testing.T) {
		p := mustPuzzle(t, exampleWords())
		n, err := p.CountSolutions("cold", "warm")
		if err != nil {
			t.Fatalf("unexpected error %v", err)
		}
		if n != 5 {
			t.Errorf("CountSolutions = %d, want 5", n)
		}
	})
}

func TestHardest(t *testing.T) {
	t.Run("Hardest from an unknown word returns ErrWord", func(t *testing.T) {
		p := mustPuzzle(t, exampleWords())
		_, _, err := p.Hardest("dold")
		wantErr(t, err, product.ErrWord)
	})
	t.Run("Hardest from an isolated word returns that word with 0 steps", func(t *testing.T) {
		p := mustPuzzle(t, []string{"cat", "dog"})
		checkHardest(t, p, "cat", "cat", 0)
	})
	t.Run("Hardest on a path graph returns the far end with its step count: cc 4", func(t *testing.T) {
		p := mustPuzzle(t, []string{"aa", "ab", "bb", "bc", "cc"})
		checkHardest(t, p, "aa", "cc", 4)
	})
	t.Run("Hardest breaks ties by the alphabetically smallest word: ab 1", func(t *testing.T) {
		p := mustPuzzle(t, []string{"aa", "ab", "ba"})
		checkHardest(t, p, "aa", "ab", 1)
	})
	t.Run("Hardest from cold in the example returns warm with 4 steps", func(t *testing.T) {
		p := mustPuzzle(t, exampleWords())
		checkHardest(t, p, "cold", "warm", 4)
	})
	t.Run("Hardest ignores words of another length: from a gives b with 1 step", func(t *testing.T) {
		p := mustPuzzle(t, []string{"a", "b", "ab"})
		checkHardest(t, p, "a", "b", 1)
	})
}
