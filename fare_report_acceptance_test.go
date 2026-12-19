package product_test

import (
	"errors"
	"testing"

	"product"
)

type tp struct {
	s string
	m int
}

func zones3(t *testing.T, daily int) *product.Zones {
	t.Helper()
	z, err := product.NewZones(map[string]int{"a": 1, "b": 3, "c": 1, "m": 2},
		product.Tariff{Base: 100, PerZone: 50, DailyCap: daily})
	if err != nil {
		t.Fatalf("NewZones: %v", err)
	}
	return z
}

func tapAll(t *testing.T, l *product.Log, card string, taps ...tp) {
	t.Helper()
	for _, x := range taps {
		if err := l.Tap(card, x.s, x.m); err != nil {
			t.Fatalf("Tap(%q, %q, %d): %v", card, x.s, x.m, err)
		}
	}
}

func report(t *testing.T, z *product.Zones, l *product.Log, card string) ([]product.Line, int) {
	t.Helper()
	lines, total, err := product.Report(z, l, card)
	if err != nil {
		t.Fatalf("Report: %v", err)
	}
	return lines, total
}

func checkReport(t *testing.T, lines []product.Line, total, wantTotal int, want ...int) {
	t.Helper()
	if len(lines) != len(want) {
		t.Fatalf("got %d lines, want %d", len(lines), len(want))
	}
	for i, w := range want {
		if lines[i].Charged != w {
			t.Errorf("line %d charged %d, want %d", i, lines[i].Charged, w)
		}
	}
	if total != wantTotal {
		t.Errorf("total %d, want %d", total, wantTotal)
	}
}

func TestZones(t *testing.T) {
	t.Run("boş istasyon haritası ErrTariff döndürür", func(t *testing.T) {
		_, err := product.NewZones(map[string]int{}, product.Tariff{Base: 100, PerZone: 50, DailyCap: 1000})
		if !errors.Is(err, product.ErrTariff) {
			t.Errorf("got %v, want ErrTariff", err)
		}
	})
	t.Run("Base 0 ErrTariff döndürür", func(t *testing.T) {
		_, err := product.NewZones(map[string]int{"a": 1}, product.Tariff{Base: 0, PerZone: 50, DailyCap: 1000})
		if !errors.Is(err, product.ErrTariff) {
			t.Errorf("got %v, want ErrTariff", err)
		}
	})
	t.Run("Base 1 kabul edilir", func(t *testing.T) {
		z, err := product.NewZones(map[string]int{"a": 1, "b": 3}, product.Tariff{Base: 1, PerZone: 0, DailyCap: 1000})
		if err != nil {
			t.Fatalf("NewZones: %v", err)
		}
		if f, err := z.Fare("a", "b"); err != nil || f != 1 {
			t.Errorf("Fare = %d, %v; want 1, nil", f, err)
		}
	})
	t.Run("DailyCap 0 ErrTariff döndürür", func(t *testing.T) {
		_, err := product.NewZones(map[string]int{"a": 1}, product.Tariff{Base: 100, PerZone: 50, DailyCap: 0})
		if !errors.Is(err, product.ErrTariff) {
			t.Errorf("got %v, want ErrTariff", err)
		}
	})
	t.Run("DailyCap 1 kabul edilir", func(t *testing.T) {
		_, err := product.NewZones(map[string]int{"a": 1}, product.Tariff{Base: 100, PerZone: 50, DailyCap: 1})
		if err != nil {
			t.Errorf("NewZones: %v, want nil", err)
		}
	})
	t.Run("PerZone -1 ErrTariff döndürür", func(t *testing.T) {
		_, err := product.NewZones(map[string]int{"a": 1}, product.Tariff{Base: 100, PerZone: -1, DailyCap: 1000})
		if !errors.Is(err, product.ErrTariff) {
			t.Errorf("got %v, want ErrTariff", err)
		}
	})
	t.Run("PerZone 0 kabul edilir ve her ücret Base olur", func(t *testing.T) {
		z, err := product.NewZones(map[string]int{"a": 1, "b": 3}, product.Tariff{Base: 100, PerZone: 0, DailyCap: 1000})
		if err != nil {
			t.Fatalf("NewZones: %v", err)
		}
		if f, err := z.Fare("a", "b"); err != nil || f != 100 {
			t.Errorf("Fare = %d, %v; want 100, nil", f, err)
		}
	})
	t.Run("aynı bölgedeki istasyonlar arası ücret Base'dir", func(t *testing.T) {
		z := zones3(t, 1000)
		if f, err := z.Fare("a", "c"); err != nil || f != 100 {
			t.Errorf("Fare(a,c) = %d, %v; want 100, nil", f, err)
		}
	})
	t.Run("farklı bölgeler arası ücret Base + PerZone × bölge farkıdır", func(t *testing.T) {
		z := zones3(t, 1000)
		if f, err := z.Fare("a", "b"); err != nil || f != 200 {
			t.Errorf("Fare(a,b) = %d, %v; want 200, nil", f, err)
		}
	})
	t.Run("ücret yön değiştirince aynıdır", func(t *testing.T) {
		z := zones3(t, 1000)
		if f, err := z.Fare("b", "a"); err != nil || f != 200 {
			t.Errorf("Fare(b,a) = %d, %v; want 200, nil", f, err)
		}
	})
	t.Run("aynı istasyon içi ücret Base'dir", func(t *testing.T) {
		z := zones3(t, 1000)
		if f, err := z.Fare("a", "a"); err != nil || f != 100 {
			t.Errorf("Fare(a,a) = %d, %v; want 100, nil", f, err)
		}
	})
	t.Run("bilinmeyen başlangıç istasyonu ErrStation döndürür", func(t *testing.T) {
		z := zones3(t, 1000)
		_, err := z.Fare("x", "a")
		if !errors.Is(err, product.ErrStation) {
			t.Errorf("got %v, want ErrStation", err)
		}
	})
	t.Run("bilinmeyen varış istasyonu ErrStation döndürür", func(t *testing.T) {
		z := zones3(t, 1000)
		_, err := z.Fare("a", "x")
		if !errors.Is(err, product.ErrStation) {
			t.Errorf("got %v, want ErrStation", err)
		}
	})
	t.Run("MaxFare en uç bölgeler arası en yüksek ücrettir", func(t *testing.T) {
		z := zones3(t, 1000)
		if m := z.MaxFare(); m != 200 {
			t.Errorf("MaxFare = %d, want 200", m)
		}
	})
	t.Run("tüm istasyonlar tek bölgedeyse MaxFare Base'dir", func(t *testing.T) {
		z, err := product.NewZones(map[string]int{"a": 4, "c": 4}, product.Tariff{Base: 100, PerZone: 50, DailyCap: 1000})
		if err != nil {
			t.Fatalf("NewZones: %v", err)
		}
		if m := z.MaxFare(); m != 100 {
			t.Errorf("MaxFare = %d, want 100", m)
		}
	})
}

func TestLog(t *testing.T) {
	t.Run("sıfır değerli Log constructor olmadan kullanılır", func(t *testing.T) {
		var l product.Log
		if err := l.Tap("k", "a", 0); err != nil {
			t.Errorf("Tap: %v, want nil", err)
		}
	})
	t.Run("ilk okutma binittir ve yarım yolculuk olarak görünür", func(t *testing.T) {
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 5})
		rides := l.Rides("k")
		if len(rides) != 1 {
			t.Fatalf("got %d rides, want 1", len(rides))
		}
		r := rides[0]
		if r.From != "a" || r.To != "" || r.Start != 5 || r.End != -1 {
			t.Errorf("ride = %+v, want From a, To empty, Start 5, End -1", r)
		}
	})
	t.Run("ikinci okutma inistir ve yolculuğu tamamlar", func(t *testing.T) {
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 5}, tp{"b", 15})
		rides := l.Rides("k")
		if len(rides) != 1 {
			t.Fatalf("got %d rides, want 1", len(rides))
		}
		r := rides[0]
		if r.From != "a" || r.To != "b" || r.Start != 5 || r.End != 15 {
			t.Errorf("ride = %+v, want a to b, Start 5, End 15", r)
		}
	})
	t.Run("okutmalar binis ve inis sırasıyla devam eder", func(t *testing.T) {
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 10}, tp{"c", 20}, tp{"d", 30})
		rides := l.Rides("k")
		if len(rides) != 2 {
			t.Fatalf("got %d rides, want 2", len(rides))
		}
		if rides[0].From != "a" || rides[0].To != "b" || rides[1].From != "c" || rides[1].To != "d" {
			t.Errorf("rides = %+v, want a-b then c-d", rides)
		}
	})
	t.Run("dakikası önceki okutmadan küçük olan okutma ErrOrder döndürür ve kaydedilmez", func(t *testing.T) {
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 10})
		err := l.Tap("k", "b", 9)
		if !errors.Is(err, product.ErrOrder) {
			t.Fatalf("got %v, want ErrOrder", err)
		}
		tapAll(t, &l, "k", tp{"b", 11})
		rides := l.Rides("k")
		if len(rides) != 1 || rides[0].From != "a" || rides[0].To != "b" || rides[0].End != 11 {
			t.Errorf("rides = %+v, want one ride a to b ending 11", rides)
		}
	})
	t.Run("dakikası önceki okutmayla aynı olan okutma kabul edilir", func(t *testing.T) {
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 10})
		if err := l.Tap("k", "b", 10); err != nil {
			t.Fatalf("Tap: %v, want nil", err)
		}
		rides := l.Rides("k")
		if len(rides) != 1 || rides[0].End != 10 || rides[0].To != "b" {
			t.Errorf("rides = %+v, want one completed ride ending 10", rides)
		}
	})
	t.Run("inis binisten tam 180 dakika sonra ise yolculuk tamamlanır", func(t *testing.T) {
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 180})
		rides := l.Rides("k")
		if len(rides) != 1 || rides[0].To != "b" || rides[0].End != 180 {
			t.Errorf("rides = %+v, want one completed ride ending 180", rides)
		}
	})
	t.Run("inis binisten 181 dakika sonra ise biniş yarım kalır ve okutma yeni binistir", func(t *testing.T) {
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 181})
		rides := l.Rides("k")
		if len(rides) != 2 {
			t.Fatalf("got %d rides, want 2: %+v", len(rides), rides)
		}
		if rides[0].From != "a" || rides[0].To != "" || rides[0].End != -1 {
			t.Errorf("first ride = %+v, want incomplete a ride", rides[0])
		}
		if rides[1].From != "b" || rides[1].Start != 181 || rides[1].To != "" || rides[1].End != -1 {
			t.Errorf("second ride = %+v, want open ride from b starting 181", rides[1])
		}
	})
	t.Run("gün sonunda açık kalan yolculuk To boş ve End -1 olur", func(t *testing.T) {
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 1400})
		rides := l.Rides("k")
		if len(rides) != 1 || rides[0].To != "" || rides[0].End != -1 {
			t.Errorf("rides = %+v, want one open ride with To empty and End -1", rides)
		}
	})
	t.Run("Rides yalnızca verilen kartın yolculuklarını döndürür", func(t *testing.T) {
		var l product.Log
		tapAll(t, &l, "k1", tp{"a", 0})
		tapAll(t, &l, "k2", tp{"c", 1}, tp{"m", 2})
		rides := l.Rides("k1")
		if len(rides) != 1 || rides[0].From != "a" {
			t.Errorf("rides = %+v, want one ride from a", rides)
		}
	})
	t.Run("bilinmeyen kart için Rides boş döner", func(t *testing.T) {
		var l product.Log
		tapAll(t, &l, "k1", tp{"a", 0})
		if rides := l.Rides("yok"); len(rides) != 0 {
			t.Errorf("got %d rides, want 0", len(rides))
		}
	})
	t.Run("farklı kartların okutma sırası birbirinden bağımsızdır", func(t *testing.T) {
		var l product.Log
		tapAll(t, &l, "k1", tp{"a", 10})
		if err := l.Tap("k2", "b", 5); err != nil {
			t.Errorf("Tap for other card: %v, want nil", err)
		}
	})
}

func TestReport(t *testing.T) {
	t.Run("örnek: 1 den 3 e 200, 10 dakika sonra 3 ten 1 e aktarmayla 100", func(t *testing.T) {
		z := zones3(t, 10000)
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 10}, tp{"b", 20}, tp{"a", 30})
		lines, total := report(t, z, &l, "k")
		checkReport(t, lines, total, 300, 200, 100)
	})
	t.Run("aktarma süresi tam 30 dakika ise indirim uygulanır", func(t *testing.T) {
		z := zones3(t, 10000)
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 10}, tp{"b", 40}, tp{"a", 50})
		lines, total := report(t, z, &l, "k")
		checkReport(t, lines, total, 300, 200, 100)
	})
	t.Run("aktarma süresi 31 dakika ise indirim uygulanmaz", func(t *testing.T) {
		z := zones3(t, 10000)
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 10}, tp{"b", 41}, tp{"a", 50})
		lines, total := report(t, z, &l, "k")
		checkReport(t, lines, total, 400, 200, 200)
	})
	t.Run("indirim alan yolculuktan sonra gelen yolculuk indirim almaz", func(t *testing.T) {
		z := zones3(t, 10000)
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 10}, tp{"b", 20}, tp{"a", 30}, tp{"a", 40}, tp{"b", 50})
		lines, total := report(t, z, &l, "k")
		checkReport(t, lines, total, 500, 200, 100, 200)
	})
	t.Run("önceki yolculuk yarım ise sonraki yolculuk indirim almaz", func(t *testing.T) {
		z := zones3(t, 10000)
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 200}, tp{"a", 205})
		lines, total := report(t, z, &l, "k")
		checkReport(t, lines, total, 400, 200, 200)
	})
	t.Run("yarım yolculuk MaxFare ile ücretlendirilir", func(t *testing.T) {
		z := zones3(t, 10000)
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0})
		lines, total := report(t, z, &l, "k")
		checkReport(t, lines, total, 200, 200)
	})
	t.Run("indirim alan yarım yolculuk MaxFare eksi Base ile ücretlendirilir", func(t *testing.T) {
		z := zones3(t, 10000)
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 10}, tp{"b", 20})
		lines, total := report(t, z, &l, "k")
		checkReport(t, lines, total, 300, 200, 100)
	})
	t.Run("günlük tavan aşılınca aşan kısım alınmaz", func(t *testing.T) {
		z := zones3(t, 250)
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 10}, tp{"b", 20}, tp{"a", 30})
		lines, total := report(t, z, &l, "k")
		checkReport(t, lines, total, 250, 200, 50)
	})
	t.Run("toplam tam günlük tavana eşitse kesinti yapılmaz", func(t *testing.T) {
		z := zones3(t, 300)
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 10}, tp{"b", 20}, tp{"a", 30})
		lines, total := report(t, z, &l, "k")
		checkReport(t, lines, total, 300, 200, 100)
	})
	t.Run("tavan doldktan sonraki yolculuk 0 ücretlenir ve satır olarak kalır", func(t *testing.T) {
		z := zones3(t, 200)
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 10}, tp{"b", 20}, tp{"a", 30})
		lines, total := report(t, z, &l, "k")
		checkReport(t, lines, total, 200, 200, 0)
	})
	t.Run("tamamlanmış yolculukta bilinmeyen varış istasyonu ErrStation döndürür", func(t *testing.T) {
		z, err := product.NewZones(map[string]int{"a": 1}, product.Tariff{Base: 100, PerZone: 50, DailyCap: 1000})
		if err != nil {
			t.Fatalf("NewZones: %v", err)
		}
		var l product.Log
		tapAll(t, &l, "k", tp{"a", 0}, tp{"b", 10})
		_, _, err = product.Report(z, &l, "k")
		if !errors.Is(err, product.ErrStation) {
			t.Errorf("got %v, want ErrStation", err)
		}
	})
	t.Run("bilinmeyen binis istasyonu ErrStation döndürür", func(t *testing.T) {
		z, err := product.NewZones(map[string]int{"b": 1}, product.Tariff{Base: 100, PerZone: 50, DailyCap: 1000})
		if err != nil {
			t.Fatalf("NewZones: %v", err)
		}
		var l product.Log
		tapAll(t, &l, "k", tp{"x", 0}, tp{"b", 10})
		_, _, err = product.Report(z, &l, "k")
		if !errors.Is(err, product.ErrStation) {
			t.Errorf("got %v, want ErrStation", err)
		}
	})
	t.Run("Report yalnızca verilen kartın yolculuklarını hesaplar", func(t *testing.T) {
		z := zones3(t, 10000)
		var l product.Log
		tapAll(t, &l, "k1", tp{"a", 0}, tp{"b", 10})
		tapAll(t, &l, "k2", tp{"c", 0}, tp{"m", 5})
		lines, total := report(t, z, &l, "k1")
		checkReport(t, lines, total, 200, 200)
	})
}
