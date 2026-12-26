package product_test

import (
	"errors"
	"math"
	"testing"

	"product"
)

func yakinMi(a, b float64) bool {
	return math.Abs(a-b) <= 0.01
}

func kopya(s []product.Sube) []product.Sube {
	c := make([]product.Sube, len(s))
	copy(c, s)
	return c
}

func TestYakinSube(t *testing.T) {
	t.Run("Boş şube listesinde EnYakinSube product.ErrBosListe hatası döndürür", func(t *testing.T) {
		_, err := product.EnYakinSube(nil, 0, 0)
		if !errors.Is(err, product.ErrBosListe) {
			t.Errorf("boş liste hatası bekleniyordu, alınan: %v", err)
		}
	})

	t.Run("En yakın şubenin adı, verilen konuma en küçük kuş uçuşu uzaklığa sahip şube olarak döner", func(t *testing.T) {
		subeler := []product.Sube{
			{Ad: "Uzak", Enlem: 10, Boylam: 10},
			{Ad: "Yakin", Enlem: 0, Boylam: 1},
			{Ad: "Orta", Enlem: 5, Boylam: 5},
		}
		s, err := product.EnYakinSube(subeler, 0, 0)
		if err != nil {
			t.Fatalf("hata beklenmiyordu: %v", err)
		}
		if s.Sube.Ad != "Yakin" {
			t.Errorf("en yakın şube Yakin olmalı, alınan: %q", s.Sube.Ad)
		}
	})

	t.Run("En yakın şubenin Mesafe alanı konumdan o şubeye kuş uçuşu uzaklığıdır (km)", func(t *testing.T) {
		subeler := []product.Sube{{Ad: "Yakin", Enlem: 0, Boylam: 1}}
		s, err := product.EnYakinSube(subeler, 0, 0)
		if err != nil {
			t.Fatalf("hata beklenmiyordu: %v", err)
		}
		if !yakinMi(s.Mesafe, 111.195) {
			t.Errorf("mesafe yaklaşık 111.195 km olmalı, alınan: %v", s.Mesafe)
		}
		if !yakinMi(s.Mesafe, product.Uzaklik(0, 0, 0, 1)) {
			t.Errorf("mesafe Uzaklik ile aynı olmalı, alınan: %v", s.Mesafe)
		}
	})

	t.Run("Tek şubeli listede o şube döner", func(t *testing.T) {
		subeler := []product.Sube{{Ad: "Tek", Enlem: 41, Boylam: 29}}
		s, err := product.EnYakinSube(subeler, 40, 28)
		if err != nil {
			t.Fatalf("hata beklenmiyordu: %v", err)
		}
		if s.Sube.Ad != "Tek" {
			t.Errorf("şube Tek olmalı, alınan: %q", s.Sube.Ad)
		}
	})

	t.Run("EnYakinSube girdi listesini değiştirmez", func(t *testing.T) {
		subeler := []product.Sube{
			{Ad: "A", Enlem: 10, Boylam: 10},
			{Ad: "B", Enlem: 0, Boylam: 1},
		}
		once := kopya(subeler)
		_, _ = product.EnYakinSube(subeler, 0, 0)
		for i := range subeler {
			if subeler[i] != once[i] {
				t.Errorf("girdi değişti, indeks %d: %v", i, subeler[i])
			}
		}
	})
}

func TestUzaklik(t *testing.T) {
	t.Run("Uzaklik iki noktanın kuş uçuşu uzaklığını km cinsinden verir", func(t *testing.T) {
		if d := product.Uzaklik(0, 0, 0, 1); !yakinMi(d, 111.195) {
			t.Errorf("(0,0)-(0,1) yaklaşık 111.195 km olmalı, alınan: %v", d)
		}
		if d := product.Uzaklik(0, 0, 1, 0); !yakinMi(d, 111.195) {
			t.Errorf("(0,0)-(1,0) yaklaşık 111.195 km olmalı, alınan: %v", d)
		}
		if d := product.Uzaklik(0, 0, 0, 180); math.Abs(d-20015.087) > 0.05 {
			t.Errorf("(0,0)-(0,180) yaklaşık 20015.087 km olmalı, alınan: %v", d)
		}
		if d := product.Uzaklik(41, 29, 41, 29); math.Abs(d) > 1e-9 {
			t.Errorf("aynı nokta için uzaklık 0 olmalı, alınan: %v", d)
		}
	})

	t.Run("Uzaklik sıra bağımsızdır: iki nokta yer değiştirince sonuç aynıdır", func(t *testing.T) {
		a := product.Uzaklik(41.0, 29.0, 39.9, 32.8)
		b := product.Uzaklik(39.9, 32.8, 41.0, 29.0)
		if math.Abs(a-b) > 1e-9 {
			t.Errorf("uzaklik simetrik olmalı: %v ile %v", a, b)
		}
	})
}

func TestSubelerMenzilde(t *testing.T) {
	t.Run("Yarıçap içindeki bütün şubeler döner ve dışarıdakiler dönmez", func(t *testing.T) {
		subeler := []product.Sube{
			{Ad: "A", Enlem: 0, Boylam: 1},
			{Ad: "B", Enlem: 0, Boylam: 2},
			{Ad: "C", Enlem: 0, Boylam: 5},
		}
		sonuc := product.SubelerMenzilde(subeler, 0, 0, 250)
		if len(sonuc) != 2 || sonuc[0].Sube.Ad != "A" || sonuc[1].Sube.Ad != "B" {
			t.Errorf("A ve B dönmeli, alınan: %v", sonuc)
		}
	})

	t.Run("Mesafesi tam yarıçapa eşit olan şube dahil edilir", func(t *testing.T) {
		d := product.Uzaklik(0, 0, 0, 1)
		subeler := []product.Sube{
			{Ad: "A", Enlem: 0, Boylam: 1},
			{Ad: "B", Enlem: 0, Boylam: 3},
		}
		sonuc := product.SubelerMenzilde(subeler, 0, 0, d)
		if len(sonuc) != 1 || sonuc[0].Sube.Ad != "A" {
			t.Errorf("yarıçap tam A mesafesine eşitken A dönmeli, alınan: %v", sonuc)
		}
	})

	t.Run("Mesafesi yarıçapın hemen üstünde olan şube dahil edilmez", func(t *testing.T) {
		d := product.Uzaklik(0, 0, 0, 1)
		subeler := []product.Sube{{Ad: "A", Enlem: 0, Boylam: 1}}
		sonuc := product.SubelerMenzilde(subeler, 0, 0, d-0.001)
		if len(sonuc) != 0 {
			t.Errorf("yarıçap A mesafesinin altındayken boş dönmeli, alınan: %v", sonuc)
		}
	})

	t.Run("Sonuçlar en yakından en uzağa sıralanır", func(t *testing.T) {
		subeler := []product.Sube{
			{Ad: "Uc", Enlem: 0, Boylam: 3},
			{Ad: "Bir", Enlem: 0, Boylam: 1},
			{Ad: "Iki", Enlem: 0, Boylam: 2},
		}
		sonuc := product.SubelerMenzilde(subeler, 0, 0, 500)
		if len(sonuc) != 3 {
			t.Fatalf("3 şube dönmeli, alınan: %d", len(sonuc))
		}
		if sonuc[0].Sube.Ad != "Bir" || sonuc[1].Sube.Ad != "Iki" || sonuc[2].Sube.Ad != "Uc" {
			t.Errorf("sıra Bir, Iki, Uc olmalı, alınan: %v", sonuc)
		}
	})

	t.Run("Hiçbir şube yarıçap içinde değilse boş dilim döner", func(t *testing.T) {
		subeler := []product.Sube{{Ad: "Uzak", Enlem: 10, Boylam: 10}}
		sonuc := product.SubelerMenzilde(subeler, 0, 0, 5)
		if len(sonuc) != 0 {
			t.Errorf("boş dilim bekleniyordu, alınan: %v", sonuc)
		}
	})

	t.Run("Her sonuç şubeyi ve konumdan uzaklığını taşır", func(t *testing.T) {
		subeler := []product.Sube{{Ad: "A", Enlem: 0, Boylam: 2}}
		sonuc := product.SubelerMenzilde(subeler, 0, 0, 300)
		if len(sonuc) != 1 {
			t.Fatalf("1 sonuç bekleniyordu, alınan: %d", len(sonuc))
		}
		if sonuc[0].Sube.Ad != "A" || !yakinMi(sonuc[0].Mesafe, product.Uzaklik(0, 0, 0, 2)) {
			t.Errorf("sonuç A ve 2 derecenin mesafesi olmalı, alınan: %v", sonuc[0])
		}
	})

	t.Run("SubelerMenzilde girdi listesini değiştirmez", func(t *testing.T) {
		subeler := []product.Sube{
			{Ad: "Uc", Enlem: 0, Boylam: 3},
			{Ad: "Bir", Enlem: 0, Boylam: 1},
		}
		once := kopya(subeler)
		_ = product.SubelerMenzilde(subeler, 0, 0, 500)
		for i := range subeler {
			if subeler[i] != once[i] {
				t.Errorf("girdi değişti, indeks %d: %v", i, subeler[i])
			}
		}
	})
}
