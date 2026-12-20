package product_test

import (
  "errors"
  "testing"

  "product"
)

var bs = string(rune(92))

func sameStrings(a, b []string) bool {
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

func checkMatch(t *testing.T, pat, path string, want bool) {
  t.Helper()
  got, err := product.Match(pat, path)
  if err != nil {
    t.Fatalf("Match(%q, %q) hata dondurdu: %v", pat, path, err)
  }
  if got != want {
    t.Errorf("Match(%q, %q) = %v, istenen %v", pat, path, got, want)
  }
}

func checkErrPattern(t *testing.T, pat, path string) {
  t.Helper()
  ok, err := product.Match(pat, path)
  if !errors.Is(err, product.ErrPattern) {
    t.Errorf("Match(%q, %q) hatasi %v, istenen ErrPattern", pat, path, err)
  }
  if ok {
    t.Errorf("Match(%q, %q) gecersiz desende true dondurdu", pat, path)
  }
}

func checkExpand(t *testing.T, pat string, want []string) {
  t.Helper()
  got, err := product.Expand(pat)
  if err != nil {
    t.Fatalf("Expand(%q) hata dondurdu: %v", pat, err)
  }
  if !sameStrings(got, want) {
    t.Errorf("Expand(%q) = %q, istenen %q", pat, got, want)
  }
}

func checkExpandErr(t *testing.T, pat string) {
  t.Helper()
  _, err := product.Expand(pat)
  if !errors.Is(err, product.ErrPattern) {
    t.Errorf("Expand(%q) hatasi %v, istenen ErrPattern", pat, err)
  }
}

func checkSelect(t *testing.T, pats, paths, want []string) {
  t.Helper()
  got, err := product.Select(pats, paths)
  if err != nil {
    t.Fatalf("Select(%q, %q) hata dondurdu: %v", pats, paths, err)
  }
  if !sameStrings(got, want) {
    t.Errorf("Select(%q, %q) = %q, istenen %q", pats, paths, got, want)
  }
}

func TestMatch(t *testing.T) {
  t.Run("Joker icermeyen desen yalnizca birebir ayni yolla eslesir", func(t *testing.T) {
    checkMatch(t, "a.txt", "a.txt", true)
    checkMatch(t, "a.txt", "a.txtx", false)
    checkMatch(t, "a.txt", "a.tx", false)
  })
  t.Run("Eslesme buyuk kucuk harf ayrimina duyarlidir", func(t *testing.T) {
    checkMatch(t, "A.go", "a.go", false)
    checkMatch(t, "A.go", "A.go", true)
  })
  t.Run("Desen yolun tamamina uymalidir, yalnizca bir parcasina degil", func(t *testing.T) {
    checkMatch(t, "a.b", "a.b.c", false)
    checkMatch(t, "b.c", "a.b.c", false)
  })
  t.Run("Yildiz bir bolum icinde sifir karakterle eslesir", func(t *testing.T) {
    checkMatch(t, "a*b", "ab", true)
    checkMatch(t, "a*b", "axyzb", true)
  })
  t.Run("Yildiz bolum icinde birden cok karakteri yakalar", func(t *testing.T) {
    checkMatch(t, "*.go", "main.go", true)
    checkMatch(t, "*.go", "x.go", true)
  })
  t.Run("Yildiz bolum sinirini gecemez", func(t *testing.T) {
    checkMatch(t, "*.go", "x/main.go", false)
    checkMatch(t, "*", "a/b", false)
    checkMatch(t, "a/*", "a/b", true)
  })
  t.Run("Soru isareti tam bir karakterle eslesir", func(t *testing.T) {
    checkMatch(t, "a?c", "abc", true)
    checkMatch(t, "a?c", "ac", false)
    checkMatch(t, "a?c", "abbc", false)
  })
  t.Run("Soru isareti bayt degil Unicode karakteriyle eslesir", func(t *testing.T) {
    checkMatch(t, "?", "é", true)
    checkMatch(t, "??", "é", false)
    checkMatch(t, "h?llo", "héllo", true)
  })
  t.Run("Soru isareti bolum sinirini gecemez", func(t *testing.T) {
    checkMatch(t, "a?b", "a/b", false)
    checkMatch(t, "a?b", "a?b", true)
  })
  t.Run("Tek basina cift yildiz sifir veya daha cok bolumle eslesir", func(t *testing.T) {
    checkMatch(t, "a/**/b", "a/b", true)
    checkMatch(t, "a/**/b", "a/x/y/b", true)
    checkMatch(t, "a/**/b", "a/xb", false)
    checkMatch(t, "a/**/b", "a/x/c", false)
  })
  t.Run("Sondaki cift yildiz sifir bolumle de eslesir", func(t *testing.T) {
    checkMatch(t, "a/**", "a", true)
    checkMatch(t, "a/**", "a/x/y", true)
    checkMatch(t, "a/**", "b/x", false)
  })
  t.Run("Yalniz cift yildiz her yolla eslesir", func(t *testing.T) {
    checkMatch(t, "**", "x/y/z", true)
    checkMatch(t, "**", "x", true)
  })
  t.Run("Bastaki cift yildiz sifir veya daha cok bolumle eslesir", func(t *testing.T) {
    checkMatch(t, "**/x", "x", true)
    checkMatch(t, "**/x", "a/b/x", true)
    checkMatch(t, "**/x", "a/xy", false)
  })
  t.Run("Bolum icindeki cift yildiz iki yildiz gibi davranir", func(t *testing.T) {
    checkMatch(t, "a**", "abc", true)
    checkMatch(t, "a**", "ab/c", false)
    checkMatch(t, "x**y", "x/z/y", false)
    checkMatch(t, "x**y", "xzy", true)
  })
  t.Run("Kose parantez kumedeki tek karakterle eslesir", func(t *testing.T) {
    checkMatch(t, "[abc]x", "bx", true)
    checkMatch(t, "[abc]x", "ax", true)
    checkMatch(t, "[abc]x", "cx", true)
    checkMatch(t, "[abc]x", "dx", false)
  })
  t.Run("Aralik ve rakam kumesinin sinir karakterleri dogru eslesir", func(t *testing.T) {
    checkMatch(t, "[a-z0-9]", "a", true)
    checkMatch(t, "[a-z0-9]", "z", true)
    checkMatch(t, "[a-z0-9]", "0", true)
    checkMatch(t, "[a-z0-9]", "9", true)
    checkMatch(t, "[a-z0-9]", "@", false)
    checkMatch(t, "[a-z0-9]", "`", false)
    checkMatch(t, "[a-z0-9]", "{", false)
    checkMatch(t, "[a-z0-9]", "A", false)
  })
  t.Run("Olumsuz kume kumede olmayan bir karakterle eslesir", func(t *testing.T) {
    checkMatch(t, "[!a-z]", "A", true)
    checkMatch(t, "[!a-z]", "5", true)
    checkMatch(t, "[!a-z]", "b", false)
  })
  t.Run("Olumsuz kume egik cizgiyle eslesmez", func(t *testing.T) {
    checkMatch(t, "[!a]", "/", false)
    checkMatch(t, "a[!b]c", "a/c", false)
    checkMatch(t, "[!a]", "x", true)
  })
  t.Run("Olumlu kume egik cizgi iceriyorsa egik cizgiyle eslesir", func(t *testing.T) {
    checkMatch(t, "a[./]b", "a/b", true)
    checkMatch(t, "a[./]b", "a.b", true)
    checkMatch(t, "a[./]b", "a-b", false)
  })
  t.Run("Sureli parantez seceneklerden biriyle eslesir", func(t *testing.T) {
    checkMatch(t, "*.{jpg,png}", "a.png", true)
    checkMatch(t, "*.{jpg,png}", "a.jpg", true)
    checkMatch(t, "*.{jpg,png}", "a.gif", false)
  })
  t.Run("Sureli parantezler ic ice olabilir", func(t *testing.T) {
    checkMatch(t, "{a,b{c,d}}e", "ae", true)
    checkMatch(t, "{a,b{c,d}}e", "bce", true)
    checkMatch(t, "{a,b{c,d}}e", "bde", true)
    checkMatch(t, "{a,b{c,d}}e", "be", false)
  })
  t.Run("Bos secenek kabul edilir", func(t *testing.T) {
    checkMatch(t, "a{,.bak}", "a", true)
    checkMatch(t, "a{,.bak}", "a.bak", true)
    checkMatch(t, "a{,.bak}", "a.b", false)
  })
  t.Run("Bos sureli parantez tek bos secenek olarak eslesir", func(t *testing.T) {
    checkMatch(t, "a{}b", "ab", true)
    checkMatch(t, "a{}b", "a{}b", false)
  })
  t.Run("Sureli parantez secenekleri egik cizgi iceribilir", func(t *testing.T) {
    checkMatch(t, "{a/b,c}/d", "a/b/d", true)
    checkMatch(t, "{a/b,c}/d", "c/d", true)
    checkMatch(t, "{a/b,c}/d", "a/d", false)
  })
  t.Run("Ters egik cizgi sonraki karakteri siradan karakter yapar", func(t *testing.T) {
    checkMatch(t, bs+"*.go", "*.go", true)
    checkMatch(t, bs+"*.go", "a.go", false)
    checkMatch(t, bs+"{x", "{x", true)
    checkMatch(t, bs+bs, bs, true)
  })
  t.Run("Kacis isareti sureli parantez icinde de gecerlidir", func(t *testing.T) {
    pat := "{a" + bs + ",b,c}d"
    checkMatch(t, pat, "a,bd", true)
    checkMatch(t, pat, "bd", false)
    checkMatch(t, pat, "cd", true)
    checkMatch(t, pat, "ad", false)
  })
  t.Run("Eslesmeyen gecerli desen hatasiz false doner", func(t *testing.T) {
    checkMatch(t, "a*", "b", false)
    checkMatch(t, "a*", "ab", true)
  })
  t.Run("Tek karakterli aralik gecerlidir", func(t *testing.T) {
    checkMatch(t, "[z-z]", "z", true)
    checkMatch(t, "[z-z]", "y", false)
  })
  t.Run("Sureli parantez disindaki kapanis parantezi ve virgul siradan karakterdir", func(t *testing.T) {
    checkMatch(t, "a}b", "a}b", true)
    checkMatch(t, "a}b", "ab", false)
    checkMatch(t, "a,b", "a,b", true)
  })
  t.Run("Kapanmayan kose parantez ErrPattern dondurur", func(t *testing.T) {
    checkErrPattern(t, "[ab", "a")
    checkErrPattern(t, "[ab", "zzz")
  })
  t.Run("Kapanmayan sureli parantez ErrPattern dondurur", func(t *testing.T) {
    checkErrPattern(t, "{a,b", "a")
    checkErrPattern(t, "x{a", "x")
  })
  t.Run("Bos kume ErrPattern dondurur", func(t *testing.T) {
    checkErrPattern(t, "[]", "a")
    checkErrPattern(t, "[!]", "a")
  })
  t.Run("Ters aralik ErrPattern dondurur", func(t *testing.T) {
    checkErrPattern(t, "[z-a]", "m")
  })
  t.Run("Sondaki tek ters egik cizgi ErrPattern dondurur", func(t *testing.T) {
    checkErrPattern(t, "abc"+bs, "abc")
    checkErrPattern(t, "abc"+bs, "x")
  })
  t.Run("Gecersiz desen yol uymasa bile ErrPattern dondurur", func(t *testing.T) {
    checkErrPattern(t, "a[", "b")
    checkErrPattern(t, "{a", "b")
  })
  t.Run("Match dogrudan cagrildiginda tek basina cift yildizli desen tam yolu eslestirir", func(t *testing.T) {
    ok, err := product.Match("a/**/b", "a/x/y/b")
    if err != nil {
      t.Fatalf("Match hata dondurdu: %v", err)
    }
    if !ok {
      t.Errorf("Match(a/**/b, a/x/y/b) = false, istenen true")
    }
    ok, err = product.Match("a/**", "a/x/y")
    if err != nil {
      t.Fatalf("Match hata dondurdu: %v", err)
    }
    if !ok {
      t.Errorf("Match(a/**, a/x/y) = false, istenen true")
    }
  })
  t.Run("Match dogrudan cagrildiginda kapanmayan kose parantez icin ErrPattern dondurur", func(t *testing.T) {
    ok, err := product.Match("[ab", "a")
    if !errors.Is(err, product.ErrPattern) {
      t.Errorf("Match hatasi %v, istenen ErrPattern", err)
    }
    if ok {
      t.Errorf("gecersiz desende true dondurdu")
    }
  })
}

func TestExpand(t *testing.T) {
  t.Run("Sureli parantezler soldan saga ve ic ice acilir", func(t *testing.T) {
    checkExpand(t, "a{b,c{1,2}}", []string{"ab", "ac1", "ac2"})
  })
  t.Run("Bos secenek acilir", func(t *testing.T) {
    checkExpand(t, "a{,.bak}", []string{"a", "a.bak"})
  })
  t.Run("Sureli parantezsiz desen kendisini tek oge olarak dondurur", func(t *testing.T) {
    checkExpand(t, "*.go", []string{"*.go"})
    checkExpand(t, "a?b[c]", []string{"a?b[c]"})
  })
  t.Run("Yinelenen acilimlar sirayla korunur", func(t *testing.T) {
    checkExpand(t, "{a,a}", []string{"a", "a"})
  })
  t.Run("Kacis isaretleri acilimda korunur", func(t *testing.T) {
    checkExpand(t, "{a"+bs+",b,c}", []string{"a"+bs+",b", "c"})
    checkExpand(t, bs+"{x}", []string{bs + "{x}"})
  })
  t.Run("Bos sureli parantez tek bos secenek olarak acilir", func(t *testing.T) {
    checkExpand(t, "a{}b", []string{"ab"})
  })
  t.Run("Birden cok sureli grup soldan saga acilir", func(t *testing.T) {
    checkExpand(t, "{a,b}{1,2}", []string{"a1", "a2", "b1", "b2"})
  })
  t.Run("Kose parantez kumesi acilimda degismeden kalir", func(t *testing.T) {
    checkExpand(t, "[ab]{x,y}", []string{"[ab]x", "[ab]y"})
  })
  t.Run("Gecersiz desen Expand ile ErrPattern dondurur", func(t *testing.T) {
    checkExpandErr(t, "{a,b")
    checkExpandErr(t, "[")
    checkExpandErr(t, "a"+bs)
    checkExpandErr(t, "[z-a]")
    checkExpandErr(t, "[]{a,b}")
  })
  t.Run("Expand dogrudan cagrildiginda sureli parantezleri soldan saga ve ic ice acar", func(t *testing.T) {
    got, err := product.Expand("a{b,c{1,2}}")
    if err != nil {
      t.Fatalf("Expand hata dondurdu: %v", err)
    }
    if !sameStrings(got, []string{"ab", "ac1", "ac2"}) {
      t.Errorf("Expand = %q, istenen [ab ac1 ac2]", got)
    }
  })
  t.Run("Expand dogrudan cagrildiginda kapanmayan sureli parantez icin ErrPattern dondurur", func(t *testing.T) {
    _, err := product.Expand("a{b")
    if !errors.Is(err, product.ErrPattern) {
      t.Errorf("Expand hatasi %v, istenen ErrPattern", err)
    }
  })
}

func TestSelect(t *testing.T) {
  t.Run("Ornekteki desenler beklenen yollari secer", func(t *testing.T) {
    checkSelect(t, []string{"**/*.go", "!**/gen_*"}, []string{"a.go", "x/gen_b.go", "x/c.go"}, []string{"a.go", "x/c.go"})
  })
  t.Run("Her yol icin son uyan desen belirleyicidir", func(t *testing.T) {
    checkSelect(t, []string{"*.go", "!a.go"}, []string{"a.go", "b.go"}, []string{"b.go"})
    checkSelect(t, []string{"!*.go", "*.go"}, []string{"a.go", "b.txt"}, []string{"a.go"})
  })
  t.Run("Hicbir desenle uymayan yol secilmez", func(t *testing.T) {
    checkSelect(t, []string{"*.txt"}, []string{"a.go"}, []string{})
  })
  t.Run("Sonuc yollarini paths sirasinda dondurur", func(t *testing.T) {
    checkSelect(t, []string{"*"}, []string{"c", "a", "b"}, []string{"c", "a", "b"})
  })
  t.Run("Ayni yol iki kez secilirse sonucta iki kez bulunur", func(t *testing.T) {
    checkSelect(t, []string{"*.go"}, []string{"a.go", "b.go", "a.go"}, []string{"a.go", "b.go", "a.go"})
  })
  t.Run("Gecersiz desen nil ve ErrPattern dondurur", func(t *testing.T) {
    for _, c := range [][2][]string{
      {{"*.go", "[a"}, {"a.go"}},
      {{"!{a"}, {"x"}},
    } {
      got, err := product.Select(c[0], c[1])
      if !errors.Is(err, product.ErrPattern) {
        t.Errorf("Select(%q, %q) hatasi %v, istenen ErrPattern", c[0], c[1], err)
      }
      if got != nil {
        t.Errorf("Select(%q, %q) hata ile %q dondurdu, istenen nil", c[0], c[1], got)
      }
    }
  })
  t.Run("Olumsuz desen onceki secimleri kaldirir", func(t *testing.T) {
    checkSelect(t, []string{"{a,b}*", "!b*"}, []string{"ax", "bx", "cx"}, []string{"ax"})
  })
  t.Run("Hicbir yol secilmediginde sonuc bostur", func(t *testing.T) {
    checkSelect(t, []string{"!*"}, []string{"a"}, []string{})
    checkSelect(t, nil, []string{"a"}, []string{})
  })
  t.Run("Hic yol verilmezse sonuc bostur", func(t *testing.T) {
    checkSelect(t, []string{"*"}, nil, []string{})
  })
}
