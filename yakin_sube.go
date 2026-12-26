package product

import (
	"errors"
	"math"
	"sort"
)

// dunyaYaricapiKm, kuş uçuşu uzaklık hesabında kullanılan ortalama Dünya yarıçapıdır (km).
const dunyaYaricapiKm = 6371.0

// ErrBosListe, şube listesi boş olduğunda döner.
var ErrBosListe = errors.New("bos sube listesi")

// Sube, adı ve koordinatları olan bir şubedir.
type Sube struct {
	Ad     string
	Enlem  float64
	Boylam float64
}

// Sonuc, bir şubeyi ve verilen konumdan kuş uçuşu uzaklığını (km) taşır.
type Sonuc struct {
	Sube   Sube
	Mesafe float64
}

// Uzaklik, iki noktanın (derece cinsinden enlem/boylam) kuş uçuşu uzaklığını km cinsinden hesaplar (haversine).
func Uzaklik(enlem1, boylam1, enlem2, boylam2 float64) float64 {
	f1 := enlem1 * math.Pi / 180
	f2 := enlem2 * math.Pi / 180
	df := (enlem2 - enlem1) * math.Pi / 180
	dl := (boylam2 - boylam1) * math.Pi / 180

	a := math.Sin(df/2)*math.Sin(df/2) + math.Cos(f1)*math.Cos(f2)*math.Sin(dl/2)*math.Sin(dl/2)
	if a < 0 {
		a = 0
	}
	if a > 1 {
		a = 1
	}
	c := 2 * math.Atan2(math.Sqrt(a), math.Sqrt(1-a))
	return dunyaYaricapiKm * c
}

// EnYakinSube, verilen konuma en yakın şubeyi ve uzaklığını döner.
// Liste boşsa ErrBosListe döner. Girdi listesi değiştirilmez.
func EnYakinSube(subeler []Sube, enlem float64, boylam float64) (Sonuc, error) {
	if len(subeler) == 0 {
		return Sonuc{}, ErrBosListe
	}
	enIyi := Sonuc{Sube: subeler[0], Mesafe: Uzaklik(enlem, boylam, subeler[0].Enlem, subeler[0].Boylam)}
	for _, s := range subeler[1:] {
		d := Uzaklik(enlem, boylam, s.Enlem, s.Boylam)
		if d < enIyi.Mesafe {
			enIyi = Sonuc{Sube: s, Mesafe: d}
		}
	}
	return enIyi, nil
}

// SubelerMenzilde, yarıçap (km) içindeki bütün şubeleri en yakından en uzağa sıralı döner.
// Mesafesi tam yarıçapa eşit olan şube dahildir. Girdi listesi değiştirilmez.
func SubelerMenzilde(subeler []Sube, enlem float64, boylam float64, yaricap float64) []Sonuc {
	sonuclar := make([]Sonuc, 0)
	for _, s := range subeler {
		d := Uzaklik(enlem, boylam, s.Enlem, s.Boylam)
		if d <= yaricap {
			sonuclar = append(sonuclar, Sonuc{Sube: s, Mesafe: d})
		}
	}
	sort.SliceStable(sonuclar, func(i, j int) bool {
		return sonuclar[i].Mesafe < sonuclar[j].Mesafe
	})
	return sonuclar
}
