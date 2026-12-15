package product_test

import (
	"errors"
	"product"
	"testing"
)

func samePath(a, b []string) bool {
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

func TestGraphCore(t *testing.T) {
	t.Run(`NewGraph yeni boş bir yönsüz grafik döndürür; bilinmeyen düğümün komşuları boş dilimdir`, func(t *testing.T) {
		g := product.NewGraph()
		if g == nil {
			t.Fatalf("NewGraph nil döndürdü")
		}
		if n := g.Neighbors("a"); len(n) != 0 {
			t.Errorf("Neighbors(a) = %v, boş olmalı", n)
		}
	})

	t.Run(`AddEdge(a, b) yönsüz kenar ekler: her iki düğüm de diğerinin komşusudur`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		if n := g.Neighbors("a"); !samePath(n, []string{"b"}) {
			t.Errorf("Neighbors(a) = %v, [b] olmalı", n)
		}
		if n := g.Neighbors("b"); !samePath(n, []string{"a"}) {
			t.Errorf("Neighbors(b) = %v, [a] olmalı", n)
		}
	})

	t.Run(`AddEdge eksik düğümleri otomatik ekler: yeni kenarın uçları arasında yol bulunur`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("x", "y")
		p, err := g.ShortestPath("x", "y")
		if err != nil {
			t.Fatalf("ShortestPath(x, y) hata verdi: %v", err)
		}
		if !samePath(p, []string{"x", "y"}) {
			t.Errorf("ShortestPath(x, y) = %v, [x y] olmalı", p)
		}
	})

	t.Run(`AddEdge(a, a) hiçbir düğüm veya kenar eklemez: a düğümü sonradan bilinmeyen sayılır`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "a")
		if n := g.Neighbors("a"); len(n) != 0 {
			t.Errorf("Neighbors(a) = %v, boş olmalı", n)
		}
		if _, err := g.ShortestPath("a", "a"); !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("ShortestPath(a, a) hatası = %v, ErrUnknownNode olmalı", err)
		}
	})

	t.Run(`Neighbors komşuları alfabetik sırada döndürür`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "c")
		g.AddEdge("a", "b")
		g.AddEdge("a", "d")
		if n := g.Neighbors("a"); !samePath(n, []string{"b", "c", "d"}) {
			t.Errorf("Neighbors(a) = %v, [b c d] olmalı", n)
		}
	})

	t.Run(`Neighbors grafikte olmayan düğüm için boş dilim döndürür`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		if n := g.Neighbors("zzz"); len(n) != 0 {
			t.Errorf("Neighbors(zzz) = %v, boş olmalı", n)
		}
	})
}

func TestGraphPaths(t *testing.T) {
	t.Run(`Doğrudan kenarla bağlı iki düğüm için yol [a b] olur`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		p, err := g.ShortestPath("a", "b")
		if err != nil {
			t.Fatalf("hata: %v", err)
		}
		if !samePath(p, []string{"a", "b"}) {
			t.Errorf("ShortestPath(a, b) = %v, [a b] olmalı", p)
		}
	})

	t.Run(`Zincirde yol uçlar dahil tüm düğümleri sırayla içerir`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		g.AddEdge("b", "c")
		g.AddEdge("c", "d")
		p, err := g.ShortestPath("a", "d")
		if err != nil {
			t.Fatalf("hata: %v", err)
		}
		if !samePath(p, []string{"a", "b", "c", "d"}) {
			t.Errorf("ShortestPath(a, d) = %v, [a b c d] olmalı", p)
		}
	})

	t.Run(`Yön tersine çevrildiğinde de yol bulunur: ShortestPath(d, a) [d c b a] olur`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		g.AddEdge("b", "c")
		g.AddEdge("c", "d")
		p, err := g.ShortestPath("d", "a")
		if err != nil {
			t.Fatalf("hata: %v", err)
		}
		if !samePath(p, []string{"d", "c", "b", "a"}) {
			t.Errorf("ShortestPath(d, a) = %v, [d c b a] olmalı", p)
		}
	})

	t.Run(`Kenar sayısı az olan yol, daha uzun yola tercih edilir: ShortestPath(a, d) [a d] olur`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		g.AddEdge("b", "c")
		g.AddEdge("c", "d")
		g.AddEdge("a", "d")
		p, err := g.ShortestPath("a", "d")
		if err != nil {
			t.Fatalf("hata: %v", err)
		}
		if !samePath(p, []string{"a", "d"}) {
			t.Errorf("ShortestPath(a, d) = %v, [a d] olmalı", p)
		}
	})

	t.Run(`Eşit uzunluklu yollar arasında sözlük sırasında en küçük olan seçilir: [a b d]`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "c")
		g.AddEdge("c", "d")
		g.AddEdge("a", "b")
		g.AddEdge("b", "d")
		p, err := g.ShortestPath("a", "d")
		if err != nil {
			t.Fatalf("hata: %v", err)
		}
		if !samePath(p, []string{"a", "b", "d"}) {
			t.Errorf("ShortestPath(a, d) = %v, [a b d] olmalı", p)
		}
	})

	t.Run(`Her adımda alfabetik en küçük komşu seçilir: ShortestPath(a, e) [a b e] olur`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "c")
		g.AddEdge("a", "b")
		g.AddEdge("c", "d")
		g.AddEdge("d", "e")
		g.AddEdge("b", "e")
		p, err := g.ShortestPath("a", "e")
		if err != nil {
			t.Fatalf("hata: %v", err)
		}
		if !samePath(p, []string{"a", "b", "e"}) {
			t.Errorf("ShortestPath(a, e) = %v, [a b e] olmalı", p)
		}
	})

	t.Run(`from ve to aynı mevcut düğüm ise ShortestPath []string{from} döndürür`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		p, err := g.ShortestPath("a", "a")
		if err != nil {
			t.Fatalf("hata: %v", err)
		}
		if !samePath(p, []string{"a"}) {
			t.Errorf("ShortestPath(a, a) = %v, [a] olmalı", p)
		}
	})

	t.Run(`from == to ve düğüm yoksa ErrUnknownNode döner`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		if _, err := g.ShortestPath("zzz", "zzz"); !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("ShortestPath(zzz, zzz) hatası = %v, ErrUnknownNode olmalı", err)
		}
	})

	t.Run(`from grafikte yoksa ErrUnknownNode döner`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		if _, err := g.ShortestPath("zzz", "b"); !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("ShortestPath(zzz, b) hatası = %v, ErrUnknownNode olmalı", err)
		}
	})

	t.Run(`to grafikte yoksa ErrUnknownNode döner`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		if _, err := g.ShortestPath("a", "zzz"); !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("ShortestPath(a, zzz) hatası = %v, ErrUnknownNode olmalı", err)
		}
	})

	t.Run(`Bağlı olmayan düğümler arasında ErrNoPath döner`, func(t *testing.T) {
		g := product.NewGraph()
		g.AddEdge("a", "b")
		g.AddEdge("c", "d")
		if _, err := g.ShortestPath("a", "c"); !errors.Is(err, product.ErrNoPath) {
			t.Errorf("ShortestPath(a, c) hatası = %v, ErrNoPath olmalı", err)
		}
	})
}
