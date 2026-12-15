package product_test

import (
	"errors"
	"testing"

	"product"
)

func TestMedian(t *testing.T) {
	t.Run("tek sayıda elemanda ortadaki eleman döner: [3,1,2] için 2", func(t *testing.T) {
		got, err := product.Median([]float64{3, 1, 2})
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if got != 2 {
			t.Errorf("Median([3,1,2]) = %v, 2 bekleniyordu", got)
		}
	})

	t.Run("çift sayıda elemanda ortadaki ikisinin ortalaması döner: [4,1,3,2] için 2.5", func(t *testing.T) {
		got, err := product.Median([]float64{4, 1, 3, 2})
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if got != 2.5 {
			t.Errorf("Median([4,1,3,2]) = %v, 2.5 bekleniyordu", got)
		}
	})

	t.Run("tek elemanlı dilimde o eleman döner: [7] için 7", func(t *testing.T) {
		got, err := product.Median([]float64{7})
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if got != 7 {
			t.Errorf("Median([7]) = %v, 7 bekleniyordu", got)
		}
	})

	t.Run("boş dilimde Median, ErrEmpty hatası döner", func(t *testing.T) {
		_, err := product.Median([]float64{})
		if !errors.Is(err, product.ErrEmpty) {
			t.Errorf("Median([]) hatası = %v, ErrEmpty bekleniyordu", err)
		}
	})

	t.Run("Median girdi dilimini değiştirmez", func(t *testing.T) {
		xs := []float64{3, 1, 2}
		_, err := product.Median(xs)
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		want := []float64{3, 1, 2}
		for i := range want {
			if xs[i] != want[i] {
				t.Fatalf("girdi değişti: %v, özgün hali %v", xs, want)
			}
		}
	})
}

func TestMode(t *testing.T) {
	t.Run("en sık geçen değeri döner: [1,2,2,3] için 2", func(t *testing.T) {
		got, err := product.Mode([]int{1, 2, 2, 3})
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if got != 2 {
			t.Errorf("Mode([1,2,2,3]) = %v, 2 bekleniyordu", got)
		}
	})

	t.Run("sıralı olmayan dilimde de en sık değeri döner: [7,1,7,2,1,7] için 7", func(t *testing.T) {
		got, err := product.Mode([]int{7, 1, 7, 2, 1, 7})
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if got != 7 {
			t.Errorf("Mode([7,1,7,2,1,7]) = %v, 7 bekleniyordu", got)
		}
	})

	t.Run("eşitlikte en küçük değeri döner: [5,3,5,3,9] için 3", func(t *testing.T) {
		got, err := product.Mode([]int{5, 3, 5, 3, 9})
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if got != 3 {
			t.Errorf("Mode([5,3,5,3,9]) = %v, 3 bekleniyordu", got)
		}
	})

	t.Run("negatif değerlerde eşitlikte en küçüğü döner: [10,-1,-1,10] için -1", func(t *testing.T) {
		got, err := product.Mode([]int{10, -1, -1, 10})
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if got != -1 {
			t.Errorf("Mode([10,-1,-1,10]) = %v, -1 bekleniyordu", got)
		}
	})

	t.Run("boş dilimde Mode, ErrEmpty hatası döner", func(t *testing.T) {
		_, err := product.Mode([]int{})
		if !errors.Is(err, product.ErrEmpty) {
			t.Errorf("Mode([]) hatası = %v, ErrEmpty bekleniyordu", err)
		}
	})
}

func TestRange(t *testing.T) {
	t.Run("en büyük eksi en küçük değeri döner: [3,9,1,4] için 8", func(t *testing.T) {
		got, err := product.Range([]int{3, 9, 1, 4})
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if got != 8 {
			t.Errorf("Range([3,9,1,4]) = %v, 8 bekleniyordu", got)
		}
	})

	t.Run("negatif değerlerle doğru çalışır: [-5,-2,-9] için 7", func(t *testing.T) {
		got, err := product.Range([]int{-5, -2, -9})
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if got != 7 {
			t.Errorf("Range([-5,-2,-9]) = %v, 7 bekleniyordu", got)
		}
	})

	t.Run("tek elemanlı dilimde Range 0 döner: [5] için 0", func(t *testing.T) {
		got, err := product.Range([]int{5})
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if got != 0 {
			t.Errorf("Range([5]) = %v, 0 bekleniyordu", got)
		}
	})

	t.Run("boş dilimde Range, ErrEmpty hatası döner", func(t *testing.T) {
		_, err := product.Range([]int{})
		if !errors.Is(err, product.ErrEmpty) {
			t.Errorf("Range([]) hatası = %v, ErrEmpty bekleniyordu", err)
		}
	})
}
