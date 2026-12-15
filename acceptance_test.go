package product_test

import (
	"product"
	"testing"
)

func checkCase(t *testing.T, s string, wantOK bool, wantIdx int) {
	t.Helper()
	ok, idx := product.Check(s)
	if ok != wantOK || idx != wantIdx {
		t.Errorf("Check(%q) = (%v, %d), want (%v, %d)", s, ok, idx, wantOK, wantIdx)
	}
}

func TestCheck(t *testing.T) {
	t.Run("bos metin dengeli sayilir ve (true, -1) doner", func(t *testing.T) {
		checkCase(t, "", true, -1)
	})
	t.Run("() dengelidir ve (true, -1) doner", func(t *testing.T) {
		checkCase(t, "()", true, -1)
	})
	t.Run("ic ice ([{}]) dengelidir ve (true, -1) doner", func(t *testing.T) {
		checkCase(t, "([{}])", true, -1)
	})
	t.Run("ardisik (a)[b]{c} dengelidir ve (true, -1) doner", func(t *testing.T) {
		checkCase(t, "(a)[b]{c}", true, -1)
	})
	t.Run("parantez disindaki karakterler yok sayilir: a(b)c dengelidir", func(t *testing.T) {
		checkCase(t, "a(b)c", true, -1)
	})
	t.Run("eslesmeyen kapanis (] icin (false, 1) doner", func(t *testing.T) {
		checkCase(t, "(]", false, 1)
	})
	t.Run("acik parantezi olmayan kapanis a) icin (false, 1) doner", func(t *testing.T) {
		checkCase(t, "a)", false, 1)
	})
	t.Run("yanlis turde kapanis [) icin (false, 1) doner", func(t *testing.T) {
		checkCase(t, "[)", false, 1)
	})
	t.Run("ic ice yanlis eslesme ([)] icin ilk hatanin indeksi 2 doner", func(t *testing.T) {
		checkCase(t, "([)]", false, 2)
	})
	t.Run("kapanmamis parantez a( icin (false, 1) doner", func(t *testing.T) {
		checkCase(t, "a(", false, 1)
	})
	t.Run("kapanmamis parantezler arasinda en soldaki indeks doner: a(()", func(t *testing.T) {
		checkCase(t, "a(()", false, 1)
	})
	t.Run("kapanmamis parantezler arasinda en soldaki indeks doner: a(b[c", func(t *testing.T) {
		checkCase(t, "a(b[c", false, 1)
	})
	t.Run("indeksler bayt cinsindendir: 2 bayt olan e harfinden sonraki ( icin indeks 2 doner", func(t *testing.T) {
		checkCase(t, "é(", false, 2)
	})
	t.Run("indeksler bayt cinsindendir: 2 bayt olan e harfinden sonraki ) icin indeks 2 doner", func(t *testing.T) {
		checkCase(t, "é)", false, 2)
	})
	t.Run("tirnak icindeki (] yok sayilir ve metin dengeli sayilir", func(t *testing.T) {
		checkCase(t, `"(]"`, true, -1)
	})
	t.Run("tirnak icindeki acik parantez yok sayilir ve metin dengeli sayilir", func(t *testing.T) {
		checkCase(t, `"("`, true, -1)
	})
	t.Run("tirnak kapandiktan sonraki kapanis icin ilk hatanin indeksi 4 doner", func(t *testing.T) {
		checkCase(t, `"x" )`, false, 4)
	})
	t.Run("tirnak kapandiktan sonraki kapanmamis ( icin indeks 3 doner", func(t *testing.T) {
		checkCase(t, `"x"(`, false, 3)
	})
	t.Run("tirnak icindeki kacisli tirnak kapatmaz: \"\"\"\" yapisi dengelidir", func(t *testing.T) {
		checkCase(t, `"\""`, true, -1)
	})
	t.Run("tirnak icinde kacisli tirnaktan sonraki parantez yok sayilir ve metin dengeli sayilir", func(t *testing.T) {
		checkCase(t, `"a\")"`, true, -1)
	})
	t.Run("kapanmamis tirnak icin tirnagin acilis indeksi doner: a sonrasi tirnak icin indeks 2", func(t *testing.T) {
		checkCase(t, `a "abc`, false, 2)
	})
	t.Run("kacisli tirnak kapanisi engeller: a\" icin kapanmamis tirnagin indeksi 1 doner", func(t *testing.T) {
		checkCase(t, `a"\"`, false, 1)
	})
	t.Run("kapanmamis tirnak ve acik parantez birlikteyse tirnagin indeksi doner", func(t *testing.T) {
		checkCase(t, `([ "x`, false, 3)
	})
	t.Run("tirnak icindeki parantezler kapanmis tirnaktan sonra dengeli eslesir", func(t *testing.T) {
		checkCase(t, `"a" (b)`, true, -1)
	})
}
