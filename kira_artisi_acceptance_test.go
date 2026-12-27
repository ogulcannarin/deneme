package product_test

import (
	"errors"
	"math"
	"testing"

	"product"
)

var rates3 = []float64{20, 15, 10}

func near(a, b float64) bool {
	return math.Abs(a-b) < 1e-9
}

func wantRent(t *testing.T, got float64, err error, want float64) {
	t.Helper()
	if err != nil {
		t.Fatalf("beklenmeyen hata: %v", err)
	}
	if !near(got, want) {
		t.Fatalf("kira %v; beklenen %v", got, want)
	}
}

func wantNotEnoughRates(t *testing.T, err error) {
	t.Helper()
	if !errors.Is(err, product.ErrNotEnoughRates) {
		t.Fatalf("ErrNotEnoughRates bekleniyordu; alınan: %v", err)
	}
}

func TestRentInMonth(t *testing.T) {
	t.Run("Sözleşme ayında kira başlangıç kirasına eşittir", func(t *testing.T) {
		got, err := product.RentInMonth(1000, 2024, 3, rates3, 2024, 3)
		wantRent(t, got, err, 1000)
	})
	t.Run("Sözleşme ayından önceki ayda (bir ay kala) artış yoktur", func(t *testing.T) {
		got, err := product.RentInMonth(1000, 2024, 3, rates3, 2025, 2)
		wantRent(t, got, err, 1000)
	})
	t.Run("Sözleşme ayında bir yıl sonra kira ilk oranla artar: 1000 kira, %20 ile 1200 olur", func(t *testing.T) {
		got, err := product.RentInMonth(1000, 2024, 3, rates3, 2025, 3)
		wantRent(t, got, err, 1200)
	})
	t.Run("Oran yüzde olarak alınır: 25 değeri %25 artış demektir, 1000 kira 1250 olur", func(t *testing.T) {
		got, err := product.RentInMonth(1000, 2024, 3, []float64{25}, 2025, 3)
		wantRent(t, got, err, 1250)
	})
	t.Run("Artışlar bileşiktir: ikinci yılın kirası birinci yılın kirasına ikinci oranın uygulanmasıyla bulunur (1200 * 1.15 = 1380)", func(t *testing.T) {
		got, err := product.RentInMonth(1000, 2024, 3, rates3, 2026, 3)
		wantRent(t, got, err, 1380)
	})
	t.Run("Üç tam yıl sonra kira üç oranın bileşik sonucudur (1380 * 1.10 = 1518)", func(t *testing.T) {
		got, err := product.RentInMonth(1000, 2024, 3, rates3, 2027, 3)
		wantRent(t, got, err, 1518)
	})
	t.Run("İki artış arasındaki aylarda kira önceki yılın kirasında kalır (2026-02 için 1200)", func(t *testing.T) {
		got, err := product.RentInMonth(1000, 2024, 3, rates3, 2026, 2)
		wantRent(t, got, err, 1200)
	})
	t.Run("Tam yıl sayısı iki iken üçüncü oran uygulanmaz (2027-02 için 1380)", func(t *testing.T) {
		got, err := product.RentInMonth(1000, 2024, 3, rates3, 2027, 2)
		wantRent(t, got, err, 1380)
	})
	t.Run("Sıfır oranlı artış kirayı değiştirmez", func(t *testing.T) {
		got, err := product.RentInMonth(1000, 2024, 3, []float64{0}, 2025, 3)
		wantRent(t, got, err, 1000)
	})
	t.Run("Kira kuruşa yuvarlanmaz: 1001 kira %0.125 artışla 1002.25125 olur", func(t *testing.T) {
		got, err := product.RentInMonth(1001, 2024, 3, []float64{0.125}, 2025, 3)
		wantRent(t, got, err, 1002.25125)
	})
	t.Run("Hiç oran verilmediğinde ilk sözleşme yılı içinde kira başlangıç kirasıdır", func(t *testing.T) {
		got, err := product.RentInMonth(1000, 2024, 3, nil, 2025, 2)
		wantRent(t, got, err, 1000)
	})
	t.Run("Bir tam yıl geçmiş ama hiç oran verilmemişse ErrNotEnoughRates döner", func(t *testing.T) {
		_, err := product.RentInMonth(1000, 2024, 3, nil, 2025, 3)
		wantNotEnoughRates(t, err)
	})
	t.Run("Örnek: oranlar [20, 15, 10], sözleşme 2024-03 iken 2028-06 (5. yıl) için ErrNotEnoughRates döner", func(t *testing.T) {
		_, err := product.RentInMonth(1000, 2024, 3, rates3, 2028, 6)
		wantNotEnoughRates(t, err)
	})
	t.Run("Üç oranın kapsadığı son ay 2028-02 hesaplanır (1518 döner)", func(t *testing.T) {
		got, err := product.RentInMonth(1000, 2024, 3, rates3, 2028, 2)
		wantRent(t, got, err, 1518)
	})
	t.Run("Üç oranın kapsamadığı ilk ay 2028-03 için ErrNotEnoughRates döner", func(t *testing.T) {
		_, err := product.RentInMonth(1000, 2024, 3, rates3, 2028, 3)
		wantNotEnoughRates(t, err)
	})
}

func TestTotalPaid(t *testing.T) {
	t.Run("Başlangıç ve bitiş aynı ay olduğunda yalnız o ayın kirası döner", func(t *testing.T) {
		got, err := product.TotalPaid(1000, 2024, 3, rates3, 2024, 3, 2024, 3)
		wantRent(t, got, err, 1000)
	})
	t.Run("İki uç ay da dahildir: 2024-03 ile 2025-02 arası 12 ay * 1000 = 12000", func(t *testing.T) {
		got, err := product.TotalPaid(1000, 2024, 3, rates3, 2024, 3, 2025, 2)
		wantRent(t, got, err, 12000)
	})
	t.Run("2024-03 ile 2025-03 arası 13 ay: 12 * 1000 + 1200 = 13200", func(t *testing.T) {
		got, err := product.TotalPaid(1000, 2024, 3, rates3, 2024, 3, 2025, 3)
		wantRent(t, got, err, 13200)
	})
	t.Run("Toplam aylık kiraların tam toplamıdır, aylık kira kuruşa yuvarlanmaz: 2025-03 ve 2025-04 için 2 * 1002.25125 = 2004.5025", func(t *testing.T) {
		got, err := product.TotalPaid(1001, 2024, 3, []float64{0.125}, 2025, 3, 2025, 4)
		wantRent(t, got, err, 2004.5025)
	})
	t.Run("Oranların yettiği aralıkta toplam hata vermeden hesaplanır: 2024-03 ile 2027-02 arası 42960", func(t *testing.T) {
		got, err := product.TotalPaid(1000, 2024, 3, rates3, 2024, 3, 2027, 2)
		wantRent(t, got, err, 42960)
	})
	t.Run("2024-03 ile 2027-03 arası 44478 döner (42960 + 1518)", func(t *testing.T) {
		got, err := product.TotalPaid(1000, 2024, 3, rates3, 2024, 3, 2027, 3)
		wantRent(t, got, err, 44478)
	})
	t.Run("Aralık oran sayısının kapsamadığı bir aya ulaşırsa ErrNotEnoughRates döner", func(t *testing.T) {
		_, err := product.TotalPaid(1000, 2024, 3, rates3, 2024, 3, 2028, 6)
		wantNotEnoughRates(t, err)
	})
}
