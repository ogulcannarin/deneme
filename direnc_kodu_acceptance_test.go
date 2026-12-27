package product_test

import (
	"errors"
	"math"
	"testing"

	"product"
)

func near(a, b float64) bool {
	return math.Abs(a-b) <= 1e-9*math.Max(1, math.Abs(b))
}

func decodeOK(t *testing.T, bands ...string) product.Resistance {
	t.Helper()
	r, err := product.Decode(bands...)
	if err != nil {
		t.Fatalf("Decode(%q) hata verdi: %v", bands, err)
	}
	return r
}

var digitNames = []string{"siyah", "kahverengi", "kırmızı", "turuncu", "sarı", "yeşil", "mavi", "mor", "gri", "beyaz"}

func checkDigits(t *testing.T) {
	for a := 0; a <= 9; a++ {
		for b := 0; b <= 9; b++ {
			r := decodeOK(t, digitNames[a], digitNames[b], "siyah", "altın")
			want := float64(a*10 + b)
			if !near(r.Ohms, want) {
				t.Errorf("bands %s,%s: Ohms = %v, want %v", digitNames[a], digitNames[b], r.Ohms, want)
			}
		}
	}
}

func checkMultipliers(t *testing.T) {
	mults := []float64{1, 10, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9}
	for i, m := range mults {
		r := decodeOK(t, "kahverengi", "siyah", digitNames[i], "altın")
		if !near(r.Ohms, 10*m) {
			t.Errorf("multiplier %s: Ohms = %v, want %v", digitNames[i], r.Ohms, 10*m)
		}
	}
}

func checkTolerance(t *testing.T, color string, want float64) {
	r := decodeOK(t, "siyah", "siyah", "siyah", color)
	if !near(r.TolerancePercent, want) {
		t.Errorf("TolerancePercent = %v, want %v", r.TolerancePercent, want)
	}
}

func checkText(t *testing.T, want string, bands ...string) {
	r := decodeOK(t, bands...)
	if r.Text != want {
		t.Errorf("Text = %q, want %q", r.Text, want)
	}
}

func expectErr(t *testing.T, want error, bands ...string) {
	_, err := product.Decode(bands...)
	if !errors.Is(err, want) {
		t.Errorf("err = %v, want %v", err, want)
	}
}

func TestDecode(t *testing.T) {
	t.Run("dört bant (sarı, mor, kırmızı, altın) 4700 Ω verir", func(t *testing.T) {
		r := decodeOK(t, "sarı", "mor", "kırmızı", "altın")
		if !near(r.Ohms, 4700) {
			t.Errorf("Ohms = %v, want 4700", r.Ohms)
		}
	})
	t.Run("beş bant (kahverengi, siyah, siyah, kırmızı, kahverengi) 10000 Ω verir", func(t *testing.T) {
		r := decodeOK(t, "kahverengi", "siyah", "siyah", "kırmızı", "kahverengi")
		if !near(r.Ohms, 10000) {
			t.Errorf("Ohms = %v, want 10000", r.Ohms)
		}
	})
	t.Run("beş bantta üç basamak sırayla okunur (kırmızı, yeşil, mavi, siyah, kahverengi) 256 Ω verir", func(t *testing.T) {
		r := decodeOK(t, "kırmızı", "yeşil", "mavi", "siyah", "kahverengi")
		if !near(r.Ohms, 256) {
			t.Errorf("Ohms = %v, want 256", r.Ohms)
		}
	})
	t.Run("her basamak rengi 0 ile 9 arasındaki değeri verir (dört bant, çarpan siyah)", func(t *testing.T) {
		checkDigits(t)
	})
	t.Run("çarpan renkleri siyah=1, kahverengi=10 ... beyaz=10^9 olarak uygulanır", func(t *testing.T) {
		checkMultipliers(t)
	})
	t.Run("altın çarpanı 0,1 ve gümüş çarpanı 0,01 uygular", func(t *testing.T) {
		r := decodeOK(t, "siyah", "kahverengi", "altın", "altın")
		if !near(r.Ohms, 0.1) {
			t.Errorf("altın: Ohms = %v, want 0.1", r.Ohms)
		}
		r = decodeOK(t, "siyah", "kahverengi", "gümüş", "altın")
		if !near(r.Ohms, 0.01) {
			t.Errorf("gümüş: Ohms = %v, want 0.01", r.Ohms)
		}
	})
}

func TestText(t *testing.T) {
	t.Run("470 Ω, Ω birimi ile yazılır", func(t *testing.T) {
		checkText(t, "470 Ω", "sarı", "mor", "kahverengi", "altın")
	})
	t.Run("999 Ω, kΩ'e çevrilmez (beş bant)", func(t *testing.T) {
		checkText(t, "999 Ω", "beyaz", "beyaz", "beyaz", "siyah", "kahverengi")
	})
	t.Run("1000 Ω tam olarak 1 kΩ yazılır, sondaki sıfırlar yazılmaz", func(t *testing.T) {
		checkText(t, "1 kΩ", "kahverengi", "siyah", "kırmızı", "altın")
	})
	t.Run("4700 Ω 4,7 kΩ yazılır (virgüllü ondalık)", func(t *testing.T) {
		checkText(t, "4,7 kΩ", "sarı", "mor", "kırmızı", "altın")
	})
	t.Run("10000 Ω 10 kΩ yazılır (beş bant)", func(t *testing.T) {
		checkText(t, "10 kΩ", "kahverengi", "siyah", "siyah", "kırmızı", "kahverengi")
	})
	t.Run("2200000 Ω 2,2 MΩ yazılır", func(t *testing.T) {
		checkText(t, "2,2 MΩ", "kırmızı", "kırmızı", "yeşil", "altın")
	})
	t.Run("1000000 Ω tam olarak 1 MΩ yazılır", func(t *testing.T) {
		checkText(t, "1 MΩ", "kahverengi", "siyah", "yeşil", "altın")
	})
	t.Run("0,1 Ω virgüllü ondalıkla yazılır", func(t *testing.T) {
		checkText(t, "0,1 Ω", "siyah", "kahverengi", "altın", "altın")
	})
	t.Run("0,01 Ω virgüllü ondalıkla yazılır", func(t *testing.T) {
		checkText(t, "0,01 Ω", "siyah", "kahverengi", "gümüş", "altın")
	})
}

func TestTolerance(t *testing.T) {
	t.Run("tolerans rengi kahverengi yüzde 1 verir (dört bant)", func(t *testing.T) {
		checkTolerance(t, "kahverengi", 1)
	})
	t.Run("tolerans rengi kırmızı yüzde 2 verir (dört bant)", func(t *testing.T) {
		checkTolerance(t, "kırmızı", 2)
	})
	t.Run("tolerans rengi yeşil yüzde 0,5 verir (dört bant)", func(t *testing.T) {
		checkTolerance(t, "yeşil", 0.5)
	})
	t.Run("tolerans rengi mavi yüzde 0,25 verir (dört bant)", func(t *testing.T) {
		checkTolerance(t, "mavi", 0.25)
	})
	t.Run("tolerans rengi mor yüzde 0,1 verir (dört bant)", func(t *testing.T) {
		checkTolerance(t, "mor", 0.1)
	})
	t.Run("tolerans rengi gri yüzde 0,05 verir (dört bant)", func(t *testing.T) {
		checkTolerance(t, "gri", 0.05)
	})
	t.Run("tolerans rengi altın yüzde 5 verir (dört bant)", func(t *testing.T) {
		checkTolerance(t, "altın", 5)
	})
	t.Run("tolerans rengi gümüş yüzde 10 verir (dört bant)", func(t *testing.T) {
		checkTolerance(t, "gümüş", 10)
	})
	t.Run("beş bantta tolerans son bantan okunur (kahverengi yüzde 1)", func(t *testing.T) {
		r := decodeOK(t, "siyah", "siyah", "siyah", "siyah", "kahverengi")
		if !near(r.TolerancePercent, 1) {
			t.Errorf("TolerancePercent = %v, want 1", r.TolerancePercent)
		}
	})
}

func TestErrors(t *testing.T) {
	t.Run("üç bant ErrBandCount hatası verir", func(t *testing.T) {
		expectErr(t, product.ErrBandCount, "sarı", "mor", "kırmızı")
	})
	t.Run("altı bant ErrBandCount hatası verir", func(t *testing.T) {
		expectErr(t, product.ErrBandCount, "sarı", "mor", "kırmızı", "altın", "altın", "altın")
	})
	t.Run("hiç bant verilmezse ErrBandCount hatası verir", func(t *testing.T) {
		expectErr(t, product.ErrBandCount)
	})
	t.Run("bilinmeyen basamak rengi ErrUnknownColor hatası verir", func(t *testing.T) {
		expectErr(t, product.ErrUnknownColor, "pembe", "mor", "siyah", "altın")
	})
	t.Run("bilinmeyen çarpan rengi ErrUnknownColor hatası verir", func(t *testing.T) {
		expectErr(t, product.ErrUnknownColor, "sarı", "mor", "pembe", "altın")
	})
	t.Run("bilinmeyen tolerans rengi ErrUnknownColor hatası verir", func(t *testing.T) {
		expectErr(t, product.ErrUnknownColor, "sarı", "mor", "kırmızı", "pembe")
	})
	t.Run("İngilizce renk adı (red) kabul edilmez ve ErrUnknownColor hatası verir", func(t *testing.T) {
		expectErr(t, product.ErrUnknownColor, "yellow", "violet", "red", "gold")
	})
	t.Run("altın rengi basamak bandında ErrUnknownColor hatası verir", func(t *testing.T) {
		expectErr(t, product.ErrUnknownColor, "altın", "mor", "kırmızı", "altın")
	})
}
