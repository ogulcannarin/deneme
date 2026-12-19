package product_test

import (
	"errors"
	"testing"

	"product"
)

func newGate(t *testing.T, capacity, refill int, every int64) *product.Gate {
	t.Helper()
	g, err := product.NewGate(capacity, refill, every)
	if err != nil {
		t.Fatalf("NewGate(%d, %d, %d) hata verdi: %v", capacity, refill, every, err)
	}
	return g
}

func take(t *testing.T, g *product.Gate, key string, cost int, now int64) product.Decision {
	t.Helper()
	d, err := g.Take(key, cost, now)
	if err != nil {
		t.Fatalf("Take(%s, %d, %d) hata verdi: %v", key, cost, now, err)
	}
	return d
}

func TestRateGate(t *testing.T) {
	t.Run("capacity, refill veya every 1'den küçükse NewGate ErrConfig döner", func(t *testing.T) {
		cases := []struct {
			capacity, refill int
			every            int64
		}{{0, 1, 1000}, {-1, 1, 1000}, {5, 0, 1000}, {5, -2, 1000}, {5, 1, 0}, {5, 1, -1}}
		for _, c := range cases {
			_, err := product.NewGate(c.capacity, c.refill, c.every)
			if !errors.Is(err, product.ErrConfig) {
				t.Errorf("NewGate(%d, %d, %d) err = %v, ErrConfig bekleniyordu", c.capacity, c.refill, c.every, err)
			}
		}
	})

	t.Run("capacity, refill ve every değerleri 1 olduğunda NewGate hata vermez", func(t *testing.T) {
		_, err := product.NewGate(1, 1, 1)
		if err != nil {
			t.Errorf("NewGate(1, 1, 1) hata verdi: %v", err)
		}
	})

	t.Run("ilk görülen anahtar kapasitesi kadar dolu başlar", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		d := take(t, g, "a", 5, 0)
		if !d.Allowed || d.Left != 0 {
			t.Errorf("Take(a, 5, 0) = %+v, Allowed true ve Left 0 bekleniyordu", d)
		}
	})

	t.Run("izin verilen istek cost kadar jeton düşürür, Allowed true ve RetryAfter 0 döner", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		d := take(t, g, "a", 2, 0)
		if !d.Allowed || d.Left != 3 || d.RetryAfter != 0 {
			t.Errorf("Take(a, 2, 0) = %+v, want Allowed true, Left 3, RetryAfter 0", d)
		}
	})

	t.Run("yetersiz jetonda hiçbir jeton düşmez, Allowed false ve Left kovadaki jetonu gösterir", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "a", 5, 0)
		d := take(t, g, "a", 1, 0)
		if d.Allowed || d.Left != 0 || d.RetryAfter != 1000 {
			t.Errorf("Take(a, 1, 0) = %+v, want Allowed false, Left 0, RetryAfter 1000", d)
		}
		if got := g.Left("a", 0); got != 0 {
			t.Errorf("Left(a, 0) = %d, want 0 (red jeton düşmemeli)", got)
		}
	})

	t.Run("örnek senaryoda Take(a, 3, 300) reddedilir, RetryAfter 1700 ve Left 0 döner", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "a", 5, 0)
		d := take(t, g, "a", 3, 300)
		if d.Allowed || d.RetryAfter != 1700 || d.Left != 0 {
			t.Errorf("Take(a, 3, 300) = %+v, want Allowed false, RetryAfter 1700, Left 0", d)
		}
	})

	t.Run("RetryAfter tam kabul anını verir: t=1999 reddedilir, t=2000 kabul edilir", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "a", 5, 0)
		d := take(t, g, "a", 3, 1999)
		if d.Allowed || d.RetryAfter != 1 {
			t.Errorf("Take(a, 3, 1999) = %+v, want Allowed false, RetryAfter 1", d)
		}
		d = take(t, g, "a", 3, 2000)
		if !d.Allowed || d.Left != 1 {
			t.Errorf("Take(a, 3, 2000) = %+v, want Allowed true, Left 1", d)
		}
	})

	t.Run("jeton harcamak yenileme anlarını kaydırmaz, Left yenilemeyi t0+every anında uygular", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		d := take(t, g, "a", 1, 0)
		if !d.Allowed || d.Left != 4 {
			t.Errorf("Take(a, 1, 0) = %+v, want Allowed true, Left 4", d)
		}
		d = take(t, g, "a", 1, 999)
		if !d.Allowed || d.Left != 3 {
			t.Errorf("Take(a, 1, 999) = %+v, want Allowed true, Left 3", d)
		}
		if got := g.Left("a", 999); got != 3 {
			t.Errorf("Left(a, 999) = %d, want 3", got)
		}
		if got := g.Left("a", 1000); got != 5 {
			t.Errorf("Left(a, 1000) = %d, want 5 (yenileme t0+every=1000 anında)", got)
		}
	})

	t.Run("kova kapasiteyi aşmaz ve yenileme yalnız tam jeton ekler", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "a", 1, 0)
		if got := g.Left("a", 10000); got != 5 {
			t.Errorf("Left(a, 10000) = %d, want 5 (kapasite)", got)
		}
		g2 := newGate(t, 10, 3, 1000)
		take(t, g2, "a", 10, 0)
		want := map[int64]int{999: 0, 1000: 3, 1999: 3, 2000: 6}
		for _, now := range []int64{999, 1000, 1999, 2000} {
			if got := g2.Left("a", now); got != want[now] {
				t.Errorf("Left(a, %d) = %d, want %d", now, got, want[now])
			}
		}
	})

	t.Run("cost 0 ya da negatifse ErrCost döner, hiçbir şey değişmez ve görülmemiş anahtar görülmüş olmaz", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		for _, cost := range []int{0, -1} {
			_, err := g.Take("a", cost, 0)
			if !errors.Is(err, product.ErrCost) {
				t.Errorf("Take(a, %d, 0) err = %v, want ErrCost", cost, err)
			}
		}
		d := take(t, g, "a", 5, 500)
		if !d.Allowed || d.Left != 0 {
			t.Errorf("Take(a, 5, 500) = %+v, want Allowed true, Left 0", d)
		}
		if got := g.Left("a", 1000); got != 0 {
			t.Errorf("Left(a, 1000) = %d, want 0 (anahtar t=500'de görülmeli, yenileme 1500'de)", got)
		}
	})

	t.Run("cost anahtarın kapasitesinden büyükse ErrCost döner, cost kapasiteye eşitse kabul edilir", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		_, err := g.Take("a", 6, 0)
		if !errors.Is(err, product.ErrCost) {
			t.Errorf("Take(a, 6, 0) err = %v, want ErrCost", err)
		}
		d := take(t, g, "a", 5, 0)
		if !d.Allowed {
			t.Errorf("Take(a, 5, 0) = %+v, want Allowed true", d)
		}
	})

	t.Run("Block süresince Take reddeder, RetryAfter engelin bitişine göre hesaplanır ve Left jetonu verir", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "a", 5, 0)
		g.Block("a", 1200)
		d := take(t, g, "a", 1, 500)
		if d.Allowed || d.RetryAfter != 700 || d.Left != 0 {
			t.Errorf("Take(a, 1, 500) under block until 1200 = %+v, want Allowed false, RetryAfter 700, Left 0", d)
		}
	})

	t.Run("Block bitiş anında (now == until) Take kabul eder", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		g.Block("a", 1000)
		d := take(t, g, "a", 1, 999)
		if d.Allowed || d.RetryAfter != 1 {
			t.Errorf("Take(a, 1, 999) = %+v, want Allowed false, RetryAfter 1", d)
		}
		d = take(t, g, "a", 1, 1000)
		if !d.Allowed {
			t.Errorf("Take(a, 1, 1000) = %+v, want Allowed true", d)
		}
	})

	t.Run("Block süresinde jetonlar dolmaya devam eder", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "a", 5, 0)
		g.Block("a", 1500)
		d := take(t, g, "a", 2, 1000)
		if d.Allowed || d.RetryAfter != 500 || d.Left != 2 {
			t.Errorf("Take(a, 2, 1000) under block until 1500 = %+v, want Allowed false, RetryAfter 500, Left 2", d)
		}
		d = take(t, g, "a", 2, 1500)
		if !d.Allowed || d.Left != 0 {
			t.Errorf("Take(a, 2, 1500) = %+v, want Allowed true, Left 0", d)
		}
	})

	t.Run("yeni Block önceki Block'un yerine geçer", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		g.Block("a", 5000)
		g.Block("a", 200)
		d := take(t, g, "a", 1, 300)
		if !d.Allowed {
			t.Errorf("Take(a, 1, 300) after Block 5000 then Block 200 = %+v, want Allowed true", d)
		}
	})

	t.Run("Block görülmemiş anahtarda saklanır ve ilk Take'te uygulanır", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		g.Block("a", 1000)
		d := take(t, g, "a", 5, 0)
		if d.Allowed || d.Left != 5 {
			t.Errorf("Take(a, 5, 0) under block = %+v, want Allowed false, Left 5", d)
		}
		d = take(t, g, "a", 5, 1000)
		if !d.Allowed {
			t.Errorf("Take(a, 5, 1000) = %+v, want Allowed true", d)
		}
	})

	t.Run("Left blok sırasında kovadaki jetonu değiştirmeden döner", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "a", 2, 0)
		g.Block("a", 1000)
		if got := g.Left("a", 500); got != 3 {
			t.Errorf("Left(a, 500) under block = %d, want 3", got)
		}
	})

	t.Run("geçersiz cost engelli anahtarda da önce ErrCost döner", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		g.Block("a", 1000)
		_, err := g.Take("a", 0, 0)
		if !errors.Is(err, product.ErrCost) {
			t.Errorf("Take(a, 0, 0) under block err = %v, want ErrCost", err)
		}
	})

	t.Run("Left görülmemiş anahtar için varsayılan kapasiteyi döner", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		if got := g.Left("x", 0); got != 5 {
			t.Errorf("Left(x, 0) = %d, want 5", got)
		}
	})

	t.Run("Left anahtarı görülmüş yapmaz", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		g.Left("x", 0)
		d := take(t, g, "x", 5, 500)
		if !d.Allowed {
			t.Errorf("Take(x, 5, 500) = %+v, want Allowed true", d)
		}
		if got := g.Left("x", 1000); got != 0 {
			t.Errorf("Left(x, 1000) = %d, want 0 (anahtar t=500'de görülmeli)", got)
		}
	})

	t.Run("SetCapacity capacity 1'den küçükse ErrConfig döner, 1 kabul edilir", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		for _, c := range []int{0, -1} {
			err := g.SetCapacity("a", c, 0)
			if !errors.Is(err, product.ErrConfig) {
				t.Errorf("SetCapacity(a, %d, 0) err = %v, want ErrConfig", c, err)
			}
		}
		if err := g.SetCapacity("a", 1, 0); err != nil {
			t.Errorf("SetCapacity(a, 1, 0) err = %v, want nil", err)
		}
	})

	t.Run("SetCapacity mevcut jetonu yeni kapasiteye kırpar", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "a", 1, 0)
		if err := g.SetCapacity("a", 2, 0); err != nil {
			t.Fatalf("SetCapacity(a, 2, 0) err = %v", err)
		}
		if got := g.Left("a", 0); got != 2 {
			t.Errorf("Left(a, 0) after cut to 2 = %d, want 2", got)
		}
	})

	t.Run("SetCapacity jetonu yeni kapasiteye eşitse kırpmaz", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "a", 1, 0)
		if err := g.SetCapacity("a", 4, 0); err != nil {
			t.Fatalf("SetCapacity(a, 4, 0) err = %v", err)
		}
		if got := g.Left("a", 0); got != 4 {
			t.Errorf("Left(a, 0) after SetCapacity 4 = %d, want 4", got)
		}
	})

	t.Run("SetCapacity kapasiteyi büyütür ama jeton eklemez, sonra yenileme normal devam eder", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "a", 5, 0)
		if err := g.SetCapacity("a", 10, 0); err != nil {
			t.Fatalf("SetCapacity(a, 10, 0) err = %v", err)
		}
		if got := g.Left("a", 0); got != 0 {
			t.Errorf("Left(a, 0) after raise = %d, want 0", got)
		}
		if got := g.Left("a", 1000); got != 2 {
			t.Errorf("Left(a, 1000) after raise = %d, want 2", got)
		}
	})

	t.Run("SetCapacity yalnız o anahtarın kapasitesini değiştirir", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "b", 1, 0)
		if err := g.SetCapacity("a", 1, 0); err != nil {
			t.Fatalf("SetCapacity(a, 1, 0) err = %v", err)
		}
		if got := g.Left("b", 0); got != 4 {
			t.Errorf("Left(b, 0) = %d, want 4", got)
		}
		if got := g.Left("a", 0); got != 1 {
			t.Errorf("Left(a, 0) = %d, want 1", got)
		}
	})

	t.Run("SetCapacity ile görülen yeni anahtar yeni kapasiteyle dolu başlar", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		if err := g.SetCapacity("n", 3, 0); err != nil {
			t.Fatalf("SetCapacity(n, 3, 0) err = %v", err)
		}
		if got := g.Left("n", 0); got != 3 {
			t.Errorf("Left(n, 0) = %d, want 3", got)
		}
		d := take(t, g, "n", 3, 0)
		if !d.Allowed || d.Left != 0 {
			t.Errorf("Take(n, 3, 0) = %+v, want Allowed true, Left 0", d)
		}
	})

	t.Run("ErrCost kontrolü anahtarın SetCapacity ile değişen kapasitesine göre yapılır", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		if err := g.SetCapacity("a", 3, 0); err != nil {
			t.Fatalf("SetCapacity(a, 3, 0) err = %v", err)
		}
		_, err := g.Take("a", 4, 0)
		if !errors.Is(err, product.ErrCost) {
			t.Errorf("Take(a, 4, 0) err = %v, want ErrCost", err)
		}
		d := take(t, g, "a", 3, 0)
		if !d.Allowed {
			t.Errorf("Take(a, 3, 0) = %+v, want Allowed true", d)
		}
	})

	t.Run("her anahtarın kendi kovası ve kendi yenileme zamanı vardır", func(t *testing.T) {
		g := newGate(t, 5, 2, 1000)
		take(t, g, "a", 5, 0)
		take(t, g, "b", 5, 500)
		if got := g.Left("a", 1000); got != 2 {
			t.Errorf("Left(a, 1000) = %d, want 2", got)
		}
		if got := g.Left("b", 1000); got != 0 {
			t.Errorf("Left(b, 1000) = %d, want 0", got)
		}
		if got := g.Left("b", 1500); got != 2 {
			t.Errorf("Left(b, 1500) = %d, want 2", got)
		}
	})
}
