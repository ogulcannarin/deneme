package product_test

import (
    "errors"
    "testing"

    "product"
)

func mustNil(t *testing.T, err error) {
    t.Helper()
    if err != nil {
        t.Fatalf(`beklenmeyen hata: %v`, err)
    }
}

func wantErr(t *testing.T, err, want error) {
    t.Helper()
    if !errors.Is(err, want) {
        t.Fatalf(`hata = %v, beklenen %v`, err, want)
    }
}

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

func TestClean(t *testing.T) {
    t.Run(`Clean başı slash olmayan ve boş yolu ErrPath ile reddeder`, func(t *testing.T) {
        for _, p := range []string{`a`, `a/b`, ``} {
            _, err := product.Clean(p)
            if err != product.ErrPath {
                t.Errorf(`Clean(%q) hata = %v, beklenen ErrPath`, p, err)
            }
        }
    })
    t.Run(`Clean dönen hatayı ErrPath sentinel değişkeninin kendisi olarak verir`, func(t *testing.T) {
        _, err := product.Clean(`x`)
        if err != product.ErrPath {
            t.Errorf(`hata = %v, sentinel ErrPath bekleniyordu`, err)
        }
    })
    t.Run(`Clean yinelenen slashları teke indirir ve sondaki slashı atar`, func(t *testing.T) {
        got, err := product.Clean(`//a///b//`)
        mustNil(t, err)
        if got != `/a/b` {
            t.Errorf(`Clean = %q, beklenen /a/b`, got)
        }
    })
    t.Run(`Clean nokta segmentlerini yok sayar`, func(t *testing.T) {
        got, err := product.Clean(`/a/./b/.`)
        mustNil(t, err)
        if got != `/a/b` {
            t.Errorf(`Clean = %q, beklenen /a/b`, got)
        }
    })
    t.Run(`Clean çift nokta segmentini bir üst dizine çıkarır`, func(t *testing.T) {
        got, err := product.Clean(`/a/b/../c`)
        mustNil(t, err)
        if got != `/a/c` {
            t.Errorf(`Clean = %q, beklenen /a/c`, got)
        }
        got, err = product.Clean(`/a/../a/b`)
        mustNil(t, err)
        if got != `/a/b` {
            t.Errorf(`Clean = %q, beklenen /a/b`, got)
        }
    })
    t.Run(`Clean kökün üstüne çıkan çift nokta için ErrPath döner`, func(t *testing.T) {
        _, err := product.Clean(`/..`)
        wantErr(t, err, product.ErrPath)
        _, err = product.Clean(`/a/../../b`)
        wantErr(t, err, product.ErrPath)
    })
    t.Run(`Clean kökü slash olarak verir ve köke çözülen yolları da kök yapar`, func(t *testing.T) {
        for _, p := range []string{`/`, `//`, `/./`, `/a/..`} {
            got, err := product.Clean(p)
            mustNil(t, err)
            if got != `/` {
                t.Errorf(`Clean(%q) = %q, beklenen /`, p, got)
            }
        }
    })
}

func TestSplitPath(t *testing.T) {
    t.Run(`SplitPath yinelenen ve sondaki slashları temizleyip üst dizin ile adı ayırır`, func(t *testing.T) {
        dir, name, err := product.SplitPath(`/a//b/`)
        mustNil(t, err)
        if dir != `/a` || name != `b` {
            t.Errorf(`SplitPath = (%q, %q), beklenen (/a, b)`, dir, name)
        }
    })
    t.Run(`SplitPath üst düzey bir adın üst dizinini kök yapar`, func(t *testing.T) {
        dir, name, err := product.SplitPath(`/b`)
        mustNil(t, err)
        if dir != `/` || name != `b` {
            t.Errorf(`SplitPath = (%q, %q), beklenen (/, b)`, dir, name)
        }
    })
    t.Run(`SplitPath kök ve köke çözülen yollar için ErrPath döner`, func(t *testing.T) {
        for _, p := range []string{`/`, `//`, `/a/..`} {
            _, _, err := product.SplitPath(p)
            wantErr(t, err, product.ErrPath)
        }
    })
    t.Run(`SplitPath başı slash olmayan yol için ErrPath döner`, func(t *testing.T) {
        _, _, err := product.SplitPath(`a/b`)
        wantErr(t, err, product.ErrPath)
    })
}

func TestTree(t *testing.T) {
    t.Run(`NewTree boş bir kök dizin ile başlar`, func(t *testing.T) {
        tr := product.NewTree()
        names, err := tr.List(`/`)
        mustNil(t, err)
        if len(names) != 0 {
            t.Errorf(`yeni ağaçta kök %d öğe içeriyor, beklenen 0`, len(names))
        }
    })
    t.Run(`Kök ReadFile ile okunamaz ve ErrIsDir döner`, func(t *testing.T) {
        tr := product.NewTree()
        _, err := tr.ReadFile(`/`)
        wantErr(t, err, product.ErrIsDir)
    })
    t.Run(`Mkdir eksik üst dizinleri de oluşturur`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/a/b/c`))
        a, err := tr.List(`/a`)
        mustNil(t, err)
        if !eqStrings(a, []string{`b/`}) {
            t.Errorf(`List(/a) = %v, beklenen [b/]`, a)
        }
        b, err := tr.List(`/a/b`)
        mustNil(t, err)
        if !eqStrings(b, []string{`c/`}) {
            t.Errorf(`List(/a/b) = %v, beklenen [c/]`, b)
        }
    })
    t.Run(`Mkdir dizin zaten varsa hata vermez`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/a`))
        mustNil(t, tr.Mkdir(`/a`))
        mustNil(t, tr.Mkdir(`/`))
    })
    t.Run(`Mkdir yolun ortasında dosya varsa ErrNotDir döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/f`, []byte(`x`)))
        wantErr(t, tr.Mkdir(`/f/x`), product.ErrNotDir)
    })
    t.Run(`Mkdir sonunda dosya olan yol için ErrNotDir döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/f`, []byte(`x`)))
        wantErr(t, tr.Mkdir(`/f`), product.ErrNotDir)
    })
    t.Run(`Mkdir yol argümanını temizler`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`//a/./b/`))
        names, err := tr.List(`/a`)
        mustNil(t, err)
        if !eqStrings(names, []string{`b/`}) {
            t.Errorf(`List(/a) = %v, beklenen [b/]`, names)
        }
    })
    t.Run(`WriteFile yeni dosya oluşturur ve ReadFile ile okunur`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/a.txt`, []byte(`hi`)))
        got, err := tr.ReadFile(`/a.txt`)
        mustNil(t, err)
        if string(got) != `hi` {
            t.Errorf(`ReadFile = %q, beklenen hi`, string(got))
        }
    })
    t.Run(`WriteFile mevcut dosyanın içeriğini değiştirir`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/a`, []byte(`first`)))
        mustNil(t, tr.WriteFile(`/a`, []byte(`second!`)))
        got, err := tr.ReadFile(`/a`)
        mustNil(t, err)
        if string(got) != `second!` {
            t.Errorf(`ReadFile = %q, beklenen second!`, string(got))
        }
    })
    t.Run(`WriteFile üst dizin yoksa ErrNotExist döner`, func(t *testing.T) {
        tr := product.NewTree()
        wantErr(t, tr.WriteFile(`/x/y`, []byte(`v`)), product.ErrNotExist)
    })
    t.Run(`WriteFile yol üzerinde dosya varsa ErrNotDir döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/f`, []byte(`x`)))
        wantErr(t, tr.WriteFile(`/f/x`, []byte(`v`)), product.ErrNotDir)
    })
    t.Run(`WriteFile hedef dizinse ErrIsDir döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d`))
        wantErr(t, tr.WriteFile(`/d`, []byte(`v`)), product.ErrIsDir)
    })
    t.Run(`WriteFile kökü hedef alırsa ErrIsDir döner`, func(t *testing.T) {
        tr := product.NewTree()
        wantErr(t, tr.WriteFile(`/`, []byte(`v`)), product.ErrIsDir)
    })
    t.Run(`WriteFile veriyi kopyalar, sonradan değişikliği dosyayı etkilemez`, func(t *testing.T) {
        tr := product.NewTree()
        buf := []byte(`abc`)
        mustNil(t, tr.WriteFile(`/f`, buf))
        buf[0] = 'X'
        got, err := tr.ReadFile(`/f`)
        mustNil(t, err)
        if string(got) != `abc` {
            t.Errorf(`ReadFile = %q, beklenen abc`, string(got))
        }
    })
    t.Run(`WriteFile yol argümanını temizler`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`//x/../y`, []byte(`data`)))
        got, err := tr.ReadFile(`/y`)
        mustNil(t, err)
        if string(got) != `data` {
            t.Errorf(`ReadFile(/y) = %q, beklenen data`, string(got))
        }
    })
    t.Run(`ReadFile içeriğin kopyasını döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/f`, []byte(`abc`)))
        got, err := tr.ReadFile(`/f`)
        mustNil(t, err)
        got[0] = 'X'
        again, err := tr.ReadFile(`/f`)
        mustNil(t, err)
        if string(again) != `abc` {
            t.Errorf(`ReadFile sonrası = %q, beklenen abc`, string(again))
        }
    })
    t.Run(`ReadFile dizin için ErrIsDir döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d`))
        _, err := tr.ReadFile(`/d`)
        wantErr(t, err, product.ErrIsDir)
    })
    t.Run(`ReadFile eksik yol için ErrNotExist döner`, func(t *testing.T) {
        tr := product.NewTree()
        _, err := tr.ReadFile(`/yok`)
        wantErr(t, err, product.ErrNotExist)
    })
    t.Run(`List adları alfabetik verir ve dizin adlarının sonuna slash ekler`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/c`, []byte(`1`)))
        mustNil(t, tr.Mkdir(`/a`))
        mustNil(t, tr.WriteFile(`/b`, []byte(`2`)))
        names, err := tr.List(`/`)
        mustNil(t, err)
        if !eqStrings(names, []string{`a/`, `b`, `c`}) {
            t.Errorf(`List(/) = %v, beklenen [a/ b c]`, names)
        }
    })
    t.Run(`List dosya için ErrNotDir döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/f`, []byte(`x`)))
        _, err := tr.List(`/f`)
        wantErr(t, err, product.ErrNotDir)
    })
    t.Run(`List eksik yol için ErrNotExist döner`, func(t *testing.T) {
        tr := product.NewTree()
        _, err := tr.List(`/yok`)
        wantErr(t, err, product.ErrNotExist)
    })
    t.Run(`List yol argümanını temizler`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/a`))
        mustNil(t, tr.WriteFile(`/a/x`, []byte(`1`)))
        names, err := tr.List(`//a/./`)
        mustNil(t, err)
        if !eqStrings(names, []string{`x`}) {
            t.Errorf(`List = %v, beklenen [x]`, names)
        }
    })
    t.Run(`Delete boş dizini recursive olmadan siler`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d`))
        mustNil(t, tr.Delete(`/d`, false))
        names, err := tr.List(`/`)
        mustNil(t, err)
        if len(names) != 0 {
            t.Errorf(`silmeden sonra kök = %v, beklenen boş`, names)
        }
    })
    t.Run(`Delete dosyayı siler`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/f`, []byte(`x`)))
        mustNil(t, tr.Delete(`/f`, false))
        _, err := tr.ReadFile(`/f`)
        wantErr(t, err, product.ErrNotExist)
    })
    t.Run(`Delete dolu dizini recursive olmadan silmez ve ErrNotEmpty döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d/e`))
        wantErr(t, tr.Delete(`/d`, false), product.ErrNotEmpty)
        names, err := tr.List(`/d`)
        mustNil(t, err)
        if !eqStrings(names, []string{`e/`}) {
            t.Errorf(`List(/d) = %v, beklenen [e/]`, names)
        }
    })
    t.Run(`Delete dolu dizini recursive ile tüm içeriğiyle siler`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d/e`))
        mustNil(t, tr.WriteFile(`/d/e/f`, []byte(`x`)))
        mustNil(t, tr.Delete(`/d`, true))
        _, err := tr.ReadFile(`/d/e/f`)
        wantErr(t, err, product.ErrNotExist)
    })
    t.Run(`Delete kökü silmez ve ErrPath döner`, func(t *testing.T) {
        tr := product.NewTree()
        wantErr(t, tr.Delete(`/`, true), product.ErrPath)
    })
    t.Run(`Delete eksik yol için ErrNotExist döner`, func(t *testing.T) {
        tr := product.NewTree()
        wantErr(t, tr.Delete(`/yok`, false), product.ErrNotExist)
    })
    t.Run(`Move dosyayı yeni yola taşır ve eskisini kaldırır`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/a`, []byte(`v`)))
        mustNil(t, tr.Move(`/a`, `/b`))
        got, err := tr.ReadFile(`/b`)
        mustNil(t, err)
        if string(got) != `v` {
            t.Errorf(`ReadFile(/b) = %q, beklenen v`, string(got))
        }
        _, err = tr.ReadFile(`/a`)
        wantErr(t, err, product.ErrNotExist)
    })
    t.Run(`Move dizini tüm içeriğiyle taşır`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d/e`))
        mustNil(t, tr.WriteFile(`/d/e/f`, []byte(`x`)))
        mustNil(t, tr.Move(`/d`, `/g`))
        got, err := tr.ReadFile(`/g/e/f`)
        mustNil(t, err)
        if string(got) != `x` {
            t.Errorf(`ReadFile(/g/e/f) = %q, beklenen x`, string(got))
        }
        _, err = tr.ReadFile(`/d/e/f`)
        wantErr(t, err, product.ErrNotExist)
    })
    t.Run(`Move hedef varsa ErrExist döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/a`, []byte(`1`)))
        mustNil(t, tr.WriteFile(`/b`, []byte(`2`)))
        wantErr(t, tr.Move(`/a`, `/b`), product.ErrExist)
    })
    t.Run(`Move kaynak yoksa ErrNotExist döner`, func(t *testing.T) {
        tr := product.NewTree()
        wantErr(t, tr.Move(`/x`, `/y`), product.ErrNotExist)
    })
    t.Run(`Move hedefin üst dizini yoksa ErrNotExist döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/a`, []byte(`1`)))
        wantErr(t, tr.Move(`/a`, `/no/b`), product.ErrNotExist)
    })
    t.Run(`Move yol üzerinde dosya varsa ErrNotDir döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/f`, []byte(`x`)))
        mustNil(t, tr.WriteFile(`/a`, []byte(`1`)))
        wantErr(t, tr.Move(`/a`, `/f/b`), product.ErrNotDir)
    })
    t.Run(`Move dizini kendi içine taşımaya çalışınca ErrPath döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d/e`))
        wantErr(t, tr.Move(`/d`, `/d/e/x`), product.ErrPath)
    })
    t.Run(`Move dizini kendisine taşımaya çalışınca ErrExist döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d`))
        wantErr(t, tr.Move(`/d`, `/d`), product.ErrExist)
    })
    t.Run(`Move dosyayı kendisine taşımaya çalışınca ErrExist döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/a`, []byte(`1`)))
        wantErr(t, tr.Move(`/a`, `/a`), product.ErrExist)
    })
    t.Run(`Move kaynak eksik ve hedef var ise ErrNotExist döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d`))
        wantErr(t, tr.Move(`/x`, `/d`), product.ErrNotExist)
    })
    t.Run(`Move kendi içine taşımada hedefin üst dizini eksikse yine ErrPath döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d`))
        wantErr(t, tr.Move(`/d`, `/d/x/y`), product.ErrPath)
    })
    t.Run(`Move iki yol argümanını da temizler`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/a`, []byte(`v`)))
        mustNil(t, tr.Move(`//a/./`, `/b/../c`))
        got, err := tr.ReadFile(`/c`)
        mustNil(t, err)
        if string(got) != `v` {
            t.Errorf(`ReadFile(/c) = %q, beklenen v`, string(got))
        }
    })
    t.Run(`Size dosyanın bayt sayısını döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/a`, []byte(`abcd`)))
        n, err := tr.Size(`/a`)
        mustNil(t, err)
        if n != 4 {
            t.Errorf(`Size = %d, beklenen 4`, n)
        }
    })
    t.Run(`Size boş dosya için sıfır döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.WriteFile(`/a`, []byte{}))
        n, err := tr.Size(`/a`)
        mustNil(t, err)
        if n != 0 {
            t.Errorf(`Size = %d, beklenen 0`, n)
        }
    })
    t.Run(`Size dizin için altındaki tüm dosyaların toplamını döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d/e`))
        mustNil(t, tr.WriteFile(`/d/a`, []byte(`ab`)))
        mustNil(t, tr.WriteFile(`/d/e/f`, []byte(`cde`)))
        mustNil(t, tr.WriteFile(`/d/g`, []byte{}))
        n, err := tr.Size(`/d`)
        mustNil(t, err)
        if n != 5 {
            t.Errorf(`Size(/d) = %d, beklenen 5`, n)
        }
    })
    t.Run(`Size boş dizin için sıfır döner`, func(t *testing.T) {
        tr := product.NewTree()
        mustNil(t, tr.Mkdir(`/d`))
        n, err := tr.Size(`/d`)
        mustNil(t, err)
        if n != 0 {
            t.Errorf(`Size(/d) = %d, beklenen 0`, n)
        }
    })
    t.Run(`Size eksik yol için ErrNotExist döner`, func(t *testing.T) {
        tr := product.NewTree()
        _, err := tr.Size(`/yok`)
        wantErr(t, err, product.ErrNotExist)
    })
}
