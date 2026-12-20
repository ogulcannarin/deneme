package product_test

import (
	"product"
	"strings"
	"testing"
)

func checkWords(t *testing.T, n int, want string) {
	t.Helper()
	if got := product.NumberWords(n); got != want {
		t.Errorf("NumberWords(%d) = %q, want %q", n, got, want)
	}
}

func TestNumberWords(t *testing.T) {
	t.Run("0 is written as sıfır", func(t *testing.T) { checkWords(t, 0, "sıfır") })
	t.Run("1 is written as bir", func(t *testing.T) { checkWords(t, 1, "bir") })
	t.Run("10 is written as on", func(t *testing.T) { checkWords(t, 10, "on") })
	t.Run("19 is written as on dokuz", func(t *testing.T) { checkWords(t, 19, "on dokuz") })
	t.Run("20 is written as yirmi", func(t *testing.T) { checkWords(t, 20, "yirmi") })
	t.Run("99 is written as doksan dokuz", func(t *testing.T) { checkWords(t, 99, "doksan dokuz") })
	t.Run("100 is written as yüz without bir", func(t *testing.T) { checkWords(t, 100, "yüz") })
	t.Run("101 is written as yüz bir", func(t *testing.T) { checkWords(t, 101, "yüz bir") })
	t.Run("200 is written as iki yüz", func(t *testing.T) { checkWords(t, 200, "iki yüz") })
	t.Run("999 is written as dokuz yüz doksan dokuz", func(t *testing.T) { checkWords(t, 999, "dokuz yüz doksan dokuz") })
	t.Run("1000 is written as bin without leading bir", func(t *testing.T) { checkWords(t, 1000, "bin") })
	t.Run("1001 is written as bin bir", func(t *testing.T) { checkWords(t, 1001, "bin bir") })
	t.Run("1250 is written as bin iki yüz elli", func(t *testing.T) { checkWords(t, 1250, "bin iki yüz elli") })
	t.Run("2000 is written as iki bin", func(t *testing.T) { checkWords(t, 2000, "iki bin") })
	t.Run("999999 is written as dokuz yüz doksan dokuz bin dokuz yüz doksan dokuz", func(t *testing.T) {
		checkWords(t, 999999, "dokuz yüz doksan dokuz bin dokuz yüz doksan dokuz")
	})
	t.Run("1000000 is written as bir milyon", func(t *testing.T) { checkWords(t, 1000000, "bir milyon") })
	t.Run("1000001 is written as bir milyon bir", func(t *testing.T) { checkWords(t, 1000001, "bir milyon bir") })
	t.Run("1000000000 is written as bir milyar", func(t *testing.T) { checkWords(t, 1000000000, "bir milyar") })
	t.Run("999999999 is written in full with milyon and bin groups", func(t *testing.T) {
		checkWords(t, 999999999, "dokuz yüz doksan dokuz milyon dokuz yüz doksan dokuz bin dokuz yüz doksan dokuz")
	})
	t.Run("2500000003 is written as iki milyar beş yüz milyon üç", func(t *testing.T) {
		checkWords(t, 2500000003, "iki milyar beş yüz milyon üç")
	})
	t.Run("the result has single spaces and no leading or trailing space", func(t *testing.T) {
		for _, n := range []int{1250, 999999999, 2500000003} {
			s := product.NumberWords(n)
			if strings.Contains(s, "  ") || strings.HasPrefix(s, " ") || strings.HasSuffix(s, " ") {
				t.Errorf("NumberWords(%d) = %q has bad spacing", n, s)
			}
		}
	})
}
