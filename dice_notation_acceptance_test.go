package product_test

import (
	"errors"
	"math"
	"testing"

	"product"
)

func parseOK(t *testing.T, expr string) *product.Dice {
	t.Helper()
	d, err := product.Parse(expr)
	if err != nil {
		t.Fatalf(`Parse(%s) hata verdi: %v`, expr, err)
	}
	return d
}

func wantSyntax(t *testing.T, expr string) {
	t.Helper()
	_, err := product.Parse(expr)
	if !errors.Is(err, product.ErrSyntax) {
		t.Errorf(`Parse(%s) hatasi ErrSyntax olmaliydi, alinan: %v`, expr, err)
	}
}

func wantLimit(t *testing.T, expr string) {
	t.Helper()
	_, err := product.Parse(expr)
	if !errors.Is(err, product.ErrLimit) {
		t.Errorf(`Parse(%s) hatasi ErrLimit olmaliydi, alinan: %v`, expr, err)
	}
}

func near(a, b float64) bool { return math.Abs(a-b) <= 1e-9 }

func intsEqual(a, b []int) bool {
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

type script struct {
	faces []int
	sides []int
	i     int
}

func (s *script) roll(sides int) int {
	s.sides = append(s.sides, sides)
	if s.i >= len(s.faces) {
		return 1
	}
	v := s.faces[s.i]
	s.i++
	return v
}

func wantString(t *testing.T, expr, want string) {
	t.Helper()
	got := parseOK(t, expr).String()
	if got != want {
		t.Errorf(`String(%s) = %s, %s bekleniyordu`, expr, got, want)
	}
}

func wantMinMax(t *testing.T, expr string, lo, hi int) {
	t.Helper()
	d := parseOK(t, expr)
	if got := d.Min(); got != lo {
		t.Errorf(`Min(%s) = %d, %d bekleniyordu`, expr, got, lo)
	}
	if got := d.Max(); got != hi {
		t.Errorf(`Max(%s) = %d, %d bekleniyordu`, expr, got, hi)
	}
}

func wantChance(t *testing.T, expr string, atLeast int, want float64) {
	t.Helper()
	got := parseOK(t, expr).Chance(atLeast)
	if !near(got, want) {
		t.Errorf(`Chance(%s, %d) = %v, %v bekleniyordu`, expr, atLeast, got, want)
	}
}

func TestParseKabul(t *testing.T) {
	t.Run(`5 sayı terimi geçerli bir ifadedir`, func(t *testing.T) {
		parseOK(t, `5`)
	})
	t.Run(`3d6 zar terimi geçerli bir ifadedir`, func(t *testing.T) {
		parseOK(t, `3d6`)
	})
	t.Run(`Zar adedi yazılmazsa 1 alınır: d20 geçerlidir ve String 1d20 verir`, func(t *testing.T) {
		wantString(t, `d20`, `1d20`)
	})
	t.Run(`d% ve d100 geçerlidir ve ikisi de 100 yüzlüdür`, func(t *testing.T) {
		wantMinMax(t, `d%`, 1, 100)
		wantMinMax(t, `d100`, 1, 100)
	})
	t.Run(`Büyük D harfi 3D6 için kabul edilir`, func(t *testing.T) {
		parseOK(t, `3D6`)
	})
	t.Run(`kh ve kl ile tutma ifadeleri geçerlidir`, func(t *testing.T) {
		parseOK(t, `2d6kh1`)
		parseOK(t, `2d6kl1`)
		parseOK(t, `4d6kh3`)
		parseOK(t, `3d6kl3`)
	})
	t.Run(`İlk terimin önündeki tek eksi kabul edilir`, func(t *testing.T) {
		parseOK(t, `-d20`)
	})
	t.Run(`İlk terimde + işareti ErrSyntax verir`, func(t *testing.T) {
		wantSyntax(t, `+2d6`)
	})
	t.Run(`Terimler arasında boşluk serbesttir`, func(t *testing.T) {
		parseOK(t, `2d6 + 3 - 1d4`)
	})
	t.Run(`Eksi ile terim arasında boşluk kabul edilir; baştaki ve sondaki boşluklar yok sayılır`, func(t *testing.T) {
		parseOK(t, `- 2d6`)
		parseOK(t, ` D% - 2d6kh1 `)
	})
	t.Run(`Terim içinde boşluk ErrSyntax verir`, func(t *testing.T) {
		wantSyntax(t, `2 d6`)
		wantSyntax(t, `2d 6`)
		wantSyntax(t, `1 0`)
		wantSyntax(t, `2d6 kh1`)
	})
	t.Run(`Tutulan sayı zar adediyle eşit olabilir: 2d6kh2 ve 3d6kl3 geçerlidir`, func(t *testing.T) {
		parseOK(t, `2d6kh2`)
		parseOK(t, `3d6kl3`)
	})
}

func TestParseHata(t *testing.T) {
	t.Run(`Boş ve yalnız boşluktan oluşan ifade ErrSyntax verir`, func(t *testing.T) {
		wantSyntax(t, ``)
		wantSyntax(t, `   `)
	})
	t.Run(`Yazım hataları ErrSyntax verir`, func(t *testing.T) {
		for _, e := range []string{`2x6`, `2d`, `d`, `2d6+`, `2d6++3`, `2d6+-3`, `--5`, `-`, `+2d6`, `2d6 d6`, `2d6*3`, `2d6KH1`, `2d6kx1`, `2d6kh`, `2d6k1`, `2d6kh1kh1`} {
			wantSyntax(t, e)
		}
	})
	t.Run(`Zar adedi 0 ErrSyntax verir`, func(t *testing.T) {
		wantSyntax(t, `0d6`)
		wantSyntax(t, `0d%`)
		wantSyntax(t, `0d6+1`)
	})
	t.Run(`Yüz sayısı 0 ErrSyntax verir`, func(t *testing.T) {
		wantSyntax(t, `2d0`)
		wantSyntax(t, `d0`)
		wantSyntax(t, `1d0-d6`)
	})
	t.Run(`Tutulan sayı 0 ise ErrSyntax verir`, func(t *testing.T) {
		wantSyntax(t, `2d6kh0`)
		wantSyntax(t, `2d6kl0`)
	})
	t.Run(`Tutulan sayı zar adedinden büyükse ErrSyntax verir`, func(t *testing.T) {
		wantSyntax(t, `2d6kh3`)
		wantSyntax(t, `2d6kl7`)
	})
	t.Run(`Sayı terimine tutma eklenemez ve ErrSyntax verir`, func(t *testing.T) {
		wantSyntax(t, `5kh1`)
	})
	t.Run(`Tutma harfleri yalnız küçük harfle yazılır; KH ve Kl ErrSyntax verir`, func(t *testing.T) {
		wantSyntax(t, `2d6KH1`)
		wantSyntax(t, `2d6Kl1`)
	})
}

func TestParseSinir(t *testing.T) {
	t.Run(`Zar adedi 20 kabul edilir, 21 ErrLimit verir`, func(t *testing.T) {
		parseOK(t, `20d6`)
		wantLimit(t, `21d6`)
		wantLimit(t, `21d6kh1`)
	})
	t.Run(`Yüz sayısı 100 kabul edilir, 101 ErrLimit verir`, func(t *testing.T) {
		parseOK(t, `2d100`)
		wantLimit(t, `2d101`)
	})
	t.Run(`Sayı terimi 10000 kabul edilir, 10001 ErrLimit verir`, func(t *testing.T) {
		parseOK(t, `10000`)
		parseOK(t, `-10000`)
		wantLimit(t, `10001`)
		wantLimit(t, `2d6+10001`)
	})
	t.Run(`Sözdizimi hatası sınır hatasından önce gelir`, func(t *testing.T) {
		wantSyntax(t, `21d6kh0`)
		wantSyntax(t, `21d6+d0`)
		wantSyntax(t, `0d6+10001`)
	})
	t.Run(`Herhangi bir terimdeki sınır ihlali ErrLimit verir`, func(t *testing.T) {
		wantLimit(t, `1d6+21d6`)
		wantLimit(t, `1d6-10001`)
	})
}

func TestString(t *testing.T) {
	t.Run(`String baştaki ve sondaki boşlukları atıp D% ifadesini 1d100-2d6kh1 yazar`, func(t *testing.T) {
		wantString(t, ` D% - 2d6kh1 `, `1d100-2d6kh1`)
	})
	t.Run(`String büyük D'yi küçük d yazar ve adedi her zaman yazar: 3D6 için 3d6, d20 için 1d20`, func(t *testing.T) {
		wantString(t, `3D6`, `3d6`)
		wantString(t, `d20`, `1d20`)
	})
	t.Run(`String baştaki eksiyi korur: -d20 için -1d20, - 2d6 için -2d6`, func(t *testing.T) {
		wantString(t, `-d20`, `-1d20`)
		wantString(t, `- 2d6`, `-2d6`)
	})
	t.Run(`String terimleri boşluksuz ve sırayla yazar: 2d6 + 5 - 3 için 2d6+5-3`, func(t *testing.T) {
		wantString(t, `2d6 + 5 - 3`, `2d6+5-3`)
	})
	t.Run(`String sayı terimini rakamlarıyla yazar: 5 için 5, -5 için -5`, func(t *testing.T) {
		wantString(t, `5`, `5`)
		wantString(t, `-5`, `-5`)
	})
	t.Run(`String tutma harflerini küçük yazar: 4D6kl1 + 2d8kh2 için 4d6kl1+2d8kh2`, func(t *testing.T) {
		wantString(t, `4D6kl1 + 2d8kh2`, `4d6kl1+2d8kh2`)
	})
	t.Run(`String d% için yüzü 100 yazar: d%+d% için 1d100+1d100`, func(t *testing.T) {
		wantString(t, `d%+d%`, `1d100+1d100`)
	})
}

func TestMinMax(t *testing.T) {
	t.Run(`Min ve Max 2d6+3 için 5 ve 15 verir`, func(t *testing.T) {
		wantMinMax(t, `2d6+3`, 5, 15)
	})
	t.Run(`Min ve Max -d20 için -20 ve -1 verir`, func(t *testing.T) {
		wantMinMax(t, `-d20`, -20, -1)
	})
	t.Run(`Eksi terim için Min ve Max uçları ters çevrilir: 2d6-1d4 için -2 ve 11`, func(t *testing.T) {
		wantMinMax(t, `2d6-1d4`, -2, 11)
	})
	t.Run(`Tutulan zarlar Min ve Max'ta hesaba katılır: 3d6kh2 için 2 ve 12, 2d6kl1 için 1 ve 6`, func(t *testing.T) {
		wantMinMax(t, `3d6kh2`, 2, 12)
		wantMinMax(t, `2d6kl1`, 1, 6)
	})
	t.Run(`Boşluklu ' D% - 2d6kh1 ' ifadesi için Min -5 ve Max 99 verir`, func(t *testing.T) {
		wantMinMax(t, ` D% - 2d6kh1 `, -5, 99)
	})
	t.Run(`Sayı terimi için Min ve Max değerin kendisidir: 5 ve -5`, func(t *testing.T) {
		wantMinMax(t, `5`, 5, 5)
		wantMinMax(t, `-5`, -5, -5)
	})
}

func TestRoll(t *testing.T) {
	t.Run(`Roll her zar için soldan sağa bir kez roll(yüz) çağırır ve yüzleri sırayla verir`, func(t *testing.T) {
		d := parseOK(t, `2d6-1d4`)
		s := &script{faces: []int{3, 5, 2}}
		total, faces := d.Roll(s.roll)
		if !intsEqual(s.sides, []int{6, 6, 4}) {
			t.Errorf(`roll çağrılarının yüzleri %v, [6 6 4] bekleniyordu`, s.sides)
		}
		if total != 6 {
			t.Errorf(`Roll toplamı = %d, 6 bekleniyordu`, total)
		}
		if !intsEqual(faces, []int{3, 5, 2}) {
			t.Errorf(`Roll faces = %v, [3 5 2] bekleniyordu`, faces)
		}
	})
	t.Run(`Roll tutulmayan zarları da faces içinde sırayla verir ve toplama yalnız tutulanları katar`, func(t *testing.T) {
		d := parseOK(t, `3d6kh2`)
		s := &script{faces: []int{1, 6, 4}}
		total, faces := d.Roll(s.roll)
		if total != 10 {
			t.Errorf(`Roll toplamı = %d, 10 bekleniyordu`, total)
		}
		if !intsEqual(faces, []int{1, 6, 4}) {
			t.Errorf(`Roll faces = %v, [1 6 4] bekleniyordu`, faces)
		}
	})
	t.Run(`Roll kl ile tutulan en düşük zarları toplar`, func(t *testing.T) {
		d := parseOK(t, `2d6kl1`)
		s := &script{faces: []int{4, 2}}
		total, faces := d.Roll(s.roll)
		if total != 2 {
			t.Errorf(`Roll toplamı = %d, 2 bekleniyordu`, total)
		}
		if !intsEqual(faces, []int{4, 2}) {
			t.Errorf(`Roll faces = %v, [4 2] bekleniyordu`, faces)
		}
	})
	t.Run(`Roll negatif zar terimini toplamdan çıkarır`, func(t *testing.T) {
		d := parseOK(t, `-d20`)
		s := &script{faces: []int{7}}
		total, faces := d.Roll(s.roll)
		if !intsEqual(s.sides, []int{20}) {
			t.Errorf(`roll çağrı yüzleri %v, [20] bekleniyordu`, s.sides)
		}
		if total != -7 {
			t.Errorf(`Roll toplamı = %d, -7 bekleniyordu`, total)
		}
		if !intsEqual(faces, []int{7}) {
			t.Errorf(`Roll faces = %v, [7] bekleniyordu`, faces)
		}
	})
	t.Run(`Roll sayı terimini zar atmadan toplama ekler`, func(t *testing.T) {
		d := parseOK(t, `5+d4`)
		s := &script{faces: []int{2}}
		total, faces := d.Roll(s.roll)
		if !intsEqual(s.sides, []int{4}) {
			t.Errorf(`roll çağrı yüzleri %v, [4] bekleniyordu`, s.sides)
		}
		if total != 7 {
			t.Errorf(`Roll toplamı = %d, 7 bekleniyordu`, total)
		}
		if !intsEqual(faces, []int{2}) {
			t.Errorf(`Roll faces = %v, [2] bekleniyordu`, faces)
		}
	})
	t.Run(`Roll zar içermeyen ifadede hiç zar atmaz ve faces boş olur`, func(t *testing.T) {
		d := parseOK(t, `5`)
		s := &script{}
		total, faces := d.Roll(s.roll)
		if len(s.sides) != 0 {
			t.Errorf(`roll %d kez çağrıldı, hiç çağrılmamalıydı`, len(s.sides))
		}
		if total != 5 {
			t.Errorf(`Roll toplamı = %d, 5 bekleniyordu`, total)
		}
		if len(faces) != 0 {
			t.Errorf(`Roll faces = %v, boş bekleniyordu`, faces)
		}
	})
	t.Run(`Roll d% için roll(100) çağırır`, func(t *testing.T) {
		d := parseOK(t, `d%`)
		s := &script{faces: []int{42}}
		total, _ := d.Roll(s.roll)
		if !intsEqual(s.sides, []int{100}) {
			t.Errorf(`roll çağrı yüzleri %v, [100] bekleniyordu`, s.sides)
		}
		if total != 42 {
			t.Errorf(`Roll toplamı = %d, 42 bekleniyordu`, total)
		}
	})
}

func TestChance(t *testing.T) {
	t.Run(`Chance 2d6+3 için atLeast 10 değerinde 21 bölü 36 verir`, func(t *testing.T) {
		wantChance(t, `2d6+3`, 10, 21.0/36.0)
	})
	t.Run(`Chance 2d6+3 için sınır değerlerde doğru olasılık verir: 5 için 1, 15 için 1 bölü 36, 16 için 0`, func(t *testing.T) {
		wantChance(t, `2d6+3`, 5, 1)
		wantChance(t, `2d6+3`, 15, 1.0/36.0)
		wantChance(t, `2d6+3`, 16, 0)
	})
	t.Run(`Chance 2d6 için en küçük ve en büyük toplam sınırlarında doğru olasılık verir: 2 için 1, 12 için 1 bölü 36, 13 için 0`, func(t *testing.T) {
		wantChance(t, `2d6`, 2, 1)
		wantChance(t, `2d6`, 12, 1.0/36.0)
		wantChance(t, `2d6`, 13, 0)
	})
	t.Run(`Chance d6 için 1 ve 6 sınırlarında doğru olasılık verir: 1 için 1, 6 için 1 bölü 6, 7 için 0`, func(t *testing.T) {
		wantChance(t, `d6`, 1, 1)
		wantChance(t, `d6`, 6, 1.0/6.0)
		wantChance(t, `d6`, 7, 0)
	})
	t.Run(`Chance sabit 5 için atLeast 5 ise 1, 6 ise 0 verir`, func(t *testing.T) {
		wantChance(t, `5`, 5, 1)
		wantChance(t, `5`, 6, 0)
	})
	t.Run(`Chance negatif zar terimini hesaba katar: -d6 için -6 ise 1, -1 ise 1 bölü 6, 0 ise 0`, func(t *testing.T) {
		wantChance(t, `-d6`, -6, 1)
		wantChance(t, `-d6`, -1, 1.0/6.0)
		wantChance(t, `-d6`, 0, 0)
	})
	t.Run(`Chance çıkarılan terimleri birleştirir: d6-d6 için atLeast 0 olasılığı 7 bölü 12`, func(t *testing.T) {
		wantChance(t, `d6-d6`, 0, 7.0/12.0)
	})
	t.Run(`Chance tutulan zarları hesaba katar: 2d6kh1 için 6 ise 11 bölü 36; 2d6kl1 için 2 ise 25 bölü 36 ve 6 ise 1 bölü 36`, func(t *testing.T) {
		wantChance(t, `2d6kh1`, 6, 11.0/36.0)
		wantChance(t, `2d6kl1`, 2, 25.0/36.0)
		wantChance(t, `2d6kl1`, 6, 1.0/36.0)
	})
	t.Run(`Chance 10d10kh3 için 30 değerinde 0,0701908264 verir (1e-9 sapma kabul), 0 ve 31 sınırları da doğru`, func(t *testing.T) {
		wantChance(t, `10d10kh3`, 30, 0.0701908264)
		wantChance(t, `10d10kh3`, 0, 1)
		wantChance(t, `10d10kh3`, 31, 0)
	})
	t.Run(`Chance 3d6+2d8-1 için -100 değerinde 1, 1000 değerinde 0 verir ve sonuç hep 0 ile 1 arasındadır`, func(t *testing.T) {
		d := parseOK(t, `3d6+2d8-1`)
		if got := d.Chance(-100); !near(got, 1) {
			t.Errorf(`Chance(-100) = %v, 1 bekleniyordu`, got)
		}
		if got := d.Chance(1000); !near(got, 0) {
			t.Errorf(`Chance(1000) = %v, 0 bekleniyordu`, got)
		}
		if got := d.Chance(10); got < 0 || got > 1 {
			t.Errorf(`Chance(10) = %v, 0 ile 1 arasında olmalıydı`, got)
		}
	})
}
