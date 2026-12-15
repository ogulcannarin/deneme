package product_test

import (
"errors"
"product"
"testing"
)

func eqs(a, b []string) bool {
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

func TestGraph(t *testing.T) {
t.Run("AddEdge(a, b) kenarı iki yönde de kullanılabilir kılar: b, a'nın; a, b'nin komşusudur", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "b")
if got := g.Neighbors("a"); !eqs(got, []string{"b"}) {
t.Errorf("Neighbors(a) = %v, want [b]", got)
}
if got := g.Neighbors("b"); !eqs(got, []string{"a"}) {
t.Errorf("Neighbors(b) = %v, want [a]", got)
}
})

t.Run("AddEdge var olmayan düğümleri ekler ve komşuları okunabilir", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("x", "y")
if got := g.Neighbors("x"); !eqs(got, []string{"y"}) {
t.Errorf("Neighbors(x) = %v, want [y]", got)
}
if got := g.Neighbors("y"); !eqs(got, []string{"x"}) {
t.Errorf("Neighbors(y) = %v, want [x]", got)
}
})

t.Run("AddEdge(a, a) hiçbir kenar eklemez ve a düğümünü eklemez", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "a")
g.AddEdge("b", "c")
if _, err := g.ShortestPath("a", "b"); !errors.Is(err, product.ErrUnknownNode) {
t.Errorf("ShortestPath(a, b) error = %v, want ErrUnknownNode", err)
}
if got := g.Neighbors("b"); !eqs(got, []string{"c"}) {
t.Errorf("Neighbors(b) = %v, want [c]", got)
}
})

t.Run("Neighbors komşuları alfabetik sırada döndürür", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "d")
g.AddEdge("a", "b")
g.AddEdge("a", "c")
if got := g.Neighbors("a"); !eqs(got, []string{"b", "c", "d"}) {
t.Errorf("Neighbors(a) = %v, want [b c d]", got)
}
})

t.Run("Neighbors var olmayan düğüm için boş dilim döndürür", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "b")
if got := g.Neighbors("zzz"); len(got) != 0 {
t.Errorf("Neighbors(zzz) = %v, want empty", got)
}
})

t.Run("NewGraph boş bir grafik döndürür; boş grafikte ShortestPath ErrUnknownNode verir", func(t *testing.T) {
g := product.NewGraph()
if g == nil {
t.Fatalf("NewGraph() returned nil")
}
if _, err := g.ShortestPath("a", "b"); !errors.Is(err, product.ErrUnknownNode) {
t.Errorf("ShortestPath(a, b) on empty graph error = %v, want ErrUnknownNode", err)
}
})

t.Run("ShortestPath en az kenarlı yolu uçlarıyla birlikte döndürür", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "b")
g.AddEdge("b", "c")
path, err := g.ShortestPath("a", "c")
if err != nil {
t.Fatalf("ShortestPath(a, c) error = %v", err)
}
if !eqs(path, []string{"a", "b", "c"}) {
t.Errorf("ShortestPath(a, c) = %v, want [a b c]", path)
}
})

t.Run("ShortestPath iki bitişik düğüm için iki elemanlı yol döndürür", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "b")
path, err := g.ShortestPath("a", "b")
if err != nil {
t.Fatalf("ShortestPath(a, b) error = %v", err)
}
if !eqs(path, []string{"a", "b"}) {
t.Errorf("ShortestPath(a, b) = %v, want [a b]", path)
}
})

t.Run("Birden çok en kısa yol varsa her adımda en küçük komşu seçilir: [a b d]", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "c")
g.AddEdge("a", "b")
g.AddEdge("b", "d")
g.AddEdge("c", "d")
path, err := g.ShortestPath("a", "d")
if err != nil {
t.Fatalf("ShortestPath(a, d) error = %v", err)
}
if !eqs(path, []string{"a", "b", "d"}) {
t.Errorf("ShortestPath(a, d) = %v, want [a b d]", path)
}
})

t.Run("Kenar sayısı alfabetik sıradan önce gelir: en kısa yol [a c d]", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "b")
g.AddEdge("b", "e")
g.AddEdge("e", "d")
g.AddEdge("a", "c")
g.AddEdge("c", "d")
path, err := g.ShortestPath("a", "d")
if err != nil {
t.Fatalf("ShortestPath(a, d) error = %v", err)
}
if !eqs(path, []string{"a", "c", "d"}) {
t.Errorf("ShortestPath(a, d) = %v, want [a c d]", path)
}
})

t.Run("from düğümü yoksa ErrUnknownNode döner", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "b")
if _, err := g.ShortestPath("z", "a"); !errors.Is(err, product.ErrUnknownNode) {
t.Errorf("ShortestPath(z, a) error = %v, want ErrUnknownNode", err)
}
})

t.Run("to düğümü yoksa ErrUnknownNode döner", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "b")
if _, err := g.ShortestPath("a", "z"); !errors.Is(err, product.ErrUnknownNode) {
t.Errorf("ShortestPath(a, z) error = %v, want ErrUnknownNode", err)
}
})

t.Run("Yol yoksa ErrNoPath döner", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "b")
g.AddEdge("c", "d")
if _, err := g.ShortestPath("a", "c"); !errors.Is(err, product.ErrNoPath) {
t.Errorf("ShortestPath(a, c) error = %v, want ErrNoPath", err)
}
})

t.Run("from == to ve düğüm varsa []string{from} döner", func(t *testing.T) {
g := product.NewGraph()
g.AddEdge("a", "b")
path, err := g.ShortestPath("a", "a")
if err != nil {
t.Fatalf("ShortestPath(a, a) error = %v", err)
}
if !eqs(path, []string{"a"}) {
t.Errorf("ShortestPath(a, a) = %v, want [a]", path)
}
})
}
