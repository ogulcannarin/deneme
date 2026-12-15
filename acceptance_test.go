package product_test

import (
	"product"
	"testing"
)

func TestShift(t *testing.T) {
	t.Run("Shift her kucuk Ingilizce harfi k kadar ileri kaydirir: abc, 1 icin bcd", func(t *testing.T) {
		if got := product.Shift("abc", 1); got != "bcd" {
			t.Errorf("Shift(\"abc\", 1) = %q, want %q", got, "bcd")
		}
	})
	t.Run("Shift alfabe sonunu sarar: xyz, 3 icin abc", func(t *testing.T) {
		if got := product.Shift("xyz", 3); got != "abc" {
			t.Errorf("Shift(\"xyz\", 3) = %q, want %q", got, "abc")
		}
	})
	t.Run("Shift z harfini k=1 ile a harfine kaydirir", func(t *testing.T) {
		if got := product.Shift("z", 1); got != "a" {
			t.Errorf("Shift(\"z\", 1) = %q, want %q", got, "a")
		}
	})
	t.Run("Shift a harfini k=25 ile z harfine kaydirir", func(t *testing.T) {
		if got := product.Shift("a", 25); got != "z" {
			t.Errorf("Shift(\"a\", 25) = %q, want %q", got, "z")
		}
	})
	t.Run("Shift buyuk harf kasasini korur: ABC, 1 icin BCD", func(t *testing.T) {
		if got := product.Shift("ABC", 1); got != "BCD" {
			t.Errorf("Shift(\"ABC\", 1) = %q, want %q", got, "BCD")
		}
	})
	t.Run("Shift buyuk harfleri sarar ve kucuk harfleri korur: Hello, World! icin 3 ile Khoor, Zruog!", func(t *testing.T) {
		if got := product.Shift("Hello, World!", 3); got != "Khoor, Zruog!" {
			t.Errorf("Shift(\"Hello, World!\", 3) = %q, want %q", got, "Khoor, Zruog!")
		}
	})
	t.Run("Shift rakam, nokta, bosluk ve sembolleri degistirmeden birakir", func(t *testing.T) {
		in := "123 !@#_\t\n.,;"
		if got := product.Shift(in, 5); got != in {
			t.Errorf("Shift(%q, 5) = %q, want unchanged", in, got)
		}
	})
	t.Run("Shift Ingilizce olmayan karakterleri degistirmeden birakir: aé, 1 icin bé", func(t *testing.T) {
		if got := product.Shift("aé", 1); got != "bé" {
			t.Errorf("Shift(\"aé\", 1) = %q, want %q", got, "bé")
		}
	})
	t.Run("Shift k=0 metni degistirmez", func(t *testing.T) {
		if got := product.Shift("Hello, World!", 0); got != "Hello, World!" {
			t.Errorf("Shift(\"Hello, World!\", 0) = %q, want unchanged", got)
		}
	})
	t.Run("Shift k=26 ve k=-26 metni degistirmez", func(t *testing.T) {
		if got := product.Shift("Hello", 26); got != "Hello" {
			t.Errorf("Shift(\"Hello\", 26) = %q, want unchanged", got)
		}
		if got := product.Shift("Hello", -26); got != "Hello" {
			t.Errorf("Shift(\"Hello\", -26) = %q, want unchanged", got)
		}
	})
	t.Run("Shift negatif k ile geri kaydirir: abc, -1 icin zab", func(t *testing.T) {
		if got := product.Shift("abc", -1); got != "zab" {
			t.Errorf("Shift(\"abc\", -1) = %q, want %q", got, "zab")
		}
	})
	t.Run("Shift 26 dan buyuk k icin k mod 26 kadar kaydirir: abc, 27 icin bcd", func(t *testing.T) {
		if got := product.Shift("abc", 27); got != "bcd" {
			t.Errorf("Shift(\"abc\", 27) = %q, want %q", got, "bcd")
		}
	})
	t.Run("Shift -27 icin abc metnini zab yapar", func(t *testing.T) {
		if got := product.Shift("abc", -27); got != "zab" {
			t.Errorf("Shift(\"abc\", -27) = %q, want %q", got, "zab")
		}
	})
	t.Run("Shift bos metin icin bos metin dondurur", func(t *testing.T) {
		if got := product.Shift("", 7); got != "" {
			t.Errorf("Shift(\"\", 7) = %q, want empty", got)
		}
	})
}

func TestUnshift(t *testing.T) {
	t.Run("Unshift her harfi k kadar geri kaydirir: bcd, 1 icin abc", func(t *testing.T) {
		if got := product.Unshift("bcd", 1); got != "abc" {
			t.Errorf("Unshift(\"bcd\", 1) = %q, want %q", got, "abc")
		}
	})
	t.Run("Unshift a harfini z harfine sararak geri kaydirir: abc, 1 icin zab", func(t *testing.T) {
		if got := product.Unshift("abc", 1); got != "zab" {
			t.Errorf("Unshift(\"abc\", 1) = %q, want %q", got, "zab")
		}
	})
	t.Run("Unshift buyuk ve kucuk harf kasasini korur: Khoor, Zruog! icin 3 ile Hello, World!", func(t *testing.T) {
		if got := product.Unshift("Khoor, Zruog!", 3); got != "Hello, World!" {
			t.Errorf("Unshift(\"Khoor, Zruog!\", 3) = %q, want %q", got, "Hello, World!")
		}
	})
	t.Run("Unshift Ingilizce olmayan karakterleri degistirmeden birakir: 1 é! icin k=4", func(t *testing.T) {
		if got := product.Unshift("1 é!", 4); got != "1 é!" {
			t.Errorf("Unshift(\"1 é!\", 4) = %q, want unchanged", got)
		}
	})
	t.Run("Unshift negatif ve 26 dan buyuk k icin de calisir: Unshift(abc, -1) = bcd", func(t *testing.T) {
		if got := product.Unshift("abc", -1); got != "bcd" {
			t.Errorf("Unshift(\"abc\", -1) = %q, want %q", got, "bcd")
		}
		if got := product.Unshift("abc", 27); got != "zab" {
			t.Errorf("Unshift(\"abc\", 27) = %q, want %q", got, "zab")
		}
	})
}

func TestShiftUnshiftRoundTrip(t *testing.T) {
	t.Run("Her metin ve her k icin Unshift(Shift(t, k), k) metin t ye esittir (k -60 ile 60 arasi)", func(t *testing.T) {
		texts := []string{"", "Hello, World!", "xyzXYZ", "abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "çğş ÜĞ 123 aé", "0-9 _ ~"}
		for _, s := range texts {
			for k := -60; k <= 60; k++ {
				got := product.Unshift(product.Shift(s, k), k)
				if got != s {
					t.Fatalf("Unshift(Shift(%q, %d), %d) = %q, want %q", s, k, k, got, s)
				}
			}
		}
	})
	t.Run("Shift sonrasi Unshift Hello, World! metnini ozgun haline dondurur", func(t *testing.T) {
		if got := product.Unshift(product.Shift("Hello, World!", 13), 13); got != "Hello, World!" {
			t.Errorf("round trip = %q, want %q", got, "Hello, World!")
		}
	})
}
