package product_test

import (
	"errors"
	"testing"

	"product"
)

func sameIv(a, b []product.Interval) bool {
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

func exampleBusy() [][]product.Interval {
	return [][]product.Interval{
		{{600, 660}, {900, 960}},
		{{630, 720}, {1000, 1100}},
	}
}

func TestMerge(t *testing.T) {
	t.Run("Merge çakışan aralıkları birleştirir: [1,5) ve [3,8) → [1,8)", func(t *testing.T) {
		got := product.Merge([]product.Interval{{1, 5}, {3, 8}})
		want := []product.Interval{{1, 8}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("Merge uç uca değen aralıkları birleştirir: [1,3) ve [3,5) → [1,5)", func(t *testing.T) {
		got := product.Merge([]product.Interval{{1, 3}, {3, 5}})
		want := []product.Interval{{1, 5}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("Merge sonucu başlangıca göre sıralar", func(t *testing.T) {
		got := product.Merge([]product.Interval{{10, 12}, {1, 2}, {5, 6}})
		want := []product.Interval{{1, 2}, {5, 6}, {10, 12}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("Merge girdi dilimini değiştirmez", func(t *testing.T) {
		in := []product.Interval{{5, 9}, {1, 6}, {20, 30}}
		copyIn := []product.Interval{{5, 9}, {1, 6}, {20, 30}}
		_ = product.Merge(in)
		if !sameIv(in, copyIn) {
			t.Errorf(`input changed to %v`, in)
		}
	})
	t.Run("Merge boş girdi için len 0 sonuç döner", func(t *testing.T) {
		if n := len(product.Merge(nil)); n != 0 {
			t.Errorf(`len(Merge(nil)) = %d, want 0`, n)
		}
		if n := len(product.Merge([]product.Interval{})); n != 0 {
			t.Errorf(`len(Merge(empty)) = %d, want 0`, n)
		}
	})
	t.Run("Merge iç içe aralığı dış aralığa birleştirir", func(t *testing.T) {
		got := product.Merge([]product.Interval{{1, 10}, {2, 3}, {4, 5}})
		want := []product.Interval{{1, 10}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("Merge ayrık aralıkları birleştirmez", func(t *testing.T) {
		got := product.Merge([]product.Interval{{1, 2}, {3, 4}})
		want := []product.Interval{{1, 2}, {3, 4}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
}

func TestFreeSlots(t *testing.T) {
	t.Run("FreeSlots örnekte minLen 60 ile [540,600) ve [720,900) döner", func(t *testing.T) {
		got, err := product.FreeSlots(exampleBusy(), 540, 1020, 60)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		want := []product.Interval{{540, 600}, {720, 900}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("FreeSlots örnekte minLen 30 ile [540,600), [720,900) ve [960,1000) döner", func(t *testing.T) {
		got, err := product.FreeSlots(exampleBusy(), 540, 1020, 30)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		want := []product.Interval{{540, 600}, {720, 900}, {960, 1000}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("FreeSlots tam minLen uzunluğundaki boşluğu dahil eder", func(t *testing.T) {
		got, err := product.FreeSlots([][]product.Interval{{{0, 40}}}, 0, 100, 60)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		want := []product.Interval{{40, 100}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("FreeSlots minLen'den kısa boşluğu dahil etmez", func(t *testing.T) {
		got, err := product.FreeSlots([][]product.Interval{{{0, 41}}}, 0, 100, 60)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if len(got) != 0 {
			t.Errorf(`got %v, want empty`, got)
		}
	})
	t.Run("FreeSlots minLen 1 ile uzunluk 1 olan boşluğu dahil eder", func(t *testing.T) {
		got, err := product.FreeSlots([][]product.Interval{{{0, 9}}}, 0, 10, 1)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		want := []product.Interval{{9, 10}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("FreeSlots sırasız ve çakışan meşguliyet listelerini doğru birleştirir", func(t *testing.T) {
		busy := [][]product.Interval{
			{{900, 960}, {600, 660}},
			{{1000, 1100}, {630, 720}},
		}
		got, err := product.FreeSlots(busy, 540, 1020, 60)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		want := []product.Interval{{540, 600}, {720, 900}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("FreeSlots pencere dışına taşan meşguliyeti pencereye kırpar", func(t *testing.T) {
		busy := [][]product.Interval{{{400, 600}}, {{1000, 1100}}}
		got, err := product.FreeSlots(busy, 540, 1020, 60)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		want := []product.Interval{{600, 1000}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("FreeSlots pencereyle hiç kesişmeyen meşguliyeti yok sayar", func(t *testing.T) {
		got, err := product.FreeSlots([][]product.Interval{{{0, 100}}}, 540, 1020, 60)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		want := []product.Interval{{540, 1020}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("FreeSlots busy boşken tüm pencereyi tek boşluk olarak döner", func(t *testing.T) {
		got, err := product.FreeSlots(nil, 540, 1020, 60)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		want := []product.Interval{{540, 1020}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("FreeSlots kişi listeleri boşken tüm pencereyi tek boşluk olarak döner", func(t *testing.T) {
		got, err := product.FreeSlots([][]product.Interval{{}, {}}, 540, 1020, 60)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		want := []product.Interval{{540, 1020}}
		if !sameIv(got, want) {
			t.Errorf(`got %v, want %v`, got, want)
		}
	})
	t.Run("FreeSlots uygun boşluk yoksa len 0 ve nil hata döner", func(t *testing.T) {
		got, err := product.FreeSlots([][]product.Interval{{{540, 1020}}}, 540, 1020, 60)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if len(got) != 0 {
			t.Errorf(`got %v, want empty`, got)
		}
	})
	t.Run("FreeSlots minLen 300 ile örnekte len 0 ve nil hata döner", func(t *testing.T) {
		got, err := product.FreeSlots(exampleBusy(), 540, 1020, 300)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if len(got) != 0 {
			t.Errorf(`got %v, want empty`, got)
		}
	})
	t.Run("FreeSlots Start >= End olan meşguliyet için ErrInvalidInterval döner", func(t *testing.T) {
		for _, busy := range [][][]product.Interval{{{{100, 100}}}, {{{200, 150}}}} {
			_, err := product.FreeSlots(busy, 0, 1000, 10)
			if !errors.Is(err, product.ErrInvalidInterval) {
				t.Errorf(`err = %v, want ErrInvalidInterval`, err)
			}
		}
	})
	t.Run("FreeSlots dayStart >= dayEnd için ErrInvalidWindow döner", func(t *testing.T) {
		for _, w := range [][2]int{{600, 600}, {700, 600}} {
			_, err := product.FreeSlots(nil, w[0], w[1], 10)
			if !errors.Is(err, product.ErrInvalidWindow) {
				t.Errorf(`err = %v, want ErrInvalidWindow`, err)
			}
		}
	})
	t.Run("FreeSlots minLen 0 ve negatif için ErrInvalidWindow döner", func(t *testing.T) {
		for _, m := range []int{0, -5} {
			_, err := product.FreeSlots(nil, 0, 100, m)
			if !errors.Is(err, product.ErrInvalidWindow) {
				t.Errorf(`minLen %d: err = %v, want ErrInvalidWindow`, m, err)
			}
		}
	})
}

func TestEarliestSlot(t *testing.T) {
	t.Run("EarliestSlot örnekte length 60 ile {540,600} döner", func(t *testing.T) {
		got, err := product.EarliestSlot(exampleBusy(), 540, 1020, 60)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if got != (product.Interval{540, 600}) {
			t.Errorf(`got %v, want {540 600}`, got)
		}
	})
	t.Run("EarliestSlot length 90 ile ilk uygun boşluğun başından {720,810} döner", func(t *testing.T) {
		got, err := product.EarliestSlot(exampleBusy(), 540, 1020, 90)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if got != (product.Interval{720, 810}) {
			t.Errorf(`got %v, want {720 810}`, got)
		}
	})
	t.Run("EarliestSlot length 180 tam boşluğa sığar: {720,900} döner", func(t *testing.T) {
		got, err := product.EarliestSlot(exampleBusy(), 540, 1020, 180)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if got != (product.Interval{720, 900}) {
			t.Errorf(`got %v, want {720 900}`, got)
		}
	})
	t.Run("EarliestSlot length 181 için ErrNoSlot döner", func(t *testing.T) {
		_, err := product.EarliestSlot(exampleBusy(), 540, 1020, 181)
		if !errors.Is(err, product.ErrNoSlot) {
			t.Errorf(`err = %v, want ErrNoSlot`, err)
		}
	})
	t.Run("EarliestSlot herkes boşsa pencere başından {dayStart, dayStart+length} döner", func(t *testing.T) {
		got, err := product.EarliestSlot(nil, 540, 1020, 100)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if got != (product.Interval{540, 640}) {
			t.Errorf(`got %v, want {540 640}`, got)
		}
	})
	t.Run("EarliestSlot length 0 ve negatif için ErrInvalidWindow döner", func(t *testing.T) {
		for _, l := range []int{0, -5} {
			_, err := product.EarliestSlot(nil, 540, 1020, l)
			if !errors.Is(err, product.ErrInvalidWindow) {
				t.Errorf(`length %d: err = %v, want ErrInvalidWindow`, l, err)
			}
		}
	})
	t.Run("EarliestSlot dayStart >= dayEnd için ErrInvalidWindow döner", func(t *testing.T) {
		_, err := product.EarliestSlot(nil, 600, 600, 10)
		if !errors.Is(err, product.ErrInvalidWindow) {
			t.Errorf(`err = %v, want ErrInvalidWindow`, err)
		}
	})
	t.Run("EarliestSlot Start >= End meşguliyet için ErrInvalidInterval döner", func(t *testing.T) {
		_, err := product.EarliestSlot([][]product.Interval{{{5, 5}}}, 0, 100, 10)
		if !errors.Is(err, product.ErrInvalidInterval) {
			t.Errorf(`err = %v, want ErrInvalidInterval`, err)
		}
	})
	t.Run("EarliestSlot tam uzunluktaki boşluğun başlangıcını döner: length 40 → {960,1000}", func(t *testing.T) {
		busy := [][]product.Interval{{{540, 960}}, {{1000, 1100}}}
		got, err := product.EarliestSlot(busy, 540, 1020, 40)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if got != (product.Interval{960, 1000}) {
			t.Errorf(`got %v, want {960 1000}`, got)
		}
	})
	t.Run("EarliestSlot pencere dışına taşan ve çakışan meşguliyeti kırpar", func(t *testing.T) {
		busy := [][]product.Interval{{{500, 600}}, {{1000, 1100}}}
		got, err := product.EarliestSlot(busy, 540, 1020, 60)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if got != (product.Interval{600, 660}) {
			t.Errorf(`got %v, want {600 660}`, got)
		}
	})
}
