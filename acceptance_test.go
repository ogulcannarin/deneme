package product_test

import (
	"errors"
	"testing"

	"product"
)

func samePath(a, b []string) bool {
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

func TestNetwork(t *testing.T) {
	t.Run("NewNetwork bos bir ag dondurur: Cheapest(a,b) dugum olmadigi icin ErrUnknownNode verir", func(t *testing.T) {
		nw := product.NewNetwork()
		_, _, err := nw.Cheapest("a", "b")
		if !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("err = %v, want ErrUnknownNode", err)
		}
	})

	t.Run("AddRoad gecerli bir yol icin nil dondurur", func(t *testing.T) {
		nw := product.NewNetwork()
		if err := nw.AddRoad("a", "b", 3); err != nil {
			t.Errorf("AddRoad(a,b,3) err = %v, want nil", err)
		}
	})

	t.Run("AddRoad negatif maliyette (-1) ErrNegativeCost dondurur", func(t *testing.T) {
		nw := product.NewNetwork()
		err := nw.AddRoad("a", "b", -1)
		if !errors.Is(err, product.ErrNegativeCost) {
			t.Errorf("err = %v, want ErrNegativeCost", err)
		}
	})

	t.Run("AddRoad maliyet 0 iken kabul edilir ve nil dondurur", func(t *testing.T) {
		nw := product.NewNetwork()
		if err := nw.AddRoad("a", "b", 0); err != nil {
			t.Errorf("AddRoad(a,b,0) err = %v, want nil", err)
		}
	})

	t.Run("Yol yonludur: a dan b ye yol varken b den a ya Cheapest ErrNoRoute verir", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 1)
		_, _, err := nw.Cheapest("b", "a")
		if !errors.Is(err, product.ErrNoRoute) {
			t.Errorf("err = %v, want ErrNoRoute", err)
		}
	})

	t.Run("AddRoad un iki ucu bilinen dugum olur: a-b 4 eklenince Cheapest(a,b) hatasiz 4 ve [a b] dondurur", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 4)
		cost, path, err := nw.Cheapest("a", "b")
		if err != nil {
			t.Fatalf("err = %v, want nil", err)
		}
		if cost != 4 {
			t.Errorf("cost = %d, want 4", cost)
		}
		if !samePath(path, []string{"a", "b"}) {
			t.Errorf("path = %v, want [a b]", path)
		}
	})
}

func TestCheapest(t *testing.T) {
	t.Run("Toplam maliyet ve yol dugum adlarinin dilimi olarak doner: a-b 2, b-c 3 icin (5, [a b c])", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 2)
		nw.AddRoad("b", "c", 3)
		cost, path, err := nw.Cheapest("a", "c")
		if err != nil {
			t.Fatalf("err = %v, want nil", err)
		}
		if cost != 5 {
			t.Errorf("cost = %d, want 5", cost)
		}
		if !samePath(path, []string{"a", "b", "c"}) {
			t.Errorf("path = %v, want [a b c]", path)
		}
	})

	t.Run("Dusuk toplam maliyet tercih edilir: a-c 10 yerine a-b-c toplam 2 ise (2, [a b c])", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "c", 10)
		nw.AddRoad("a", "b", 1)
		nw.AddRoad("b", "c", 1)
		cost, path, err := nw.Cheapest("a", "c")
		if err != nil {
			t.Fatalf("err = %v, want nil", err)
		}
		if cost != 2 {
			t.Errorf("cost = %d, want 2", cost)
		}
		if !samePath(path, []string{"a", "b", "c"}) {
			t.Errorf("path = %v, want [a b c]", path)
		}
	})

	t.Run("Ayni yol tekrar eklenirse en kucuk maliyet gecerlidir: 5, 2, 7 eklenince Cheapest 2 verir", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 5)
		nw.AddRoad("a", "b", 2)
		nw.AddRoad("a", "b", 7)
		cost, _, err := nw.Cheapest("a", "b")
		if err != nil {
			t.Fatalf("err = %v, want nil", err)
		}
		if cost != 2 {
			t.Errorf("cost = %d, want 2", cost)
		}
	})

	t.Run("Ayni yol once 2 sonra 5 eklenirse yine en kucuk maliyet 2 gecerlidir", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 2)
		nw.AddRoad("a", "b", 5)
		cost, _, err := nw.Cheapest("a", "b")
		if err != nil {
			t.Fatalf("err = %v, want nil", err)
		}
		if cost != 2 {
			t.Errorf("cost = %d, want 2", cost)
		}
	})

	t.Run("Esit maliyette daha az duraklı yol secilir: a-c 2 dogrudan, a-b-c toplam 2 ise [a c]", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 1)
		nw.AddRoad("b", "c", 1)
		nw.AddRoad("a", "c", 2)
		cost, path, err := nw.Cheapest("a", "c")
		if err != nil {
			t.Fatalf("err = %v, want nil", err)
		}
		if cost != 2 {
			t.Errorf("cost = %d, want 2", cost)
		}
		if !samePath(path, []string{"a", "c"}) {
			t.Errorf("path = %v, want [a c]", path)
		}
	})

	t.Run("Esit maliyet ve durak sayisinda sozluk sirasinda kucuk yol secilir: [a b d], [a c d] yerine", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "c", 1)
		nw.AddRoad("c", "d", 1)
		nw.AddRoad("a", "b", 1)
		nw.AddRoad("b", "d", 1)
		cost, path, err := nw.Cheapest("a", "d")
		if err != nil {
			t.Fatalf("err = %v, want nil", err)
		}
		if cost != 2 {
			t.Errorf("cost = %d, want 2", cost)
		}
		if !samePath(path, []string{"a", "b", "d"}) {
			t.Errorf("path = %v, want [a b d]", path)
		}
	})

	t.Run("Sifir maliyetli yollarda toplam 0 ve yol [a b c] doner", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 0)
		nw.AddRoad("b", "c", 0)
		cost, path, err := nw.Cheapest("a", "c")
		if err != nil {
			t.Fatalf("err = %v, want nil", err)
		}
		if cost != 0 {
			t.Errorf("cost = %d, want 0", cost)
		}
		if !samePath(path, []string{"a", "b", "c"}) {
			t.Errorf("path = %v, want [a b c]", path)
		}
	})

	t.Run("Bilinmeyen baslangic dugumu ErrUnknownNode verir", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 1)
		_, _, err := nw.Cheapest("x", "b")
		if !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("err = %v, want ErrUnknownNode", err)
		}
	})

	t.Run("Bilinmeyen hedef dugumu ErrUnknownNode verir", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 1)
		_, _, err := nw.Cheapest("a", "x")
		if !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("err = %v, want ErrUnknownNode", err)
		}
	})

	t.Run("Ulasilamayan hedef ErrNoRoute verir", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 1)
		nw.AddRoad("c", "d", 1)
		_, _, err := nw.Cheapest("a", "d")
		if !errors.Is(err, product.ErrNoRoute) {
			t.Errorf("err = %v, want ErrNoRoute", err)
		}
	})

	t.Run("from esit to ve dugum agda varsa (0, [a], nil) doner", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 3)
		cost, path, err := nw.Cheapest("a", "a")
		if err != nil {
			t.Fatalf("err = %v, want nil", err)
		}
		if cost != 0 {
			t.Errorf("cost = %d, want 0", cost)
		}
		if !samePath(path, []string{"a"}) {
			t.Errorf("path = %v, want [a]", path)
		}
	})

	t.Run("from esit to ve dugum agda yoksa ErrUnknownNode verir", func(t *testing.T) {
		nw := product.NewNetwork()
		nw.AddRoad("a", "b", 3)
		_, _, err := nw.Cheapest("x", "x")
		if !errors.Is(err, product.ErrUnknownNode) {
			t.Errorf("err = %v, want ErrUnknownNode", err)
		}
	})
}
