package product_test

import (
	"product"
	"testing"
)

func check(t *testing.T, in string, want bool) {
	t.Helper()
	if got := product.Valid(in); got != want {
		t.Errorf("Valid(%q) = %v, want %v", in, got, want)
	}
}

func TestValid(t *testing.T) {
	t.Run("Geçerli Luhn numarası true döner: 79927398713", func(t *testing.T) {
		check(t, "79927398713", true)
	})
	t.Run("Son rakamı değiştirilen numara false döner: 79927398710", func(t *testing.T) {
		check(t, "79927398710", false)
	})
	t.Run("Boşluklar yok sayılır: '7992 7398 713' geçerli sayılır", func(t *testing.T) {
		check(t, "7992 7398 713", true)
	})
	t.Run("Boşluklar çıkarıldıktan sonra kalan 1 karakter false döner: '5 '", func(t *testing.T) {
		check(t, "5 ", false)
	})
	t.Run("Boş metin false döner", func(t *testing.T) {
		check(t, "", false)
	})
	t.Run("Yalnız boşluklardan oluşan metin false döner", func(t *testing.T) {
		check(t, "   ", false)
	})
	t.Run("Tam 2 karakterli geçerli sayı true döner: 00", func(t *testing.T) {
		check(t, "00", true)
	})
	t.Run("Harf içeren giriş false döner: 4539a1488", func(t *testing.T) {
		check(t, "4539a1488", false)
	})
	t.Run("Nokta içeren giriş false döner: 79.92", func(t *testing.T) {
		check(t, "79.92", false)
	})
	t.Run("Çift basamak 5 iki katına çıkınca 10 olur, 9 çıkarılıp 1 kalır: 59 true", func(t *testing.T) {
		check(t, "59", true)
	})
	t.Run("Çift basamak 9 iki katına çıkınca 18 olur, 9 çıkarılıp 9 kalır: 91 true", func(t *testing.T) {
		check(t, "91", true)
	})
	t.Run("Çift basamak 1 iki katına çıkınca 2 olur, çıkarma yapılmaz: 18 true", func(t *testing.T) {
		check(t, "18", true)
	})
	t.Run("Çift basamak 4 iki katına çıkınca 8 olur, toplam 10'a bölünmezse false: 48 false", func(t *testing.T) {
		check(t, "48", false)
	})
	t.Run("Toplam 10'un katı değilse false döner: 12", func(t *testing.T) {
		check(t, "12", false)
	})
	t.Run("Uzun geçerli numara true döner: 4539 1488 0343 6467", func(t *testing.T) {
		check(t, "4539 1488 0343 6467", true)
	})
	t.Run("Uzun numaranın son rakamı değişince false döner: 4539 1488 0343 6468", func(t *testing.T) {
		check(t, "4539 1488 0343 6468", false)
	})
}
