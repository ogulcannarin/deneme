package product_test

import (
	"errors"
	"sort"
	"testing"

	"product"
)

func allocOK(t *testing.T, a *product.Allocator, size int) product.Handle {
	t.Helper()
	h, err := a.Alloc(size)
	if err != nil {
		t.Fatalf("Alloc %d hata verdi: %v", size, err)
	}
	return h
}

func offsetOK(t *testing.T, a *product.Allocator, h product.Handle) int {
	t.Helper()
	off, err := a.Offset(h)
	if err != nil {
		t.Fatalf("Offset hata verdi: %v", err)
	}
	return off
}

func freeOK(t *testing.T, a *product.Allocator, h product.Handle) {
	t.Helper()
	if err := a.Free(h); err != nil {
		t.Fatalf("Free hata verdi: %v", err)
	}
}

func TestAllocBasics(t *testing.T) {
	t.Run("Yeni ayırıcı tüm bölgeyi tek boş blok olarak sunar: LargestFree kapasiteye eşittir", func(t *testing.T) {
		a := product.New(100)
		if got := a.LargestFree(); got != 100 {
			t.Errorf("LargestFree 100 olmalıydı, %d geldi", got)
		}
	})

	t.Run("Alloc istenen boyda blok ayırır ve ayırmadan sonra kalan en büyük boş blok küçülür", func(t *testing.T) {
		a := product.New(100)
		_ = allocOK(t, a, 30)
		if got := a.LargestFree(); got != 70 {
			t.Errorf("30 ayrıldıktan sonra LargestFree 70 olmalıydı, %d geldi", got)
		}
	})

	t.Run("Alloc tam bölge boyutunda blok ayırabilir ve bölge dolunca sonraki Alloc ErrNoSpace döner", func(t *testing.T) {
		a := product.New(64)
		h := allocOK(t, a, 64)
		if off := offsetOK(t, a, h); off != 0 {
			t.Errorf("tam bölge bloğunun konumu 0 olmalıydı, %d geldi", off)
		}
		if got := a.LargestFree(); got != 0 {
			t.Errorf("bölge dolunca LargestFree 0 olmalıydı, %d geldi", got)
		}
		if _, err := a.Alloc(1); !errors.Is(err, product.ErrNoSpace) {
			t.Errorf("dolu bölgede ErrNoSpace bekleniyordu, %v geldi", err)
		}
	})

	t.Run("Boş alan tam istenen boyda olduğunda Alloc başarılı olur", func(t *testing.T) {
		a := product.New(100)
		_ = allocOK(t, a, 60)
		_ = allocOK(t, a, 40)
		if got := a.LargestFree(); got != 0 {
			t.Errorf("kalan boş alan 0 olmalıydı, %d geldi", got)
		}
	})

	t.Run("Offset canlı bloğun bölge başına göre uzaklığını verir", func(t *testing.T) {
		a := product.New(100)
		_ = allocOK(t, a, 30)
		y := allocOK(t, a, 20)
		if off := offsetOK(t, a, y); off != 30 {
			t.Errorf("ikinci bloğun konumu 30 olmalıydı, %d geldi", off)
		}
	})
}

func TestFreeReuse(t *testing.T) {
	t.Run("Free bloğu serbest bırakır ve alanı geri kazandırır", func(t *testing.T) {
		a := product.New(100)
		h := allocOK(t, a, 100)
		freeOK(t, a, h)
		if got := a.LargestFree(); got != 100 {
			t.Errorf("Free sonrası LargestFree 100 olmalıydı, %d geldi", got)
		}
	})

	t.Run("Free ile boşalan alan sonraki Alloc çağrısında yeniden kullanılır", func(t *testing.T) {
		a := product.New(90)
		a1 := allocOK(t, a, 30)
		_ = allocOK(t, a, 30)
		_ = allocOK(t, a, 30)
		offA := offsetOK(t, a, a1)
		freeOK(t, a, a1)
		h := allocOK(t, a, 30)
		if off := offsetOK(t, a, h); off != offA {
			t.Errorf("boşalan alan yeniden kullanılmalıydı: konum %d olmalıydı, %d geldi", offA, off)
		}
	})

	t.Run("Yan yana boş bloklar Free sonrası birleşir ve birleşik alan tek blok olarak ayrılabilir", func(t *testing.T) {
		a := product.New(90)
		a1 := allocOK(t, a, 30)
		b1 := allocOK(t, a, 30)
		_ = allocOK(t, a, 30)
		freeOK(t, a, a1)
		freeOK(t, a, b1)
		if got := a.LargestFree(); got != 60 {
			t.Errorf("iki bitişik boş blok birleşince LargestFree 60 olmalıydı, %d geldi", got)
		}
		_ = allocOK(t, a, 60)
	})

	t.Run("Aralarında dolu blok kalan boş bloklar birleşmez", func(t *testing.T) {
		a := product.New(90)
		a1 := allocOK(t, a, 30)
		_ = allocOK(t, a, 30)
		c1 := allocOK(t, a, 30)
		freeOK(t, a, a1)
		freeOK(t, a, c1)
		if got := a.LargestFree(); got != 30 {
			t.Errorf("ortada dolu blok varken LargestFree 30 olmalıydı, %d geldi", got)
		}
	})
}

func TestShifting(t *testing.T) {
	t.Run("Parçalanma nedeniyle yer yoksa dolu bloklar kaydırılır ve Alloc başarılı olur", func(t *testing.T) {
		a := product.New(100)
		a1 := allocOK(t, a, 30)
		b := allocOK(t, a, 30)
		c := allocOK(t, a, 30)
		freeOK(t, a, a1)
		freeOK(t, a, c)
		h, err := a.Alloc(50)
		if err != nil {
			t.Fatalf("parçalı bölgede 50 istendi, toplam boş alan yettiği halde hata geldi: %v", err)
		}
		offB := offsetOK(t, a, b)
		offH := offsetOK(t, a, h)
		if offB+30 > offH {
			t.Errorf("yeni blok canlı bloğun üstüne bindi: canlı blok %d, yeni blok %d", offB, offH)
		}
		if offH < 0 || offH+50 > 100 {
			t.Errorf("yeni blok bölge dışında: konum %d", offH)
		}
	})

	t.Run("Kaydırmadan sonra canlı handle'lar geçerli kalır ve Offset güncel konumu verir", func(t *testing.T) {
		a := product.New(100)
		a1 := allocOK(t, a, 20)
		b := allocOK(t, a, 20)
		c := allocOK(t, a, 20)
		d := allocOK(t, a, 20)
		freeOK(t, a, a1)
		freeOK(t, a, c)
		h := allocOK(t, a, 45)
		if off := offsetOK(t, a, b); off != 0 {
			t.Errorf("kaydırma sonrası ilk canlı blok 0 konumunda olmalıydı, %d geldi", off)
		}
		if off := offsetOK(t, a, d); off != 20 {
			t.Errorf("kaydırma sonrası ikinci canlı blok 20 konumunda olmalıydı, %d geldi", off)
		}
		if off := offsetOK(t, a, h); off < 40 {
			t.Errorf("yeni blok kaydırılmış canlı blokların üstüne bindi: konum %d", off)
		}
		freeOK(t, a, b)
		freeOK(t, a, d)
		freeOK(t, a, h)
	})
}

func TestErrors(t *testing.T) {
	t.Run("Yer toplam olarak da yetmiyorsa Alloc ErrNoSpace döner ve ayırıcı durumu değişmez", func(t *testing.T) {
		a := product.New(100)
		a1 := allocOK(t, a, 40)
		b := allocOK(t, a, 40)
		if _, err := a.Alloc(30); !errors.Is(err, product.ErrNoSpace) {
			t.Fatalf("yetersiz alanda ErrNoSpace bekleniyordu, %v geldi", err)
		}
		if got := a.LargestFree(); got != 20 {
			t.Errorf("hatalı Alloc sonrası LargestFree 20 olmalıydı, %d geldi", got)
		}
		if off := offsetOK(t, a, a1); off != 0 {
			t.Errorf("hatalı Alloc sonrası ilk blok 0 konumunda olmalıydı, %d geldi", off)
		}
		if off := offsetOK(t, a, b); off != 40 {
			t.Errorf("hatalı Alloc sonrası ikinci blok 40 konumunda olmalıydı, %d geldi", off)
		}
		_ = allocOK(t, a, 20)
	})

	t.Run("Free geçersiz bir handle için ErrInvalidHandle döner", func(t *testing.T) {
		a := product.New(100)
		_ = allocOK(t, a, 10)
		if err := a.Free(product.Handle(12345)); !errors.Is(err, product.ErrInvalidHandle) {
			t.Errorf("bilinmeyen handle için ErrInvalidHandle bekleniyordu, %v geldi", err)
		}
	})

	t.Run("Free aynı handle'ı ikinci kez çağırınca ErrInvalidHandle döner", func(t *testing.T) {
		a := product.New(100)
		h := allocOK(t, a, 10)
		freeOK(t, a, h)
		if err := a.Free(h); !errors.Is(err, product.ErrInvalidHandle) {
			t.Errorf("serbest bırakılmış handle için ErrInvalidHandle bekleniyordu, %v geldi", err)
		}
	})
}

func TestRandomized(t *testing.T) {
	t.Run("Canlı bloklar hiç üst üste binmez ve hiçbiri bölge dışına taşmaz (rastgele işlem dizisi)", func(t *testing.T) {
		const capacity = 1000
		a := product.New(capacity)
		seed := uint32(12345)
		next := func(n int) int {
			seed = seed*1103515245 + 12345
			return int((seed >> 16) % uint32(n))
		}
		type live struct {
			h    product.Handle
			size int
		}
		var lives []live
		for step := 0; step < 3000; step++ {
			if len(lives) == 0 || next(2) == 0 {
				size := next(80) + 1
				h, err := a.Alloc(size)
				if err != nil {
					if !errors.Is(err, product.ErrNoSpace) {
						t.Fatalf("adım %d: beklenmeyen hata %v", step, err)
					}
					total := 0
					for _, l := range lives {
						total += l.size
					}
					if total+size <= capacity {
						t.Fatalf("adım %d: toplam boş alan yetmesine rağmen ErrNoSpace geldi", step)
					}
				} else {
					lives = append(lives, live{h, size})
				}
			} else {
				i := next(len(lives))
				freeOK(t, a, lives[i].h)
				lives = append(lives[:i], lives[i+1:]...)
			}
			type span struct{ off, size int }
			var spans []span
			for _, l := range lives {
				off := offsetOK(t, a, l.h)
				if off < 0 || off+l.size > capacity {
					t.Fatalf("adım %d: blok bölge dışında, konum %d boyut %d", step, off, l.size)
				}
				spans = append(spans, span{off, l.size})
			}
			sort.Slice(spans, func(i, j int) bool { return spans[i].off < spans[j].off })
			for i := 1; i < len(spans); i++ {
				if spans[i-1].off+spans[i-1].size > spans[i].off {
					t.Fatalf("adım %d: canlı bloklar üst üste bindi", step)
				}
			}
		}
	})
}
