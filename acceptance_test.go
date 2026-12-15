package product_test

import (
	"errors"
	"testing"

	"product"
)

func sameLines(a, b []string) bool {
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

func expectLines(t *testing.T, text string, width int, want []string) {
	t.Helper()
	got, err := product.Wrap(text, width)
	if err != nil {
		t.Fatalf("Wrap(%q, %d) hata verdi: %v", text, width, err)
	}
	if !sameLines(got, want) {
		t.Fatalf("Wrap(%q, %d) = %q, beklenen %q", text, width, got, want)
	}
}

func TestWrapGreedy(t *testing.T) {
	t.Run("satıra sığan kelimeler tek boşlukla birleştirilir", func(t *testing.T) {
		expectLines(t, "a b c", 5, []string{"a b c"})
	})
	t.Run("satır uzunluğu width'e tam eşitse kabul edilir", func(t *testing.T) {
		expectLines(t, "ab cd", 5, []string{"ab cd"})
	})
	t.Run("sığmayan kelime yeni satıra geçer", func(t *testing.T) {
		expectLines(t, "aaa bbb ccc", 7, []string{"aaa bbb", "ccc"})
	})
	t.Run("satır uzunluğu width'i aşmaz", func(t *testing.T) {
		expectLines(t, "aaa bbb ccc", 6, []string{"aaa", "bbb", "ccc"})
	})
	t.Run("birden fazla boşluk tek boşluğa indirilir", func(t *testing.T) {
		expectLines(t, "a   b", 10, []string{"a b"})
	})
	t.Run("baştaki ve sondaki boşluklar yok sayılır", func(t *testing.T) {
		expectLines(t, "  a b  ", 10, []string{"a b"})
	})
	t.Run("boşluk, sekme ve satır sonu kelime ayırıcıdır", func(t *testing.T) {
		expectLines(t, "a\tb\nc", 10, []string{"a b c"})
	})
	t.Run("tek kelime width'e eşitse bölünmez", func(t *testing.T) {
		expectLines(t, "abcde", 5, []string{"abcde"})
	})
}

func TestWrapLongWord(t *testing.T) {
	t.Run("width'ten uzun kelime width uzunluğunda parçalara bölünür", func(t *testing.T) {
		expectLines(t, "abcdefgh", 3, []string{"abc", "def", "gh"})
	})
	t.Run("tam katı uzunluktaki kelime kalan parça olmadan bölünür", func(t *testing.T) {
		expectLines(t, "abcdef", 3, []string{"abc", "def"})
	})
	t.Run("bölünen kelimenin ilk parçası önceki satıra eklenmez", func(t *testing.T) {
		expectLines(t, "ab abcdefgh cd", 5, []string{"ab", "abcde", "fgh", "cd"})
	})
	t.Run("bölünen kelimeden sonraki kelime yeni satırda başlar", func(t *testing.T) {
		expectLines(t, "abcdefgh x", 5, []string{"abcde", "fgh", "x"})
	})
	t.Run("width 1 kabul edilir ve her karakter ayrı satır olur", func(t *testing.T) {
		expectLines(t, "ab", 1, []string{"a", "b"})
	})
}

func TestWrapRunes(t *testing.T) {
	t.Run("uzunluk bayt değil rune sayısıyla ölçülür", func(t *testing.T) {
		expectLines(t, "ççç", 3, []string{"ççç"})
	})
	t.Run("rune sayısına göre bölme yapılır", func(t *testing.T) {
		expectLines(t, "éééé", 3, []string{"ééé", "é"})
	})
}

func TestWrapEmpty(t *testing.T) {
	t.Run("boş metin boş dilim ve nil hata döndürür", func(t *testing.T) {
		got, err := product.Wrap("", 5)
		if err != nil {
			t.Fatalf("Wrap(\"\", 5) hata verdi: %v", err)
		}
		if len(got) != 0 {
			t.Errorf("Wrap(\"\", 5) = %q, beklenen boş dilim", got)
		}
	})
	t.Run("yalnız boşluk içeren metin boş dilim döndürür", func(t *testing.T) {
		got, err := product.Wrap("  \t\n ", 5)
		if err != nil {
			t.Fatalf("yalnız boşluklu metin hata verdi: %v", err)
		}
		if len(got) != 0 {
			t.Errorf("yalnız boşluklu metin = %q, beklenen boş dilim", got)
		}
	})
}

func TestWrapWidthError(t *testing.T) {
	t.Run("width 0 ErrInvalidWidth döndürür", func(t *testing.T) {
		_, err := product.Wrap("abc", 0)
		if !errors.Is(err, product.ErrInvalidWidth) {
			t.Errorf("Wrap(\"abc\", 0) hatası = %v, beklenen ErrInvalidWidth", err)
		}
	})
	t.Run("negatif width ErrInvalidWidth döndürür", func(t *testing.T) {
		_, err := product.Wrap("abc", -1)
		if !errors.Is(err, product.ErrInvalidWidth) {
			t.Errorf("Wrap(\"abc\", -1) hatası = %v, beklenen ErrInvalidWidth", err)
		}
	})
	t.Run("width kontrolü boş metinden önce yapılır", func(t *testing.T) {
		_, err := product.Wrap("", 0)
		if !errors.Is(err, product.ErrInvalidWidth) {
			t.Errorf("Wrap(\"\", 0) hatası = %v, beklenen ErrInvalidWidth", err)
		}
		_, err = product.Wrap("   ", -3)
		if !errors.Is(err, product.ErrInvalidWidth) {
			t.Errorf("Wrap(yalnız boşluk, -3) hatası = %v, beklenen ErrInvalidWidth", err)
		}
	})
}
