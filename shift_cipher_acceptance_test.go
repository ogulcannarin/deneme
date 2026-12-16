package product_test

import (
	"testing"

	"product"
)

func expect(t *testing.T, name, got, want string) {
	t.Helper()
	if got != want {
		t.Errorf("%s = %q, want %q", name, got, want)
	}
}

func TestShift(t *testing.T) {
	t.Run("Shift abc k=1 harflari ileri kaydirir: bcd", func(t *testing.T) {
		expect(t, "Shift(abc,1)", product.Shift("abc", 1), "bcd")
	})
	t.Run("Shift xyz k=3 alfabe sonundan basa sarar: abc", func(t *testing.T) {
		expect(t, "Shift(xyz,3)", product.Shift("xyz", 3), "abc")
	})
	t.Run("Shift buyuk harfleri ayni kurala gore kaydirir ve buyuk harf kalir: ABC", func(t *testing.T) {
		expect(t, "Shift(XYZ,3)", product.Shift("XYZ", 3), "ABC")
	})
	t.Run("Shift buyuk ve kucuk harf durumunu korur: AbZz k=1 icin BcAa", func(t *testing.T) {
		expect(t, "Shift(AbZz,1)", product.Shift("AbZz", 1), "BcAa")
	})
	t.Run("Shift rakam bosluk ve noktalama karakterlerini degistirmez", func(t *testing.T) {
		expect(t, "Shift(1 2, !?,5)", product.Shift("1 2, !?", 5), "1 2, !?")
	})
	t.Run("Shift Ingilizce olmayan harfleri degistirmez: cgs o icin ayni metin", func(t *testing.T) {
		expect(t, "Shift(çğş ö,1)", product.Shift("çğş ö", 1), "çğş ö")
	})
	t.Run("Shift bos metin icin bos metin dondurur", func(t *testing.T) {
		expect(t, "Shift(\"\",7)", product.Shift("", 7), "")
	})
	t.Run("Shift k=0 metni degistirmez", func(t *testing.T) {
		expect(t, "Shift(Hello, World!,0)", product.Shift("Hello, World!", 0), "Hello, World!")
	})
	t.Run("Shift k=26 metni degistirmez", func(t *testing.T) {
		expect(t, "Shift(Hello, World!,26)", product.Shift("Hello, World!", 26), "Hello, World!")
	})
	t.Run("Shift k=52 metni degistirmez", func(t *testing.T) {
		expect(t, "Shift(Hello, World!,52)", product.Shift("Hello, World!", 52), "Hello, World!")
	})
	t.Run("Shift k=27 k=1 ile ayni sonucu verir: bcd", func(t *testing.T) {
		expect(t, "Shift(abc,27)", product.Shift("abc", 27), "bcd")
	})
	t.Run("Shift negatif k kabul eder: abc k=-1 icin zab", func(t *testing.T) {
		expect(t, "Shift(abc,-1)", product.Shift("abc", -1), "zab")
	})
	t.Run("Shift k=-27 buyuk harfleri -27 e denk kaydirir: ABC icin ZAB", func(t *testing.T) {
		expect(t, "Shift(ABC,-27)", product.Shift("ABC", -27), "ZAB")
	})
	t.Run("Shift k=-26 metni degistirmez", func(t *testing.T) {
		expect(t, "Shift(Hello, World!,-26)", product.Shift("Hello, World!", -26), "Hello, World!")
	})
	t.Run("Shift standart ornek Hello World k=3 icin Khoor Zruog verir", func(t *testing.T) {
		expect(t, "Shift(Hello, World!,3)", product.Shift("Hello, World!", 3), "Khoor, Zruog!")
	})
}

func TestUnshift(t *testing.T) {
	t.Run("Unshift bcd k=1 harflarini geri kaydirir: abc", func(t *testing.T) {
		expect(t, "Unshift(bcd,1)", product.Unshift("bcd", 1), "abc")
	})
	t.Run("Unshift abc k=1 alfabe basindan sona sarar: zab", func(t *testing.T) {
		expect(t, "Unshift(abc,1)", product.Unshift("abc", 1), "zab")
	})
	t.Run("Unshift buyuk ve kucuk harf durumunu korur: BcAa k=1 icin AbZz", func(t *testing.T) {
		expect(t, "Unshift(BcAa,1)", product.Unshift("BcAa", 1), "AbZz")
	})
	t.Run("Unshift rakam bosluk ve noktalama karakterlerini degistirmez", func(t *testing.T) {
		expect(t, "Unshift(1 2, !?,5)", product.Unshift("1 2, !?", 5), "1 2, !?")
	})
	t.Run("Unshift Ingilizce olmayan harfleri degistirmez", func(t *testing.T) {
		expect(t, "Unshift(çğş ö,1)", product.Unshift("çğş ö", 1), "çğş ö")
	})
	t.Run("Unshift bos metin icin bos metin dondurur", func(t *testing.T) {
		expect(t, "Unshift(\"\",7)", product.Unshift("", 7), "")
	})
	t.Run("Unshift k=0 metni degistirmez", func(t *testing.T) {
		expect(t, "Unshift(Hello, World!,0)", product.Unshift("Hello, World!", 0), "Hello, World!")
	})
	t.Run("Unshift k=26 metni degistirmez", func(t *testing.T) {
		expect(t, "Unshift(Hello, World!,26)", product.Unshift("Hello, World!", 26), "Hello, World!")
	})
	t.Run("Unshift k=27 k=1 ile ayni sonucu verir: abc icin zab", func(t *testing.T) {
		expect(t, "Unshift(abc,27)", product.Unshift("abc", 27), "zab")
	})
	t.Run("Unshift negatif k kabul eder: zab k=-1 icin abc", func(t *testing.T) {
		expect(t, "Unshift(zab,-1)", product.Unshift("zab", -1), "abc")
	})
	t.Run("Unshift k=-27 buyuk harfleri -27 ile geri kaydirir: ZAB icin ABC", func(t *testing.T) {
		expect(t, "Unshift(ZAB,-27)", product.Unshift("ZAB", -27), "ABC")
	})
	t.Run("Unshift standart ornek Khoor Zruog k=3 icin Hello World verir", func(t *testing.T) {
		expect(t, "Unshift(Khoor, Zruog!,3)", product.Unshift("Khoor, Zruog!", 3), "Hello, World!")
	})
}

func TestShiftUnshiftRoundTrip(t *testing.T) {
	t.Run("Unshift Shift sonucunu her metin ve k icin orijinal metne geri dondurur", func(t *testing.T) {
		expect(t, "Shift(abc,1) on kontrolu", product.Shift("abc", 1), "bcd")
		texts := []string{"Hello, World!", "abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "Zz 0-9 çğ", ""}
		ks := []int{0, 1, 13, 25, 26, 27, -1, -26, -27, 100, -100}
		for _, text := range texts {
			for _, k := range ks {
				enc := product.Shift(text, k)
				if got := product.Unshift(enc, k); got != text {
					t.Errorf("Unshift(Shift(%q,%d),%d) = %q, want %q", text, k, k, got, text)
				}
			}
		}
	})
}
