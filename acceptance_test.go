package product_test

import (
	"product"
	"testing"
)

func expectValid(t *testing.T, in string, want bool) {
	t.Helper()
	if got := product.Valid(in); got != want {
		t.Errorf("Valid(%q) = %v, want %v", in, got, want)
	}
}

func TestValid(t *testing.T) {
	t.Run("79927398713 geçerli bir Luhn numarasıdır ve true döner", func(t *testing.T) {
		expectValid(t, "79927398713", true)
	})

	t.Run("79927398710 (son rakamı bozulmuş) geçersizdir ve false döner", func(t *testing.T) {
		expectValid(t, "79927398710", false)
	})

	t.Run("18 geçerlidir: sağdan ikinci rakam 1 iki katına çıkar (2), toplam 10", func(t *testing.T) {
		expectValid(t, "18", true)
	})

	t.Run("11 geçersizdir: toplam 1+2=3, 10'a bölünmez", func(t *testing.T) {
		expectValid(t, "11", false)
	})

	t.Run("00 geçerlidir: tüm rakamların toplamı 0, 10'a bölünür", func(t *testing.T) {
		expectValid(t, "00", true)
	})

	t.Run("83 geçerlidir: iki katına çıkan 8 değeri 16 olur, 9 çıkarılıp 7 olur, toplam 3+7=10", func(t *testing.T) {
		expectValid(t, "83", true)
	})

	t.Run("59 geçerlidir: iki katına çıkan 5 değeri 10 olur, 9 çıkarılıp 1 olur, toplam 9+1=10", func(t *testing.T) {
		expectValid(t, "59", true)
	})

	t.Run("tek karakterli \"0\" (en az 2 karakter şartı) false döner", func(t *testing.T) {
		expectValid(t, "0", false)
	})

	t.Run("tek karakterli \"1\" (en az 2 karakter şartı) false döner", func(t *testing.T) {
		expectValid(t, "1", false)
	})

	t.Run("boş metin false döner", func(t *testing.T) {
		expectValid(t, "", false)
	})

	t.Run("yalnız boşluklardan oluşan metin false döner (kalan karakter sayısı 0)", func(t *testing.T) {
		expectValid(t, "   ", false)
	})

	t.Run("boşluklar yok sayılır: \"7992 7398 713\" geçerli olarak true döner", func(t *testing.T) {
		expectValid(t, "7992 7398 713", true)
	})

	t.Run("baştaki ve sondaki boşluklar yok sayılır: \"  18  \" true döner", func(t *testing.T) {
		expectValid(t, "  18  ", true)
	})

	t.Run("boşluk sayılmayan tab karakteri rakam olmayan karakter sayılır: \"1\\t8\" false döner", func(t *testing.T) {
		expectValid(t, "1\t8", false)
	})

	t.Run("harf içeren \"1a8\" rakam olmayan karakter nedeniyle false döner", func(t *testing.T) {
		expectValid(t, "1a8", false)
	})

	t.Run("tire içeren \"7992-7398-713\" rakam olmayan karakter nedeniyle false döner", func(t *testing.T) {
		expectValid(t, "7992-7398-713", false)
	})

	t.Run("ASCII olmayan rakamlar (Arapça-Hint rakamları) geçerli rakam sayılmaz ve false döner", func(t *testing.T) {
		expectValid(t, "\u0661\u0668", false)
	})

	t.Run("uzun standart geçerli numara \"378282246310005\" true döner", func(t *testing.T) {
		expectValid(t, "378282246310005", true)
	})

	t.Run("boşluklardan sonra tek rakam kalan \"1 \" false döner", func(t *testing.T) {
		expectValid(t, "1 ", false)
	})
}
