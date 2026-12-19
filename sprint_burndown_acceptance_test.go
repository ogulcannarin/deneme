package product_test

import (
	"errors"
	"testing"

	"product"
)

var (
	todo  = product.Status("todo")
	doing = product.Status("doing")
	done  = product.Status("done")
)

func newSprint(t *testing.T, days int) *product.Sprint {
	t.Helper()
	s, err := product.NewSprint(days)
	if err != nil {
		t.Fatalf("NewSprint(%d) hata verdi: %v", days, err)
	}
	if s == nil {
		t.Fatalf("NewSprint(%d) nil sprint döndürdü", days)
	}
	return s
}

func addStory(t *testing.T, s *product.Sprint, id string, points int) {
	t.Helper()
	if err := s.AddStory(id, points); err != nil {
		t.Fatalf("AddStory(%q, %d) hata verdi: %v", id, points, err)
	}
}

func mustMove(t *testing.T, s *product.Sprint, id string, to product.Status, day int) {
	t.Helper()
	if err := s.Move(id, to, day); err != nil {
		t.Fatalf("Move(%q, %q, %d) hata verdi: %v", id, to, day, err)
	}
}

func sameInts(a, b []int) bool {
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

func sameFloats(a, b []float64) bool {
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		d := a[i] - b[i]
		if d < 0 {
			d = -d
		}
		if d > 1e-9 {
			return false
		}
	}
	return true
}

func TestCanMove(t *testing.T) {
	t.Run("todo→doing, doing→done, doing→todo ve done→doing geçişleri izinlidir", func(t *testing.T) {
		cases := []struct{ from, to product.Status }{{todo, doing}, {doing, done}, {doing, todo}, {done, doing}}
		for _, c := range cases {
			if !product.CanMove(c.from, c.to) {
				t.Errorf("CanMove(%q, %q) = false, true bekleniyordu", c.from, c.to)
			}
		}
	})
	t.Run("Aynı duruma geçiş (todo→todo, doing→doing, done→done) izinli değildir", func(t *testing.T) {
		for _, st := range []product.Status{todo, doing, done} {
			if product.CanMove(st, st) {
				t.Errorf("CanMove(%q, %q) = true, false bekleniyordu", st, st)
			}
		}
	})
	t.Run("todo ile done arasındaki doğrudan geçişler izinli değildir", func(t *testing.T) {
		if product.CanMove(todo, done) {
			t.Errorf("CanMove(todo, done) = true, false bekleniyordu")
		}
		if product.CanMove(done, todo) {
			t.Errorf("CanMove(done, todo) = true, false bekleniyordu")
		}
	})
	t.Run("Geçersiz durum değerleri içeren geçişler izinli değildir", func(t *testing.T) {
		if product.CanMove(todo, product.Status("blocked")) {
			t.Errorf("CanMove(todo, blocked) = true, false bekleniyordu")
		}
		if product.CanMove(product.Status("blocked"), todo) {
			t.Errorf("CanMove(blocked, todo) = true, false bekleniyordu")
		}
		if product.CanMove(doing, product.Status("")) {
			t.Errorf("CanMove(doing, boş durum) = true, false bekleniyordu")
		}
	})
}

func TestNewSprint(t *testing.T) {
	t.Run("days 0 ve -1 için NewSprint ErrDay döndürür", func(t *testing.T) {
		for _, d := range []int{0, -1} {
			_, err := product.NewSprint(d)
			if !errors.Is(err, product.ErrDay) {
				t.Errorf("NewSprint(%d) hatası ErrDay olmalıydı, alınan: %v", d, err)
			}
		}
	})
	t.Run("days 1 hatasız kabul edilir", func(t *testing.T) {
		s, err := product.NewSprint(1)
		if err != nil {
			t.Errorf("NewSprint(1) hata verdi: %v", err)
		}
		if s == nil {
			t.Errorf("NewSprint(1) nil sprint döndürdü")
		}
	})
}

func TestAddStory(t *testing.T) {
	t.Run("Puan 1 ve 100 kabul edilir", func(t *testing.T) {
		s := newSprint(t, 3)
		if err := s.AddStory("a", 1); err != nil {
			t.Errorf("AddStory(a, 1) hata verdi: %v", err)
		}
		if err := s.AddStory("b", 100); err != nil {
			t.Errorf("AddStory(b, 100) hata verdi: %v", err)
		}
	})
	t.Run("Puan 0 ve 101 ErrPoints döndürür", func(t *testing.T) {
		s := newSprint(t, 3)
		if err := s.AddStory("z0", 0); !errors.Is(err, product.ErrPoints) {
			t.Errorf("AddStory(z0, 0) hatası ErrPoints olmalıydı, alınan: %v", err)
		}
		if err := s.AddStory("z101", 101); !errors.Is(err, product.ErrPoints) {
			t.Errorf("AddStory(z101, 101) hatası ErrPoints olmalıydı, alınan: %v", err)
		}
	})
	t.Run("Tekrar eden ID ErrDuplicate döndürür ve ilk hikâye değişmez", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 3)
		if err := s.AddStory("a", 9); !errors.Is(err, product.ErrDuplicate) {
			t.Errorf("tekrar eden ID hatası ErrDuplicate olmalıydı, alınan: %v", err)
		}
		st, ok := s.Story("a")
		if !ok || st.Points != 3 {
			t.Errorf("ilk hikâye değişmemeliydi, alınan: %+v (bulundu: %v)", st, ok)
		}
	})
	t.Run("Yeni hikâye todo durumunda ve DoneDay -1 ile eklenir", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 5)
		st, ok := s.Story("a")
		if !ok {
			t.Fatalf("Story(a) bulunamadı")
		}
		if st.ID != "a" || st.Points != 5 || st.Status != todo || st.DoneDay != -1 {
			t.Errorf("yeni hikâye todo ve DoneDay -1 olmalıydı, alınan: %+v", st)
		}
	})
	t.Run("Stories hikâyeleri eklenme sırasıyla döndürür", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "b", 1)
		addStory(t, s, "a", 2)
		addStory(t, s, "c", 3)
		got := s.Stories()
		want := []string{"b", "a", "c"}
		if len(got) != len(want) {
			t.Fatalf("Stories() %d hikâye döndürdü, 3 bekleniyordu", len(got))
		}
		for i := range want {
			if got[i].ID != want[i] {
				t.Errorf("Stories()[%d].ID = %q, %q bekleniyordu", i, got[i].ID, want[i])
			}
		}
	})
	t.Run("Bilinmeyen ID için Story sıfır değer ve false döndürür", func(t *testing.T) {
		s := newSprint(t, 3)
		st, ok := s.Story("yok")
		if ok {
			t.Errorf("Story(yok) true döndürdü, false bekleniyordu")
		}
		if st != (product.Story{}) {
			t.Errorf("Story(yok) sıfır değer döndürmeliydi, alınan: %+v", st)
		}
	})
}

func TestMove(t *testing.T) {
	t.Run("Bilinmeyen hikâye ErrUnknown döndürür", func(t *testing.T) {
		s := newSprint(t, 3)
		if err := s.Move("x", doing, 0); !errors.Is(err, product.ErrUnknown) {
			t.Errorf("bilinmeyen hikâye hatası ErrUnknown olmalıydı, alınan: %v", err)
		}
	})
	t.Run("Hikâye kontrolü gün ve geçiş kontrollerinden önce yapılır", func(t *testing.T) {
		s := newSprint(t, 3)
		if err := s.Move("x", product.Status("blocked"), 99); !errors.Is(err, product.ErrUnknown) {
			t.Errorf("bilinmeyen hikâye geçersiz gün ve geçişte de ErrUnknown olmalıydı, alınan: %v", err)
		}
	})
	t.Run("Gün 0 ve days-1 kabul edilir", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 2)
		if err := s.Move("a", doing, 0); err != nil {
			t.Errorf("gün 0 kabul edilmeliydi: %v", err)
		}
		if err := s.Move("a", done, 2); err != nil {
			t.Errorf("gün days-1 = 2 kabul edilmeliydi: %v", err)
		}
	})
	t.Run("Gün -1 ve days değeri ErrDay döndürür", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 2)
		if err := s.Move("a", doing, -1); !errors.Is(err, product.ErrDay) {
			t.Errorf("gün -1 hatası ErrDay olmalıydı, alınan: %v", err)
		}
		if err := s.Move("a", doing, 3); !errors.Is(err, product.ErrDay) {
			t.Errorf("gün days = 3 hatası ErrDay olmalıydı, alınan: %v", err)
		}
	})
	t.Run("Gün, kabul edilmiş önceki bir hareketin gününden küçükse ErrDay döner", func(t *testing.T) {
		s := newSprint(t, 4)
		addStory(t, s, "a", 2)
		addStory(t, s, "b", 2)
		mustMove(t, s, "a", doing, 2)
		if err := s.Move("b", doing, 1); !errors.Is(err, product.ErrDay) {
			t.Errorf("önceki hareketten geriye gitme ErrDay olmalıydı, alınan: %v", err)
		}
	})
	t.Run("Aynı gündeki hareketler kabul edilir", func(t *testing.T) {
		s := newSprint(t, 4)
		addStory(t, s, "a", 2)
		addStory(t, s, "b", 2)
		mustMove(t, s, "a", doing, 2)
		if err := s.Move("b", doing, 2); err != nil {
			t.Errorf("aynı gündeki hareket kabul edilmeliydi: %v", err)
		}
	})
	t.Run("Geçersiz geçiş ErrTransition döndürür", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 2)
		if err := s.Move("a", done, 0); !errors.Is(err, product.ErrTransition) {
			t.Errorf("todo→done hatası ErrTransition olmalıydı, alınan: %v", err)
		}
	})
	t.Run("Aynı duruma hareket ErrTransition döndürür", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 2)
		if err := s.Move("a", todo, 0); !errors.Is(err, product.ErrTransition) {
			t.Errorf("todo→todo hatası ErrTransition olmalıydı, alınan: %v", err)
		}
		mustMove(t, s, "a", doing, 0)
		if err := s.Move("a", doing, 1); !errors.Is(err, product.ErrTransition) {
			t.Errorf("doing→doing hatası ErrTransition olmalıydı, alınan: %v", err)
		}
	})
	t.Run("Hedef geçerli üç durumdan biri değilse ErrTransition döner", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 2)
		if err := s.Move("a", product.Status("blocked"), 0); !errors.Is(err, product.ErrTransition) {
			t.Errorf("geçersiz hedef durum hatası ErrTransition olmalıydı, alınan: %v", err)
		}
	})
	t.Run("Gün kontrolü geçiş kontrolünden önce yapılır", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 2)
		if err := s.Move("a", done, -1); !errors.Is(err, product.ErrDay) {
			t.Errorf("geçersiz gün ve geçiş hatası ErrDay olmalıydı, alınan: %v", err)
		}
	})
	t.Run("Reddedilen hareket hiçbir şeyi değiştirmez", func(t *testing.T) {
		s := newSprint(t, 6)
		addStory(t, s, "a", 4)
		before, _ := s.Story("a")
		if err := s.Move("a", done, 5); !errors.Is(err, product.ErrTransition) {
			t.Errorf("todo→done hatası ErrTransition olmalıydı, alınan: %v", err)
		}
		after, _ := s.Story("a")
		if after != before {
			t.Errorf("reddedilen hareket hikâyeyi değiştirdi: önce %+v, sonra %+v", before, after)
		}
		if err := s.Move("a", doing, 2); err != nil {
			t.Errorf("reddedilen hareketten sonra gün 2 kabul edilmeliydi: %v", err)
		}
	})
	t.Run("todo→doing hareketi durumu doing yapar ve DoneDay -1 kalır", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 2)
		mustMove(t, s, "a", doing, 0)
		st, _ := s.Story("a")
		if st.Status != doing || st.DoneDay != -1 {
			t.Errorf("doing ve DoneDay -1 olmalıydı, alınan: %+v", st)
		}
	})
	t.Run("done olunca DoneDay hareketin gününe eşit olur", func(t *testing.T) {
		s := newSprint(t, 5)
		addStory(t, s, "a", 2)
		mustMove(t, s, "a", doing, 0)
		mustMove(t, s, "a", done, 3)
		st, _ := s.Story("a")
		if st.Status != done || st.DoneDay != 3 {
			t.Errorf("done ve DoneDay 3 olmalıydı, alınan: %+v", st)
		}
	})
	t.Run("done'dan doing'e dönünce DoneDay -1 olur", func(t *testing.T) {
		s := newSprint(t, 5)
		addStory(t, s, "a", 2)
		mustMove(t, s, "a", doing, 0)
		mustMove(t, s, "a", done, 3)
		mustMove(t, s, "a", doing, 4)
		st, _ := s.Story("a")
		if st.Status != doing || st.DoneDay != -1 {
			t.Errorf("doing ve DoneDay -1 olmalıydı, alınan: %+v", st)
		}
	})
	t.Run("doing→todo hareketi durumu todo yapar ve DoneDay -1 kalır", func(t *testing.T) {
		s := newSprint(t, 5)
		addStory(t, s, "a", 2)
		mustMove(t, s, "a", doing, 0)
		mustMove(t, s, "a", todo, 1)
		st, _ := s.Story("a")
		if st.Status != todo || st.DoneDay != -1 {
			t.Errorf("todo ve DoneDay -1 olmalıydı, alınan: %+v", st)
		}
	})
}

func TestBurndown(t *testing.T) {
	t.Run("Hareket yokken her günün değeri toplam puandır ve uzunluk days olur", func(t *testing.T) {
		s := newSprint(t, 4)
		addStory(t, s, "a", 3)
		addStory(t, s, "b", 5)
		got := product.Burndown(s)
		if !sameInts(got, []int{8, 8, 8, 8}) {
			t.Errorf("Burndown = %v, [8 8 8 8] bekleniyordu", got)
		}
	})
	t.Run("Done olan hikâye done olduğu günden sonra Burndown değerinden düşer", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 3)
		addStory(t, s, "b", 5)
		mustMove(t, s, "a", doing, 0)
		mustMove(t, s, "a", done, 1)
		got := product.Burndown(s)
		if !sameInts(got, []int{8, 5, 5}) {
			t.Errorf("Burndown = %v, [8 5 5] bekleniyordu", got)
		}
	})
	t.Run("Yeniden açılan hikâye açıldığı günden itibaren yeniden sayılır", func(t *testing.T) {
		s := newSprint(t, 4)
		addStory(t, s, "a", 4)
		mustMove(t, s, "a", doing, 0)
		mustMove(t, s, "a", done, 1)
		mustMove(t, s, "a", doing, 2)
		mustMove(t, s, "a", done, 3)
		got := product.Burndown(s)
		if !sameInts(got, []int{4, 0, 4, 0}) {
			t.Errorf("Burndown = %v, [4 0 4 0] bekleniyordu", got)
		}
	})
	t.Run("Gün sonu durumu o gün ve öncesindeki son harekete göre belirlenir", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 4)
		mustMove(t, s, "a", doing, 0)
		mustMove(t, s, "a", done, 1)
		mustMove(t, s, "a", doing, 1)
		got := product.Burndown(s)
		if !sameInts(got, []int{4, 4, 4}) {
			t.Errorf("Burndown = %v, [4 4 4] bekleniyordu", got)
		}
	})
	t.Run("Hikâye yoksa Burndown uzunluğu days olan sıfırlardan oluşur", func(t *testing.T) {
		s := newSprint(t, 3)
		got := product.Burndown(s)
		if !sameInts(got, []int{0, 0, 0}) {
			t.Errorf("Burndown = %v, [0 0 0] bekleniyordu", got)
		}
	})
}

func TestIdeal(t *testing.T) {
	t.Run("days 1 için Ideal [0] döner", func(t *testing.T) {
		s := newSprint(t, 1)
		addStory(t, s, "a", 7)
		got := product.Ideal(s)
		if !sameFloats(got, []float64{0}) {
			t.Errorf("Ideal = %v, [0] bekleniyordu", got)
		}
	})
	t.Run("Ideal i. eleman toplam puan T ile (days-1-i) çarpımının (days-1) ile bölümüne eşittir", func(t *testing.T) {
		s := newSprint(t, 3)
		addStory(t, s, "a", 6)
		addStory(t, s, "b", 4)
		got := product.Ideal(s)
		if !sameFloats(got, []float64{10, 5, 0}) {
			t.Errorf("Ideal = %v, [10 5 0] bekleniyordu", got)
		}
	})
	t.Run("Ideal uzunluğu days olur ve hikâye durumları T'yi değiştirmez", func(t *testing.T) {
		s := newSprint(t, 5)
		addStory(t, s, "a", 5)
		addStory(t, s, "b", 7)
		mustMove(t, s, "a", doing, 0)
		mustMove(t, s, "a", done, 1)
		got := product.Ideal(s)
		if !sameFloats(got, []float64{12, 9, 6, 3, 0}) {
			t.Errorf("Ideal = %v, [12 9 6 3 0] bekleniyordu", got)
		}
	})
	t.Run("Hikâye yoksa Ideal tüm elemanları 0 olur", func(t *testing.T) {
		s := newSprint(t, 3)
		got := product.Ideal(s)
		if !sameFloats(got, []float64{0, 0, 0}) {
			t.Errorf("Ideal = %v, [0 0 0] bekleniyordu", got)
		}
	})
}

func TestVelocity(t *testing.T) {
	t.Run("Velocity done puanlarını gün sayısına böler", func(t *testing.T) {
		s := newSprint(t, 5)
		addStory(t, s, "a", 10)
		addStory(t, s, "b", 3)
		mustMove(t, s, "a", doing, 0)
		mustMove(t, s, "a", done, 1)
		mustMove(t, s, "b", doing, 1)
		if v := product.Velocity(s); v < 2-1e-9 || v > 2+1e-9 {
			t.Errorf("Velocity = %v, 2 bekleniyordu", v)
		}
	})
	t.Run("Yeniden açılan hikâye Velocity'ye dahil edilmez", func(t *testing.T) {
		s := newSprint(t, 5)
		addStory(t, s, "a", 10)
		mustMove(t, s, "a", doing, 0)
		mustMove(t, s, "a", done, 1)
		mustMove(t, s, "a", doing, 2)
		if v := product.Velocity(s); v < -1e-9 || v > 1e-9 {
			t.Errorf("Velocity = %v, 0 bekleniyordu", v)
		}
	})
	t.Run("Hiç hikâye yoksa Velocity 0 döner", func(t *testing.T) {
		s := newSprint(t, 5)
		if v := product.Velocity(s); v < -1e-9 || v > 1e-9 {
			t.Errorf("Velocity = %v, 0 bekleniyordu", v)
		}
	})
}
