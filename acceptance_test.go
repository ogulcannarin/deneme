package product_test

import (
	"errors"
	"testing"

	"product"
)

func mustNewLot(t *testing.T, c int) *product.Lot {
	t.Helper()
	l, err := product.NewLot(c)
	if err != nil {
		t.Fatalf("NewLot(%d) hata verdi: %v", c, err)
	}
	return l
}

func mustEnter(t *testing.T, l *product.Lot, plate string) {
	t.Helper()
	if err := l.Enter(plate); err != nil {
		t.Fatalf("Enter(%q) hata verdi: %v", plate, err)
	}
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

func TestNewLot(t *testing.T) {
	t.Run("kapasite 1 kabul edilir ve yeni otoparkın boş yer sayısı kapasiteye eşittir", func(t *testing.T) {
		l := mustNewLot(t, 1)
		if got := l.Free(); got != 1 {
			t.Errorf("Free() = %d, 1 bekleniyor", got)
		}
	})
	t.Run("kapasite 0 ise ErrInvalidCapacity döner ve otopark nil olur", func(t *testing.T) {
		l, err := product.NewLot(0)
		if !errors.Is(err, product.ErrInvalidCapacity) {
			t.Errorf("NewLot(0) hatası = %v, ErrInvalidCapacity bekleniyor", err)
		}
		if l != nil {
			t.Errorf("NewLot(0) otoparkı nil olmalı")
		}
	})
	t.Run("kapasite -1 ise ErrInvalidCapacity döner", func(t *testing.T) {
		_, err := product.NewLot(-1)
		if !errors.Is(err, product.ErrInvalidCapacity) {
			t.Errorf("NewLot(-1) hatası = %v, ErrInvalidCapacity bekleniyor", err)
		}
	})
}

func TestEnter(t *testing.T) {
	t.Run("boş plaka ile Enter ErrInvalidPlate döndürür ve boş yer sayısı değişmez", func(t *testing.T) {
		l := mustNewLot(t, 2)
		err := l.Enter("")
		if !errors.Is(err, product.ErrInvalidPlate) {
			t.Errorf("Enter(\"\") hatası = %v, ErrInvalidPlate bekleniyor", err)
		}
		if got := l.Free(); got != 2 {
			t.Errorf("Free() = %d, 2 bekleniyor", got)
		}
	})
	t.Run("içeride olmayan bir araç Enter ile kabul edilir ve boş yer sayısı bir azalır", func(t *testing.T) {
		l := mustNewLot(t, 2)
		if err := l.Enter("34 AB 1"); err != nil {
			t.Fatalf("Enter hata verdi: %v", err)
		}
		if got := l.Free(); got != 1 {
			t.Errorf("Free() = %d, 1 bekleniyor", got)
		}
	})
	t.Run("içeride olan plaka ile Enter ErrAlreadyInside döndürür ve durum değişmez", func(t *testing.T) {
		l := mustNewLot(t, 2)
		mustEnter(t, l, "34 AB 1")
		err := l.Enter("34 AB 1")
		if !errors.Is(err, product.ErrAlreadyInside) {
			t.Errorf("ikinci Enter hatası = %v, ErrAlreadyInside bekleniyor", err)
		}
		if got := l.Free(); got != 1 {
			t.Errorf("Free() = %d, 1 bekleniyor", got)
		}
	})
	t.Run("dolu otoparka Enter ErrFull döndürür ve içerideki plakalar değişmez", func(t *testing.T) {
		l := mustNewLot(t, 1)
		mustEnter(t, l, "A1")
		err := l.Enter("B2")
		if !errors.Is(err, product.ErrFull) {
			t.Errorf("Enter hatası = %v, ErrFull bekleniyor", err)
		}
		if got := l.Plates(); !sameStrings(got, []string{"A1"}) {
			t.Errorf("Plates() = %v, [A1] bekleniyor", got)
		}
	})
	t.Run("kapasiteye tam ulaşan son araç kabul edilir: kapasite 2 iken iki Enter de nil döner", func(t *testing.T) {
		l := mustNewLot(t, 2)
		mustEnter(t, l, "A1")
		if err := l.Enter("B2"); err != nil {
			t.Fatalf("son yer için Enter hata verdi: %v", err)
		}
		if got := l.Free(); got != 0 {
			t.Errorf("Free() = %d, 0 bekleniyor", got)
		}
	})
	t.Run("Leave ile çıkarılan plaka Enter ile tekrar girebilir", func(t *testing.T) {
		l := mustNewLot(t, 1)
		mustEnter(t, l, "A1")
		if err := l.Leave("A1"); err != nil {
			t.Fatalf("Leave hata verdi: %v", err)
		}
		if err := l.Enter("A1"); err != nil {
			t.Errorf("çıkıştan sonra Enter hata verdi: %v", err)
		}
	})
}

func TestLeave(t *testing.T) {
	t.Run("içerideki araç Leave ile çıkarılır ve boş yer sayısı bir artar", func(t *testing.T) {
		l := mustNewLot(t, 2)
		mustEnter(t, l, "A1")
		if err := l.Leave("A1"); err != nil {
			t.Fatalf("Leave hata verdi: %v", err)
		}
		if got := l.Free(); got != 2 {
			t.Errorf("Free() = %d, 2 bekleniyor", got)
		}
	})
	t.Run("içeride olmayan plaka için Leave ErrNotInside döndürür ve durum değişmez", func(t *testing.T) {
		l := mustNewLot(t, 2)
		mustEnter(t, l, "A1")
		err := l.Leave("B2")
		if !errors.Is(err, product.ErrNotInside) {
			t.Errorf("Leave hatası = %v, ErrNotInside bekleniyor", err)
		}
		if got := l.Free(); got != 1 {
			t.Errorf("Free() = %d, 1 bekleniyor", got)
		}
		if got := l.Plates(); !sameStrings(got, []string{"A1"}) {
			t.Errorf("Plates() = %v, [A1] bekleniyor", got)
		}
	})
	t.Run("boş otoparkta Leave ErrNotInside döndürür", func(t *testing.T) {
		l := mustNewLot(t, 2)
		err := l.Leave("A1")
		if !errors.Is(err, product.ErrNotInside) {
			t.Errorf("Leave hatası = %v, ErrNotInside bekleniyor", err)
		}
	})
}

func TestFree(t *testing.T) {
	t.Run("Free, araçlar girip çıktıkça kapasite eksi içerideki araç sayısını döndürür", func(t *testing.T) {
		l := mustNewLot(t, 3)
		check := func(step string, want int) {
			t.Helper()
			if got := l.Free(); got != want {
				t.Errorf("%s: Free() = %d, %d bekleniyor", step, got, want)
			}
		}
		check("başlangıç", 3)
		mustEnter(t, l, "A1")
		check("A1 girdi", 2)
		mustEnter(t, l, "B2")
		check("B2 girdi", 1)
		if err := l.Leave("A1"); err != nil {
			t.Fatalf("Leave hata verdi: %v", err)
		}
		check("A1 çıktı", 2)
		mustEnter(t, l, "C3")
		check("C3 girdi", 1)
	})
}

func TestPlates(t *testing.T) {
	t.Run("Plates plakaları byte sırasına göre artan sırada döndürür", func(t *testing.T) {
		l := mustNewLot(t, 5)
		for _, p := range []string{"34 B 2", "06 A 1", "Z9", "a1", "34 A 1"} {
			mustEnter(t, l, p)
		}
		want := []string{"06 A 1", "34 A 1", "34 B 2", "Z9", "a1"}
		if got := l.Plates(); !sameStrings(got, want) {
			t.Errorf("Plates() = %v, %v bekleniyor", got, want)
		}
	})
	t.Run("otopark boşken Plates boş dilim (uzunluk 0) döndürür", func(t *testing.T) {
		l := mustNewLot(t, 2)
		if got := l.Plates(); len(got) != 0 {
			t.Errorf("Plates() = %v, boş dilim bekleniyor", got)
		}
	})
}
