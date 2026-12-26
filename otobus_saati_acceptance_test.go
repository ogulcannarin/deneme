package product_test

import (
	"errors"
	"testing"

	"product"
)

func TestNextBus(t *testing.T) {
	t.Run("şimdiden sonraki ilk kalkış seçilir ve dakika farkı verilir", func(t *testing.T) {
		dep, min, err := product.NextBus([]string{"08:00", "07:00", "09:30"}, "07:30")
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if dep != "08:00" || min != 30 {
			t.Errorf("got (%q, %d), want (\"08:00\", 30)", dep, min)
		}
	})

	t.Run("kalkış listesi sırasız olsa da en erken sonraki saat seçilir", func(t *testing.T) {
		dep, min, err := product.NextBus([]string{"18:00", "09:15", "12:00"}, "10:00")
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if dep != "12:00" || min != 120 {
			t.Errorf("got (%q, %d), want (\"12:00\", 120)", dep, min)
		}
	})

	t.Run("tam o anki saatteki kalkış atlanır ve bir sonraki kalkış seçilir", func(t *testing.T) {
		dep, min, err := product.NextBus([]string{"07:30", "07:45"}, "07:30")
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if dep != "07:45" || min != 15 {
			t.Errorf("got (%q, %d), want (\"07:45\", 15)", dep, min)
		}
	})

	t.Run("bugün kalkış yoksa ertesi günün ilk otobüsü ve gece yarısını aşan dakika sayımı döner", func(t *testing.T) {
		dep, min, err := product.NextBus([]string{"06:00", "08:00"}, "08:01")
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if dep != "06:00" || min != 1319 {
			t.Errorf("got (%q, %d), want (\"06:00\", 1319)", dep, min)
		}
	})

	t.Run("şimdi ile tek kalkış aynı saatteyse ertesi günün aynı saatteki kalkışı 1440 dakika sonra döner", func(t *testing.T) {
		dep, min, err := product.NextBus([]string{"07:30"}, "07:30")
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if dep != "07:30" || min != 1440 {
			t.Errorf("got (%q, %d), want (\"07:30\", 1440)", dep, min)
		}
	})

	t.Run("gece yarısını aşan durumda dakika sayımı doğrudur (23:05 den 00:10 a 65 dakika)", func(t *testing.T) {
		dep, min, err := product.NextBus([]string{"00:10"}, "23:05")
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if dep != "00:10" || min != 65 {
			t.Errorf("got (%q, %d), want (\"00:10\", 65)", dep, min)
		}
	})

	t.Run("gece yarısına 1 dakika kala 00:00 kalkışı 1 dakika sonra döner", func(t *testing.T) {
		dep, min, err := product.NextBus([]string{"00:00"}, "23:59")
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if dep != "00:00" || min != 1 {
			t.Errorf("got (%q, %d), want (\"00:00\", 1)", dep, min)
		}
	})

	t.Run("şimdi 00:00 iken 00:00 atlanır ve 00:01 kalkışı 1 dakika sonra seçilir", func(t *testing.T) {
		dep, min, err := product.NextBus([]string{"00:00", "00:01"}, "00:00")
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if dep != "00:01" || min != 1 {
			t.Errorf("got (%q, %d), want (\"00:01\", 1)", dep, min)
		}
	})

	t.Run("23:59 kalkışı 24 saat biçiminde geçerli kabul edilir ve 1 dakika sonra döner", func(t *testing.T) {
		dep, min, err := product.NextBus([]string{"23:59"}, "23:58")
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if dep != "23:59" || min != 1 {
			t.Errorf("got (%q, %d), want (\"23:59\", 1)", dep, min)
		}
	})

	t.Run("boş kalkış listesi ErrInvalid hatası verir ve kalkış dönmez", func(t *testing.T) {
		dep, _, err := product.NextBus([]string{}, "07:30")
		if !errors.Is(err, product.ErrInvalid) {
			t.Fatalf("err = %v, want ErrInvalid", err)
		}
		if dep != "" {
			t.Errorf("departure = %q, want empty", dep)
		}
	})

	t.Run("HH:MM biçiminde olmayan kalkış saati ErrInvalid hatası verir ve kalkış dönmez", func(t *testing.T) {
		bad := []string{"7:30", "24:00", "12:60", "1230", "ab:cd", ""}
		for _, b := range bad {
			dep, _, err := product.NextBus([]string{"08:00", b}, "07:00")
			if !errors.Is(err, product.ErrInvalid) {
				t.Errorf("departure %q: err = %v, want ErrInvalid", b, err)
			}
			if dep != "" {
				t.Errorf("departure %q: got departure %q, want empty", b, dep)
			}
		}
	})

	t.Run("HH:MM biçiminde olmayan şimdi saati ErrInvalid hatası verir ve kalkış dönmez", func(t *testing.T) {
		bad := []string{"7:30", "24:00", "07:60", "0730"}
		for _, b := range bad {
			dep, _, err := product.NextBus([]string{"08:00"}, b)
			if !errors.Is(err, product.ErrInvalid) {
				t.Errorf("now %q: err = %v, want ErrInvalid", b, err)
			}
			if dep != "" {
				t.Errorf("now %q: got departure %q, want empty", b, dep)
			}
		}
	})

	t.Run("00:00 ve 23:59 sınır saatleri HH:MM olarak geçerlidir", func(t *testing.T) {
		dep, min, err := product.NextBus([]string{"23:59", "00:00"}, "00:00")
		if err != nil {
			t.Fatalf("beklenmeyen hata: %v", err)
		}
		if dep != "23:59" || min != 1439 {
			t.Errorf("got (%q, %d), want (\"23:59\", 1439)", dep, min)
		}
	})
}
