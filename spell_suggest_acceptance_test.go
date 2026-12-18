package product_test

import (
	"product"
	"testing"
)

func eqStrings(a, b []string) bool {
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

func exampleDict() *product.Dictionary {
	return product.NewDictionary(map[string]int{"hello": 10, "world": 8, "word": 3, "help": 5})
}

func TestDistance(t *testing.T) {
	t.Run("Distance(ca, abc) is 3, so a substring is never edited twice", func(t *testing.T) {
		if got := product.Distance("ca", "abc"); got != 3 {
			t.Errorf("Distance(ca, abc) = %d, want 3", got)
		}
	})
	t.Run("Distance(abcd, acbd) is 1: one adjacent transposition", func(t *testing.T) {
		if got := product.Distance("abcd", "acbd"); got != 1 {
			t.Errorf("Distance(abcd, acbd) = %d, want 1", got)
		}
	})
	t.Run("Distance(kitten, sitting) is 3", func(t *testing.T) {
		if got := product.Distance("kitten", "sitting"); got != 3 {
			t.Errorf("Distance(kitten, sitting) = %d, want 3", got)
		}
	})
	t.Run("Distance against an empty string is the length of the other string, and Distance of two empty strings is 0", func(t *testing.T) {
		if got := product.Distance("", "abc"); got != 3 {
			t.Errorf("Distance(\"\", abc) = %d, want 3", got)
		}
		if got := product.Distance("abc", ""); got != 3 {
			t.Errorf("Distance(abc, \"\") = %d, want 3", got)
		}
		if got := product.Distance("", ""); got != 0 {
			t.Errorf("Distance(\"\", \"\") = %d, want 0", got)
		}
	})
	t.Run("Distance counts runes not bytes: café versus cafe is 1 and 日本 versus 日本語 is 1", func(t *testing.T) {
		if got := product.Distance("café", "cafe"); got != 1 {
			t.Errorf("Distance(café, cafe) = %d, want 1", got)
		}
		if got := product.Distance("日本", "日本語"); got != 1 {
			t.Errorf("Distance(日本, 日本語) = %d, want 1", got)
		}
	})
	t.Run("Swapping two adjacent letters costs 1: Distance(ab, ba) is 1 and Distance(wrold, world) is 1", func(t *testing.T) {
		if got := product.Distance("ab", "ba"); got != 1 {
			t.Errorf("Distance(ab, ba) = %d, want 1", got)
		}
		if got := product.Distance("wrold", "world"); got != 1 {
			t.Errorf("Distance(wrold, world) = %d, want 1", got)
		}
	})
	t.Run("One insertion, one deletion or one substitution each cost 1", func(t *testing.T) {
		if got := product.Distance("word", "words"); got != 1 {
			t.Errorf("Distance(word, words) = %d, want 1", got)
		}
		if got := product.Distance("words", "word"); got != 1 {
			t.Errorf("Distance(words, word) = %d, want 1", got)
		}
		if got := product.Distance("cat", "cut"); got != 1 {
			t.Errorf("Distance(cat, cut) = %d, want 1", got)
		}
	})
	t.Run("Identical strings have distance 0", func(t *testing.T) {
		if got := product.Distance("hello", "hello"); got != 0 {
			t.Errorf("Distance(hello, hello) = %d, want 0", got)
		}
	})
}

func TestNewDictionary(t *testing.T) {
	t.Run("NewDictionary lower-cases stored words: Hello in the map is found by Suggest(hello, 0, 5)", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"Hello": 1})
		got := d.Suggest("hello", 0, 5)
		if !eqStrings(got, []string{"hello"}) {
			t.Errorf("Suggest(hello, 0, 5) = %q, want [hello]", got)
		}
	})
	t.Run("Keys equal after lower-casing have their frequencies added: Bat 2 plus bat 3 outranks Cat 4", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"Bat": 2, "bat": 3, "Cat": 4})
		got := d.Suggest("xat", 1, 10)
		if !eqStrings(got, []string{"bat", "cat"}) {
			t.Errorf("Suggest(xat, 1, 10) = %q, want [bat cat]", got)
		}
	})
	t.Run("NewDictionary does not modify the map passed in", func(t *testing.T) {
		m := map[string]int{"Hello": 1, "world": 2}
		product.NewDictionary(m)
		if len(m) != 2 || m["Hello"] != 1 || m["world"] != 2 {
			t.Errorf("map after NewDictionary = %v, want map[Hello:1 world:2]", m)
		}
	})
	t.Run("NewDictionary does not keep the map: changing it afterwards does not change the dictionary", func(t *testing.T) {
		m := map[string]int{"bat": 5, "cat": 4}
		d := product.NewDictionary(m)
		m["zzz"] = 5
		m["cat"] = 100
		if got := d.Suggest("zzz", 0, 5); len(got) != 0 {
			t.Errorf("Suggest(zzz, 0, 5) = %q, want empty", got)
		}
		if got := d.Suggest("xat", 1, 10); !eqStrings(got, []string{"bat", "cat"}) {
			t.Errorf("Suggest(xat, 1, 10) = %q, want [bat cat]", got)
		}
	})
}

func TestSuggest(t *testing.T) {
	t.Run("Suggest(wor, 2, 5) returns [word world]", func(t *testing.T) {
		got := exampleDict().Suggest("wor", 2, 5)
		if !eqStrings(got, []string{"word", "world"}) {
			t.Errorf("Suggest(wor, 2, 5) = %q, want [word world]", got)
		}
	})
	t.Run("A dictionary word is its own best suggestion at distance 0: Suggest(the, 0, 5) returns [the]", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"the": 1, "then": 100})
		got := d.Suggest("the", 0, 5)
		if !eqStrings(got, []string{"the"}) {
			t.Errorf("Suggest(the, 0, 5) = %q, want [the]", got)
		}
	})
	t.Run("Suggest lower-cases its word before matching: Suggest(WOR, 2, 5) returns [word world]", func(t *testing.T) {
		got := exampleDict().Suggest("WOR", 2, 5)
		if !eqStrings(got, []string{"word", "world"}) {
			t.Errorf("Suggest(WOR, 2, 5) = %q, want [word world]", got)
		}
	})
	t.Run("Suggest returns only words within maxDist: Suggest(wor, 1, 5) returns [word]", func(t *testing.T) {
		got := exampleDict().Suggest("wor", 1, 5)
		if !eqStrings(got, []string{"word"}) {
			t.Errorf("Suggest(wor, 1, 5) = %q, want [word]", got)
		}
	})
	t.Run("maxDist 0 returns nothing when the word is not in the dictionary: Suggest(wor, 0, 5) is empty", func(t *testing.T) {
		if got := exampleDict().Suggest("wor", 0, 5); len(got) != 0 {
			t.Errorf("Suggest(wor, 0, 5) = %q, want empty", got)
		}
	})
	t.Run("Suggest orders by distance ascending before frequency: Suggest(the, 1, 5) over then 100 and the 1 returns [the then]", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"then": 100, "the": 1})
		got := d.Suggest("the", 1, 5)
		if !eqStrings(got, []string{"the", "then"}) {
			t.Errorf("Suggest(the, 1, 5) = %q, want [the then]", got)
		}
	})
	t.Run("Equal distance orders by frequency descending: Suggest(xat, 1, 10) over cat 9, bat 5, hat 1 returns [cat bat hat]", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"bat": 5, "cat": 9, "hat": 1})
		got := d.Suggest("xat", 1, 10)
		if !eqStrings(got, []string{"cat", "bat", "hat"}) {
			t.Errorf("Suggest(xat, 1, 10) = %q, want [cat bat hat]", got)
		}
	})
	t.Run("Equal distance and frequency orders alphabetically: Suggest(xat, 1, 10) over bat 5 and cat 5 returns [bat cat]", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"cat": 5, "bat": 5})
		got := d.Suggest("xat", 1, 10)
		if !eqStrings(got, []string{"bat", "cat"}) {
			t.Errorf("Suggest(xat, 1, 10) = %q, want [bat cat]", got)
		}
	})
	t.Run("limit keeps only the best entries: Suggest(wor, 2, 1) returns [word]", func(t *testing.T) {
		got := exampleDict().Suggest("wor", 2, 1)
		if !eqStrings(got, []string{"word"}) {
			t.Errorf("Suggest(wor, 2, 1) = %q, want [word]", got)
		}
	})
	t.Run("limit equal to the number of matches returns all matches: Suggest(wor, 2, 2) returns [word world]", func(t *testing.T) {
		got := exampleDict().Suggest("wor", 2, 2)
		if !eqStrings(got, []string{"word", "world"}) {
			t.Errorf("Suggest(wor, 2, 2) = %q, want [word world]", got)
		}
	})
	t.Run("limit 0 and a negative limit both give an empty result", func(t *testing.T) {
		if got := exampleDict().Suggest("wor", 2, 0); len(got) != 0 {
			t.Errorf("Suggest(wor, 2, 0) = %q, want empty", got)
		}
		if got := exampleDict().Suggest("wor", 2, -1); len(got) != 0 {
			t.Errorf("Suggest(wor, 2, -1) = %q, want empty", got)
		}
	})
	t.Run("A word with no dictionary word within maxDist gives an empty result", func(t *testing.T) {
		if got := exampleDict().Suggest("qqqqqqq", 2, 5); len(got) != 0 {
			t.Errorf("Suggest(qqqqqqq, 2, 5) = %q, want empty", got)
		}
	})
}

func TestCorrect(t *testing.T) {
	t.Run("Correct(Helo, wrold! HELP me) returns Hello, world! HELP me", func(t *testing.T) {
		got := exampleDict().Correct("Helo, wrold! HELP me")
		if got != "Hello, world! HELP me" {
			t.Errorf("Correct = %q, want %q", got, "Hello, world! HELP me")
		}
	})
	t.Run("A word already in the dictionary is unchanged in any case: Correct(Hello hello) returns Hello hello", func(t *testing.T) {
		got := exampleDict().Correct("Hello hello")
		if got != "Hello hello" {
			t.Errorf("Correct(Hello hello) = %q, want %q", got, "Hello hello")
		}
	})
	t.Run("An all upper-case misspelling of more than one letter gives an upper-case suggestion: HELO becomes HELLO", func(t *testing.T) {
		got := exampleDict().Correct("HELO")
		if got != "HELLO" {
			t.Errorf("Correct(HELO) = %q, want HELLO", got)
		}
	})
	t.Run("A misspelling with an upper-case first letter gives a suggestion with its first letter upper-cased: Helo becomes Hello", func(t *testing.T) {
		got := exampleDict().Correct("Helo")
		if got != "Hello" {
			t.Errorf("Correct(Helo) = %q, want Hello", got)
		}
	})
	t.Run("A lower-case or mixed-case misspelling gives a lower-case suggestion: helo becomes hello and wrOld becomes world", func(t *testing.T) {
		if got := exampleDict().Correct("helo"); got != "hello" {
			t.Errorf("Correct(helo) = %q, want hello", got)
		}
		if got := exampleDict().Correct("wrOld"); got != "world" {
			t.Errorf("Correct(wrOld) = %q, want world", got)
		}
	})
	t.Run("A single upper-case letter counts as first-letter upper-case, not all-upper: A becomes At", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"at": 1})
		if got := d.Correct("A"); got != "At" {
			t.Errorf("Correct(A) = %q, want At", got)
		}
	})
	t.Run("A misspelling at distance 2 from a dictionary word is corrected: ab becomes abcd", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"abcd": 1})
		if got := d.Correct("ab"); got != "abcd" {
			t.Errorf("Correct(ab) = %q, want abcd", got)
		}
	})
	t.Run("A misspelling at distance 3 from every dictionary word is left unchanged: abc stays abc", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"abcdef": 1})
		if got := d.Correct("abc"); got != "abc" {
			t.Errorf("Correct(abc) = %q, want abc", got)
		}
	})
	t.Run("Correct uses the best Suggest result: xat becomes bat when bat has frequency 9 and cat has 1", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"cat": 1, "bat": 9})
		if got := d.Correct("xat"); got != "bat" {
			t.Errorf("Correct(xat) = %q, want bat", got)
		}
	})
	t.Run("A word with no suggestion stays unchanged: zzzzzzzz", func(t *testing.T) {
		if got := exampleDict().Correct("zzzzzzzz"); got != "zzzzzzzz" {
			t.Errorf("Correct(zzzzzzzz) = %q, want unchanged", got)
		}
	})
	t.Run("Text without letters is returned unchanged: 123 , !?", func(t *testing.T) {
		if got := exampleDict().Correct("123 , !?"); got != "123 , !?" {
			t.Errorf("Correct(123 , !?) = %q, want unchanged", got)
		}
	})
	t.Run("Maximal letter runs are words and other characters split them: a1t becomes at1at", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"at": 1})
		if got := d.Correct("a1t"); got != "at1at" {
			t.Errorf("Correct(a1t) = %q, want at1at", got)
		}
	})
	t.Run("Unicode letters form words: cafe becomes café and CAFE becomes CAFÉ", func(t *testing.T) {
		d := product.NewDictionary(map[string]int{"café": 1})
		if got := d.Correct("cafe"); got != "café" {
			t.Errorf("Correct(cafe) = %q, want café", got)
		}
		if got := d.Correct("CAFE"); got != "CAFÉ" {
			t.Errorf("Correct(CAFE) = %q, want CAFÉ", got)
		}
	})
}
