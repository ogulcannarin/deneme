package product_test

import (
	"errors"
	"testing"

	"product"
)

func mustAdd(t *testing.T, start string, n int, hol []string) string {
	t.Helper()
	got, err := product.AddBusinessDays(start, n, hol)
	if err != nil {
		t.Fatalf("AddBusinessDays(%q, %d) returned error: %v", start, n, err)
	}
	return got
}

func mustBetween(t *testing.T, start, end string, hol []string) int {
	t.Helper()
	got, err := product.BusinessDaysBetween(start, end, hol)
	if err != nil {
		t.Fatalf("BusinessDaysBetween(%q, %q) returned error: %v", start, end, err)
	}
	return got
}

func wantDate(t *testing.T, start string, n int, hol []string, want string) {
	t.Helper()
	if got := mustAdd(t, start, n, hol); got != want {
		t.Errorf("AddBusinessDays(%q, %d) = %q, want %q", start, n, got, want)
	}
}

func wantCount(t *testing.T, start, end string, hol []string, want int) {
	t.Helper()
	if got := mustBetween(t, start, end, hol); got != want {
		t.Errorf("BusinessDaysBetween(%q, %q) = %d, want %d", start, end, got, want)
	}
}

func TestAddBusinessDays(t *testing.T) {
	t.Run("Cuma tarihinden 1 iş günü sonra Pazartesi gelir: 2024-01-05 + 1 = 2024-01-08", func(t *testing.T) {
		wantDate(t, "2024-01-05", 1, nil, "2024-01-08")
	})
	t.Run("Çarşamba tarihinden 1 iş günü sonra Perşembe gelir: 2024-01-03 + 1 = 2024-01-04", func(t *testing.T) {
		wantDate(t, "2024-01-03", 1, nil, "2024-01-04")
	})
	t.Run("Hafta sonu atlanır: 2024-01-04 + 5 iş günü = 2024-01-11", func(t *testing.T) {
		wantDate(t, "2024-01-04", 5, nil, "2024-01-11")
	})
	t.Run("Pazartesi tarihinden 5 iş günü sonra Pazartesi gelir: 2024-01-01 + 5 = 2024-01-08", func(t *testing.T) {
		wantDate(t, "2024-01-01", 5, nil, "2024-01-08")
	})
	t.Run("Tatil günü iş günü sayılmaz: 2024-01-03 + 1, tatil 2024-01-04 ise 2024-01-05", func(t *testing.T) {
		wantDate(t, "2024-01-03", 1, []string{"2024-01-04"}, "2024-01-05")
	})
	t.Run("Hafta sonuna denk gelen tatil sonucu değiştirmez: 2024-01-04 + 1, tatil 2024-01-06 ise 2024-01-05", func(t *testing.T) {
		wantDate(t, "2024-01-04", 1, []string{"2024-01-06"}, "2024-01-05")
	})
	t.Run("Hafta sonu ile birleşen tatiller atlanır: 2024-01-05 + 1, tatil 2024-01-08 ise 2024-01-09", func(t *testing.T) {
		wantDate(t, "2024-01-05", 1, []string{"2024-01-08"}, "2024-01-09")
	})
	t.Run("Art arda tatiller atlanır: 2024-01-02 + 2, tatiller 2024-01-03 ve 2024-01-04 ise 2024-01-08", func(t *testing.T) {
		wantDate(t, "2024-01-02", 2, []string{"2024-01-03", "2024-01-04"}, "2024-01-08")
	})
	t.Run("Yıl sonunu geçer ve tatil verilmemişse 1 Ocak iş günüdür: 2023-12-29 + 1 = 2024-01-01", func(t *testing.T) {
		wantDate(t, "2023-12-29", 1, nil, "2024-01-01")
	})
	t.Run("Artık yıl Şubat 29'u sayar: 2024-02-28 + 2 = 2024-03-01", func(t *testing.T) {
		wantDate(t, "2024-02-28", 2, nil, "2024-03-01")
	})
	t.Run("Artık olmayan yılda Şubat 28'den sonraki iş günü 1 Mart'tır: 2023-02-28 + 1 = 2023-03-01", func(t *testing.T) {
		wantDate(t, "2023-02-28", 1, nil, "2023-03-01")
	})
	t.Run("Geçersiz başlangıç tarihi (2024-1-5) ErrInvalidDate hatası verir", func(t *testing.T) {
		_, err := product.AddBusinessDays("2024-1-5", 1, nil)
		if !errors.Is(err, product.ErrInvalidDate) {
			t.Errorf("err = %v, want ErrInvalidDate", err)
		}
	})
	t.Run("Geçersiz ay (2024-13-01) ErrInvalidDate hatası verir", func(t *testing.T) {
		_, err := product.AddBusinessDays("2024-13-01", 1, nil)
		if !errors.Is(err, product.ErrInvalidDate) {
			t.Errorf("err = %v, want ErrInvalidDate", err)
		}
	})
	t.Run("Geçersiz tatil tarihi (bad) ErrInvalidDate hatası verir", func(t *testing.T) {
		_, err := product.AddBusinessDays("2024-01-05", 1, []string{"bad"})
		if !errors.Is(err, product.ErrInvalidDate) {
			t.Errorf("err = %v, want ErrInvalidDate", err)
		}
	})
	t.Run("Takvimde olmayan gün (2024-02-30) ErrInvalidDate hatası verir", func(t *testing.T) {
		_, err := product.AddBusinessDays("2024-02-30", 1, nil)
		if !errors.Is(err, product.ErrInvalidDate) {
			t.Errorf("err = %v, want ErrInvalidDate", err)
		}
	})
}

func TestBusinessDaysBetween(t *testing.T) {
	t.Run("Başlangıç hariç, bitiş dahil: 2024-01-03 ile 2024-01-04 arası 1 iş günüdür", func(t *testing.T) {
		wantCount(t, "2024-01-03", "2024-01-04", nil, 1)
	})
	t.Run("Cumartesi ve Pazar sayılmaz: 2024-01-05 ile 2024-01-08 arası 1 iş günüdür", func(t *testing.T) {
		wantCount(t, "2024-01-05", "2024-01-08", nil, 1)
	})
	t.Run("2024-01-01 ile 2024-01-07 arası 4 iş günüdür", func(t *testing.T) {
		wantCount(t, "2024-01-01", "2024-01-07", nil, 4)
	})
	t.Run("Aynı tarih arasında 0 iş günüdür", func(t *testing.T) {
		wantCount(t, "2024-01-03", "2024-01-03", nil, 0)
	})
	t.Run("Tatil bitişten önce ise sayılmaz: 2024-01-01 ile 2024-01-07 arası, tatil 2024-01-03 ile 3 iş günüdür", func(t *testing.T) {
		wantCount(t, "2024-01-01", "2024-01-07", []string{"2024-01-03"}, 3)
	})
	t.Run("Bitiş günü tatilse sayılmaz: 2024-01-01 ile 2024-01-05 arası, tatil 2024-01-05 ile 3 iş günüdür", func(t *testing.T) {
		wantCount(t, "2024-01-01", "2024-01-05", []string{"2024-01-05"}, 3)
	})
	t.Run("2024 yılının tamamı (2024-01-01 hariç, 2024-12-31 dahil) 261 iş günüdür", func(t *testing.T) {
		wantCount(t, "2024-01-01", "2024-12-31", nil, 261)
	})
	t.Run("Geçersiz bitiş tarihi (2024-01-5) ErrInvalidDate hatası verir", func(t *testing.T) {
		_, err := product.BusinessDaysBetween("2024-01-01", "2024-01-5", nil)
		if !errors.Is(err, product.ErrInvalidDate) {
			t.Errorf("err = %v, want ErrInvalidDate", err)
		}
	})
	t.Run("Geçersiz tatil tarihi (2024-02-30) ErrInvalidDate hatası verir", func(t *testing.T) {
		_, err := product.BusinessDaysBetween("2024-01-01", "2024-01-05", []string{"2024-02-30"})
		if !errors.Is(err, product.ErrInvalidDate) {
			t.Errorf("err = %v, want ErrInvalidDate", err)
		}
	})
	t.Run("Tatilli AddBusinessDays sonucu BusinessDaysBetween ile geri ölçülür: n=1..10 için değer n'dir", func(t *testing.T) {
		hol := []string{"2024-01-04", "2024-01-15"}
		for n := 1; n <= 10; n++ {
			end := mustAdd(t, "2024-01-02", n, hol)
			wantCount(t, "2024-01-02", end, hol, n)
		}
	})
}
