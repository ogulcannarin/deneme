package product_test

import (
	"errors"
	"testing"

	"product"
)

func mustNew(t *testing.T, f, h int, o int64) *product.Breaker {
	t.Helper()
	b, err := product.New(f, h, o)
	if err != nil {
		t.Fatalf("New(%d, %d, %d) returned error: %v", f, h, o, err)
	}
	return b
}

func failN(b *product.Breaker, now int64, n int) {
	for i := 0; i < n; i++ {
		b.Report(now, false)
	}
}

// open3 returns New(3, 2, 1000) opened at time 0 by three failures.
func open3(t *testing.T) *product.Breaker {
	t.Helper()
	b := mustNew(t, 3, 2, 1000)
	failN(b, 0, 3)
	return b
}

func TestConfig(t *testing.T) {
	t.Run("sıfır veya negatif bir değer New için ErrConfig hatası verir", func(t *testing.T) {
		cases := []struct {
			f, h int
			o    int64
		}{{0, 1, 1}, {-1, 1, 1}, {1, 0, 1}, {1, -1, 1}, {1, 1, 0}, {1, 1, -1}}
		for _, c := range cases {
			_, err := product.New(c.f, c.h, c.o)
			if !errors.Is(err, product.ErrConfig) {
				t.Errorf("New(%d, %d, %d): error %v, want ErrConfig", c.f, c.h, c.o, err)
			}
		}
	})
	t.Run("üç değer de 1 olduğunda New hata vermez", func(t *testing.T) {
		if _, err := product.New(1, 1, 1); err != nil {
			t.Errorf("New(1, 1, 1) returned error %v", err)
		}
	})
}

func TestState(t *testing.T) {
	t.Run("State.String Closed, Open ve HalfOpen için closed, open, half-open döndürür", func(t *testing.T) {
		c, o, h := product.Closed.String(), product.Open.String(), product.HalfOpen.String()
		if c != "closed" || o != "open" || h != "half-open" {
			t.Errorf("String values %q %q %q, want closed open half-open", c, o, h)
		}
	})
	t.Run("yeni kesici Closed durumunda başlar", func(t *testing.T) {
		b := mustNew(t, 3, 2, 1000)
		if s := b.State(0); s != product.Closed {
			t.Errorf("State(0) = %v, want closed", s)
		}
	})
}

func TestClosed(t *testing.T) {
	t.Run("Closed durumunda Allow zaman ne olursa olsun true döner", func(t *testing.T) {
		b := mustNew(t, 3, 2, 1000)
		for _, now := range []int64{0, 1, 999, 1000, 5000000} {
			if !b.Allow(now) {
				t.Errorf("Allow(%d) = false in Closed, want true", now)
			}
		}
	})
	t.Run("eşikten az art arda hata kesiciyi Closed bırakır", func(t *testing.T) {
		b := mustNew(t, 3, 2, 1000)
		failN(b, 0, 2)
		if s := b.State(0); s != product.Closed {
			t.Errorf("State after 2 failures = %v, want closed", s)
		}
	})
	t.Run("eşik sayısı kadar art arda hata kesiciyi Open yapar", func(t *testing.T) {
		b := open3(t)
		if s := b.State(0); s != product.Open {
			t.Errorf("State after 3 failures = %v, want open", s)
		}
	})
	t.Run("başarılı rapor art arda hata sayacını sıfırlar", func(t *testing.T) {
		b := mustNew(t, 3, 2, 1000)
		failN(b, 0, 2)
		b.Report(0, true)
		failN(b, 0, 2)
		if s := b.State(0); s != product.Closed {
			t.Errorf("State = %v after success reset, want closed", s)
		}
		b.Report(0, false)
		if s := b.State(0); s != product.Open {
			t.Errorf("State = %v after third consecutive failure, want open", s)
		}
	})
	t.Run("failureThreshold 1 iken tek hata kesiciyi Open yapar", func(t *testing.T) {
		b := mustNew(t, 1, 1, 1000)
		b.Report(0, false)
		if s := b.State(0); s != product.Open {
			t.Errorf("State = %v, want open", s)
		}
	})
	t.Run("Closed durumunda açılma anı eşiğe ulaşan hatanın now değeridir", func(t *testing.T) {
		b := mustNew(t, 3, 2, 1000)
		failN(b, 0, 2)
		b.Report(5, false)
		if b.Allow(1004) {
			t.Errorf("Allow(1004) = true, want false (opened at 5)")
		}
		if !b.Allow(1005) {
			t.Errorf("Allow(1005) = false, want true (opened at 5, openFor 1000)")
		}
	})
}

func TestOpen(t *testing.T) {
	t.Run("Open durumunda openFor milisaniye geçmeden Allow false döner", func(t *testing.T) {
		b := open3(t)
		if b.Allow(999) {
			t.Errorf("Allow(999) = true, want false")
		}
	})
	t.Run("Open durumunda openFor milisaniye tam geçince Allow true döner", func(t *testing.T) {
		b := open3(t)
		if !b.Allow(1000) {
			t.Errorf("Allow(1000) = false, want true")
		}
	})
	t.Run("Open durumunda Report çağrıları yok sayılır", func(t *testing.T) {
		b := open3(t)
		b.Report(500, true)
		b.Report(600, true)
		if s := b.State(999); s != product.Open {
			t.Errorf("State(999) = %v, want open (reports ignored)", s)
		}
		if s := b.State(1000); s != product.HalfOpen {
			t.Errorf("State(1000) = %v, want half-open", s)
		}
	})
	t.Run("State süresi dolmuş Open kesici için HalfOpen, dolmamışken Open döner", func(t *testing.T) {
		b := open3(t)
		if s := b.State(999); s != product.Open {
			t.Errorf("State(999) = %v, want open", s)
		}
		if s := b.State(1000); s != product.HalfOpen {
			t.Errorf("State(1000) = %v, want half-open", s)
		}
	})
}

func TestHalfOpen(t *testing.T) {
	t.Run("örnek senaryo: New(3, 2, 1000) ile Allow sonuçları false, true, true, false sırasıyla", func(t *testing.T) {
		b := open3(t)
		if b.Allow(999) {
			t.Errorf("Allow(999) = true, want false")
		}
		if !b.Allow(1000) {
			t.Errorf("Allow(1000) #1 = false, want true")
		}
		if !b.Allow(1000) {
			t.Errorf("Allow(1000) #2 = false, want true")
		}
		if b.Allow(1000) {
			t.Errorf("Allow(1000) #3 = true, want false")
		}
	})
	t.Run("HalfOpen'da bildirilmemiş izinler halfOpenMax'a göre sayılır ve bir rapor izni azaltır", func(t *testing.T) {
		b := open3(t)
		b.Allow(1000)
		b.Allow(1000)
		if b.Allow(1000) {
			t.Errorf("third permit while two unreported = true, want false")
		}
		b.Report(1000, true)
		if !b.Allow(1000) {
			t.Errorf("Allow after one report = false, want true")
		}
		if b.Allow(1000) {
			t.Errorf("Allow with two unreported again = true, want false")
		}
	})
	t.Run("HalfOpen'da başarısız deneme kesiciyi o anda yeniden Open yapar", func(t *testing.T) {
		b := open3(t)
		b.Allow(1000)
		b.Report(1000, false)
		if s := b.State(1999); s != product.Open {
			t.Errorf("State(1999) = %v, want open (reopened at 1000)", s)
		}
		if s := b.State(2000); s != product.HalfOpen {
			t.Errorf("State(2000) = %v, want half-open", s)
		}
	})
	t.Run("HalfOpen'da halfOpenMax başarılı rapor kesiciyi Closed yapar", func(t *testing.T) {
		b := open3(t)
		b.Allow(1000)
		b.Report(1000, true)
		if s := b.State(1000); s != product.HalfOpen {
			t.Errorf("State after 1 of 2 successes = %v, want half-open", s)
		}
		b.Allow(1000)
		b.Report(1000, true)
		if s := b.State(1000); s != product.Closed {
			t.Errorf("State after 2 successes = %v, want closed", s)
		}
	})
	t.Run("Closed'a dönen kesicide hata sayacı sıfırlanır", func(t *testing.T) {
		b := open3(t)
		b.Allow(1000)
		b.Report(1000, true)
		b.Allow(1000)
		b.Report(1000, true)
		failN(b, 1000, 2)
		if s := b.State(1000); s != product.Closed {
			t.Errorf("State after 2 failures = %v, want closed", s)
		}
		b.Report(1000, false)
		if s := b.State(1000); s != product.Open {
			t.Errorf("State after 3rd failure = %v, want open", s)
		}
	})
	t.Run("halfOpenMax 1 iken tek başarılı rapor kesiciyi Closed yapar", func(t *testing.T) {
		b := mustNew(t, 1, 1, 1000)
		b.Report(0, false)
		b.Allow(1000)
		b.Report(1000, true)
		if s := b.State(1000); s != product.Closed {
			t.Errorf("State = %v, want closed", s)
		}
	})
	t.Run("süresi dolmuş Open üzerine gelen başarılı Report önce HalfOpen'a geçirir ve raporu sayar", func(t *testing.T) {
		b := mustNew(t, 1, 1, 1000)
		b.Report(0, false)
		b.Report(1000, true)
		if s := b.State(1000); s != product.Closed {
			t.Errorf("State = %v, want closed", s)
		}
	})
	t.Run("süresi dolmuş Open üzerine gelen başarısız Report kesiciyi yeniden Open yapar", func(t *testing.T) {
		b := mustNew(t, 1, 1, 1000)
		b.Report(0, false)
		b.Report(1000, false)
		if s := b.State(1999); s != product.Open {
			t.Errorf("State(1999) = %v, want open", s)
		}
		if s := b.State(2000); s != product.HalfOpen {
			t.Errorf("State(2000) = %v, want half-open", s)
		}
	})
}

func TestStats(t *testing.T) {
	t.Run("başlangıçta Stats (0, 0) döner", func(t *testing.T) {
		b := mustNew(t, 3, 2, 1000)
		opens, rejected := b.Stats()
		if opens != 0 || rejected != 0 {
			t.Errorf("Stats() = (%d, %d), want (0, 0)", opens, rejected)
		}
	})
	t.Run("Stats açılma sayısını (HalfOpen'dan yeniden açılmalar dahil) ve Allow'un false sayısını döndürür", func(t *testing.T) {
		b := open3(t)
		b.Allow(999)
		b.Allow(1000)
		b.Report(1000, false)
		b.Allow(1001)
		opens, rejected := b.Stats()
		if opens != 2 || rejected != 2 {
			t.Errorf("Stats() = (%d, %d), want (2, 2)", opens, rejected)
		}
	})
}
