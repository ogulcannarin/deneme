package product_test

import (
    "errors"
    "testing"

    "product"
)

func newClk(t *testing.T, base, bonus int64, mode string) *product.Clock {
    t.Helper()
    c, err := product.NewClock(base, bonus, mode)
    if err != nil {
        t.Fatalf("NewClock(%d, %d, %q) hata verdi: %v", base, bonus, mode, err)
    }
    return c
}

func wantNoErr(t *testing.T, what string, err error) {
    t.Helper()
    if err != nil {
        t.Fatalf("%s: beklenmeyen hata: %v", what, err)
    }
}

func wantErrIs(t *testing.T, what string, err, target error) {
    t.Helper()
    if !errors.Is(err, target) {
        t.Fatalf("%s: %v bekleniyordu, %v geldi", what, target, err)
    }
}

func wantRemaining(t *testing.T, c *product.Clock, side string, now, want int64) {
    t.Helper()
    if got := c.Remaining(side, now); got != want {
        t.Fatalf("Remaining(%q, %d) = %d, %d bekleniyordu", side, now, got, want)
    }
}

func wantFlag(t *testing.T, c *product.Clock, now int64, want string) {
    t.Helper()
    if got := c.Flagged(now); got != want {
        t.Fatalf("Flagged(%d) = %q, %q bekleniyordu", now, got, want)
    }
}

func wantMoves(t *testing.T, c *product.Clock, side string, want int) {
    t.Helper()
    if got := c.Moves(side); got != want {
        t.Fatalf("Moves(%q) = %d, %d bekleniyordu", side, got, want)
    }
}

func TestConfig(t *testing.T) {
    t.Run("base 0 ve negatif base ErrConfig döndürür", func(t *testing.T) {
        for _, b := range []int64{0, -1} {
            _, err := product.NewClock(b, 0, "fischer")
            wantErrIs(t, "NewClock base", err, product.ErrConfig)
        }
    })
    t.Run("base 1 ve bonus 0 geçerlidir (sınır değer)", func(t *testing.T) {
        _, err := product.NewClock(1, 0, "fischer")
        wantNoErr(t, "NewClock(1,0,fischer)", err)
    })
    t.Run("bonus -1 ErrConfig döndürür, bonus 0 kabul edilir", func(t *testing.T) {
        _, err := product.NewClock(1000, -1, "fischer")
        wantErrIs(t, "NewClock bonus -1", err, product.ErrConfig)
        _, err = product.NewClock(1000, 0, "fischer")
        wantNoErr(t, "NewClock bonus 0", err)
    })
    t.Run("bilinmeyen mod ErrConfig döndürür", func(t *testing.T) {
        for _, m := range []string{"Fischer", "", "classic"} {
            _, err := product.NewClock(1000, 0, m)
            wantErrIs(t, "NewClock mode "+m, err, product.ErrConfig)
        }
    })
    t.Run("fischer, delay ve bronstein modları kabul edilir", func(t *testing.T) {
        for _, m := range []string{"fischer", "delay", "bronstein"} {
            _, err := product.NewClock(1000, 0, m)
            wantNoErr(t, "NewClock mode "+m, err)
        }
    })
}

func TestStart(t *testing.T) {
    t.Run("başlamamış saatte Remaining iki taraf için de base döndürür", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantRemaining(t, c, "white", 0, 60000)
        wantRemaining(t, c, "black", 0, 60000)
    })
    t.Run("Start beyaz süresini başlatır, siyah süresi değişmez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantRemaining(t, c, "white", 3000, 57000)
        wantRemaining(t, c, "black", 3000, 60000)
    })
    t.Run("ikinci Start ErrState döner ve durum değişmez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantErrIs(t, "second Start", c.Start(1000), product.ErrState)
        wantRemaining(t, c, "white", 3000, 57000)
    })
    t.Run("Start'tan önce Press ErrState döner", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantErrIs(t, "Press before Start", c.Press(0), product.ErrState)
        wantMoves(t, c, "white", 0)
    })
    t.Run("Start'tan önce Pause ErrState döner", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantErrIs(t, "Pause before Start", c.Pause(0), product.ErrState)
    })
    t.Run("Start'tan önce Resume ErrState döner", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantErrIs(t, "Resume before Start", c.Resume(0), product.ErrState)
    })
    t.Run("Start'tan önce Moves her iki taraf için 0 döner", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantMoves(t, c, "white", 0)
        wantMoves(t, c, "black", 0)
    })
}

func TestIncrement(t *testing.T) {
    t.Run("örnek: 60000 ms, bonus 2000 fischer, 5000 ms düşünüp basılınca beyazda 57000 kalır", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(5000))
        wantRemaining(t, c, "white", 5000, 57000)
    })
    t.Run("hamle sırasında düşünülen süre sıradaki tarafın kalanından düşer, bonus henüz eklenmez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantRemaining(t, c, "white", 4000, 56000)
    })
    t.Run("rakibin saati, kendi hamlesi başladığında çalışmaya başlar", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(5000))
        wantRemaining(t, c, "black", 8000, 57000)
    })
    t.Run("fischer bonus hamleyi bitiren tarafa eklenir, rakibe eklenmez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press 1", c.Press(5000))
        wantNoErr(t, "Press 2", c.Press(8000))
        wantRemaining(t, c, "black", 8000, 59000)
        wantRemaining(t, c, "white", 8000, 57000)
    })
    t.Run("fischer bonus 0 iken Press süreyi yalnız düşürür", func(t *testing.T) {
        c := newClk(t, 60000, 0, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(4000))
        wantRemaining(t, c, "white", 4000, 56000)
    })
    t.Run("Press hamle sayısını basan tarafta artırır", func(t *testing.T) {
        c := newClk(t, 60000, 0, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press 1", c.Press(1000))
        wantNoErr(t, "Press 2", c.Press(2000))
        wantNoErr(t, "Press 3", c.Press(3000))
        wantMoves(t, c, "white", 2)
        wantMoves(t, c, "black", 1)
    })
    t.Run("bronstein: bonus düşünülen süre kadar eklenir (d > bonus ise yalnız bonus)", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "bronstein")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(5000))
        wantRemaining(t, c, "white", 5000, 57000)
    })
    t.Run("bronstein: düşünülen süre bonustan kısaysa tam süre geri eklenir", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "bronstein")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(1000))
        wantRemaining(t, c, "white", 1000, 60000)
    })
    t.Run("bronstein: d tam bonusa eşitken tam bonus eklenir (sınır)", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "bronstein")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(2000))
        wantRemaining(t, c, "white", 2000, 60000)
    })
    t.Run("bronstein: hamle sırasında süre d kadar düşer", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "bronstein")
        wantNoErr(t, "Start", c.Start(0))
        wantRemaining(t, c, "white", 1500, 58500)
    })
    t.Run("delay: bonus süresi içindeki düşünme süresi hiç düşmez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "delay")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(1500))
        wantRemaining(t, c, "white", 1500, 60000)
    })
    t.Run("delay: bonusu aşan kısım düşer ve Press bir şey eklemez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "delay")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(5000))
        wantRemaining(t, c, "white", 5000, 57000)
    })
    t.Run("delay: hamle sırasında Remaining max(0, d-bonus) kadar düşer", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "delay")
        wantNoErr(t, "Start", c.Start(0))
        wantRemaining(t, c, "white", 4000, 58000)
    })
    t.Run("delay: d tam bonusa eşitken hiçbir şey düşmez (sınır)", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "delay")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(2000))
        wantRemaining(t, c, "white", 2000, 60000)
    })
    t.Run("delay: d bonustan bir ms fazlaysa 1 ms düşer", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "delay")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(2001))
        wantRemaining(t, c, "white", 2001, 59999)
    })
    t.Run("delay: rakibin süresi kendi hamlesi sürerken bonus kuralıyla düşer", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "delay")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(1000))
        wantRemaining(t, c, "black", 4000, 59000)
    })
}

func TestRemaining(t *testing.T) {
    t.Run("sırası olmayan tarafın süresi hamle sırasında değişmez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(5000))
        wantRemaining(t, c, "white", 20000, 57000)
    })
    t.Run("Remaining sıfırın altına inmez", func(t *testing.T) {
        c := newClk(t, 1000, 0, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantRemaining(t, c, "white", 5000, 0)
    })
}

func TestFlag(t *testing.T) {
    t.Run("kalan süre tam 0 olduğu anda bayrak düşer (sınır)", func(t *testing.T) {
        c := newClk(t, 1000, 0, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantFlag(t, c, 999, "")
        wantRemaining(t, c, "white", 999, 1)
        wantFlag(t, c, 1000, "white")
    })
    t.Run("bayrak düşünce Remaining 0 döner ve rakibin süresi etkilenmez", func(t *testing.T) {
        c := newClk(t, 1000, 0, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantFlag(t, c, 1000, "white")
        wantRemaining(t, c, "white", 5000, 0)
        wantRemaining(t, c, "black", 5000, 1000)
    })
    t.Run("bayrak yalnız düşen tarafın adını döndürür (siyah)", func(t *testing.T) {
        c := newClk(t, 1000, 0, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(400))
        wantFlag(t, c, 1399, "")
        wantFlag(t, c, 1400, "black")
        wantRemaining(t, c, "white", 1400, 600)
    })
    t.Run("delay modunda bayrak yalnız d - bonus kalanı bitirince düşer", func(t *testing.T) {
        c := newClk(t, 2000, 1000, "delay")
        wantNoErr(t, "Start", c.Start(0))
        wantFlag(t, c, 2999, "")
        wantFlag(t, c, 3000, "white")
    })
    t.Run("tam bayrak anında Press ErrFlag döner, ekleme yapılmaz", func(t *testing.T) {
        c := newClk(t, 1000, 500, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantErrIs(t, "Press at flag", c.Press(1000), product.ErrFlag)
        wantFlag(t, c, 1000, "white")
        wantMoves(t, c, "white", 0)
        wantRemaining(t, c, "white", 1000, 0)
        wantRemaining(t, c, "black", 1000, 1000)
    })
    t.Run("bayrak düştükten sonra Press ErrFlag döner", func(t *testing.T) {
        c := newClk(t, 1000, 500, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantErrIs(t, "Press after flag", c.Press(2000), product.ErrFlag)
        wantMoves(t, c, "white", 0)
    })
    t.Run("bayrak düştükten sonra Pause ErrFlag döner", func(t *testing.T) {
        c := newClk(t, 1000, 500, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantErrIs(t, "Pause after flag", c.Pause(2000), product.ErrFlag)
    })
    t.Run("bayrak düştükten sonra Resume ErrFlag döner", func(t *testing.T) {
        c := newClk(t, 1000, 500, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantErrIs(t, "Resume after flag", c.Resume(2000), product.ErrFlag)
    })
    t.Run("bayrak düştükten sonra saat durur: Press ve Pause hiçbir süre eklemez", func(t *testing.T) {
        c := newClk(t, 1000, 500, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantErrIs(t, "Press after flag", c.Press(2000), product.ErrFlag)
        wantErrIs(t, "Pause after flag", c.Pause(2000), product.ErrFlag)
        wantRemaining(t, c, "white", 5000, 0)
    })
}

func TestPause(t *testing.T) {
    t.Run("Pause süreyi durdurur: duraklamada süre düşmez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Pause", c.Pause(2000))
        wantRemaining(t, c, "white", 2000, 58000)
        wantRemaining(t, c, "white", 10000, 58000)
    })
    t.Run("Resume aynı hamleyi sürdürür, duraklama süresi düşmez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Pause", c.Pause(2000))
        wantNoErr(t, "Resume", c.Resume(10000))
        wantRemaining(t, c, "white", 11000, 57000)
    })
    t.Run("duraklatılmışken Press ErrState döner ve durum değişmez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Pause", c.Pause(2000))
        wantErrIs(t, "Press while paused", c.Press(3000), product.ErrState)
        wantMoves(t, c, "white", 0)
        wantNoErr(t, "Resume", c.Resume(10000))
        wantRemaining(t, c, "white", 11000, 57000)
    })
    t.Run("duraklatılmışken ikinci Pause ErrState döner ve durum değişmez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Pause", c.Pause(2000))
        wantErrIs(t, "second Pause", c.Pause(3000), product.ErrState)
        wantNoErr(t, "Resume", c.Resume(10000))
        wantRemaining(t, c, "white", 11000, 57000)
    })
    t.Run("çalışırken Resume ErrState döner ve durum değişmez", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantErrIs(t, "Resume while running", c.Resume(1000), product.ErrState)
        wantRemaining(t, c, "white", 3000, 57000)
    })
    t.Run("siyah hamlesi duraklatılıp sürdürülebilir", func(t *testing.T) {
        c := newClk(t, 60000, 2000, "fischer")
        wantNoErr(t, "Start", c.Start(0))
        wantNoErr(t, "Press", c.Press(1000))
        wantNoErr(t, "Pause", c.Pause(3000))
        wantRemaining(t, c, "black", 3000, 58000)
        wantNoErr(t, "Resume", c.Resume(9000))
        wantRemaining(t, c, "black", 10000, 57000)
        wantMoves(t, c, "black", 0)
    })
}
