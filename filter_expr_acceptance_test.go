package product_test

import (
    "errors"
    "testing"

    "product"
)

func compileExpr(t *testing.T, expr string) *product.Filter {
    t.Helper()
    f, err := product.Compile(expr)
    if err != nil {
        t.Fatalf("Compile(%q) hata verdi: %v", expr, err)
    }
    return f
}

func matchExpr(t *testing.T, expr string, rec map[string]any) (bool, error) {
    t.Helper()
    return compileExpr(t, expr).Match(rec)
}

func wantMatch(t *testing.T, expr string, rec map[string]any, want bool) {
    t.Helper()
    got, err := matchExpr(t, expr, rec)
    if err != nil {
        t.Fatalf("Match(%q) hata verdi: %v", expr, err)
    }
    if got != want {
        t.Errorf("Match(%q) = %v, istenen %v", expr, got, want)
    }
}

func wantTypeErr(t *testing.T, expr string, rec map[string]any) {
    t.Helper()
    _, err := matchExpr(t, expr, rec)
    if !errors.Is(err, product.ErrType) {
        t.Errorf("Match(%q) hatasi %v; ErrType bekleniyor", expr, err)
    }
}

func wantSyntaxErr(t *testing.T, expr string) {
    t.Helper()
    _, err := product.Compile(expr)
    if !errors.Is(err, product.ErrSyntax) {
        t.Errorf("Compile(%q) hatasi %v; ErrSyntax bekleniyor", expr, err)
    }
}

func TestCompile(t *testing.T) {
    t.Run("geçerli bir ifade nil olmayan *Filter ve nil hata döndürür", func(t *testing.T) {
        f, err := product.Compile(`age >= 18 && (city == "Ankara" || vip) && !banned`)
        if err != nil {
            t.Fatalf("hata verdi: %v", err)
        }
        if f == nil {
            t.Fatalf("nil *Filter döndü")
        }
    })

    t.Run("boş ve yalnız boşluklardan oluşan ifade ErrSyntax verir", func(t *testing.T) {
        for _, e := range []string{"", "   ", "\t"} {
            wantSyntaxErr(t, e)
        }
    })

    t.Run("dengesiz parantez ErrSyntax verir", func(t *testing.T) {
        for _, e := range []string{"(a == 1", "a == 1)", "((true)", ")"} {
            wantSyntaxErr(t, e)
        }
    })

    t.Run("kapanmayan metin ErrSyntax verir", func(t *testing.T) {
        wantSyntaxErr(t, `name == "abc`)
        wantSyntaxErr(t, `"abc`)
    })

    t.Run("bilinmeyen karakter ErrSyntax verir", func(t *testing.T) {
        for _, e := range []string{"a # 1", "a = 1", "a & b", "a | b", "a == 1;"} {
            wantSyntaxErr(t, e)
        }
    })

    t.Run("eksik işlenen ErrSyntax verir", func(t *testing.T) {
        for _, e := range []string{"a ==", "&& a", "a &&", "!", "()", "a <", "a || || b"} {
            wantSyntaxErr(t, e)
        }
    })

    t.Run("fazladan belirteç ErrSyntax verir", func(t *testing.T) {
        for _, e := range []string{"a b", "a == 1 2", "true false", "!a b"} {
            wantSyntaxErr(t, e)
        }
    })

    t.Run("zincirleme karşılaştırma a < b < c ErrSyntax verir", func(t *testing.T) {
        wantSyntaxErr(t, "a < b < c")
        wantSyntaxErr(t, "1 <= 2 > 0")
    })

    t.Run("boşluklar serbesttir: boşluksuz ifade aynı şekilde derlenir ve eşleşir", func(t *testing.T) {
        wantMatch(t, "age>=18&&vip", map[string]any{"age": 20, "vip": true}, true)
        wantMatch(t, "age>=18&&vip", map[string]any{"age": 10, "vip": true}, false)
    })

    t.Run("negatif ve kesirli sayı sabiti karşılaştırmada doğru çalışır", func(t *testing.T) {
        wantMatch(t, "x == -3.5", map[string]any{"x": -3.5}, true)
        wantMatch(t, "x == 3.5", map[string]any{"x": -3.5}, false)
        wantMatch(t, "x == -3.5", map[string]any{"x": 3.5}, false)
    })

    t.Run("metin kaçışları (kaçırılmış tırnak ve ters eğik çizgi) doğru çözülür", func(t *testing.T) {
        wantMatch(t, `s == "a\"b"`, map[string]any{"s": `a"b`}, true)
        wantMatch(t, `s == "c\\d"`, map[string]any{"s": `c\d`}, true)
    })

    t.Run("true ve false ayrılmış sözcüklerdir, alan adı olarak okunmaz", func(t *testing.T) {
        wantMatch(t, "true", map[string]any{"true": false}, true)
    })

    t.Run("alan adı _ ile başlayabilir ve rakam içerebilir", func(t *testing.T) {
        wantMatch(t, "_x1 == 1", map[string]any{"_x1": 1}, true)
        wantMatch(t, "A_b9 == 2", map[string]any{"A_b9": 2}, true)
    })

    t.Run("ErrSyntax ve ErrType birbirinden ayrı sentinel hatalardır", func(t *testing.T) {
        _, err := product.Compile("a ==")
        if !errors.Is(err, product.ErrSyntax) {
            t.Errorf("Compile hatası %v; ErrSyntax bekleniyor", err)
        }
        _, err = matchExpr(t, `n < "a"`, map[string]any{"n": 1})
        if errors.Is(err, product.ErrSyntax) || !errors.Is(err, product.ErrType) {
            t.Errorf("Match hatası %v; ErrType (ErrSyntax degil) bekleniyor", err)
        }
    })
}

func TestDirectCalls(t *testing.T) {
    t.Run("Compile boş ifadede ErrSyntax sentinel hatasını döndürür", func(t *testing.T) {
        _, err := product.Compile("")
        if !errors.Is(err, product.ErrSyntax) {
            t.Errorf("Compile(\"\") hatası %v; ErrSyntax bekleniyor", err)
        }
    })

    t.Run("Compile dengesiz parantezde ErrSyntax sentinel hatasını döndürür", func(t *testing.T) {
        _, err := product.Compile("(a == 1")
        if !errors.Is(err, product.ErrSyntax) {
            t.Errorf("Compile hatası %v; ErrSyntax bekleniyor", err)
        }
    })

    t.Run("Compile kapanmayan metinde ErrSyntax sentinel hatasını döndürür", func(t *testing.T) {
        _, err := product.Compile(`s == "abc`)
        if !errors.Is(err, product.ErrSyntax) {
            t.Errorf("Compile hatası %v; ErrSyntax bekleniyor", err)
        }
    })

    t.Run("Compile bilinmeyen karakterde ErrSyntax sentinel hatasını döndürür", func(t *testing.T) {
        _, err := product.Compile("a # 1")
        if !errors.Is(err, product.ErrSyntax) {
            t.Errorf("Compile hatası %v; ErrSyntax bekleniyor", err)
        }
    })

    t.Run("Compile eksik işlenen ifadede (ör. \"a ==\") ErrSyntax sentinel hatasını döndürür", func(t *testing.T) {
        _, err := product.Compile("a ==")
        if !errors.Is(err, product.ErrSyntax) {
            t.Errorf("Compile hatası %v; ErrSyntax bekleniyor", err)
        }
    })

    t.Run("Compile fazladan belirteçte ErrSyntax sentinel hatasını döndürür", func(t *testing.T) {
        _, err := product.Compile("a b")
        if !errors.Is(err, product.ErrSyntax) {
            t.Errorf("Compile hatası %v; ErrSyntax bekleniyor", err)
        }
    })

    t.Run("Compile zincirleme karşılaştırma a < b < c için ErrSyntax sentinel hatasını döndürür", func(t *testing.T) {
        _, err := product.Compile("a < b < c")
        if !errors.Is(err, product.ErrSyntax) {
            t.Errorf("Compile hatası %v; ErrSyntax bekleniyor", err)
        }
    })

    t.Run("Match derlenmiş ifadeyi kayıt üzerinde değerlendirir ve bool sonucu döndürür", func(t *testing.T) {
        f, err := product.Compile("vip")
        if err != nil {
            t.Fatalf("Compile hata verdi: %v", err)
        }
        got, err := f.Match(map[string]any{"vip": true})
        if err != nil {
            t.Fatalf("Match hata verdi: %v", err)
        }
        if !got {
            t.Errorf("Match(vip=true) = false, istenen true")
        }
    })
}

func TestMatch(t *testing.T) {
    t.Run("Türkçe örnek ifade örnek kayıtta true döner", func(t *testing.T) {
        rec := map[string]any{"age": 30, "city": "İzmir", "vip": true}
        wantMatch(t, `age >= 18 && (city == "Ankara" || vip) && !banned`, rec, true)
    })

    t.Run("int, int64 ve float64 alanları float64 olarak karşılaştırılır", func(t *testing.T) {
        for _, rec := range []map[string]any{{"n": 3}, {"n": int64(3)}, {"n": float64(3)}} {
            wantMatch(t, "n == 3", rec, true)
        }
        wantMatch(t, "n == 3", map[string]any{"n": 3.5}, false)
    })

    t.Run("bool alan tek başına koşul olarak kendi değerini verir", func(t *testing.T) {
        wantMatch(t, "vip", map[string]any{"vip": true}, true)
        wantMatch(t, "vip", map[string]any{"vip": false}, false)
    })

    t.Run("tek başına eksik alan koşulu false yapar ve hata vermez", func(t *testing.T) {
        wantMatch(t, "ghost", map[string]any{}, false)
        wantMatch(t, "!ghost", map[string]any{}, true)
    })

    t.Run("eksik alan karşılaştırmayı false yapar, != dahil, ve hata vermez", func(t *testing.T) {
        rec := map[string]any{"n": 1}
        for _, e := range []string{"ghost == 1", "ghost != 1", "ghost < 1", "ghost <= 1", "ghost > 1", "ghost >= 1", "1 != ghost", `"a" == ghost`} {
            wantMatch(t, e, rec, false)
        }
    })

    t.Run("eksik alan sıralama türü hatasından önce gelir: sonuç false, hata yok", func(t *testing.T) {
        rec := map[string]any{"n": 1}
        wantMatch(t, `ghost < "a"`, rec, false)
        wantMatch(t, `ghost > true`, rec, false)
        wantMatch(t, `ghost <= 5`, rec, false)
    })

    t.Run("sayı ya da metin sabiti tek başına koşul olarak ErrType verir", func(t *testing.T) {
        wantTypeErr(t, "5", map[string]any{})
        wantTypeErr(t, `"a"`, map[string]any{})
        wantTypeErr(t, "!5", map[string]any{})
    })

    t.Run("true ve false sabitleri olduğu gibi değerlendirilir", func(t *testing.T) {
        wantMatch(t, "true", map[string]any{}, true)
        wantMatch(t, "false", map[string]any{}, false)
        wantMatch(t, "!false", map[string]any{}, true)
    })

    t.Run("bool olmayan alan tek başına koşul olarak ErrType verir", func(t *testing.T) {
        wantTypeErr(t, "name", map[string]any{"name": "x"})
        wantTypeErr(t, "n", map[string]any{"n": 1})
    })

    t.Run("farklı türler arasında == false, != true olur ve hata vermez", func(t *testing.T) {
        rec := map[string]any{"n": 3, "flag": true, "s": "3"}
        cases := []struct {
            expr string
            want bool
        }{
            {`n == "3"`, false},
            {`n != "3"`, true},
            {"flag == 1", false},
            {"flag != 1", true},
            {"1 == true", false},
            {"true != 1", true},
            {"s == 3", false},
            {"s != 3", true},
        }
        for _, c := range cases {
            wantMatch(t, c.expr, rec, c.want)
        }
    })

    t.Run("sayı ile metni sıralama işleciyle karşılaştırmak ErrType verir", func(t *testing.T) {
        wantTypeErr(t, `n < "3"`, map[string]any{"n": 3})
        wantTypeErr(t, `"a" >= n`, map[string]any{"n": 3})
        wantTypeErr(t, "s < 1", map[string]any{"s": "a"})
    })

    t.Run("bool değerleri sıralama işleciyle karşılaştırmak ErrType verir", func(t *testing.T) {
        wantTypeErr(t, "flag < true", map[string]any{"flag": true})
        wantTypeErr(t, "flag >= false", map[string]any{"flag": true})
        wantTypeErr(t, "true < false", map[string]any{})
    })

    t.Run("metinler bayt sırasıyla karşılaştırılır", func(t *testing.T) {
        rec := map[string]any{}
        wantMatch(t, `"apple" < "banana"`, rec, true)
        wantMatch(t, `"B" < "a"`, rec, true)
        wantMatch(t, `"abc" < "abd"`, rec, true)
        wantMatch(t, `"ab" < "abc"`, rec, true)
        wantMatch(t, `"b" > "a"`, rec, true)
        wantMatch(t, `"b" <= "b"`, rec, true)
        wantMatch(t, `"a" >= "b"`, rec, false)
        wantMatch(t, `"é" > "z"`, rec, true)
    })

    t.Run("sayısal sıralama işleçleri sınır değerlerde doğru sonuç verir", func(t *testing.T) {
        rec := map[string]any{"n": 3}
        cases := []struct {
            expr string
            want bool
        }{
            {"n <= 3", true},
            {"n < 3", false},
            {"n >= 3", true},
            {"n > 3", false},
            {"n < 4", true},
            {"n > 2", true},
        }
        for _, c := range cases {
            wantMatch(t, c.expr, rec, c.want)
        }
    })

    t.Run("negatif ve kesirli sayılar doğru sıralanır", func(t *testing.T) {
        rec := map[string]any{"x": -3.5}
        cases := []struct {
            expr string
            want bool
        }{
            {"x > -3.6", true},
            {"x >= -3.5", true},
            {"x > -3.5", false},
            {"x < -3.4", true},
            {"x <= -3.5", true},
            {"x == -3.5", true},
        }
        for _, c := range cases {
            wantMatch(t, c.expr, rec, c.want)
        }
    })

    t.Run("bool, metin, sayı dışındaki kayıt değeri (nil dahil) kullanılınca ErrType verir", func(t *testing.T) {
        recs := []map[string]any{{"x": []int{1}}, {"x": nil}, {"x": map[string]any{"a": 1}}}
        exprs := []string{"x == 1", "x", "!x", "x < 1"}
        for _, rec := range recs {
            for _, e := range exprs {
                wantTypeErr(t, e, rec)
            }
        }
    })

    t.Run("kullanılmayan desteklenmeyen kayıt değeri hata üretmez", func(t *testing.T) {
        wantMatch(t, "n == 1", map[string]any{"bad": []int{1}, "n": 1}, true)
    })

    t.Run("&& sol taraf false iken sağ taraf değerlendirilmez", func(t *testing.T) {
        wantMatch(t, `false && "a"`, map[string]any{}, false)
        wantMatch(t, `false && n < "x"`, map[string]any{"n": 1}, false)
    })

    t.Run("|| sol taraf true iken sağ taraf değerlendirilmez", func(t *testing.T) {
        wantMatch(t, `true || "a"`, map[string]any{}, true)
        wantMatch(t, `n == 1 || s < 1`, map[string]any{"n": 1, "s": "a"}, true)
    })

    t.Run("&& ve || sağ taraf değerlendirilirse tür hatası verir", func(t *testing.T) {
        wantTypeErr(t, `true && "a"`, map[string]any{})
        wantTypeErr(t, "false || 5", map[string]any{})
        wantTypeErr(t, `true && n < "x"`, map[string]any{"n": 1})
    })

    t.Run("&& önce bağlanır: a || b && c ve a && b || c doğru gruplanır", func(t *testing.T) {
        wantMatch(t, "a || b && c", map[string]any{"a": true, "b": false, "c": false}, true)
        wantMatch(t, "a && b || c", map[string]any{"a": false, "b": true, "c": true}, true)
    })

    t.Run("! tüm karşılaştırmayı değillenir: !n == 2 ifadesi !(n == 2) gibidir", func(t *testing.T) {
        wantMatch(t, "!n == 2", map[string]any{"n": 1}, true)
        wantMatch(t, "!n == 1", map[string]any{"n": 1}, false)
    })

    t.Run("parantez gruplamayı değiştirir", func(t *testing.T) {
        wantMatch(t, "(a || b) && c", map[string]any{"a": true, "b": false, "c": false}, false)
    })

    t.Run("parantezli ifade bool işlenen olarak karşılaştırılabilir", func(t *testing.T) {
        wantMatch(t, "(n > 1) == true", map[string]any{"n": 2}, true)
    })

    t.Run("çift olumsuzluk bool alanı korur", func(t *testing.T) {
        wantMatch(t, "!!vip", map[string]any{"vip": true}, true)
    })

    t.Run("alan adı tek anahtardır: iç içe harita yolu takip edilmez", func(t *testing.T) {
        wantMatch(t, "user.age >= 18", map[string]any{"user.age": 30}, true)
        wantMatch(t, "user.age >= 18", map[string]any{"user": map[string]any{"age": 30}}, false)
    })
}
