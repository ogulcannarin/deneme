package product_test

import (
	"errors"
	"fmt"
	"testing"

	"product"
)

func must(t *testing.T, err error) {
	t.Helper()
	if err != nil {
		t.Fatalf("beklenmeyen hata: %v", err)
	}
}

func expectErr(t *testing.T, err, want error) {
	t.Helper()
	if !errors.Is(err, want) {
		t.Fatalf("hata %v, beklenen %v", err, want)
	}
}

func eqMap(a, b map[string]int) bool {
	if len(a) != len(b) {
		return false
	}
	for k, v := range a {
		if w, ok := b[k]; !ok || w != v {
			return false
		}
	}
	return true
}

func expectMap(t *testing.T, got, want map[string]int) {
	t.Helper()
	if !eqMap(got, want) {
		t.Fatalf("sonuc %v, beklenen %v", got, want)
	}
}

func expectInt(t *testing.T, got, want int) {
	t.Helper()
	if got != want {
		t.Fatalf("sonuc %d, beklenen %d", got, want)
	}
}

// setup: vida(2), levha(5), boru(3) ham parca; masa = levha*4 + vida*8; sehpa = masa*1 + boru*2.
func setup(t *testing.T) *product.Catalog {
	t.Helper()
	c := product.NewCatalog()
	must(t, c.AddRaw("vida", 2))
	must(t, c.AddRaw("levha", 5))
	must(t, c.AddRaw("boru", 3))
	must(t, c.AddAssembly("masa", map[string]int{"levha": 4, "vida": 8}))
	must(t, c.AddAssembly("sehpa", map[string]int{"masa": 1, "boru": 2}))
	return c
}

func TestCatalog(t *testing.T) {
	t.Run("NewCatalog ile olusan bos katalogun Names sonucu bos", func(t *testing.T) {
		c := product.NewCatalog()
		if n := len(c.Names()); n != 0 {
			t.Fatalf("Names uzunlugu %d, beklenen 0", n)
		}
	})

	t.Run("AddRaw tanimlanan ham parcayi Names listesine ekler", func(t *testing.T) {
		c := product.NewCatalog()
		must(t, c.AddRaw("vida", 2))
		got := c.Names()
		if len(got) != 1 || got[0] != "vida" {
			t.Fatalf("Names %v, beklenen [vida]", got)
		}
	})

	t.Run("AddRaw birim maliyet 0 iken kabul edilir", func(t *testing.T) {
		c := product.NewCatalog()
		must(t, c.AddRaw("bedava", 0))
		got, err := product.TotalCost(c, "bedava", 1)
		must(t, err)
		expectInt(t, got, 0)
	})

	t.Run("AddRaw bos ada ErrInvalid dondurur", func(t *testing.T) {
		c := product.NewCatalog()
		expectErr(t, c.AddRaw("", 1), product.ErrInvalid)
	})

	t.Run("AddRaw zaten tanimli ada ErrInvalid dondurur", func(t *testing.T) {
		c := setup(t)
		expectErr(t, c.AddRaw("vida", 9), product.ErrInvalid)
	})

	t.Run("AddRaw negatif birim maliyete ErrInvalid dondurur", func(t *testing.T) {
		c := product.NewCatalog()
		expectErr(t, c.AddRaw("vida", -1), product.ErrInvalid)
	})

	t.Run("AddAssembly adet 0 olan bilesene ErrInvalid dondurur", func(t *testing.T) {
		c := setup(t)
		expectErr(t, c.AddAssembly("yeni", map[string]int{"vida": 0}), product.ErrInvalid)
	})

	t.Run("AddAssembly adet 1 olan bileseni kabul eder", func(t *testing.T) {
		c := setup(t)
		must(t, c.AddAssembly("yeni", map[string]int{"vida": 1}))
		got, err := product.RawNeeds(c, "yeni", 1)
		must(t, err)
		expectMap(t, got, map[string]int{"vida": 1})
	})

	t.Run("AddAssembly bos bilesen haritasina ErrInvalid dondurur", func(t *testing.T) {
		c := setup(t)
		expectErr(t, c.AddAssembly("yeni", map[string]int{}), product.ErrInvalid)
	})

	t.Run("AddAssembly bos ada ErrInvalid dondurur", func(t *testing.T) {
		c := setup(t)
		expectErr(t, c.AddAssembly("", map[string]int{"vida": 1}), product.ErrInvalid)
	})

	t.Run("AddAssembly zaten tanimli ada ErrInvalid dondurur", func(t *testing.T) {
		c := setup(t)
		expectErr(t, c.AddAssembly("masa", map[string]int{"vida": 1}), product.ErrInvalid)
	})

	t.Run("AddAssembly tanimsiz bileseni kabul eder ve sonra tanimlanan parca ile calisir", func(t *testing.T) {
		c := product.NewCatalog()
		must(t, c.AddAssembly("x", map[string]int{"yay": 3}))
		must(t, c.AddRaw("yay", 1))
		got, err := product.RawNeeds(c, "x", 2)
		must(t, err)
		expectMap(t, got, map[string]int{"yay": 6})
	})

	t.Run("AddAssembly kendisini bileşen olarak iceren tanima ErrCycle dondurur", func(t *testing.T) {
		c := setup(t)
		expectErr(t, c.AddAssembly("x", map[string]int{"x": 1}), product.ErrCycle)
	})

	t.Run("AddAssembly dolayli dongu olusturan tanima ErrCycle dondurur", func(t *testing.T) {
		c := product.NewCatalog()
		must(t, c.AddRaw("r", 1))
		must(t, c.AddAssembly("a", map[string]int{"b": 1}))
		must(t, c.AddAssembly("b", map[string]int{"c": 1}))
		expectErr(t, c.AddAssembly("c", map[string]int{"a": 1}), product.ErrCycle)
	})

	t.Run("Basarisiz AddAssembly katalogu degistirmez", func(t *testing.T) {
		c := setup(t)
		expectErr(t, c.AddAssembly("x", map[string]int{"x": 1}), product.ErrCycle)
		for _, n := range c.Names() {
			if n == "x" {
				t.Fatalf("basarisiz eklemeden sonra x tanimli gorunuyor")
			}
		}
		must(t, c.AddAssembly("x", map[string]int{"vida": 1}))
	})

	t.Run("Basarisiz AddRaw katalogu degistirmez", func(t *testing.T) {
		c := setup(t)
		before := len(c.Names())
		expectErr(t, c.AddRaw("", 1), product.ErrInvalid)
		expectErr(t, c.AddRaw("levha", 9), product.ErrInvalid)
		if after := len(c.Names()); after != before {
			t.Fatalf("Names uzunlugu %d, beklenen %d", after, before)
		}
		got, err := product.TotalCost(c, "levha", 1)
		must(t, err)
		expectInt(t, got, 5)
	})

	t.Run("AddAssembly verilen bilesen haritasini kopyalar", func(t *testing.T) {
		c := product.NewCatalog()
		must(t, c.AddRaw("vida", 2))
		m := map[string]int{"vida": 2}
		must(t, c.AddAssembly("x", m))
		m["vida"] = 100
		got, err := product.RawNeeds(c, "x", 1)
		must(t, err)
		expectMap(t, got, map[string]int{"vida": 2})
	})

	t.Run("Names tum ham parca ve montajlari alfabetik sirayla dondurur", func(t *testing.T) {
		c := product.NewCatalog()
		must(t, c.AddRaw("c", 1))
		must(t, c.AddAssembly("a", map[string]int{"c": 1}))
		must(t, c.AddRaw("b", 1))
		got := c.Names()
		want := []string{"a", "b", "c"}
		if len(got) != len(want) {
			t.Fatalf("Names %v, beklenen %v", got, want)
		}
		for i := range want {
			if got[i] != want[i] {
				t.Fatalf("Names %v, beklenen %v", got, want)
			}
		}
	})
}

func TestPlanning(t *testing.T) {
	t.Run("RawNeeds ham parca icin {ad: qty} dondurur", func(t *testing.T) {
		c := setup(t)
		got, err := product.RawNeeds(c, "vida", 3)
		must(t, err)
		expectMap(t, got, map[string]int{"vida": 3})
	})

	t.Run("RawNeeds montaj adedini bilesenlerle carpar", func(t *testing.T) {
		c := setup(t)
		got, err := product.RawNeeds(c, "masa", 2)
		must(t, err)
		expectMap(t, got, map[string]int{"levha": 8, "vida": 16})
	})

	t.Run("RawNeeds ic ice montajlari toplam ham parcaya acar", func(t *testing.T) {
		c := setup(t)
		got, err := product.RawNeeds(c, "sehpa", 3)
		must(t, err)
		expectMap(t, got, map[string]int{"levha": 12, "vida": 24, "boru": 6})
	})

	t.Run("RawNeeds ayni alt montaj birden fazla yoldan gelirse miktarlari toplar", func(t *testing.T) {
		c := setup(t)
		must(t, c.AddAssembly("ikili", map[string]int{"masa": 2, "vida": 1}))
		got, err := product.RawNeeds(c, "ikili", 1)
		must(t, err)
		expectMap(t, got, map[string]int{"levha": 8, "vida": 17})
	})

	t.Run("RawNeeds qty 0 ve negatif qty icin ErrInvalid dondurur, tanimsiz ad olsa bile", func(t *testing.T) {
		c := setup(t)
		_, err := product.RawNeeds(c, "masa", 0)
		expectErr(t, err, product.ErrInvalid)
		_, err = product.RawNeeds(c, "masa", -1)
		expectErr(t, err, product.ErrInvalid)
		_, err = product.RawNeeds(c, "nope", 0)
		expectErr(t, err, product.ErrInvalid)
	})

	t.Run("RawNeeds tanimsiz ad icin ErrUnknownPart dondurur", func(t *testing.T) {
		c := setup(t)
		_, err := product.RawNeeds(c, "yok", 1)
		expectErr(t, err, product.ErrUnknownPart)
	})

	t.Run("RawNeeds icerideki tanimsiz parca icin ErrUnknownPart dondurur", func(t *testing.T) {
		c := setup(t)
		must(t, c.AddAssembly("x", map[string]int{"yok": 1}))
		_, err := product.RawNeeds(c, "x", 1)
		expectErr(t, err, product.ErrUnknownPart)
	})

	t.Run("TotalCost montaj icin ham parca miktarlarinin maliyet toplamini dondurur", func(t *testing.T) {
		c := setup(t)
		got, err := product.TotalCost(c, "masa", 2)
		must(t, err)
		expectInt(t, got, 72)
	})

	t.Run("TotalCost ic ice montaj ve ham parca icin dogru maliyeti dondurur", func(t *testing.T) {
		c := setup(t)
		got, err := product.TotalCost(c, "sehpa", 3)
		must(t, err)
		expectInt(t, got, 126)
		got, err = product.TotalCost(c, "vida", 3)
		must(t, err)
		expectInt(t, got, 6)
	})

	t.Run("TotalCost qty 0 icin ErrInvalid, tanimsiz ad icin ErrUnknownPart dondurur", func(t *testing.T) {
		c := setup(t)
		_, err := product.TotalCost(c, "masa", 0)
		expectErr(t, err, product.ErrInvalid)
		_, err = product.TotalCost(c, "yok", 1)
		expectErr(t, err, product.ErrUnknownPart)
	})

	t.Run("Shortage yalnizca eksik ham parcalari dondurur", func(t *testing.T) {
		c := setup(t)
		got, err := product.Shortage(c, "masa", 2, map[string]int{"levha": 5, "vida": 10})
		must(t, err)
		expectMap(t, got, map[string]int{"levha": 3, "vida": 6})
	})

	t.Run("Shortage tam karsilanan parcalari sonuca koymaz", func(t *testing.T) {
		c := setup(t)
		got, err := product.Shortage(c, "masa", 2, map[string]int{"levha": 8, "vida": 16})
		must(t, err)
		expectMap(t, got, map[string]int{})
	})

	t.Run("Shortage kendi adindaki stogu hesaba katmaz", func(t *testing.T) {
		c := setup(t)
		got, err := product.Shortage(c, "masa", 2, map[string]int{"masa": 5})
		must(t, err)
		expectMap(t, got, map[string]int{"levha": 8, "vida": 16})
	})

	t.Run("Shortage hazir alt montaji once kullanir, sadece kalanini uretir", func(t *testing.T) {
		c := setup(t)
		got, err := product.Shortage(c, "sehpa", 1, map[string]int{"masa": 1})
		must(t, err)
		expectMap(t, got, map[string]int{"boru": 2})
		got, err = product.Shortage(c, "sehpa", 1, map[string]int{"masa": 1, "boru": 2})
		must(t, err)
		expectMap(t, got, map[string]int{})
	})

	t.Run("Shortage yetersiz hazir alt montajdan kalan kismi uretir", func(t *testing.T) {
		c := setup(t)
		got, err := product.Shortage(c, "sehpa", 2, map[string]int{"masa": 1})
		must(t, err)
		expectMap(t, got, map[string]int{"levha": 4, "vida": 8, "boru": 4})
	})

	t.Run("Shortage ham parca adi icin ErrInvalid, qty 0 icin ErrInvalid, tanimsiz ad icin ErrUnknownPart dondurur", func(t *testing.T) {
		c := setup(t)
		_, err := product.Shortage(c, "vida", 1, map[string]int{})
		expectErr(t, err, product.ErrInvalid)
		_, err = product.Shortage(c, "masa", 0, map[string]int{})
		expectErr(t, err, product.ErrInvalid)
		_, err = product.Shortage(c, "yok", 1, map[string]int{})
		expectErr(t, err, product.ErrUnknownPart)
	})

	t.Run("Shortage verilen stok haritasini degistirmez", func(t *testing.T) {
		c := setup(t)
		stock := map[string]int{"levha": 5, "masa": 1}
		_, err := product.Shortage(c, "sehpa", 2, stock)
		must(t, err)
		if !eqMap(stock, map[string]int{"levha": 5, "masa": 1}) {
			t.Fatalf("stok degisti: %v", stock)
		}
	})

	t.Run("MaxBuildable stokla yapilabilecek en fazla adedi dondurur", func(t *testing.T) {
		c := setup(t)
		got, err := product.MaxBuildable(c, "masa", map[string]int{"levha": 9, "vida": 17})
		must(t, err)
		expectInt(t, got, 2)
	})

	t.Run("MaxBuildable tam stok siniri kadar adedi kabul eder ve bir fazlasini kabul etmez", func(t *testing.T) {
		c := setup(t)
		got, err := product.MaxBuildable(c, "masa", map[string]int{"levha": 8, "vida": 16})
		must(t, err)
		expectInt(t, got, 2)
		got, err = product.MaxBuildable(c, "masa", map[string]int{"levha": 8, "vida": 15})
		must(t, err)
		expectInt(t, got, 1)
	})

	t.Run("MaxBuildable bos veya nil stokla 0 dondurur", func(t *testing.T) {
		c := setup(t)
		got, err := product.MaxBuildable(c, "masa", map[string]int{})
		must(t, err)
		expectInt(t, got, 0)
		got, err = product.MaxBuildable(c, "masa", nil)
		must(t, err)
		expectInt(t, got, 0)
	})

	t.Run("MaxBuildable hazir alt montajlari once kullanir", func(t *testing.T) {
		c := setup(t)
		got, err := product.MaxBuildable(c, "sehpa", map[string]int{"masa": 1, "boru": 10, "levha": 4, "vida": 8})
		must(t, err)
		expectInt(t, got, 2)
	})

	t.Run("MaxBuildable kendi adindaki stogu saymaz", func(t *testing.T) {
		c := setup(t)
		got, err := product.MaxBuildable(c, "sehpa", map[string]int{"sehpa": 5})
		must(t, err)
		expectInt(t, got, 0)
	})

	t.Run("MaxBuildable ham parca icin ErrInvalid, tanimsiz ad icin ErrUnknownPart dondurur", func(t *testing.T) {
		c := setup(t)
		_, err := product.MaxBuildable(c, "boru", map[string]int{})
		expectErr(t, err, product.ErrInvalid)
		_, err = product.MaxBuildable(c, "yok", map[string]int{})
		expectErr(t, err, product.ErrUnknownPart)
	})

	t.Run("MaxBuildable verilen stok haritasini degistirmez", func(t *testing.T) {
		c := setup(t)
		stock := map[string]int{"levha": 9, "vida": 17}
		_, err := product.MaxBuildable(c, "masa", stock)
		must(t, err)
		if !eqMap(stock, map[string]int{"levha": 9, "vida": 17}) {
			t.Fatalf("stok degisti: %v", stock)
		}
	})

	t.Run("Derin 40 seviyeli paylasimli urun RawNeeds sonucunu aninda hesaplar", func(t *testing.T) {
		c := product.NewCatalog()
		must(t, c.AddRaw("A0", 1))
		must(t, c.AddRaw("B0", 1))
		for i := 1; i <= 40; i++ {
			prevA := fmt.Sprintf("A%d", i-1)
			prevB := fmt.Sprintf("B%d", i-1)
			must(t, c.AddAssembly(fmt.Sprintf("A%d", i), map[string]int{prevA: 1, prevB: 1}))
			must(t, c.AddAssembly(fmt.Sprintf("B%d", i), map[string]int{prevA: 1, prevB: 1}))
		}
		got, err := product.RawNeeds(c, "A40", 1)
		must(t, err)
		expectMap(t, got, map[string]int{"A0": 1 << 39, "B0": 1 << 39})
	})

	t.Run("Derin 40 seviyeli paylasimli urun MaxBuildable sonucunu aninda hesaplar", func(t *testing.T) {
		c := product.NewCatalog()
		must(t, c.AddRaw("A0", 1))
		must(t, c.AddRaw("B0", 1))
		for i := 1; i <= 40; i++ {
			prevA := fmt.Sprintf("A%d", i-1)
			prevB := fmt.Sprintf("B%d", i-1)
			must(t, c.AddAssembly(fmt.Sprintf("A%d", i), map[string]int{prevA: 1, prevB: 1}))
			must(t, c.AddAssembly(fmt.Sprintf("B%d", i), map[string]int{prevA: 1, prevB: 1}))
		}
		got, err := product.MaxBuildable(c, "A40", map[string]int{"A0": 1 << 39, "B0": 1 << 39})
		must(t, err)
		expectInt(t, got, 1)
		got, err = product.MaxBuildable(c, "A40", map[string]int{"A0": 1<<39 - 1, "B0": 1 << 39})
		must(t, err)
		expectInt(t, got, 0)
	})
}
