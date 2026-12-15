package product_test

import (
	"errors"
	"testing"

	"product"
)

func mustAdd(t *testing.T, n *product.Network, a, b string, c int) {
	t.Helper()
	if err := n.AddRoad(a, b, c); err != nil {
		t.Fatalf("AddRoad(%q, %q, %d) hata verdi: %v", a, b, c, err)
	}
}

func equalPath(a, b []string) bool {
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

func checkRoute(t *testing.T, n *product.Network, from, to string, wantCost int, wantPath []string) {
	t.Helper()
	cost, path, err := n.Cheapest(from, to)
	if err != nil {
		t.Fatalf("Cheapest(%q, %q) hata verdi: %v", from, to, err)
	}
	if cost != wantCost {
		t.Errorf("maliyet = %d, beklenen %d", cost, wantCost)
	}
	if !equalPath(path, wantPath) {
		t.Errorf("yol = %v, beklenen %v", path, wantPath)
	}
}

func TestWeightedRoute(t *testing.T) {
	t.Run("NewNetwork yeni bir ag dondurur; dugumu olmadigi icin Cheapest ErrUnknownNode verir", func(t *testing.T) {
		n := product.NewNetwork()
		if n == nil {
			t.Fatal("NewNetwork nil dondurdu")
		}
		_, _, err := n.Cheapest("a", "b")
		if !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("hata = %v, beklenen ErrUnknownNode", err)
		}
	})

	t.Run("AddRoad negatif maliyette ErrNegativeCost dondurur", func(t *testing.T) {
		n := product.NewNetwork()
		err := n.AddRoad("a", "b", -1)
		if !errors.Is(err, product.ErrNegativeCost) {
			t.Errorf("hata = %v, beklenen ErrNegativeCost", err)
		}
	})

	t.Run("AddRoad maliyet 0 kabul eder ve yol 0 maliyetle kullanilir", func(t *testing.T) {
		n := product.NewNetwork()
		if err := n.AddRoad("a", "b", 0); err != nil {
			t.Fatalf("AddRoad hata verdi: %v", err)
		}
		checkRoute(t, n, "a", "b", 0, []string{"a", "b"})
	})

	t.Run("Yol yonludur: a->b yolu icin Cheapest(b, a) ErrNoRoute verir", func(t *testing.T) {
		n := product.NewNetwork()
		mustAdd(t, n, "a", "b", 1)
		_, _, err := n.Cheapest("b", "a")
		if !errors.Is(err, product.ErrNoRoute) {
			t.Errorf("hata = %v, beklenen ErrNoRoute", err)
		}
	})

	t.Run("Ayni yol tekrar eklenirse en kucuk maliyet gecerli olur", func(t *testing.T) {
		n := product.NewNetwork()
		mustAdd(t, n, "a", "b", 5)
		mustAdd(t, n, "a", "b", 3)
		checkRoute(t, n, "a", "b", 3, []string{"a", "b"})
		mustAdd(t, n, "a", "b", 7)
		checkRoute(t, n, "a", "b", 3, []string{"a", "b"})
	})

	t.Run("Cheapest en dusuk toplam maliyeti ve o yolun dugum dizisini dondurur", func(t *testing.T) {
		n := product.NewNetwork()
		mustAdd(t, n, "a", "b", 1)
		mustAdd(t, n, "b", "c", 2)
		mustAdd(t, n, "a", "c", 5)
		checkRoute(t, n, "a", "c", 3, []string{"a", "b", "c"})
	})

	t.Run("Esit maliyette daha az duraklı (ara dugumu az) yol secilir", func(t *testing.T) {
		n := product.NewNetwork()
		mustAdd(t, n, "a", "b", 1)
		mustAdd(t, n, "b", "c", 1)
		mustAdd(t, n, "a", "c", 2)
		checkRoute(t, n, "a", "c", 2, []string{"a", "c"})
	})

	t.Run("Esit maliyet ve duraklamada sozluk sirasinda en kucuk yol secilir", func(t *testing.T) {
		n := product.NewNetwork()
		mustAdd(t, n, "a", "c", 1)
		mustAdd(t, n, "c", "d", 1)
		mustAdd(t, n, "a", "b", 1)
		mustAdd(t, n, "b", "d", 1)
		checkRoute(t, n, "a", "d", 2, []string{"a", "b", "d"})
	})

	t.Run("from dugumu yoksa Cheapest ErrUnknownNode dondurur", func(t *testing.T) {
		n := product.NewNetwork()
		mustAdd(t, n, "a", "b", 1)
		_, _, err := n.Cheapest("x", "b")
		if !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("hata = %v, beklenen ErrUnknownNode", err)
		}
	})

	t.Run("to dugumu yoksa Cheapest ErrUnknownNode dondurur", func(t *testing.T) {
		n := product.NewNetwork()
		mustAdd(t, n, "a", "b", 1)
		_, _, err := n.Cheapest("a", "x")
		if !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("hata = %v, beklenen ErrUnknownNode", err)
		}
	})

	t.Run("to dugumune ulasilamiyorsa Cheapest ErrNoRoute dondurur", func(t *testing.T) {
		n := product.NewNetwork()
		mustAdd(t, n, "a", "b", 1)
		mustAdd(t, n, "c", "d", 1)
		_, _, err := n.Cheapest("a", "d")
		if !errors.Is(err, product.ErrNoRoute) {
			t.Errorf("hata = %v, beklenen ErrNoRoute", err)
		}
	})

	t.Run("from esit to ise maliyet 0 ve yol []string{from} dondurur", func(t *testing.T) {
		n := product.NewNetwork()
		mustAdd(t, n, "a", "b", 1)
		checkRoute(t, n, "a", "a", 0, []string{"a"})
	})
}
