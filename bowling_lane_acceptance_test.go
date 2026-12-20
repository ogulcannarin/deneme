package product_test

import (
	"errors"
	"testing"

	"product"
)

func mustLane(t *testing.T, names ...string) *product.Lane {
	t.Helper()
	l, err := product.NewLane(names)
	if err != nil {
		t.Fatalf(`NewLane(%v) error = %v`, names, err)
	}
	if l == nil {
		t.Fatalf(`NewLane(%v) returned nil lane`, names)
	}
	return l
}

func rollEach(t *testing.T, l *product.Lane, pins ...int) {
	t.Helper()
	for _, p := range pins {
		if err := l.Roll(p); err != nil {
			t.Fatalf(`Roll(%d) error = %v`, p, err)
		}
	}
}

func rollTimes(t *testing.T, l *product.Lane, n, pins int) {
	t.Helper()
	for i := 0; i < n; i++ {
		rollEach(t, l, pins)
	}
}

func framesOf(t *testing.T, l *product.Lane, name string) []product.Frame {
	t.Helper()
	fs, err := l.Frames(name)
	if err != nil {
		t.Fatalf(`Frames(%s) error = %v`, name, err)
	}
	return fs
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

func sameStrings(a, b []string) bool {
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

func wantFrame(t *testing.T, fs []product.Frame, i int, rolls []int, ready bool, total int) {
	t.Helper()
	if i >= len(fs) {
		t.Fatalf(`frame %d missing, have %d frames`, i+1, len(fs))
	}
	f := fs[i]
	if !sameInts(f.Rolls, rolls) || f.Ready != ready || f.Total != total {
		t.Fatalf(`frame %d = Rolls %v Ready %v Total %d, want Rolls %v Ready %v Total %d`, i+1, f.Rolls, f.Ready, f.Total, rolls, ready, total)
	}
}

func wantCurrent(t *testing.T, l *product.Lane, player string, frame, ball int) {
	t.Helper()
	p, f, b := l.Current()
	if p != player || f != frame || b != ball {
		t.Fatalf(`Current() = %v,%d,%d, want %v,%d,%d`, p, f, b, player, frame, ball)
	}
}

func wantFinished(t *testing.T, l *product.Lane, want bool) {
	t.Helper()
	if got := l.Finished(); got != want {
		t.Fatalf(`Finished() = %v, want %v`, got, want)
	}
}

func TestSetup(t *testing.T) {
	t.Run(`boş oyuncu listesi ErrPlayer hatası verir`, func(t *testing.T) {
		_, err := product.NewLane(nil)
		if !errors.Is(err, product.ErrPlayer) {
			t.Fatalf(`NewLane(nil) error = %v, want ErrPlayer`, err)
		}
	})
	t.Run(`boş ad içeren liste ErrPlayer hatası verir`, func(t *testing.T) {
		_, err := product.NewLane([]string{"Ali", ""})
		if !errors.Is(err, product.ErrPlayer) {
			t.Fatalf(`error = %v, want ErrPlayer`, err)
		}
	})
	t.Run(`tekrar eden ad içeren liste ErrPlayer hatası verir`, func(t *testing.T) {
		_, err := product.NewLane([]string{"Ali", "Ayse", "Ali"})
		if !errors.Is(err, product.ErrPlayer) {
			t.Fatalf(`error = %v, want ErrPlayer`, err)
		}
	})
	t.Run(`tek oyunculu liste geçerli kabul edilir`, func(t *testing.T) {
		l, err := product.NewLane([]string{"Ali"})
		if err != nil || l == nil {
			t.Fatalf(`NewLane one player = %v, error %v`, l, err)
		}
	})
	t.Run(`kurulan salonda ilk sıra ilk oyuncuda, 1. tur ve 1. atıştadır`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		wantCurrent(t, l, "A", 1, 1)
	})
}

func TestTurnOrder(t *testing.T) {
	t.Run(`oyuncular listedeki sırayla birer tur oynar`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		rollEach(t, l, 3, 4)
		wantCurrent(t, l, "B", 1, 1)
		rollEach(t, l, 5, 0)
		wantCurrent(t, l, "A", 2, 1)
	})
	t.Run(`1-9. turda iki atıştan sonra tur biter ve sıra sonraki oyuncuya geçer`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		rollEach(t, l, 3)
		wantCurrent(t, l, "A", 1, 2)
		rollEach(t, l, 4)
		wantCurrent(t, l, "B", 1, 1)
	})
	t.Run(`1-9. turda ilk atış 10 ise tur hemen biter ve sıra geçer`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		rollEach(t, l, 10)
		wantCurrent(t, l, "B", 1, 1)
		fs := framesOf(t, l, "A")
		wantFrame(t, fs, 0, []int{10}, false, 0)
	})
	t.Run(`oyun her oyuncunun 10 turu bitince sona erer`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		rollTimes(t, l, 39, 0)
		wantFinished(t, l, false)
		wantCurrent(t, l, "B", 10, 2)
		rollEach(t, l, 0)
		wantFinished(t, l, true)
		wantCurrent(t, l, "", 0, 0)
	})
	t.Run(`10. turda ilk iki atış toplamı 10 değilse üçüncü atış hakkı doğmaz`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollTimes(t, l, 18, 0)
		wantCurrent(t, l, "A", 10, 1)
		rollEach(t, l, 3, 4)
		wantFinished(t, l, true)
	})
}

func TestFrameRules(t *testing.T) {
	t.Run(`10. turda ilk atış strike ise üçüncü atış hakkı doğar`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollTimes(t, l, 18, 0)
		rollEach(t, l, 10)
		wantCurrent(t, l, "A", 10, 2)
		rollEach(t, l, 5)
		wantCurrent(t, l, "A", 10, 3)
		rollEach(t, l, 5)
		wantFinished(t, l, true)
		fs := framesOf(t, l, "A")
		wantFrame(t, fs, 9, []int{10, 5, 5}, true, 20)
	})
	t.Run(`10. turda ilk iki atış toplamı 10 ise üçüncü atış hakkı doğar`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollTimes(t, l, 18, 0)
		rollEach(t, l, 3, 7)
		wantCurrent(t, l, "A", 10, 3)
		rollEach(t, l, 10)
		wantFinished(t, l, true)
	})
	t.Run(`10. turda strike sonrası ikinci atış strike ise ayakta 10 labut olur ve üçüncü atış yapılır`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollTimes(t, l, 18, 0)
		rollEach(t, l, 10, 10)
		wantCurrent(t, l, "A", 10, 3)
		rollEach(t, l, 10)
		wantFinished(t, l, true)
	})
	t.Run(`10. turda strike sonrası üçüncü atış ayakta kalan labut sayısını aşamaz`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollTimes(t, l, 18, 0)
		rollEach(t, l, 10, 3)
		wantCurrent(t, l, "A", 10, 3)
		if err := l.Roll(8); !errors.Is(err, product.ErrPins) {
			t.Fatalf(`Roll(8) with 7 standing error = %v, want ErrPins`, err)
		}
		rollEach(t, l, 7)
		wantFinished(t, l, true)
	})
	t.Run(`1-9. turda ikinci atış ayakta kalan labut sayısını aşamaz; tam kalan sayı kabul edilir ve sonraki tur 10 labutla başlar`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollEach(t, l, 3)
		if err := l.Roll(8); !errors.Is(err, product.ErrPins) {
			t.Fatalf(`Roll(8) with 7 standing error = %v, want ErrPins`, err)
		}
		rollEach(t, l, 7)
		wantCurrent(t, l, "A", 2, 1)
		rollEach(t, l, 10)
		wantCurrent(t, l, "A", 3, 1)
	})
}

func TestPins(t *testing.T) {
	t.Run(`negatif labut sayısı ErrPins verir`, func(t *testing.T) {
		l := mustLane(t, "A")
		if err := l.Roll(-1); !errors.Is(err, product.ErrPins) {
			t.Fatalf(`Roll(-1) error = %v, want ErrPins`, err)
		}
	})
	t.Run(`ayakta olan labut sayısından fazla atış ErrPins verir`, func(t *testing.T) {
		l := mustLane(t, "A")
		if err := l.Roll(11); !errors.Is(err, product.ErrPins) {
			t.Fatalf(`Roll(11) error = %v, want ErrPins`, err)
		}
	})
	t.Run(`0 devirme ve tüm ayakta labutların devrilmesi (10) kabul edilir`, func(t *testing.T) {
		l0 := mustLane(t, "A")
		rollEach(t, l0, 0)
		wantCurrent(t, l0, "A", 1, 2)
		l10 := mustLane(t, "A")
		rollEach(t, l10, 10)
		wantCurrent(t, l10, "A", 2, 1)
	})
	t.Run(`ErrPins hatası durumu değiştirmez`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		rollEach(t, l, 3)
		if err := l.Roll(8); !errors.Is(err, product.ErrPins) {
			t.Fatalf(`Roll(8) error = %v, want ErrPins`, err)
		}
		wantCurrent(t, l, "A", 1, 2)
		fs := framesOf(t, l, "A")
		wantFrame(t, fs, 0, []int{3}, false, 0)
		rollEach(t, l, 7)
		wantCurrent(t, l, "B", 1, 1)
	})
}

func TestErrors(t *testing.T) {
	t.Run(`Roll geçersiz labutta ErrPins sentineli verir ve ErrFinished ile eşleşmez`, func(t *testing.T) {
		l := mustLane(t, "A")
		err := l.Roll(-1)
		if !errors.Is(err, product.ErrPins) {
			t.Fatalf(`Roll(-1) error = %v, want ErrPins`, err)
		}
		if errors.Is(err, product.ErrFinished) {
			t.Fatalf(`Roll(-1) error = %v, must not be ErrFinished`, err)
		}
	})
}

func TestFinished(t *testing.T) {
	t.Run(`oyun bitene kadar Finished false döner, son atıştan sonra true olur`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollTimes(t, l, 19, 0)
		wantFinished(t, l, false)
		rollEach(t, l, 0)
		wantFinished(t, l, true)
	})
	t.Run(`bitmiş oyunda Roll ErrFinished hatası verir ve durum değişmez`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollTimes(t, l, 20, 0)
		if err := l.Roll(0); !errors.Is(err, product.ErrFinished) {
			t.Fatalf(`Roll after finish error = %v, want ErrFinished`, err)
		}
		wantFinished(t, l, true)
		wantCurrent(t, l, "", 0, 0)
	})
	t.Run(`oyun bitince Current boş ad, 0, 0 döndürür`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		rollTimes(t, l, 40, 0)
		wantCurrent(t, l, "", 0, 0)
	})
}

func TestScoring(t *testing.T) {
	t.Run(`açık turun puanı labut toplamıdır ve tur hazır olur`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollEach(t, l, 3, 4)
		fs := framesOf(t, l, "A")
		wantFrame(t, fs, 0, []int{3, 4}, true, 7)
	})
	t.Run(`spare'de sonraki bir atış o turun puanına eklenir`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollEach(t, l, 3, 7, 5)
		fs := framesOf(t, l, "A")
		wantFrame(t, fs, 0, []int{3, 7}, true, 15)
		wantFrame(t, fs, 1, []int{5}, false, 0)
	})
	t.Run(`spare bonusu gelmeden tur hazır değildir ve Total 0 olur`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollEach(t, l, 3, 7)
		fs := framesOf(t, l, "A")
		wantFrame(t, fs, 0, []int{3, 7}, false, 0)
	})
	t.Run(`strike sonrası iki atış o turun puanına eklenir`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollEach(t, l, 10, 3, 4)
		fs := framesOf(t, l, "A")
		wantFrame(t, fs, 0, []int{10}, true, 17)
		wantFrame(t, fs, 1, []int{3, 4}, true, 24)
	})
	t.Run(`strike bonusu tek atışla tamamlanmaz; tur hazır değildir`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollEach(t, l, 10, 3)
		fs := framesOf(t, l, "A")
		wantFrame(t, fs, 0, []int{10}, false, 0)
	})
	t.Run(`bonus atışları aynı oyuncunun sonraki atışlarından alınır, başka oyuncunun atışlarından alınmaz`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		rollEach(t, l, 10)
		rollEach(t, l, 2, 3)
		rollEach(t, l, 4, 5)
		fa := framesOf(t, l, "A")
		wantFrame(t, fa, 0, []int{10}, true, 19)
		wantFrame(t, fa, 1, []int{4, 5}, true, 28)
		fb := framesOf(t, l, "B")
		wantFrame(t, fb, 0, []int{2, 3}, true, 5)
	})
	t.Run(`10. turun puanı yalnız kendi atışlarının toplamıdır`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollTimes(t, l, 16, 0)
		rollEach(t, l, 10)
		rollEach(t, l, 10, 10, 10)
		wantFinished(t, l, true)
		fs := framesOf(t, l, "A")
		wantFrame(t, fs, 8, []int{10}, true, 30)
		wantFrame(t, fs, 9, []int{10, 10, 10}, true, 60)
	})
	t.Run(`on iki strike üst üste 300 puan eder`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollTimes(t, l, 12, 10)
		wantFinished(t, l, true)
		fs := framesOf(t, l, "A")
		wantFrame(t, fs, 9, []int{10, 10, 10}, true, 300)
	})
	t.Run(`örnek 3,4,6,4,10 atışları 7 ve 27 hazır turlarını, hazır olmayan üçüncü turu verir`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollEach(t, l, 3, 4, 6, 4, 10)
		fs := framesOf(t, l, "A")
		wantFrame(t, fs, 0, []int{3, 4}, true, 7)
		wantFrame(t, fs, 1, []int{6, 4}, true, 27)
		wantFrame(t, fs, 2, []int{10}, false, 0)
	})
}

func TestFrames(t *testing.T) {
	t.Run(`Frames başlanmamış oyuncu için hata vermeden boş liste döndürür`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		rollEach(t, l, 3)
		fs := framesOf(t, l, "B")
		if len(fs) != 0 {
			t.Fatalf(`Frames(B) len = %d, want 0`, len(fs))
		}
	})
	t.Run(`Frames yalnız başlanan turları verir; devam eden tur hazır değildir ve Total 0'dır`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollEach(t, l, 3)
		fs := framesOf(t, l, "A")
		if len(fs) != 1 {
			t.Fatalf(`Frames len = %d, want 1`, len(fs))
		}
		wantFrame(t, fs, 0, []int{3}, false, 0)
	})
	t.Run(`Frames bilinmeyen oyuncu için ErrPlayer hatası verir`, func(t *testing.T) {
		l := mustLane(t, "A")
		_, err := l.Frames("Zeynep")
		if !errors.Is(err, product.ErrPlayer) {
			t.Fatalf(`Frames(Zeynep) error = %v, want ErrPlayer`, err)
		}
	})
	t.Run(`Frames her oyuncu için yalnız kendi turlarını verir`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		rollEach(t, l, 3, 4)
		rollEach(t, l, 5)
		fb := framesOf(t, l, "B")
		if len(fb) != 1 {
			t.Fatalf(`Frames(B) len = %d, want 1`, len(fb))
		}
		wantFrame(t, fb, 0, []int{5}, false, 0)
		fa := framesOf(t, l, "A")
		wantFrame(t, fa, 0, []int{3, 4}, true, 7)
	})
}

func TestCurrent(t *testing.T) {
	t.Run(`Current devam eden turda kaçıncı atış olduğunu 1'den başlayarak verir`, func(t *testing.T) {
		l := mustLane(t, "A")
		rollEach(t, l, 3)
		wantCurrent(t, l, "A", 1, 2)
		rollEach(t, l, 4)
		wantCurrent(t, l, "A", 2, 1)
	})
}

func TestLeaders(t *testing.T) {
	t.Run(`Leaders başlangıçta tüm oyuncuları oyuncu sırasıyla verir`, func(t *testing.T) {
		l := mustLane(t, "A", "B", "C")
		if got := l.Leaders(); !sameStrings(got, []string{"A", "B", "C"}) {
			t.Fatalf(`Leaders() = %v, want [A B C]`, got)
		}
	})
	t.Run(`Leaders en yüksek son hazır Total'a sahip oyuncuları oyuncu sırasıyla verir`, func(t *testing.T) {
		l := mustLane(t, "A", "B", "C")
		rollEach(t, l, 1, 1, 3, 4, 3, 4)
		if got := l.Leaders(); !sameStrings(got, []string{"B", "C"}) {
			t.Fatalf(`Leaders() = %v, want [B C]`, got)
		}
	})
	t.Run(`hazır turu olmayan oyuncunun puanı 0 sayılır`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		rollEach(t, l, 1, 1)
		if got := l.Leaders(); !sameStrings(got, []string{"A"}) {
			t.Fatalf(`Leaders() = %v, want [A]`, got)
		}
	})
	t.Run(`Leaders strike'ta henüz hazır olmayan turu saymaz`, func(t *testing.T) {
		l := mustLane(t, "A", "B")
		rollEach(t, l, 10)
		rollEach(t, l, 1, 1)
		if got := l.Leaders(); !sameStrings(got, []string{"B"}) {
			t.Fatalf(`Leaders() = %v, want [B]`, got)
		}
	})
}
