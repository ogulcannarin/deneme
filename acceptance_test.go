package product_test

import (
	"errors"
	"testing"

	"product"
)

func TestMedian(t *testing.T) {
    t.Run("tek sayıda elemanda ortanca ortadaki değeri döndürür ve hata nil olur", func(t *testing.T) {
        got, err := product.Median([]float64{5, 1, 3})
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if got != 3 {
            t.Errorf("Median = %v, 3 bekleniyordu", got)
        }
    })

    t.Run("çift sayıda elemanda ortadaki iki değerin ortalamasını döndürür", func(t *testing.T) {
        got, err := product.Median([]float64{4, 1, 3, 2})
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if got != 2.5 {
            t.Errorf("Median = %v, 2.5 bekleniyordu", got)
        }
    })

    t.Run("tek elemanlı dilimde o elemanı döndürür", func(t *testing.T) {
        got, err := product.Median([]float64{7})
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if got != 7 {
            t.Errorf("Median = %v, 7 bekleniyordu", got)
        }
    })

    t.Run("boş dilimde Median ErrEmpty hatasını döndürür", func(t *testing.T) {
        _, err := product.Median([]float64{})
        if !errors.Is(err, product.ErrEmpty) {
            t.Errorf("hata = %v, ErrEmpty bekleniyordu", err)
        }
    })

    t.Run("girdi dilimini değiştirmez", func(t *testing.T) {
        xs := []float64{3, 1, 2}
        _, err := product.Median(xs)
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if xs[0] != 3 || xs[1] != 1 || xs[2] != 2 {
            t.Errorf("girdi değişti: %v, [3 1 2] bekleniyordu", xs)
        }
    })
}

func TestMode(t *testing.T) {
    t.Run("en sık geçen değeri döndürür", func(t *testing.T) {
        got, err := product.Mode([]int{1, 2, 2, 3})
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if got != 2 {
            t.Errorf("Mode = %d, 2 bekleniyordu", got)
        }
    })

    t.Run("eşitlikte en küçük değeri döndürür", func(t *testing.T) {
        got, err := product.Mode([]int{5, 3, 5, 3, 9})
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if got != 3 {
            t.Errorf("Mode = %d, 3 bekleniyordu", got)
        }
    })

    t.Run("negatif değerlerde eşitlikte en küçük değeri döndürür", func(t *testing.T) {
        got, err := product.Mode([]int{-1, 0, -1, 0})
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if got != -1 {
            t.Errorf("Mode = %d, -1 bekleniyordu", got)
        }
    })

    t.Run("tek elemanlı dilimde o değeri döndürür", func(t *testing.T) {
        got, err := product.Mode([]int{-4})
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if got != -4 {
            t.Errorf("Mode = %d, -4 bekleniyordu", got)
        }
    })

    t.Run("boş dilimde Mode ErrEmpty hatasını döndürür", func(t *testing.T) {
        _, err := product.Mode([]int{})
        if !errors.Is(err, product.ErrEmpty) {
            t.Errorf("hata = %v, ErrEmpty bekleniyordu", err)
        }
    })
}

func TestRange(t *testing.T) {
    t.Run("en büyük eksi en küçük değeri döndürür", func(t *testing.T) {
        got, err := product.Range([]int{4, -2, 9, 0})
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if got != 11 {
            t.Errorf("Range = %d, 11 bekleniyordu", got)
        }
    })

    t.Run("tek elemanlı dilimde 0 döndürür", func(t *testing.T) {
        got, err := product.Range([]int{5})
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if got != 0 {
            t.Errorf("Range = %d, 0 bekleniyordu", got)
        }
    })

    t.Run("boş dilimde Range ErrEmpty hatasını döndürür", func(t *testing.T) {
        _, err := product.Range([]int{})
        if !errors.Is(err, product.ErrEmpty) {
            t.Errorf("hata = %v, ErrEmpty bekleniyordu", err)
        }
    })
}
