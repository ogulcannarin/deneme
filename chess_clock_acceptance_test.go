package product_test

import (
    "errors"
    "testing"

    "product"
)

func mustClock(t *testing.T, base, bonus int64, mode string) *product.Clock {
    t.Helper()
    c, err := product.NewClock(base, bonus, mode)
    if err != nil {
        t.Fatalf("NewClock(%d, %d, %s) hata verdi: %v", base, bonus, mode, err)
    }
    return c
}

func wantErr(t *testing.T, what string, err, want error) {
    t.Helper()
    if !errors.Is(err, want) {
        t.Fatalf("%s: beklenen hata %v, alinan %v", what, want, err)
    }
}

func wantNil(t *testing.T, what string, err error) {
    t.Helper()
    if err != nil {
        t.Fatalf("%s: beklenmeyen hata: %v", what, err)
    }
}

func wantInt(t *testing.T, what string, got, want int64) {
    t.Helper()
    if got != want {
        t.Errorf("%s: beklenen %d, alinan %d", what, want, got)
    }
}

func wantStr(t *testing.T, what string, got, want string) {
    t.Helper()
    if got != want {
        t.Errorf("%s: beklenen %q, alinan %q", what, want, got)
    }
}

func TestConfig(t *testing.T) {
    t.Run("base 0 ile NewClock ErrConfig döner", func(t *testing.T) {
        _, err := product.NewClock(0, 0, "fischer")
        wantErr(t, "NewClock(0,0,fischer)", err, product.ErrConfig)
    })
    t.Run("base -1 ile NewClock ErrConfig döner", func(t *testing.T) {
        _, err := product.NewClock(-1, 0, "fischer")
        wantErr(t, "NewClock(-1,0,fischer)", err, product.ErrConfig)
    })
    t.Run("bonus -1 ile NewClock ErrConfig döner", func(t *testing.T) {
        _, err := product.NewClock(60000, -1, "fischer")
        wantErr(t, "NewClock(60000,-1,fischer)", err, product.ErrConfig)
    })
    t.Run("bilinmeyen mod ile NewClock ErrConfig döner", func(t *testing.T) {
        _, err := product.NewClock(60000, 0, "hourglass")
        wantErr(t, "NewClock(60000,0,hourglass)", err, product.ErrConfig)
    })
    t.Run("base 1 ve bonus 0 kabul edilir", func(t *testing.T) {
        _, err := product.NewClock(1, 0, "delay")
        wantNil(t, "NewClock(1,0,delay)", err)
    })
    t.Run("bonus 0 ile üç mod da kabul edilir", func(t *testing.T) {
        for _, m := range []string{"fischer", "delay", "bronstein"} {
            _, err := product.NewClock(60000, 0, m)
            wantNil(t, "NewClock mode "+m, err)
        }
    })
    t.Run("yeni saatte iki taraf da base süreyle başlar, bayrak yok", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantInt(t, "white", c.Remaining("white", 0), 60000)
        wantInt(t, "black", c.Remaining("black", 0), 60000)
        wantStr(t, "Flagged(0)", c.Flagged(0), "")
    })
}

func TestStart(t *testing.T) {
    t.Run("Start beyazın süresini başlatır, siyah süresi değişmez", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantInt(t, "white at 2500", c.Remaining("white", 2500), 57500)
        wantInt(t, "black at 2500", c.Remaining("black", 2500), 60000)
    })
    t.Run("ikinci Start ErrState döner ve durum değişmez", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantErr(t, "second Start", c.Start(1000), product.ErrState)
        wantNil(t, "Press(5000)", c.Press(5000))
        wantInt(t, "white after press", c.Remaining("white", 5000), 57000)
    })
    t.Run("başlamamış saatte Press, Pause ve Resume ErrState döner", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantErr(t, "Press", c.Press(0), product.ErrState)
        wantErr(t, "Pause", c.Pause(0), product.ErrState)
        wantErr(t, "Resume", c.Resume(0), product.ErrState)
        wantInt(t, "white unchanged", c.Remaining("white", 0), 60000)
    })
}

func TestPress(t *testing.T) {
    t.Run("örnek: fischer base 60000 bonus 2000 ve 5000 ms düşünme sonrası beyaz 57000 kalır", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Press(5000)", c.Press(5000))
        wantInt(t, "white", c.Remaining("white", 5000), 57000)
    })
    t.Run("Press sıradaki rakibin süresini başlatır", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Press(5000)", c.Press(5000))
        wantInt(t, "black at 8000", c.Remaining("black", 8000), 57000)
    })
    t.Run("Moves tamamlanan hamle sayısını döner ve taraf adını yok sayar", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Press(5000)", c.Press(5000))
        wantInt(t, "Moves(white) after 1", int64(c.Moves("white")), 1)
        wantInt(t, "Moves(black) after 1", int64(c.Moves("black")), 1)
        wantNil(t, "Press(6000)", c.Press(6000))
        wantInt(t, "Moves(black) after 2", int64(c.Moves("black")), 2)
        wantInt(t, "Moves(white) after 2", int64(c.Moves("white")), 2)
    })
    t.Run("yeni saatte Moves 0 döner", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantInt(t, "Moves", int64(c.Moves("white")), 0)
    })
    t.Run("bronstein d=1000 iken min ile bonus eklenir, süre 60000 kalır", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "bronstein")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Press(1000)", c.Press(1000))
        wantInt(t, "white", c.Remaining("white", 1000), 60000)
    })
    t.Run("bronstein d=5000 ve bonus 2000 için beyaz 57000 kalır", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "bronstein")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Press(5000)", c.Press(5000))
        wantInt(t, "white", c.Remaining("white", 5000), 57000)
    })
    t.Run("delay yalnız max(0, d-bonus) düşer: d=5000 ve bonus 2000 için beyaz 57000 kalır", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "delay")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Press(5000)", c.Press(5000))
        wantInt(t, "white", c.Remaining("white", 5000), 57000)
    })
    t.Run("delay d bonustan küçükken hiç düşmez ve bonus eklenmez: d=1500 için beyaz 60000 kalır", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "delay")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Press(1500)", c.Press(1500))
        wantInt(t, "white", c.Remaining("white", 1500), 60000)
    })
    t.Run("Press tam 0 anında ErrFlag döner ve bonus eklenmez", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantErr(t, "Press(60000)", c.Press(60000), product.ErrFlag)
        wantInt(t, "Moves", int64(c.Moves("white")), 0)
        wantInt(t, "white", c.Remaining("white", 60000), 0)
    })
    t.Run("Press 59999 ms'de kabul edilir ve kalan süre 1 ms olur", func(t *testing.T) {
        c := mustClock(t, 60000, 0, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Press(59999)", c.Press(59999))
        wantInt(t, "white", c.Remaining("white", 59999), 1)
    })
}

func TestRemaining(t *testing.T) {
    t.Run("Remaining çalışan tarafın süresini çağrı olmadan da düşürür", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantInt(t, "white at 2500", c.Remaining("white", 2500), 57500)
    })
    t.Run("Remaining 0 altına inmez", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantInt(t, "white at 100000", c.Remaining("white", 100000), 0)
    })
    t.Run("sırası olmayan tarafın süresi değişmez", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantInt(t, "black at 50000", c.Remaining("black", 50000), 60000)
    })
}

func TestPauseResume(t *testing.T) {
    t.Run("Pause süreyi durdurur, duraklatılan süre düşünme süresine sayılmaz", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Pause(2000)", c.Pause(2000))
        wantInt(t, "white while paused", c.Remaining("white", 9000), 58000)
        wantNil(t, "Resume(10000)", c.Resume(10000))
        wantNil(t, "Press(13000)", c.Press(13000))
        wantInt(t, "white", c.Remaining("white", 13000), 57000)
    })
    t.Run("delay modunda duraklatılan süre d hesabına dahil edilmez", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "delay")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Pause(1000)", c.Pause(1000))
        wantNil(t, "Resume(50000)", c.Resume(50000))
        wantNil(t, "Press(52000)", c.Press(52000))
        wantInt(t, "white", c.Remaining("white", 52000), 59000)
    })
    t.Run("duraklatılmışken ikinci Pause ErrState döner ve durum değişmez", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Pause(2000)", c.Pause(2000))
        wantErr(t, "second Pause", c.Pause(3000), product.ErrState)
        wantNil(t, "Resume(4000)", c.Resume(4000))
        wantInt(t, "white", c.Remaining("white", 4000), 58000)
    })
    t.Run("çalışırken Resume ErrState döner", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantErr(t, "Resume(1000)", c.Resume(1000), product.ErrState)
        wantInt(t, "white", c.Remaining("white", 1000), 59000)
    })
    t.Run("duraklatılmışken Press ErrState döner ve hamle sayılmaz", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Pause(2000)", c.Pause(2000))
        wantErr(t, "Press(3000)", c.Press(3000), product.ErrState)
        wantInt(t, "Moves", int64(c.Moves("white")), 0)
        wantInt(t, "white", c.Remaining("white", 3000), 58000)
    })
}

func TestFlag(t *testing.T) {
    t.Run("bayrak düşmeden Flagged boş metin döner", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Press(1000)", c.Press(1000))
        wantStr(t, "Flagged(1000)", c.Flagged(1000), "")
    })
    t.Run("beyaz süresi bitince Flagged white döner, 1 ms önce boş", func(t *testing.T) {
        c := mustClock(t, 60000, 0, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantStr(t, "Flagged(59999)", c.Flagged(59999), "")
        wantStr(t, "Flagged(60000)", c.Flagged(60000), "white")
    })
    t.Run("siyah süresi bitince Flagged black döner, 1 ms önce boş", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Press(1000)", c.Press(1000))
        wantStr(t, "Flagged(60999)", c.Flagged(60999), "")
        wantStr(t, "Flagged(61000)", c.Flagged(61000), "black")
    })
    t.Run("delay modunda bayrak toplam düşünme base+bonus olunca düşer", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "delay")
        wantNil(t, "Start(0)", c.Start(0))
        wantStr(t, "Flagged(61999)", c.Flagged(61999), "")
        wantStr(t, "Flagged(62000)", c.Flagged(62000), "white")
    })
    t.Run("duraklatılan süre bayrak süresine eklenmez", func(t *testing.T) {
        c := mustClock(t, 60000, 0, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Pause(1000)", c.Pause(1000))
        wantNil(t, "Resume(50000)", c.Resume(50000))
        wantStr(t, "Flagged(108999)", c.Flagged(108999), "")
        wantStr(t, "Flagged(109000)", c.Flagged(109000), "white")
    })
    t.Run("fischer bonusu sonrası bayrak rakibin kalan süresine göre düşer", func(t *testing.T) {
        c := mustClock(t, 10000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantNil(t, "Press(5000)", c.Press(5000))
        wantNil(t, "Press(6000)", c.Press(6000))
        wantStr(t, "Flagged(12999)", c.Flagged(12999), "")
        wantStr(t, "Flagged(13000)", c.Flagged(13000), "white")
    })
    t.Run("bronstein'de base kadar düşünme Press ile ErrFlag verir", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "bronstein")
        wantNil(t, "Start(0)", c.Start(0))
        wantErr(t, "Press(60000)", c.Press(60000), product.ErrFlag)
    })
    t.Run("bayrak düştükten sonra Press ErrFlag döner, hamle sayılmaz ve süre 0 kalır", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantErr(t, "Press(70000)", c.Press(70000), product.ErrFlag)
        wantInt(t, "Moves", int64(c.Moves("white")), 0)
        wantInt(t, "white", c.Remaining("white", 70000), 0)
        wantStr(t, "Flagged(70000)", c.Flagged(70000), "white")
    })
    t.Run("bayrak düştükten sonra Pause ve Resume ErrFlag döner", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantErr(t, "Pause(70000)", c.Pause(70000), product.ErrFlag)
        wantErr(t, "Resume(70000)", c.Resume(70000), product.ErrFlag)
    })
    t.Run("bayrak düşmüşken Resume çalışan saatte ErrState yerine ErrFlag döner", func(t *testing.T) {
        c := mustClock(t, 60000, 2000, "fischer")
        wantNil(t, "Start(0)", c.Start(0))
        wantErr(t, "Resume(60000)", c.Resume(60000), product.ErrFlag)
    })
}
