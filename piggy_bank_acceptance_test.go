package product_test

import (
	"errors"
	"testing"

	"product"
)

var acceptedCoins = []int{1, 5, 10, 25, 50, 100}

// state returns the total followed by the count of each accepted coin.
func state(b *product.PiggyBank) []int {
	s := []int{b.Total()}
	for _, c := range acceptedCoins {
		s = append(s, b.Count(c))
	}
	return s
}

func sameState(a, b []int) bool {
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

func TestPiggyBank(t *testing.T) {
	t.Run("sıfır değer PiggyBank{} doğrudan kullanılabilir, toplam 0 ve her madeni için sayı 0", func(t *testing.T) {
		b := product.PiggyBank{}
		if got := b.Total(); got != 0 {
			t.Errorf("Total() = %d, want 0", got)
		}
		for _, c := range acceptedCoins {
			if got := b.Count(c); got != 0 {
				t.Errorf("Count(%d) = %d, want 0", c, got)
			}
		}
	})

	for _, c := range acceptedCoins {
		coin := c
		t.Run("Add kabul edilen madeni parayı hata vermeden ekler ve toplamı artırır", func(t *testing.T) {
			var b product.PiggyBank
			if err := b.Add(coin); err != nil {
				t.Fatalf("Add(%d) error = %v, want nil", coin, err)
			}
			if got := b.Count(coin); got != 1 {
				t.Errorf("Count(%d) = %d, want 1", coin, got)
			}
			if got := b.Total(); got != coin {
				t.Errorf("Total() = %d, want %d", got, coin)
			}
		})
	}

	t.Run("kabul edilmeyen değerler ErrInvalidCoin hatası döndürür (0, 2, 3, 15, 75, 101, -1)", func(t *testing.T) {
		for _, c := range []int{0, 2, 3, 15, 75, 101, -1} {
			var b product.PiggyBank
			err := b.Add(c)
			if !errors.Is(err, product.ErrInvalidCoin) {
				t.Errorf("Add(%d) error = %v, want ErrInvalidCoin", c, err)
			}
		}
	})

	t.Run("kabul edilmeyen madeni para kumbarayı değiştirmez (toplam ve sayılar aynı kalır)", func(t *testing.T) {
		var b product.PiggyBank
		if err := b.Add(100); err != nil {
			t.Fatalf("Add(100) error = %v", err)
		}
		if err := b.Add(25); err != nil {
			t.Fatalf("Add(25) error = %v", err)
		}
		before := state(&b)
		if err := b.Add(3); !errors.Is(err, product.ErrInvalidCoin) {
			t.Fatalf("Add(3) error = %v, want ErrInvalidCoin", err)
		}
		after := state(&b)
		if !sameState(before, after) {
			t.Errorf("state changed after rejected Add(3): before %v, after %v", before, after)
		}
	})

	t.Run("sıfır durumdaki kumbaraya kabul edilmeyen madeni para eklemek toplamı ve sayıları 0 bırakır", func(t *testing.T) {
		var b product.PiggyBank
		if err := b.Add(0); !errors.Is(err, product.ErrInvalidCoin) {
			t.Fatalf("Add(0) error = %v, want ErrInvalidCoin", err)
		}
		if got := b.Total(); got != 0 {
			t.Errorf("Total() = %d, want 0", got)
		}
		for _, c := range acceptedCoins {
			if got := b.Count(c); got != 0 {
				t.Errorf("Count(%d) = %d, want 0", c, got)
			}
		}
	})

	t.Run("Total 1 lira ve 25 kuruşu toplayınca 125 döndürür", func(t *testing.T) {
		var b product.PiggyBank
		if err := b.Add(100); err != nil {
			t.Fatalf("Add(100) error = %v", err)
		}
		if err := b.Add(25); err != nil {
			t.Fatalf("Add(25) error = %v", err)
		}
		if got := b.Total(); got != 125 {
			t.Errorf("Total() = %d, want 125", got)
		}
	})

	t.Run("aynı madeniyi tekrar eklemek sayıyı ve toplamı birlikte artırır (25 iki kez: sayı 2, toplam 50)", func(t *testing.T) {
		var b product.PiggyBank
		for i := 0; i < 2; i++ {
			if err := b.Add(25); err != nil {
				t.Fatalf("Add(25) error = %v", err)
			}
		}
		if got := b.Count(25); got != 2 {
			t.Errorf("Count(25) = %d, want 2", got)
		}
		if got := b.Total(); got != 50 {
			t.Errorf("Total() = %d, want 50", got)
		}
	})

	t.Run("Count eklenmemiş bir madeni için 0 döndürür", func(t *testing.T) {
		var b product.PiggyBank
		if err := b.Add(100); err != nil {
			t.Fatalf("Add(100) error = %v", err)
		}
		if got := b.Count(50); got != 0 {
			t.Errorf("Count(50) = %d, want 0", got)
		}
	})

	t.Run("Count kabul edilmeyen bir değer için (3 ve 0) 0 döndürür", func(t *testing.T) {
		var b product.PiggyBank
		if err := b.Add(100); err != nil {
			t.Fatalf("Add(100) error = %v", err)
		}
		if got := b.Count(3); got != 0 {
			t.Errorf("Count(3) = %d, want 0", got)
		}
		if got := b.Count(0); got != 0 {
			t.Errorf("Count(0) = %d, want 0", got)
		}
	})

	t.Run("Empty toplamı kuruş olarak döndürür ve sonrasında Total 0, her Count 0 olur", func(t *testing.T) {
		var b product.PiggyBank
		if err := b.Add(100); err != nil {
			t.Fatalf("Add(100) error = %v", err)
		}
		if err := b.Add(25); err != nil {
			t.Fatalf("Add(25) error = %v", err)
		}
		if got := b.Empty(); got != 125 {
			t.Errorf("Empty() = %d, want 125", got)
		}
		if got := b.Total(); got != 0 {
			t.Errorf("Total() after Empty = %d, want 0", got)
		}
		for _, c := range acceptedCoins {
			if got := b.Count(c); got != 0 {
				t.Errorf("Count(%d) after Empty = %d, want 0", c, got)
			}
		}
	})

	t.Run("boş kumbarada Empty 0 döndürür", func(t *testing.T) {
		var b product.PiggyBank
		if got := b.Empty(); got != 0 {
			t.Errorf("Empty() = %d, want 0", got)
		}
	})

	t.Run("Empty sonrası yeni eklenen madeniler yalnız yeni toplamı oluşturur", func(t *testing.T) {
		var b product.PiggyBank
		if err := b.Add(50); err != nil {
			t.Fatalf("Add(50) error = %v", err)
		}
		b.Empty()
		if err := b.Add(10); err != nil {
			t.Fatalf("Add(10) error = %v", err)
		}
		if got := b.Total(); got != 10 {
			t.Errorf("Total() = %d, want 10", got)
		}
		if got := b.Count(10); got != 1 {
			t.Errorf("Count(10) = %d, want 1", got)
		}
	})

	t.Run("altı kabul edilen madeninin tamamı eklenince toplam 191 ve Empty 191 döndürür", func(t *testing.T) {
		var b product.PiggyBank
		for _, c := range acceptedCoins {
			if err := b.Add(c); err != nil {
				t.Fatalf("Add(%d) error = %v", c, err)
			}
		}
		if got := b.Total(); got != 191 {
			t.Errorf("Total() = %d, want 191", got)
		}
		if got := b.Empty(); got != 191 {
			t.Errorf("Empty() = %d, want 191", got)
		}
	})
}
