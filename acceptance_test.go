package product_test

import (
	"errors"
	"testing"

	"product"
)

func TestEval(t *testing.T) {
	t.Run("Tek tam sayı literali kendi değerine eşittir: 42 için 42 döner", func(t *testing.T) {
		got, err := product.Eval("42")
		if err != nil {
			t.Fatalf("Eval(\"42\") hata döndürdü: %v", err)
		}
		if got != 42 {
			t.Errorf("Eval(\"42\") = %d, beklenen 42", got)
		}
	})

	t.Run("Parantezli tek sayı ve tekli eksi ile tek sayı doğru değeri verir: (7) için 7, -5 için -5", func(t *testing.T) {
		cases := map[string]int64{"(7)": 7, "-5": -5}
		for expr, want := range cases {
			got, err := product.Eval(expr)
			if err != nil {
				t.Errorf("Eval(%q) hata döndürdü: %v", expr, err)
				continue
			}
			if got != want {
				t.Errorf("Eval(%q) = %d, beklenen %d", expr, got, want)
			}
		}
	})

	t.Run("Toplama ve çıkarma doğru hesaplanır: 2+3 için 5, 10-4 için 6", func(t *testing.T) {
		cases := map[string]int64{"2+3": 5, "10-4": 6}
		for expr, want := range cases {
			got, err := product.Eval(expr)
			if err != nil {
				t.Errorf("Eval(%q) hata döndürdü: %v", expr, err)
				continue
			}
			if got != want {
				t.Errorf("Eval(%q) = %d, beklenen %d", expr, got, want)
			}
		}
	})

	t.Run("Çarpma önce uygulanır: 2+3*4 için 14", func(t *testing.T) {
		got, err := product.Eval("2+3*4")
		if err != nil {
			t.Fatalf("hata döndürdü: %v", err)
		}
		if got != 14 {
			t.Errorf("Eval(\"2+3*4\") = %d, beklenen 14", got)
		}
	})

	t.Run("Çarpma ve bölme toplama ve çıkarmadan önce uygulanır: 10-6*2 için -2", func(t *testing.T) {
		got, err := product.Eval("10-6*2")
		if err != nil {
			t.Fatalf("hata döndürdü: %v", err)
		}
		if got != -2 {
			t.Errorf("Eval(\"10-6*2\") = %d, beklenen -2", got)
		}
	})

	t.Run("Eşit öncelikli çıkarmalar soldan sağaya uygulanır: 8-3-2 için 3", func(t *testing.T) {
		got, err := product.Eval("8-3-2")
		if err != nil {
			t.Fatalf("hata döndürdü: %v", err)
		}
		if got != 3 {
			t.Errorf("Eval(\"8-3-2\") = %d, beklenen 3", got)
		}
	})

	t.Run("Bölme işlemleri soldan sağaya uygulanır: 8 bölü 4 bölü 2 ifadesi 1 eder", func(t *testing.T) {
		got, err := product.Eval("8/4/2")
		if err != nil {
			t.Fatalf("hata döndürdü: %v", err)
		}
		if got != 1 {
			t.Errorf("Eval(\"8/4/2\") = %d, beklenen 1", got)
		}
	})

	t.Run("Parantez öncelik değiştirir: (1+2)*3 için 9", func(t *testing.T) {
		got, err := product.Eval("(1+2)*3")
		if err != nil {
			t.Fatalf("hata döndürdü: %v", err)
		}
		if got != 9 {
			t.Errorf("Eval(\"(1+2)*3\") = %d, beklenen 9", got)
		}
	})

	t.Run("Tekli eksi çarpımla birlikte çalışır: 2*-3 için -6", func(t *testing.T) {
		got, err := product.Eval("2*-3")
		if err != nil {
			t.Fatalf("hata döndürdü: %v", err)
		}
		if got != -6 {
			t.Errorf("Eval(\"2*-3\") = %d, beklenen -6", got)
		}
	})

	t.Run("Tam sayı bölmesi sıfıra doğru kesilir: -7 bölü 2 için -3", func(t *testing.T) {
		got, err := product.Eval("-7/2")
		if err != nil {
			t.Fatalf("hata döndürdü: %v", err)
		}
		if got != -3 {
			t.Errorf("Eval(\"-7/2\") = %d, beklenen -3", got)
		}
	})

	t.Run("Negatif bölende de bölme sıfıra doğru kesilir: 7 bölü -2 için -3", func(t *testing.T) {
		got, err := product.Eval("7/-2")
		if err != nil {
			t.Fatalf("hata döndürdü: %v", err)
		}
		if got != -3 {
			t.Errorf("Eval(\"7/-2\") = %d, beklenen -3", got)
		}
	})

	t.Run("Boşluklar yok sayılır: ' 2 + 3 ' ifadesi 5 verir", func(t *testing.T) {
		got, err := product.Eval(" 2 + 3 ")
		if err != nil {
			t.Fatalf("hata döndürdü: %v", err)
		}
		if got != 5 {
			t.Errorf("Eval(\" 2 + 3 \") = %d, beklenen 5", got)
		}
	})

	t.Run("Sıfıra bölme ErrDivByZero döndürür: 1 bölü 0 ve 5 bölü (2-2) ifadeleri için", func(t *testing.T) {
		for _, expr := range []string{"1/0", "5/(2-2)"} {
			_, err := product.Eval(expr)
			if !errors.Is(err, product.ErrDivByZero) {
				t.Errorf("Eval(%q) hatası ErrDivByZero olmalı, alınan: %v", expr, err)
			}
		}
	})

	t.Run("Boş ifade ve yalnız boşluktan oluşan ifade ErrSyntax döndürür", func(t *testing.T) {
		for _, expr := range []string{"", "   "} {
			_, err := product.Eval(expr)
			if !errors.Is(err, product.ErrSyntax) {
				t.Errorf("Eval(%q) hatası ErrSyntax olmalı, alınan: %v", expr, err)
			}
		}
	})

	t.Run("Dengesiz parantez ErrSyntax döndürür: (1+2 ve 1+2) ifadeleri için", func(t *testing.T) {
		for _, expr := range []string{"(1+2", "1+2)"} {
			_, err := product.Eval(expr)
			if !errors.Is(err, product.ErrSyntax) {
				t.Errorf("Eval(%q) hatası ErrSyntax olmalı, alınan: %v", expr, err)
			}
		}
	})

	t.Run("Bilinmeyen karakter ErrSyntax döndürür: 1+a ve 2%3 ifadeleri için", func(t *testing.T) {
		for _, expr := range []string{"1+a", "2%3"} {
			_, err := product.Eval(expr)
			if !errors.Is(err, product.ErrSyntax) {
				t.Errorf("Eval(%q) hatası ErrSyntax olmalı, alınan: %v", expr, err)
			}
		}
	})

	t.Run("Eksik işlenen ErrSyntax döndürür: 1+ , *2 ve () ifadeleri için", func(t *testing.T) {
		for _, expr := range []string{"1+", "*2", "()"} {
			_, err := product.Eval(expr)
			if !errors.Is(err, product.ErrSyntax) {
				t.Errorf("Eval(%q) hatası ErrSyntax olmalı, alınan: %v", expr, err)
			}
		}
	})
}
