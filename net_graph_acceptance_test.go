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

func eqGroups(a, b [][]string) bool {
    if len(a) != len(b) {
        return false
    }
    for i := range a {
        if !eqStrings(a[i], b[i]) {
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

func TestRemoveEdge(t *testing.T) {
    t.Run("RemoveEdge(a,b) kenarı iki yönden de siler: a artık b'nin, b artık a'nın komşusu değildir", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.RemoveEdge("a", "b")
        if containsString(g.Neighbors("a"), "b") {
            t.Errorf("RemoveEdge sonrası Neighbors(\"a\") = %v, \"b\" içermemeli", g.Neighbors("a"))
        }
        if containsString(g.Neighbors("b"), "a") {
            t.Errorf("RemoveEdge sonrası Neighbors(\"b\") = %v, \"a\" içermemeli", g.Neighbors("b"))
        }
    })

    t.Run("RemoveEdge argümanların sırası önemsizdir: RemoveEdge(b,a) a-b kenarını siler", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.RemoveEdge("b", "a")
        if got := g.Neighbors("a"); len(got) != 0 {
            t.Errorf("RemoveEdge(b,a) sonrası Neighbors(\"a\") = %v, boş olmalı", got)
        }
        if got := g.Neighbors("b"); len(got) != 0 {
            t.Errorf("RemoveEdge(b,a) sonrası Neighbors(\"b\") = %v, boş olmalı", got)
        }
    })

    t.Run("RemoveEdge yalnızca hedef kenarı siler: diğer komşular kalır", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.AddEdge("a", "c")
        g.RemoveEdge("a", "b")
        if got := g.Neighbors("a"); !eqStrings(got, []string{"c"}) {
            t.Errorf("RemoveEdge(a,b) sonrası Neighbors(\"a\") = %v, [c] olmalı", got)
        }
    })

    t.Run("RemoveEdge var olmayan bir kenar için hiçbir şey yapmaz: mevcut kenarlar ve düğümler kalır", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.AddEdge("c", "d")
        g.RemoveEdge("a", "c")
        if got := g.Neighbors("a"); !eqStrings(got, []string{"b"}) {
            t.Errorf("Neighbors(\"a\") = %v, [b] olmalı", got)
        }
        if got := g.Neighbors("c"); !eqStrings(got, []string{"d"}) {
            t.Errorf("Neighbors(\"c\") = %v, [d] olmalı", got)
        }
    })

    t.Run("RemoveEdge grafta olmayan bir düğüm içeren kenar için hiçbir şey yapmaz ve düğüm oluşturmaz", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.RemoveEdge("a", "yok")
        if got := g.Neighbors("a"); !eqStrings(got, []string{"b"}) {
            t.Errorf("Neighbors(\"a\") = %v, [b] olmalı", got)
        }
        if _, err := g.ShortestPath("yok", "a"); !errors.Is(err, product.ErrUnknownNode) {
            t.Errorf("RemoveEdge sonrası ShortestPath(\"yok\",\"a\") hatası = %v, ErrUnknownNode olmalı", err)
        }
    })

    t.Run("RemoveEdge düğümleri silmez: kenar kaldırıldıktan sonra her iki uç düğüm de grafta kalır", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.RemoveEdge("a", "b")
        path, err := g.ShortestPath("a", "a")
        if err != nil {
            t.Fatalf("ShortestPath(\"a\",\"a\") hata verdi: %v", err)
        }
        if !eqStrings(path, []string{"a"}) {
            t.Errorf("ShortestPath(\"a\",\"a\") = %v, [a] olmalı", path)
        }
        path, err = g.ShortestPath("b", "b")
        if err != nil {
            t.Fatalf("ShortestPath(\"b\",\"b\") hata verdi: %v", err)
        }
        if !eqStrings(path, []string{"b"}) {
            t.Errorf("ShortestPath(\"b\",\"b\") = %v, [b] olmalı", path)
        }
    })

    t.Run("RemoveEdge boş grafikte paniklemez ve düğüm oluşturmaz", func(t *testing.T) {
        g := product.NewGraph()
        g.RemoveEdge("a", "b")
        if _, err := g.ShortestPath("a", "b"); !errors.Is(err, product.ErrUnknownNode) {
            t.Errorf("ShortestPath(\"a\",\"b\") hatası = %v, ErrUnknownNode olmalı", err)
        }
    })
}

func TestReachable(t *testing.T) {
    t.Run("Reachable from'dan ulaşılabilen tüm düğümleri, from hariç, alfabetik sırada döndürür", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "z")
        g.AddEdge("a", "m")
        g.AddEdge("m", "b")
        g.AddEdge("x", "y")
        got, err := g.Reachable("a")
        if err != nil {
            t.Fatalf("Reachable(\"a\") hata verdi: %v", err)
        }
        if !eqStrings(got, []string{"b", "m", "z"}) {
            t.Errorf("Reachable(\"a\") = %v, [b m z] olmalı", got)
        }
    })

    t.Run("Reachable çok adımlı yolları izler", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.AddEdge("b", "c")
        g.AddEdge("c", "d")
        g.AddEdge("d", "e")
        got, err := g.Reachable("a")
        if err != nil {
            t.Fatalf("Reachable(\"a\") hata verdi: %v", err)
        }
        if !eqStrings(got, []string{"b", "c", "d", "e"}) {
            t.Errorf("Reachable(\"a\") = %v, [b c d e] olmalı", got)
        }
        got, err = g.Reachable("e")
        if err != nil {
            t.Fatalf("Reachable(\"e\") hata verdi: %v", err)
        }
        if !eqStrings(got, []string{"a", "b", "c", "d"}) {
            t.Errorf("Reachable(\"e\") = %v, [a b c d] olmalı", got)
        }
    })

    t.Run("Reachable döngülerde from'u sonuca eklemez ve düğümleri yinelemez", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.AddEdge("b", "c")
        g.AddEdge("c", "a")
        got, err := g.Reachable("a")
        if err != nil {
            t.Fatalf("Reachable(\"a\") hata verdi: %v", err)
        }
        if !eqStrings(got, []string{"b", "c"}) {
            t.Errorf("Reachable(\"a\") = %v, [b c] olmalı", got)
        }
    })

    t.Run("Reachable kopuk bileşenin düğümlerini içermez", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.AddEdge("x", "y")
        got, err := g.Reachable("a")
        if err != nil {
            t.Fatalf("Reachable(\"a\") hata verdi: %v", err)
        }
        if !eqStrings(got, []string{"b"}) {
            t.Errorf("Reachable(\"a\") = %v, [b] olmalı", got)
        }
    })

    t.Run("Reachable ulaşılabilir düğüm yoksa boş dilim ve nil hata döndürür", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.RemoveEdge("a", "b")
        got, err := g.Reachable("a")
        if err != nil {
            t.Fatalf("Reachable(\"a\") hata verdi: %v", err)
        }
        if len(got) != 0 {
            t.Errorf("Reachable(\"a\") = %v, boş olmalı", got)
        }
    })

    t.Run("Reachable, from grafta yoksa ErrUnknownNode döndürür", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        if _, err := g.Reachable("yok"); !errors.Is(err, product.ErrUnknownNode) {
            t.Errorf("Reachable(\"yok\") hatası = %v, ErrUnknownNode olmalı", err)
        }
    })

    t.Run("Reachable boş grafikte herhangi bir from için ErrUnknownNode döndürür", func(t *testing.T) {
        g := product.NewGraph()
        if _, err := g.Reachable("a"); !errors.Is(err, product.ErrUnknownNode) {
            t.Errorf("boş grafikte Reachable(\"a\") hatası = %v, ErrUnknownNode olmalı", err)
        }
    })

    t.Run("Reachable, RemoveEdge sonrası ulaşılabilirliği günceller", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.AddEdge("b", "c")
        g.RemoveEdge("b", "c")
        got, err := g.Reachable("a")
        if err != nil {
            t.Fatalf("Reachable(\"a\") hata verdi: %v", err)
        }
        if !eqStrings(got, []string{"b"}) {
            t.Errorf("Reachable(\"a\") = %v, [b] olmalı", got)
        }
    })

    t.Run("Reachable, yalnızca self-loop eklenmiş (düğüm oluşmamış) from için ErrUnknownNode döndürür", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "a")
        if _, err := g.Reachable("a"); !errors.Is(err, product.ErrUnknownNode) {
            t.Errorf("Reachable(\"a\") hatası = %v, ErrUnknownNode olmalı", err)
        }
    })
}

func TestComponents(t *testing.T) {
    t.Run("Components boş grafikte boş döner; bir kenar eklenince tek parça döner", func(t *testing.T) {
        g := product.NewGraph()
        if got := g.Components(); len(got) != 0 {
            t.Errorf("boş grafikte Components() = %v, boş olmalı", got)
        }
        g.AddEdge("a", "b")
        if got := g.Components(); !eqGroups(got, [][]string{{"a", "b"}}) {
            t.Errorf("Components() = %v, [[a b]] olmalı", got)
        }
    })

    t.Run("Components birbirine bağlı olmayan iki parçayı ayrı listeler: [[a b] [x y]]", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("x", "y")
        g.AddEdge("a", "b")
        if got := g.Components(); !eqGroups(got, [][]string{{"a", "b"}, {"x", "y"}}) {
            t.Errorf("Components() = %v, [[a b] [x y]] olmalı", got)
        }
    })

    t.Run("Components parçaları en küçük düğüm adına göre sıralar ve her parçanın adlarını alfabetik verir", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("z", "q")
        g.AddEdge("m", "c")
        g.AddEdge("b", "a")
        if got := g.Components(); !eqGroups(got, [][]string{{"a", "b"}, {"c", "m"}, {"q", "z"}}) {
            t.Errorf("Components() = %v, [[a b] [c m] [q z]] olmalı", got)
        }
    })

    t.Run("Components yönsüz bağlantıyı sayar: c-a kenarı ile a ve c aynı parçadadır", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("c", "a")
        if got := g.Components(); !eqGroups(got, [][]string{{"a", "c"}}) {
            t.Errorf("Components() = %v, [[a c]] olmalı", got)
        }
    })

    t.Run("Components kenarı kaldırılmış bir düğümü tek adlık kendi parçası olarak listeler", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.RemoveEdge("a", "b")
        if got := g.Components(); !eqGroups(got, [][]string{{"a"}, {"b"}}) {
            t.Errorf("Components() = %v, [[a] [b]] olmalı", got)
        }
    })

    t.Run("Components zincirle bağlı düğümleri tek parçada alfabetik sırada listeler", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("z", "m")
        g.AddEdge("m", "b")
        g.AddEdge("b", "k")
        if got := g.Components(); !eqGroups(got, [][]string{{"b", "k", "m", "z"}}) {
            t.Errorf("Components() = %v, [[b k m z]] olmalı", got)
        }
    })

    t.Run("Components her düğümü tam bir parçada listeler ve parça sayısı sonucun uzunluğudur: 4 parça", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "b")
        g.AddEdge("d", "e")
        g.AddEdge("e", "f")
        g.AddEdge("c", "x")
        g.RemoveEdge("c", "x")
        want := [][]string{{"a", "b"}, {"c"}, {"d", "e", "f"}, {"x"}}
        if got := g.Components(); !eqGroups(got, want) {
            t.Errorf("Components() = %v, %v olmalı", got, want)
        }
    })

    t.Run("AddEdge(a,a) düğüm oluşturmaz: Components boş kalır", func(t *testing.T) {
        g := product.NewGraph()
        g.AddEdge("a", "a")
        if got := g.Components(); len(got) != 0 {
            t.Errorf("AddEdge(a,a) sonrası Components() = %v, boş olmalı", got)
        }
    })
}
