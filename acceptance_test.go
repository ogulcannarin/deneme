package product_test

import (
    "errors"
    "testing"

    "product"
)

func newWalletWith(t *testing.T, s string) *product.Wallet {
    t.Helper()
    w := product.NewWallet()
    if err := w.Add(s); err != nil {
        t.Fatalf("Add(%q) hata döndürdü: %v", s, err)
    }
    return w
}

func checkHistory(t *testing.T, w *product.Wallet, want []string) {
    t.Helper()
    got := w.History()
    if len(got) != len(want) {
        t.Errorf("History() = %q, %q bekleniyordu", got, want)
        return
    }
    for i := range want {
        if got[i] != want[i] {
            t.Errorf("History() = %q, %q bekleniyordu", got, want)
            return
        }
    }
}

func TestParseAmount(t *testing.T) {
    t.Run("ParseAmount '12' girdisini 1200 kuruş olarak ve nil hata ile döndürür", func(t *testing.T) {
        c, err := product.ParseAmount("12")
        if err != nil {
            t.Fatalf("ParseAmount(\"12\") hata döndürdü: %v", err)
        }
        if c != 1200 {
            t.Errorf("ParseAmount(\"12\") = %d, 1200 bekleniyordu", int64(c))
        }
    })

    t.Run("ParseAmount '12.3' girdisini 1230 kuruş olarak döndürür", func(t *testing.T) {
        c, err := product.ParseAmount("12.3")
        if err != nil {
            t.Fatalf("ParseAmount(\"12.3\") hata döndürdü: %v", err)
        }
        if c != 1230 {
            t.Errorf("ParseAmount(\"12.3\") = %d, 1230 bekleniyordu", int64(c))
        }
    })

    t.Run("ParseAmount '12.34' girdisini 1234 kuruş olarak döndürür", func(t *testing.T) {
        c, err := product.ParseAmount("12.34")
        if err != nil {
            t.Fatalf("ParseAmount(\"12.34\") hata döndürdü: %v", err)
        }
        if c != 1234 {
            t.Errorf("ParseAmount(\"12.34\") = %d, 1234 bekleniyordu", int64(c))
        }
    })

    t.Run("ParseAmount '0' girdisini 0 kuruş olarak ve nil hata ile döndürür", func(t *testing.T) {
        c, err := product.ParseAmount("0")
        if err != nil {
            t.Fatalf("ParseAmount(\"0\") hata döndürdü: %v", err)
        }
        if c != 0 {
            t.Errorf("ParseAmount(\"0\") = %d, 0 bekleniyordu", int64(c))
        }
    })

    t.Run("ParseAmount '0.05' girdisini 5 kuruş olarak döndürür", func(t *testing.T) {
        c, err := product.ParseAmount("0.05")
        if err != nil {
            t.Fatalf("ParseAmount(\"0.05\") hata döndürdü: %v", err)
        }
        if c != 5 {
            t.Errorf("ParseAmount(\"0.05\") = %d, 5 bekleniyordu", int64(c))
        }
    })

    t.Run("ParseAmount '0.5' girdisini 50 kuruş olarak döndürür", func(t *testing.T) {
        c, err := product.ParseAmount("0.5")
        if err != nil {
            t.Fatalf("ParseAmount(\"0.5\") hata döndürdü: %v", err)
        }
        if c != 50 {
            t.Errorf("ParseAmount(\"0.5\") = %d, 50 bekleniyordu", int64(c))
        }
    })

    t.Run("ParseAmount, ondalık kısmı ikiden fazla basamaklı veya biçimi bozuk girdilerde ErrBadAmount döndürür", func(t *testing.T) {
        bad := []string{"", "-1", "+1", "1,5", "12.", ".5", "12.345", "1 2", " 12", "12 ", "abc", "1.2.3", "12a", "1..2", "--1"}
        for _, s := range bad {
            _, err := product.ParseAmount(s)
            if !errors.Is(err, product.ErrBadAmount) {
                t.Errorf("ParseAmount(%q) err = %v, ErrBadAmount bekleniyordu", s, err)
            }
        }
    })
}

func TestCentsString(t *testing.T) {
    t.Run("Cents(1234).String() '12.34' döndürür", func(t *testing.T) {
        if got := product.Cents(1234).String(); got != "12.34" {
            t.Errorf("Cents(1234).String() = %q, \"12.34\" bekleniyordu", got)
        }
    })

    t.Run("Cents(5).String() '0.05' döndürür", func(t *testing.T) {
        if got := product.Cents(5).String(); got != "0.05" {
            t.Errorf("Cents(5).String() = %q, \"0.05\" bekleniyordu", got)
        }
    })

    t.Run("Cents(0).String() '0.00' döndürür", func(t *testing.T) {
        if got := product.Cents(0).String(); got != "0.00" {
            t.Errorf("Cents(0).String() = %q, \"0.00\" bekleniyordu", got)
        }
    })

    t.Run("Cents(1230).String() '12.30' döndürür, her zaman iki ondalık basamak yazar", func(t *testing.T) {
        if got := product.Cents(1230).String(); got != "12.30" {
            t.Errorf("Cents(1230).String() = %q, \"12.30\" bekleniyordu", got)
        }
    })

    t.Run("Cents(100).String() '1.00' döndürür", func(t *testing.T) {
        if got := product.Cents(100).String(); got != "1.00" {
            t.Errorf("Cents(100).String() = %q, \"1.00\" bekleniyordu", got)
        }
    })
}

func TestWallet(t *testing.T) {
    t.Run("NewWallet nil olmayan bir cüzdan döndürür ve yeni cüzdanın bakiyesi 0'dır", func(t *testing.T) {
        w := product.NewWallet()
        if w == nil {
            t.Fatal("NewWallet nil döndürdü")
        }
        if b := w.Balance(); b != 0 {
            t.Errorf("yeni cüzdanın bakiyesi %d, 0 bekleniyordu", int64(b))
        }
    })

    t.Run("Add '12.34' girdisiyle bakiyeyi 1234 kuruş artırır", func(t *testing.T) {
        w := product.NewWallet()
        if err := w.Add("12.34"); err != nil {
            t.Fatalf("Add(\"12.34\") hata döndürdü: %v", err)
        }
        if b := w.Balance(); b != 1234 {
            t.Errorf("Balance() = %d, 1234 bekleniyordu", int64(b))
        }
    })

    t.Run("Add '5' ve sonra '0.05' çağrılırsa bakiye 505 kuruş olur", func(t *testing.T) {
        w := product.NewWallet()
        if err := w.Add("5"); err != nil {
            t.Fatalf("Add(\"5\") hata döndürdü: %v", err)
        }
        if err := w.Add("0.05"); err != nil {
            t.Fatalf("Add(\"0.05\") hata döndürdü: %v", err)
        }
        if b := w.Balance(); b != 505 {
            t.Errorf("Balance() = %d, 505 bekleniyordu", int64(b))
        }
    })

    t.Run("Add sıfır tutarla ('0' ve '0.00') ErrBadAmount döndürür", func(t *testing.T) {
        w := product.NewWallet()
        for _, s := range []string{"0", "0.00"} {
            err := w.Add(s)
            if !errors.Is(err, product.ErrBadAmount) {
                t.Errorf("Add(%q) err = %v, ErrBadAmount bekleniyordu", s, err)
            }
        }
    })

    t.Run("Spend sıfır tutarla ('0') ErrBadAmount döndürür", func(t *testing.T) {
        w := newWalletWith(t, "10")
        err := w.Spend("0")
        if !errors.Is(err, product.ErrBadAmount) {
            t.Errorf("Spend(\"0\") err = %v, ErrBadAmount bekleniyordu", err)
        }
    })

    t.Run("Add biçimi bozuk girdilerle ('abc' ve '12.345') ErrBadAmount döndürür", func(t *testing.T) {
        w := product.NewWallet()
        for _, s := range []string{"abc", "12.345"} {
            err := w.Add(s)
            if !errors.Is(err, product.ErrBadAmount) {
                t.Errorf("Add(%q) err = %v, ErrBadAmount bekleniyordu", s, err)
            }
        }
    })

    t.Run("Spend negatif girdiyle ('-1') ErrBadAmount döndürür", func(t *testing.T) {
        w := newWalletWith(t, "10")
        err := w.Spend("-1")
        if !errors.Is(err, product.ErrBadAmount) {
            t.Errorf("Spend(\"-1\") err = %v, ErrBadAmount bekleniyordu", err)
        }
    })

    t.Run("Spend bakiyeden az bir tutar '2.50' ile bakiyeyi 750 kuruşa düşürür", func(t *testing.T) {
        w := newWalletWith(t, "10")
        if err := w.Spend("2.50"); err != nil {
            t.Fatalf("Spend(\"2.50\") hata döndürdü: %v", err)
        }
        if b := w.Balance(); b != 750 {
            t.Errorf("Balance() = %d, 750 bekleniyordu", int64(b))
        }
    })

    t.Run("Spend tam bakiye kadar ('10') hata vermeden bakiyeyi 0 yapar", func(t *testing.T) {
        w := newWalletWith(t, "10")
        if err := w.Spend("10"); err != nil {
            t.Fatalf("Spend(\"10\") hata döndürdü: %v", err)
        }
        if b := w.Balance(); b != 0 {
            t.Errorf("Balance() = %d, 0 bekleniyordu", int64(b))
        }
    })

    t.Run("Spend bakiyeyi aşan tutarda ErrInsufficient döndürür ve bakiye 1000 kuruş olarak kalır", func(t *testing.T) {
        w := newWalletWith(t, "10")
        err := w.Spend("10.01")
        if !errors.Is(err, product.ErrInsufficient) {
            t.Errorf("Spend(\"10.01\") err = %v, ErrInsufficient bekleniyordu", err)
        }
        if b := w.Balance(); b != 1000 {
            t.Errorf("Balance() = %d, 1000 bekleniyordu", int64(b))
        }
    })

    t.Run("Boş cüzdandan '0.01' harcamak ErrInsufficient döndürür", func(t *testing.T) {
        w := product.NewWallet()
        err := w.Spend("0.01")
        if !errors.Is(err, product.ErrInsufficient) {
            t.Errorf("Spend(\"0.01\") err = %v, ErrInsufficient bekleniyordu", err)
        }
    })

    t.Run("Add '12.3' ardından Spend '0.05' bakiyeyi 1225 kuruş yapar", func(t *testing.T) {
        w := newWalletWith(t, "12.3")
        if err := w.Spend("0.05"); err != nil {
            t.Fatalf("Spend(\"0.05\") hata döndürdü: %v", err)
        }
        if b := w.Balance(); b != 1225 {
            t.Errorf("Balance() = %d, 1225 bekleniyordu", int64(b))
        }
    })

    t.Run("Balance sonucu product.Cents türündedir ve '12.34' eklenmiş cüzdanda 1234 değerini verir", func(t *testing.T) {
        w := newWalletWith(t, "12.34")
        var b product.Cents = w.Balance()
        if b != product.Cents(1234) {
            t.Errorf("Balance() = %d, 1234 bekleniyordu", int64(b))
        }
    })
}

func TestHistory(t *testing.T) {
    t.Run("Yeni cüzdanın History sonucu boştur (uzunluk 0)", func(t *testing.T) {
        w := product.NewWallet()
        if h := w.History(); len(h) != 0 {
            t.Errorf("yeni cüzdanın History() = %q, boş bekleniyordu", h)
        }
    })

    t.Run("Başarılı Add, tutarı Cents.String ile '+' önekiyle geçmişe kaydeder: Add 12.34 geçmişi +12.34 yapar", func(t *testing.T) {
        w := newWalletWith(t, "12.34")
        checkHistory(t, w, []string{"+12.34"})
    })

    t.Run("Add 1.5 geçmişe +1.50 olarak kaydedilir, tutar iki ondalık basamakla yazılır", func(t *testing.T) {
        w := newWalletWith(t, "1.5")
        checkHistory(t, w, []string{"+1.50"})
    })

    t.Run("Başarılı Spend, tutarı '-' önekiyle geçmişe kaydeder: 12.34 eklenip 5 harcanınca geçmiş +12.34 ve -5.00 olur", func(t *testing.T) {
        w := newWalletWith(t, "12.34")
        if err := w.Spend("5"); err != nil {
            t.Fatalf("Spend(\"5\") hata döndürdü: %v", err)
        }
        checkHistory(t, w, []string{"+12.34", "-5.00"})
    })

    t.Run("Bakiyenin tamamını harcamak (10 için 10) geçmişe -10.00 olarak kaydedilir", func(t *testing.T) {
        w := newWalletWith(t, "10")
        if err := w.Spend("10"); err != nil {
            t.Fatalf("Spend(\"10\") hata döndürdü: %v", err)
        }
        checkHistory(t, w, []string{"+10.00", "-10.00"})
    })

    t.Run("Geçmiş işlemlerin gerçekleşme sırasını korur: Add 1, Add 2, Spend 0.5 sonrası geçmiş +1.00, +2.00, -0.50 olur", func(t *testing.T) {
        w := product.NewWallet()
        if err := w.Add("1"); err != nil {
            t.Fatalf("Add(\"1\") hata döndürdü: %v", err)
        }
        if err := w.Add("2"); err != nil {
            t.Fatalf("Add(\"2\") hata döndürdü: %v", err)
        }
        if err := w.Spend("0.5"); err != nil {
            t.Fatalf("Spend(\"0.5\") hata döndürdü: %v", err)
        }
        checkHistory(t, w, []string{"+1.00", "+2.00", "-0.50"})
    })

    t.Run("Biçimi bozuk Add ('abc') hata verir ve geçmişe kayıt eklemez", func(t *testing.T) {
        w := product.NewWallet()
        err := w.Add("abc")
        if !errors.Is(err, product.ErrBadAmount) {
            t.Errorf("Add(\"abc\") err = %v, ErrBadAmount bekleniyordu", err)
        }
        checkHistory(t, w, []string{})
    })

    t.Run("Sıfır tutarlı Add ('0') hata verir ve geçmişe kayıt eklemez", func(t *testing.T) {
        w := product.NewWallet()
        err := w.Add("0")
        if !errors.Is(err, product.ErrBadAmount) {
            t.Errorf("Add(\"0\") err = %v, ErrBadAmount bekleniyordu", err)
        }
        checkHistory(t, w, []string{})
    })

    t.Run("Bakiyeyi aşan Spend (10 varken 10.01) ErrInsufficient verir ve geçmişe kayıt eklemez", func(t *testing.T) {
        w := newWalletWith(t, "10")
        err := w.Spend("10.01")
        if !errors.Is(err, product.ErrInsufficient) {
            t.Errorf("Spend(\"10.01\") err = %v, ErrInsufficient bekleniyordu", err)
        }
        checkHistory(t, w, []string{"+10.00"})
    })

    t.Run("Negatif Spend ('-1') hata verir ve geçmişe kayıt eklemez", func(t *testing.T) {
        w := newWalletWith(t, "10")
        err := w.Spend("-1")
        if !errors.Is(err, product.ErrBadAmount) {
            t.Errorf("Spend(\"-1\") err = %v, ErrBadAmount bekleniyordu", err)
        }
        checkHistory(t, w, []string{"+10.00"})
    })

    t.Run("Döndürülen History dilimindeki bir elemanı değiştirmek cüzdanın geçmişini değiştirmez", func(t *testing.T) {
        w := newWalletWith(t, "12.34")
        h := w.History()
        if len(h) != 1 {
            t.Fatalf("History() uzunluğu %d, 1 bekleniyordu", len(h))
        }
        h[0] = "x"
        checkHistory(t, w, []string{"+12.34"})
    })

    t.Run("Döndürülen History dilimine eleman eklemek cüzdanın geçmişini değiştirmez", func(t *testing.T) {
        w := newWalletWith(t, "12.34")
        h := w.History()
        _ = append(h, "+1.00")
        checkHistory(t, w, []string{"+12.34"})
    })

    t.Run("Aynı tutarın iki kez Add edilmesi geçmişe iki ayrı +5.00 kaydı ekler", func(t *testing.T) {
        w := newWalletWith(t, "5")
        if err := w.Add("5"); err != nil {
            t.Fatalf("Add(\"5\") hata döndürdü: %v", err)
        }
        checkHistory(t, w, []string{"+5.00", "+5.00"})
    })
}
