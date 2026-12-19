package product_test

import (
	"errors"
	"fmt"
	"testing"

	"product"
)

func expectRange(t *testing.T, err error, what string) {
	t.Helper()
	if !errors.Is(err, product.ErrRange) {
		t.Errorf("%s: err = %v, want ErrRange", what, err)
	}
}

func snapshot(t *testing.T, s *product.Series) []int {
	t.Helper()
	out := make([]int, s.Len())
	for i := range out {
		v, err := s.Sum(i, i)
		if err != nil {
			t.Fatalf("Sum(%d,%d) err = %v", i, i, err)
		}
		out[i] = v
	}
	return out
}

func sameInts(t *testing.T, got, want []int) {
	t.Helper()
	if len(got) != len(want) {
		t.Errorf("series = %v, want %v", got, want)
		return
	}
	for i := range want {
		if got[i] != want[i] {
			t.Errorf("series = %v, want %v", got, want)
			return
		}
	}
}

func minCheck(t *testing.T, s *product.Series, from, to, wantV, wantI int) {
	t.Helper()
	v, idx, err := s.Min(from, to)
	if err != nil {
		t.Fatalf("Min(%d,%d) err = %v", from, to, err)
	}
	if v != wantV || idx != wantI {
		t.Errorf("Min(%d,%d) = (%d,%d), want (%d,%d)", from, to, v, idx, wantV, wantI)
	}
}

func sumCheck(t *testing.T, s *product.Series, from, to, want int) {
	t.Helper()
	got, err := s.Sum(from, to)
	if err != nil {
		t.Fatalf("Sum(%d,%d) err = %v", from, to, err)
	}
	if got != want {
		t.Errorf("Sum(%d,%d) = %d, want %d", from, to, got, want)
	}
}

func fbCheck(t *testing.T, s *product.Series, from, limit, want int) {
	t.Helper()
	got, err := s.FirstBelow(from, limit)
	if err != nil {
		t.Fatalf("FirstBelow(%d,%d) err = %v", from, limit, err)
	}
	if got != want {
		t.Errorf("FirstBelow(%d,%d) = %d, want %d", from, limit, got, want)
	}
}

func TestLen(t *testing.T) {
	t.Run("Len, seride tutulan ölçüm sayısını döner", func(t *testing.T) {
		s := product.NewSeries([]int{5, 3, 8, 3})
		if got := s.Len(); got != 4 {
			t.Errorf("Len() = %d, want 4", got)
		}
	})
	t.Run("boş dilimle oluşturulan seri Len 0 döner", func(t *testing.T) {
		if got := product.NewSeries(nil).Len(); got != 0 {
			t.Errorf("NewSeries(nil).Len() = %d, want 0", got)
		}
		if got := product.NewSeries([]int{}).Len(); got != 0 {
			t.Errorf("NewSeries([]int{}).Len() = %d, want 0", got)
		}
	})
	t.Run("NewSeries verilen değerleri 0'dan başlayan indekslerle tutar", func(t *testing.T) {
		vals := []int{5, 3, 8, 3}
		s := product.NewSeries(vals)
		for i, want := range vals {
			got, err := s.Sum(i, i)
			if err != nil {
				t.Fatalf("Sum(%d,%d) err = %v", i, i, err)
			}
			if got != want {
				t.Errorf("Sum(%d,%d) = %d, want %d", i, i, got, want)
			}
		}
	})
	t.Run("NewSeries dilimi kopyalar; çağıran dilimi sonradan değiştirse seri etkilenmez", func(t *testing.T) {
		vals := []int{5, 3, 8, 3}
		s := product.NewSeries(vals)
		vals[0] = 100
		vals[2] = -7
		sumCheck(t, s, 0, 3, 19)
	})
}

func TestRanges(t *testing.T) {
	t.Run("Aralık uçları dahildir: [i,i] aralığı yalnızca i indeksindeki ölçümü kapsar", func(t *testing.T) {
		for i := 0; i < 3; i++ {
			s := product.NewSeries([]int{1, 2, 3})
			if err := s.Add(i, i, 10); err != nil {
				t.Fatalf("Add(%d,%d,10) err = %v", i, i, err)
			}
			want := []int{1, 2, 3}
			want[i] += 10
			sameInts(t, snapshot(t, s), want)
		}
	})
	t.Run("from > to olan aralık Add, Min ve Sum için ErrRange döner ve seri değişmez", func(t *testing.T) {
		s := product.NewSeries([]int{5, 3, 8, 3})
		_, _, err := s.Min(2, 1)
		expectRange(t, err, "Min(2,1)")
		_, err = s.Sum(3, 0)
		expectRange(t, err, "Sum(3,0)")
		err = s.Add(2, 1, 5)
		expectRange(t, err, "Add(2,1,5)")
		sameInts(t, snapshot(t, s), []int{5, 3, 8, 3})
	})
	t.Run("Dizi dışına çıkan uç (-1 veya Len) Add, Min ve Sum için ErrRange döner ve seri değişmez", func(t *testing.T) {
		s := product.NewSeries([]int{5, 3, 8, 3})
		cases := [][2]int{{-1, 2}, {0, 4}, {2, 4}, {-3, -1}, {4, 4}, {-1, -1}}
		for _, c := range cases {
			from, to := c[0], c[1]
			expectRange(t, s.Add(from, to, 1), fmt.Sprintf("Add(%d,%d,1)", from, to))
			_, _, err := s.Min(from, to)
			expectRange(t, err, fmt.Sprintf("Min(%d,%d)", from, to))
			_, err = s.Sum(from, to)
			expectRange(t, err, fmt.Sprintf("Sum(%d,%d)", from, to))
		}
		sameInts(t, snapshot(t, s), []int{5, 3, 8, 3})
	})
	t.Run("Sınır değerler 0 ve Len-1 kabul edilir", func(t *testing.T) {
		s := product.NewSeries([]int{5, 3, 8, 3})
		if err := s.Add(0, 0, 1); err != nil {
			t.Fatalf("Add(0,0,1) err = %v", err)
		}
		if err := s.Add(3, 3, 1); err != nil {
			t.Fatalf("Add(3,3,1) err = %v", err)
		}
		if err := s.Add(0, 3, 0); err != nil {
			t.Fatalf("Add(0,3,0) err = %v", err)
		}
		sumCheck(t, s, 0, 3, 21)
	})
	t.Run("Boş seride Add, Min, Sum ve FirstBelow her zaman ErrRange döner", func(t *testing.T) {
		s := product.NewSeries(nil)
		expectRange(t, s.Add(0, 0, 1), "Add(0,0,1)")
		_, _, err := s.Min(0, 0)
		expectRange(t, err, "Min(0,0)")
		_, err = s.Sum(0, 0)
		expectRange(t, err, "Sum(0,0)")
		_, err = s.FirstBelow(0, 10)
		expectRange(t, err, "FirstBelow(0,10)")
	})
	t.Run("ErrRange nil olmayan bir hata değişkenidir ve errors.Is ile denetlenir", func(t *testing.T) {
		if product.ErrRange == nil {
			t.Fatal("ErrRange is nil")
		}
		err := product.NewSeries([]int{1}).Add(1, 0, 1)
		if !errors.Is(err, product.ErrRange) {
			t.Errorf("Add(1,0,1) err = %v, want ErrRange", err)
		}
	})
}

func TestAdd(t *testing.T) {
	t.Run("Add aralıktaki her ölçüme delta ekler ve aralık dışındakileri değiştirmez", func(t *testing.T) {
		s := product.NewSeries([]int{5, 3, 8, 3})
		if err := s.Add(1, 2, 4); err != nil {
			t.Fatalf("Add(1,2,4) err = %v", err)
		}
		sameInts(t, snapshot(t, s), []int{5, 7, 12, 3})
	})
	t.Run("Add negatif delta ile ölçümleri azaltır", func(t *testing.T) {
		s := product.NewSeries([]int{5, 3, 8, 3})
		if err := s.Add(0, 3, -4); err != nil {
			t.Fatalf("Add(0,3,-4) err = %v", err)
		}
		sameInts(t, snapshot(t, s), []int{1, -1, 4, -1})
	})
	t.Run("Aynı aralığa üst üste Add çağrıları sonuçları birikerek birleştirir", func(t *testing.T) {
		s := product.NewSeries([]int{0, 0, 0})
		if err := s.Add(0, 2, 2); err != nil {
			t.Fatalf("Add(0,2,2) err = %v", err)
		}
		if err := s.Add(1, 1, 3); err != nil {
			t.Fatalf("Add(1,1,3) err = %v", err)
		}
		if err := s.Add(1, 2, -1); err != nil {
			t.Fatalf("Add(1,2,-1) err = %v", err)
		}
		sameInts(t, snapshot(t, s), []int{2, 4, 1})
	})
}

func TestMin(t *testing.T) {
	t.Run("Min en küçük değeri ve o değerin aralıktaki en küçük indeksini döner", func(t *testing.T) {
		s := product.NewSeries([]int{5, 3, 8, 3})
		minCheck(t, s, 0, 3, 3, 1)
		minCheck(t, s, 2, 3, 3, 3)
		minCheck(t, s, 0, 0, 5, 0)
	})
	t.Run("Min eşit en küçük değerler arasından aralıktaki en küçük indeksi seçer", func(t *testing.T) {
		s := product.NewSeries([]int{4, 1, 7, 1, 1})
		minCheck(t, s, 0, 4, 1, 1)
		minCheck(t, s, 2, 4, 1, 3)
		minCheck(t, s, 3, 4, 1, 3)
		minCheck(t, s, 4, 4, 1, 4)
	})
	t.Run("Min negatif değerleri doğru karşılaştırır", func(t *testing.T) {
		s := product.NewSeries([]int{2, -5, -5, 0})
		minCheck(t, s, 0, 3, -5, 1)
		minCheck(t, s, 0, 0, 2, 0)
	})
}

func TestSum(t *testing.T) {
	t.Run("Sum aralığın değerlerinin toplamını döner", func(t *testing.T) {
		s := product.NewSeries([]int{5, 7, 12, 3})
		sumCheck(t, s, 0, 2, 24)
		sumCheck(t, s, 1, 3, 22)
		sumCheck(t, s, 2, 2, 12)
		sumCheck(t, s, 0, 3, 27)
	})
	t.Run("Sum negatif değerlerle doğru toplar", func(t *testing.T) {
		s := product.NewSeries([]int{-3, 4, -1})
		sumCheck(t, s, 0, 2, 0)
		sumCheck(t, s, 0, 0, -3)
	})
}

func TestFirstBelow(t *testing.T) {
	t.Run("FirstBelow, from ve sonrasında limit'ten kesin küçük ilk ölçümün indeksini döner", func(t *testing.T) {
		s := product.NewSeries([]int{1, 9, 4, 2, 0})
		fbCheck(t, s, 0, 5, 0)
		fbCheck(t, s, 1, 5, 2)
		fbCheck(t, s, 3, 5, 3)
		fbCheck(t, s, 4, 1, 4)
	})
	t.Run("FirstBelow değeri limit'e eşit olan ölçümü atlar", func(t *testing.T) {
		s := product.NewSeries([]int{5, 5, 6, 4})
		fbCheck(t, s, 0, 5, 3)
		fbCheck(t, s, 0, 4, -1)
	})
	t.Run("FirstBelow hiçbir uygun ölçüm yoksa -1 ve nil hata döner", func(t *testing.T) {
		s := product.NewSeries([]int{5, 6, 7})
		fbCheck(t, s, 0, 5, -1)
		fbCheck(t, s, 2, 7, -1)
	})
	t.Run("FirstBelow geçersiz from için ErrRange döner: from < 0 veya from >= Len", func(t *testing.T) {
		s := product.NewSeries([]int{5, 1, 2})
		for _, from := range []int{-1, 3, 10} {
			_, err := s.FirstBelow(from, 3)
			expectRange(t, err, fmt.Sprintf("FirstBelow(%d,3)", from))
		}
	})
	t.Run("FirstBelow from = Len-1 değerini geçerli kabul eder", func(t *testing.T) {
		s := product.NewSeries([]int{5, 1, 2})
		fbCheck(t, s, 2, 3, 2)
		fbCheck(t, s, 2, 2, -1)
	})
	t.Run("FirstBelow, Add sonrası güncel değerleri kullanır", func(t *testing.T) {
		s := product.NewSeries([]int{5, 5, 5})
		if err := s.Add(1, 2, -3); err != nil {
			t.Fatalf("Add(1,2,-3) err = %v", err)
		}
		fbCheck(t, s, 0, 4, 1)
		fbCheck(t, s, 2, 4, 2)
	})
}

func TestExamples(t *testing.T) {
	t.Run("örnek: [5,3,8,3] üzerinde Min(0,3) değer 3 ve indeks 1 verir", func(t *testing.T) {
		s := product.NewSeries([]int{5, 3, 8, 3})
		minCheck(t, s, 0, 3, 3, 1)
	})
	t.Run("örnek: [5,3,8,3] üzerinde Add(1,2,4) sonrası seri [5,7,12,3] olur", func(t *testing.T) {
		s := product.NewSeries([]int{5, 3, 8, 3})
		if err := s.Add(1, 2, 4); err != nil {
			t.Fatalf("Add(1,2,4) err = %v", err)
		}
		sameInts(t, snapshot(t, s), []int{5, 7, 12, 3})
	})
	t.Run("örnek: [5,7,12,3] üzerinde Sum(0,2) 24 verir", func(t *testing.T) {
		s := product.NewSeries([]int{5, 7, 12, 3})
		sumCheck(t, s, 0, 2, 24)
	})
	t.Run("örnek: [5,7,12,3] üzerinde FirstBelow(0,5) 3 verir", func(t *testing.T) {
		s := product.NewSeries([]int{5, 7, 12, 3})
		fbCheck(t, s, 0, 5, 3)
	})
}

func TestPerformance(t *testing.T) {
	t.Run("200.000 ölçümlük seride 200.000 karışık işlem tamamlanır ve sonuçlar doğrudur", func(t *testing.T) {
		n := 200000
		s := product.NewSeries(make([]int, n))
		adds := 0
		for i := 0; i < 200000; i++ {
			switch i % 4 {
			case 0:
				if err := s.Add(0, n-1, 1); err != nil {
					t.Fatalf("step %d: Add err = %v", i, err)
				}
				adds++
			case 1:
				v, idx, err := s.Min(0, n-1)
				if err != nil {
					t.Fatalf("step %d: Min err = %v", i, err)
				}
				if v != adds || idx != 0 {
					t.Fatalf("step %d: Min = (%d,%d), want (%d,0)", i, v, idx, adds)
				}
			case 2:
				sum, err := s.Sum(0, n-1)
				if err != nil {
					t.Fatalf("step %d: Sum err = %v", i, err)
				}
				if sum != adds*n {
					t.Fatalf("step %d: Sum = %d, want %d", i, sum, adds*n)
				}
			case 3:
				idx, err := s.FirstBelow(0, adds+1)
				if err != nil {
					t.Fatalf("step %d: FirstBelow err = %v", i, err)
				}
				if idx != 0 {
					t.Fatalf("step %d: FirstBelow(0,%d) = %d, want 0", i, adds+1, idx)
				}
				idx, err = s.FirstBelow(0, adds)
				if err != nil {
					t.Fatalf("step %d: FirstBelow err = %v", i, err)
				}
				if idx != -1 {
					t.Fatalf("step %d: FirstBelow(0,%d) = %d, want -1", i, adds, idx)
				}
			}
		}
	})
}

func TestModel(t *testing.T) {
	t.Run("rastgele karışık işlemler basit bir modelle aynı sonuçları verir", func(t *testing.T) {
		state := uint64(12345)
		next := func(k int) int {
			state = state*6364136223846793005 + 1442695040888963407
			return int((state >> 33) % uint64(k))
		}
		n := 300
		model := make([]int, n)
		for i := range model {
			model[i] = next(101) - 50
		}
		s := product.NewSeries(model)
		for step := 0; step < 3000; step++ {
			op := next(4)
			from := next(n+4) - 2
			to := next(n+4) - 2
			valid := from >= 0 && from <= to && to < n
			switch op {
			case 0:
				d := next(21) - 10
				err := s.Add(from, to, d)
				if !valid {
					if !errors.Is(err, product.ErrRange) {
						t.Fatalf("step %d: Add(%d,%d,%d) err = %v, want ErrRange", step, from, to, d, err)
					}
				} else {
					if err != nil {
						t.Fatalf("step %d: Add(%d,%d,%d) err = %v", step, from, to, d, err)
					}
					for i := from; i <= to; i++ {
						model[i] += d
					}
				}
			case 1:
				v, idx, err := s.Min(from, to)
				if !valid {
					if !errors.Is(err, product.ErrRange) {
						t.Fatalf("step %d: Min(%d,%d) err = %v, want ErrRange", step, from, to, err)
					}
				} else {
					if err != nil {
						t.Fatalf("step %d: Min(%d,%d) err = %v", step, from, to, err)
					}
					wv, wi := model[from], from
					for i := from; i <= to; i++ {
						if model[i] < wv {
							wv, wi = model[i], i
						}
					}
					if v != wv || idx != wi {
						t.Fatalf("step %d: Min(%d,%d) = (%d,%d), want (%d,%d)", step, from, to, v, idx, wv, wi)
					}
				}
			case 2:
				sum, err := s.Sum(from, to)
				if !valid {
					if !errors.Is(err, product.ErrRange) {
						t.Fatalf("step %d: Sum(%d,%d) err = %v, want ErrRange", step, from, to, err)
					}
				} else {
					if err != nil {
						t.Fatalf("step %d: Sum(%d,%d) err = %v", step, from, to, err)
					}
					ws := 0
					for i := from; i <= to; i++ {
						ws += model[i]
					}
					if sum != ws {
						t.Fatalf("step %d: Sum(%d,%d) = %d, want %d", step, from, to, sum, ws)
					}
				}
			case 3:
				limit := next(41) - 20
				idx, err := s.FirstBelow(from, limit)
				if from < 0 || from >= n {
					if !errors.Is(err, product.ErrRange) {
						t.Fatalf("step %d: FirstBelow(%d,%d) err = %v, want ErrRange", step, from, limit, err)
					}
				} else {
					if err != nil {
						t.Fatalf("step %d: FirstBelow(%d,%d) err = %v", step, from, limit, err)
					}
					want := -1
					for j := from; j < n; j++ {
						if model[j] < limit {
							want = j
							break
						}
					}
					if idx != want {
						t.Fatalf("step %d: FirstBelow(%d,%d) = %d, want %d", step, from, limit, idx, want)
					}
				}
			}
		}
	})
}
