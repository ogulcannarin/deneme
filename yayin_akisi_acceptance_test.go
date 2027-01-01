package product_test

import (
	"errors"
	"fmt"
	"testing"

	"product"
)

func mustAdd(t *testing.T, s *product.Schedule, p product.Program) {
	t.Helper()
	if err := s.Add(p); err != nil {
		t.Fatalf("Add(%q) failed: %v", p.Name, err)
	}
}

func find(ps []product.Program, name string) (product.Program, bool) {
	for _, p := range ps {
		if p.Name == name {
			return p, true
		}
	}
	return product.Program{}, false
}

func snap(s *product.Schedule) string {
	return fmt.Sprintf("%v", s.Programs())
}

func TestSchedule(t *testing.T) {
	t.Run("Bitişik programlar (biri diğerinin başladığı dakikada biter) çakışmaz sayılır ve ikisi de eklenir", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "A", Start: 1000, Duration: 30})
		if err := s.Add(product.Program{Name: "B", Start: 1030, Duration: 30}); err != nil {
			t.Fatalf("touching-after program rejected: %v", err)
		}
		if err := s.Add(product.Program{Name: "C", Start: 970, Duration: 30}); err != nil {
			t.Fatalf("touching-before program rejected: %v", err)
		}
		if n := len(s.Programs()); n != 3 {
			t.Errorf("got %d programs, want 3", n)
		}
	})

	t.Run("Zaman aralığı kesişen program eklenince ErrOverlap döner ve program listesi değişmez", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "A", Start: 1000, Duration: 30})
		before := snap(&s)
		err := s.Add(product.Program{Name: "X", Start: 1020, Duration: 30})
		if !errors.Is(err, product.ErrOverlap) {
			t.Fatalf("got error %v, want ErrOverlap", err)
		}
		if after := snap(&s); after != before {
			t.Errorf("schedule changed: before %s, after %s", before, after)
		}
	})

	t.Run("Başka programın içinde kalan program eklenince ErrOverlap döner", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "A", Start: 1000, Duration: 30})
		err := s.Add(product.Program{Name: "Y", Start: 1005, Duration: 10})
		if !errors.Is(err, product.ErrOverlap) {
			t.Fatalf("got error %v, want ErrOverlap", err)
		}
	})

	t.Run("Aynı başlangıç dakikasındaki program eklenince ErrOverlap döner", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "A", Start: 1000, Duration: 30})
		err := s.Add(product.Program{Name: "Z", Start: 1000, Duration: 5})
		if !errors.Is(err, product.ErrOverlap) {
			t.Fatalf("got error %v, want ErrOverlap", err)
		}
	})

	t.Run("Zero value Schedule boş ve kullanılabilir; ilk Add çalışır ve programı saklar", func(t *testing.T) {
		var s product.Schedule
		if n := len(s.Programs()); n != 0 {
			t.Fatalf("new schedule has %d programs, want 0", n)
		}
		mustAdd(t, &s, product.Program{Name: "Dizi", Start: 1200, Duration: 60})
		ps := s.Programs()
		if len(ps) != 1 || ps[0].Name != "Dizi" {
			t.Errorf("Programs() = %v, want one program named Dizi", ps)
		}
	})

	t.Run("Fixed true olan program Fixed olarak saklanır, false olan Fixed false kalır", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "Ana Haber", Start: 1140, Duration: 30, Fixed: true})
		mustAdd(t, &s, product.Program{Name: "Dizi", Start: 1200, Duration: 60, Fixed: false})
		ps := s.Programs()
		ah, ok := find(ps, "Ana Haber")
		if !ok || !ah.Fixed {
			t.Errorf("Ana Haber stored as %+v, want Fixed true", ah)
		}
		dz, ok := find(ps, "Dizi")
		if !ok || dz.Fixed {
			t.Errorf("Dizi stored as %+v, want Fixed false", dz)
		}
	})

	t.Run("Programs tüm programları başlangıç zamanına göre artan sırada döndürür", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "C", Start: 1200, Duration: 30})
		mustAdd(t, &s, product.Program{Name: "A", Start: 900, Duration: 30})
		mustAdd(t, &s, product.Program{Name: "B", Start: 1000, Duration: 30})
		ps := s.Programs()
		if len(ps) != 3 {
			t.Fatalf("got %d programs, want 3", len(ps))
		}
		for i := 1; i < len(ps); i++ {
			if ps[i-1].Start >= ps[i].Start {
				t.Errorf("not ascending by Start: %v", ps)
			}
		}
		if ps[0].Name != "A" || ps[1].Name != "B" || ps[2].Name != "C" {
			t.Errorf("order = %v, want A, B, C", ps)
		}
	})

	t.Run("Canlı program uzarsa sonrasındaki sabit olmayan programlar uzama kadar ileri kayar ve süreleri korunur", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "Maç", Start: 1000, Duration: 30})
		mustAdd(t, &s, product.Program{Name: "Dizi", Start: 1030, Duration: 20})
		mustAdd(t, &s, product.Program{Name: "Film", Start: 1050, Duration: 20})
		if err := s.Overrun("Maç", 10); err != nil {
			t.Fatalf("Overrun returned %v, want nil", err)
		}
		ps := s.Programs()
		m, _ := find(ps, "Maç")
		if m.Start != 1000 || m.Duration != 40 {
			t.Errorf("Maç = start %d duration %d, want 1000 and 40", m.Start, m.Duration)
		}
		d, _ := find(ps, "Dizi")
		if d.Start != 1040 || d.Duration != 20 {
			t.Errorf("Dizi = start %d duration %d, want 1040 and 20", d.Start, d.Duration)
		}
		f, _ := find(ps, "Film")
		if f.Start != 1060 || f.Duration != 20 {
			t.Errorf("Film = start %d duration %d, want 1060 and 20", f.Start, f.Duration)
		}
	})

	t.Run("Sonrasında program olmayan canlı program uzayınca yalnızca kendi süresi artar", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "Maç", Start: 1000, Duration: 30})
		if err := s.Overrun("Maç", 10); err != nil {
			t.Fatalf("Overrun returned %v, want nil", err)
		}
		ps := s.Programs()
		if len(ps) != 1 || ps[0].Start != 1000 || ps[0].Duration != 40 {
			t.Errorf("Programs() = %v, want Maç start 1000 duration 40", ps)
		}
	})

	t.Run("Canlı program önce uzarsa sonraki sabit saatli program başlangıcını korur", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "Maç", Start: 1000, Duration: 30})
		mustAdd(t, &s, product.Program{Name: "Dizi", Start: 1030, Duration: 20})
		mustAdd(t, &s, product.Program{Name: "Ana Haber", Start: 1200, Duration: 30, Fixed: true})
		if err := s.Overrun("Maç", 15); err != nil {
			t.Fatalf("Overrun returned %v, want nil", err)
		}
		ah, ok := find(s.Programs(), "Ana Haber")
		if !ok || ah.Start != 1200 || ah.Duration != 30 || !ah.Fixed {
			t.Errorf("Ana Haber = %+v, want start 1200 duration 30 fixed", ah)
		}
		d, _ := find(s.Programs(), "Dizi")
		if d.Start != 1045 {
			t.Errorf("Dizi start = %d, want 1045", d.Start)
		}
	})

	t.Run("Kayma sabit saatli programa çarparsa Overrun ErrOverlap döner ve program listesi değişmez", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "Maç", Start: 1000, Duration: 30})
		mustAdd(t, &s, product.Program{Name: "Dizi", Start: 1030, Duration: 60})
		mustAdd(t, &s, product.Program{Name: "Ana Haber", Start: 1100, Duration: 30, Fixed: true})
		before := snap(&s)
		err := s.Overrun("Maç", 15)
		if !errors.Is(err, product.ErrOverlap) {
			t.Fatalf("got error %v, want ErrOverlap", err)
		}
		if after := snap(&s); after != before {
			t.Errorf("schedule changed: before %s, after %s", before, after)
		}
	})

	t.Run("Canlı programın uzaması doğrudan sabit saatli programla çakışırsa Overrun ErrOverlap döner ve liste değişmez", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "Maç", Start: 1000, Duration: 30})
		mustAdd(t, &s, product.Program{Name: "Ana Haber", Start: 1030, Duration: 30, Fixed: true})
		before := snap(&s)
		err := s.Overrun("Maç", 1)
		if !errors.Is(err, product.ErrOverlap) {
			t.Fatalf("got error %v, want ErrOverlap", err)
		}
		if after := snap(&s); after != before {
			t.Errorf("schedule changed: before %s, after %s", before, after)
		}
	})

	t.Run("Kayan program sabit programa tam bitişecek şekilde kayarsa kabul edilir", func(t *testing.T) {
		var s product.Schedule
		mustAdd(t, &s, product.Program{Name: "Maç", Start: 1000, Duration: 30})
		mustAdd(t, &s, product.Program{Name: "Dizi", Start: 1030, Duration: 30})
		mustAdd(t, &s, product.Program{Name: "Ana Haber", Start: 1075, Duration: 30, Fixed: true})
		if err := s.Overrun("Maç", 15); err != nil {
			t.Fatalf("Overrun returned %v, want nil", err)
		}
		ps := s.Programs()
		d, _ := find(ps, "Dizi")
		if d.Start != 1045 || d.Start+d.Duration != 1075 {
			t.Errorf("Dizi = start %d end %d, want start 1045 end 1075", d.Start, d.Start+d.Duration)
		}
		m, _ := find(ps, "Maç")
		if m.Duration != 45 {
			t.Errorf("Maç duration = %d, want 45", m.Duration)
		}
	})
}
