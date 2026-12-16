package product_test

import (
	"errors"
	"testing"

	"product"
)

func eqStrings(a, b []string) bool {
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

func containsString(list []string, s string) bool {
	for _, x := range list {
		if x == s {
			return true
		}
	}
	return false
}

func TestGraph(t *testing.T) {
	t.Run("NewGraph boş bir *Graph döndürür; herhangi bir düğümün komşusu yoktur", func(t *testing.T) {
		g := product.NewGraph()
		if g == nil {
			t.Fatalf("NewGraph() nil döndü")
		}
		if got := g.Neighbors("a"); len(got) != 0 {
			t.Errorf("boş grafikte Neighbors(\"a\") = %v, boş olmalı", got)
		}
	})

	t.Run("AddEdge(a,b) yönsüzdür: b, a'nın; a, b'nin komşusudur", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		if !containsString(g.Neighbors("a"), "b") {
			t.Errorf("Neighbors(\"a\") = %v, \"b\" içermeli", g.Neighbors("a"))
		}
		if !containsString(g.Neighbors("b"), "a") {
			t.Errorf("Neighbors(\"b\") = %v, \"a\" içermeli", g.Neighbors("b"))
		}
	})

	t.Run("AddEdge eksik düğümleri otomatik ekler: sonrasında ShortestPath bu düğümler için ErrUnknownNode vermez", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("x", "y")
		path, err := g.ShortestPath("x", "y")
		if err != nil {
			t.Fatalf("ShortestPath(\"x\",\"y\") hata verdi: %v", err)
		}
		if !eqStrings(path, []string{"x", "y"}) {
			t.Errorf("ShortestPath(\"x\",\"y\") = %v, [x y] olmalı", path)
		}
	})

	t.Run("AddEdge(a,a) hiçbir şey yapmaz: kenar eklenmez ve düğüm oluşturulmaz", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "a")
		if got := g.Neighbors("a"); len(got) != 0 {
			t.Errorf("AddEdge(a,a) sonrası Neighbors(\"a\") = %v, boş olmalı", got)
		}
		if _, err := g.ShortestPath("a", "a"); !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("AddEdge(a,a) sonrası ShortestPath(\"a\",\"a\") hatası = %v, ErrUnknownNode olmalı", err)
		}
	})

	t.Run("Neighbors komşuları alfabetik sırada döndürür", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("m", "z")
		g.AddEdge("m", "b")
		g.AddEdge("m", "k")
		got := g.Neighbors("m")
		if !eqStrings(got, []string{"b", "k", "z"}) {
			t.Errorf("Neighbors(\"m\") = %v, [b k z] olmalı", got)
		}
	})

	t.Run("Neighbors bilinmeyen bir düğüm için boş dilim döndürür", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		if got := g.Neighbors("yok"); len(got) != 0 {
			t.Errorf("Neighbors(\"yok\") = %v, boş olmalı", got)
		}
	})
}

func TestShortestPath(t *testing.T) {
	t.Run("ShortestPath doğrudan kenarı olan iki düğüm için [a b] döndürür", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		path, err := g.ShortestPath("a", "b")
		if err != nil {
			t.Fatalf("ShortestPath(\"a\",\"b\") hata verdi: %v", err)
		}
		if !eqStrings(path, []string{"a", "b"}) {
			t.Errorf("ShortestPath(\"a\",\"b\") = %v, [a b] olmalı", path)
		}
	})

	t.Run("ShortestPath en az kenarlı yolu döndürür ve yol iki ucu da içerir", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		g.AddEdge("b", "c")
		g.AddEdge("c", "d")
		g.AddEdge("a", "d")
		path, err := g.ShortestPath("a", "d")
		if err != nil {
			t.Fatalf("ShortestPath(\"a\",\"d\") hata verdi: %v", err)
		}
		if !eqStrings(path, []string{"a", "d"}) {
			t.Errorf("ShortestPath(\"a\",\"d\") = %v, [a d] olmalı", path)
		}
	})

	t.Run("ShortestPath aynı uzunlukta birden çok yol varsa sözlük sırasında en küçük olanı döndürür: [a b t]", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "c")
		g.AddEdge("c", "t")
		g.AddEdge("a", "b")
		g.AddEdge("b", "t")
		path, err := g.ShortestPath("a", "t")
		if err != nil {
			t.Fatalf("ShortestPath(\"a\",\"t\") hata verdi: %v", err)
		}
		if !eqStrings(path, []string{"a", "b", "t"}) {
			t.Errorf("ShortestPath(\"a\",\"t\") = %v, [a b t] olmalı", path)
		}
	})

	t.Run("ShortestPath her adımda yalnızca en kısa yol üzerindeki komşular arasından en küçüğünü seçer: a-b çıkmaz yol, sonuç [a c t]", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		g.AddEdge("b", "d")
		g.AddEdge("a", "c")
		g.AddEdge("c", "t")
		path, err := g.ShortestPath("a", "t")
		if err != nil {
			t.Fatalf("ShortestPath(\"a\",\"t\") hata verdi: %v", err)
		}
		if !eqStrings(path, []string{"a", "c", "t"}) {
			t.Errorf("ShortestPath(\"a\",\"t\") = %v, [a c t] olmalı", path)
		}
	})

	t.Run("ShortestPath from veya to bilinmiyorsa ErrUnknownNode döndürür", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		if _, err := g.ShortestPath("yok", "b"); !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("bilinmeyen from için hata = %v, ErrUnknownNode olmalı", err)
		}
		if _, err := g.ShortestPath("a", "yok"); !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("bilinmeyen to için hata = %v, ErrUnknownNode olmalı", err)
		}
	})

	t.Run("ShortestPath from==to ve düğüm bilinmiyorsa ErrUnknownNode döndürür", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		if _, err := g.ShortestPath("yok", "yok"); !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("ShortestPath(\"yok\",\"yok\") hatası = %v, ErrUnknownNode olmalı", err)
		}
	})

	t.Run("ShortestPath bağlantısız düğümler için ErrNoPath döndürür", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		g.AddEdge("x", "y")
		if _, err := g.ShortestPath("a", "x"); !errors.Is(err, product.ErrNoPath) {
			t.Errorf("ShortestPath(\"a\",\"x\") hatası = %v, ErrNoPath olmalı", err)
		}
	})

	t.Run("ShortestPath(a,a), bilinen a düğümü için [a] döndürür", func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		path, err := g.ShortestPath("a", "a")
		if err != nil {
			t.Fatalf("ShortestPath(\"a\",\"a\") hata verdi: %v", err)
		}
		if !eqStrings(path, []string{"a"}) {
			t.Errorf("ShortestPath(\"a\",\"a\") = %v, [a] olmalı", path)
		}
	})
}
