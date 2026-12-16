package product_test

import (
	"errors"
	"testing"

	"product"
)

func TestMedian(t *testing.T) {
	t.Run("tek elemanlı dilimde Median o elemanı ve nil hatayı döndürür", func(t *testing.T) {
		got, err := product.Median([]float64{7})
		if err != nil {
			t.Fatalf("beklenen nil hata, alınan %v", err)
		}
		if got != 7 {
			t.Errorf("Median([7]) = %v, beklenen 7", got)
		}
	})

	t.Run("tek sayıda elemanda Median ortadaki değeri döndürür", func(t *testing.T) {
		got, err := product.Median([]float64{5, 1, 3})
		if err != nil {
			t.Fatalf("beklenen nil hata, alınan %v", err)
		}
		if got != 3 {
			t.Errorf("Median([5 1 3]) = %v, beklenen 3", got)
		}
	})

	t.Run("çift sayıda elemanda Median ortadaki iki değerin ortalamasını döndürür", func(t *testing.T) {
		got, err := product.Median([]float64{4, 1, 3, 2})
		if err != nil {
			t.Fatalf("beklenen nil hata, alınan %v", err)
		}
		if got != 2.5 {
			t.Errorf("Median([4 1 3 2]) = %v, beklenen 2.5", got)
		}
	})

	t.Run("Median boş dilimde ErrEmpty döndürür", func(t *testing.T) {
		_, err := product.Median([]float64{})
		if !errors.Is(err, product.ErrEmpty) {
			t.Errorf("Median(boş) hatası ErrEmpty olmalı, alınan %v", err)
		}
	})

	t.Run("Median girdi dilimini değiştirmez", func(t *testing.T) {
		xs := []float64{3, 1, 2}
		_, err := product.Median(xs)
		if err != nil {
			t.Fatalf("beklenen nil hata, alınan %v", err)
		}
		if xs[0] != 3 || xs[1] != 1 || xs[2] != 2 {
			t.Errorf("girdi değişti: %v, beklenen [3 1 2]", xs)
		}
	})
}

func TestMode(t *testing.T) {
	t.Run("Mode en sık geçen değeri döndürür", func(t *testing.T) {
		got, err := product.Mode([]int{4, 2, 4, 9})
		if err != nil {
			t.Fatalf("beklenen nil hata, alınan %v", err)
		}
		if got != 4 {
			t.Errorf("Mode([4 2 4 9]) = %d, beklenen 4", got)
		}
	})

	t.Run("Mode eşitlikte en küçük değeri döndürür", func(t *testing.T) {
		got, err := product.Mode([]int{3, 1, 3, 1, 2})
		if err != nil {
			t.Fatalf("beklenen nil hata, alınan %v", err)
		}
		if got != 1 {
			t.Errorf("Mode([3 1 3 1 2]) = %d, beklenen 1", got)
		}
	})

	t.Run("Mode negatif değerlerde en sık ve eşitlikte en küçük değeri döndürür", func(t *testing.T) {
		got, err := product.Mode([]int{-5, 2, -5, 2, 7})
		if err != nil {
			t.Fatalf("beklenen nil hata, alınan %v", err)
		}
		if got != -5 {
			t.Errorf("Mode([-5 2 -5 2 7]) = %d, beklenen -5", got)
		}
	})

	t.Run("Mode boş dilimde ErrEmpty döndürür", func(t *testing.T) {
		_, err := product.Mode([]int{})
		if !errors.Is(err, product.ErrEmpty) {
			t.Errorf("Mode(boş) hatası ErrEmpty olmalı, alınan %v", err)
		}
	})
}

func TestRange(t *testing.T) {
	t.Run("Range en büyük eksi en küçük değeri döndürür", func(t *testing.T) {
		got, err := product.Range([]int{3, -2, 8, 0})
		if err != nil {
			t.Fatalf("beklenen nil hata, alınan %v", err)
		}
		if got != 10 {
			t.Errorf("Range([3 -2 8 0]) = %d, beklenen 10", got)
		}
	})

	t.Run("Range tek elemanlı dilimde 0 döndürür", func(t *testing.T) {
		got, err := product.Range([]int{5})
		if err != nil {
			t.Fatalf("beklenen nil hata, alınan %v", err)
		}
		if got != 0 {
			t.Errorf("Range([5]) = %d, beklenen 0", got)
		}
	})

	t.Run("Range yalnız negatif değerlerle doğru farkı döndürür", func(t *testing.T) {
		got, err := product.Range([]int{-7, -3, -5})
		if err != nil {
			t.Fatalf("beklenen nil hata, alınan %v", err)
		}
		if got != 4 {
			t.Errorf("Range([-7 -3 -5]) = %d, beklenen 4", got)
		}
	})

	t.Run("Range boş dilimde ErrEmpty döndürür", func(t *testing.T) {
		_, err := product.Range([]int{})
		if !errors.Is(err, product.ErrEmpty) {
			t.Errorf("Range(boş) hatası ErrEmpty olmalı, alınan %v", err)
		}
	})
}

func TestErrEmpty(t *testing.T) {
	t.Run("ErrEmpty Median, Mode ve Range tarafından aynı hata değeri olarak döndürülür", func(t *testing.T) {
		_, errM := product.Median([]float64{})
		_, errO := product.Mode([]int{})
		_, errR := product.Range([]int{})
		if !errors.Is(errM, product.ErrEmpty) {
			t.Errorf("Median hatası ErrEmpty değil: %v", errM)
		}
		if !errors.Is(errO, product.ErrEmpty) {
			t.Errorf("Mode hatası ErrEmpty değil: %v", errO)
		}
		if !errors.Is(errR, product.ErrEmpty) {
			t.Errorf("Range hatası ErrEmpty değil: %v", errR)
		}
	})
}
