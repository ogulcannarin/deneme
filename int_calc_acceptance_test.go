package product_test

import (
	"errors"
	"testing"

	"product"
)

func mustEval(t *testing.T, c *product.Calc, line string, want int64) {
	t.Helper()
	got, err := c.Eval(line)
	if err != nil {
		t.Fatalf("Eval(%q) returned error %v, want %d", line, err, want)
	}
	if got != want {
		t.Fatalf("Eval(%q) = %d, want %d", line, got, want)
	}
}

func mustErr(t *testing.T, c *product.Calc, line string, target error) {
	t.Helper()
	got, err := c.Eval(line)
	if !errors.Is(err, target) {
		t.Fatalf("Eval(%q) = %d, %v; want error %v", line, got, err, target)
	}
}

func TestCalcEvaluation(t *testing.T) {
	t.Run("yeni hesap makinesinde ans henüz başarılı sonuç olmadığı için ErrUnknown verir", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "ans", product.ErrUnknown)
	})

	t.Run("tek başına onluk tam sayı kendi değerini verir: 42 ve 0", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "42", 42)
		mustEval(t, c, "0", 0)
	})

	t.Run("boşluklar yok sayılır: ' 2 + 3 ' ve '2+3' ikisi de 5 verir", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, " 2 + 3 ", 5)
		mustEval(t, c, "2+3", 5)
	})

	t.Run("toplama ve çıkarma soldan sağa işlenir: 10 - 4 - 3 eşittir 3 ve 10 - 4 + 3 eşittir 9", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "10 - 4 - 3", 3)
		mustEval(t, c, "10 - 4 + 3", 9)
	})

	t.Run("çarpma ve bölme toplama ve çıkarmadan önce gelir: 2 + 3 * 4 eşittir 14 ve 2 * 3 - 4 eşittir 2", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "2 + 3 * 4", 14)
		mustEval(t, c, "2 * 3 - 4", 2)
	})

	t.Run("çarpma bölme ve kalan soldan sağa işlenir: 100 bölü 10 bölü 5 eşittir 2 ve 2 * 7 % 4 eşittir 2", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "100 / 10 / 5", 2)
		mustEval(t, c, "2 * 7 % 4", 2)
	})

	t.Run("parantezler önceliği değiştirir: (2 + 3) * 4 eşittir 20 ve 2 * (3 + 4) eşittir 14", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "(2 + 3) * 4", 20)
		mustEval(t, c, "2 * (3 + 4)", 14)
	})

	t.Run("tekli eksi biçimleri: -3, -(2+1), 2*-3, --3 ve -(-3) sırasıyla -3, -3, -6, 3, 3 verir", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "-3", -3)
		mustEval(t, c, "-(2+1)", -3)
		mustEval(t, c, "2*-3", -6)
		mustEval(t, c, "--3", 3)
		mustEval(t, c, "-(-3)", 3)
	})

	t.Run("tekli eksi toplama ve çıkarmadan sıkı bağlanır: 2 - -3 eşittir 5 ve -2 + 5 eşittir 3", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "2 - -3", 5)
		mustEval(t, c, "-2 + 5", 3)
	})

	t.Run("bölme sıfıra doğru kesilir: -7 bölü 2 eşittir -3 ve 7 bölü -2 eşittir -3", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "-7 / 2", -3)
		mustEval(t, c, "7 / -2", -3)
	})

	t.Run("kalan Go gibidir: -7 % 3 eşittir -1 ve 7 % -3 eşittir 1", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "-7 % 3", -1)
		mustEval(t, c, "7 % -3", 1)
	})

	t.Run("sıfıra bölme ErrDivZero verir: 5 bölü 0 ve 0 bölü 0", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "5 / 0", product.ErrDivZero)
		mustErr(t, c, "0 / 0", product.ErrDivZero)
	})

	t.Run("sıfıra göre kalan ErrDivZero verir: 5 % 0", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "5 % 0", product.ErrDivZero)
	})
}

func TestCalcAssignment(t *testing.T) {
	t.Run("x = 4 satırı 4 döner ve x değişkenini atar", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "x = 4", 4)
		mustEval(t, c, "x", 4)
	})

	t.Run("y = x * 2 + 1 önceki x ile 9 verir", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "x = 4", 4)
		mustEval(t, c, "y = x * 2 + 1", 9)
		mustEval(t, c, "y", 9)
	})

	t.Run("atama satırının değeri ans olur: k = 7 sonrasında ans 7 verir", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "k = 7", 7)
		mustEval(t, c, "ans", 7)
	})

	t.Run("değişken yeniden atanabilir: x = 4 ve sonra x = x + 1 yapılınca x 5 olur", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "x = 4", 4)
		mustEval(t, c, "x = x + 1", 5)
		mustEval(t, c, "x", 5)
	})

	t.Run("boşluksuz x=4 atamadır ve 4 verir", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "x=4", 4)
		mustEval(t, c, "x", 4)
	})

	t.Run("ad harfle başlar ve harf, rakam ve alt çizgi içerebilir: a_1 = 2 ve a_1 * 3 eşittir 6, B9 = 1", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "a_1 = 2", 2)
		mustEval(t, c, "a_1 * 3", 6)
		mustEval(t, c, "B9 = 1", 1)
	})

	t.Run("ad rakamla başlayamaz: 1x = 2 ErrSyntax verir", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "1x = 2", product.ErrSyntax)
	})

	t.Run("ad alt çizgiyle başlayamaz: _x = 1 ErrSyntax verir", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "_x = 1", product.ErrSyntax)
	})

	t.Run("atanmamış ad ErrUnknown verir: z + 1", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "z + 1", product.ErrUnknown)
	})

	t.Run("atama sağ tarafında atanmamış ad ErrUnknown verir ve sol taraftaki ad atanmaz: y = z sonrası y ErrUnknown", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "y = z", product.ErrUnknown)
		mustErr(t, c, "y", product.ErrUnknown)
	})

	t.Run("ad içinde harfler arasına boşluk girilemez ve iki operand boşlukla yan yana ErrSyntax verir: a b = 1, a b, 1 2 ve 2 3", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "a b = 1", product.ErrSyntax)
		mustErr(t, c, "a b", product.ErrSyntax)
		mustErr(t, c, "1 2", product.ErrSyntax)
		mustErr(t, c, "2 3", product.ErrSyntax)
	})

	t.Run("sayının eşittir solunda kullanımı ErrSyntax verir: 3 = 4", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "3 = 4", product.ErrSyntax)
	})

	t.Run("zincirleme atama a = b = 3 ErrSyntax verir", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "a = b = 3", product.ErrSyntax)
	})

	t.Run("ans adına atama ErrSyntax verir ve ans değeri değişmez: 1 + 1 sonrası ans = 5 ErrSyntax, ans 2", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "1 + 1", 2)
		mustErr(t, c, "ans = 5", product.ErrSyntax)
		mustEval(t, c, "ans", 2)
	})
}

func TestCalcSyntaxErrors(t *testing.T) {
	t.Run("boş satır ve yalnız boşluklar ErrSyntax verir: '' ve '   '", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "", product.ErrSyntax)
		mustErr(t, c, "   ", product.ErrSyntax)
	})

	t.Run("eksik işlenen ErrSyntax verir: 2 +, 2 * * 3, x =, = 3", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "2 +", product.ErrSyntax)
		mustErr(t, c, "2 * * 3", product.ErrSyntax)
		mustErr(t, c, "x =", product.ErrSyntax)
		mustErr(t, c, "= 3", product.ErrSyntax)
	})

	t.Run("parantez hataları ErrSyntax verir: (2 + 3, 2 + 3), ()", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "(2 + 3", product.ErrSyntax)
		mustErr(t, c, "2 + 3)", product.ErrSyntax)
		mustErr(t, c, "()", product.ErrSyntax)
	})

	t.Run("tanınmayan karakter ErrSyntax verir: 2 $ 3, 2.5, 2 # 1", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "2 $ 3", product.ErrSyntax)
		mustErr(t, c, "2.5", product.ErrSyntax)
		mustErr(t, c, "2 # 1", product.ErrSyntax)
	})

	t.Run("tekli artı yoktur: +3 ve 2 + +3 ErrSyntax verir", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "+3", product.ErrSyntax)
		mustErr(t, c, "2 + +3", product.ErrSyntax)
	})

	t.Run("sözdizimi hatası çalışma zamanı hatasından önce bulunur: x bölü 0 + ve z + ErrSyntax verir", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "x / 0 +", product.ErrSyntax)
		mustErr(t, c, "z +", product.ErrSyntax)
	})

	t.Run("sözdizimi doğruysa soldan sağa ilk çalışma zamanı hatası döner: z + 1 bölü 0 ErrUnknown ve 1 bölü 0 + z ErrDivZero verir", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "z + 1 / 0", product.ErrUnknown)
		mustErr(t, c, "1 / 0 + z", product.ErrDivZero)
	})
}

func TestCalcErrorIdentity(t *testing.T) {
	t.Run("boş satır ve yalnız boşluk Eval ile errors.Is ErrSyntax sağlar: '' ve '   '", func(t *testing.T) {
		c := product.NewCalc()
		for _, line := range []string{"", "   "} {
			_, err := c.Eval(line)
			if !errors.Is(err, product.ErrSyntax) {
				t.Fatalf("Eval(%q) error = %v, want ErrSyntax", line, err)
			}
		}
	})

	t.Run("eksik işlenen, parantez, tanınmayan karakter ve yanlış = Eval ile ErrSyntax döndürür: 2 +, 2 * * 3, (2 + 3, 2 3, 2 $ 3, 3 = 4", func(t *testing.T) {
		c := product.NewCalc()
		for _, line := range []string{"2 +", "2 * * 3", "(2 + 3", "2 3", "2 $ 3", "3 = 4"} {
			_, err := c.Eval(line)
			if !errors.Is(err, product.ErrSyntax) {
				t.Fatalf("Eval(%q) error = %v, want ErrSyntax", line, err)
			}
		}
	})

	t.Run("tanımsız ad ve ans başarılı sonuçtan önce Eval ile ErrUnknown döndürür: z ve ans", func(t *testing.T) {
		c := product.NewCalc()
		for _, line := range []string{"z", "ans"} {
			_, err := c.Eval(line)
			if !errors.Is(err, product.ErrUnknown) {
				t.Fatalf("Eval(%q) error = %v, want ErrUnknown", line, err)
			}
		}
	})

	t.Run("sıfıra bölme Eval ile ErrDivZero döndürür: 4 bölü 0 ve 4 yüzde 0", func(t *testing.T) {
		c := product.NewCalc()
		for _, line := range []string{"4 / 0", "4 % 0"} {
			_, err := c.Eval(line)
			if !errors.Is(err, product.ErrDivZero) {
				t.Fatalf("Eval(%q) error = %v, want ErrDivZero", line, err)
			}
		}
	})
}

func TestCalcRequiredErrors(t *testing.T) {
	t.Run("atanmamış ad errors.Is ile ErrUnknown'a eşittir: 'z + 1'", func(t *testing.T) {
		c := product.NewCalc()
		_, err := c.Eval("z + 1")
		if !errors.Is(err, product.ErrUnknown) {
			t.Fatalf("Eval(\"z + 1\") error = %v, want ErrUnknown", err)
		}
	})

	t.Run("boş satır errors.Is ile ErrSyntax'a eşittir: ''", func(t *testing.T) {
		c := product.NewCalc()
		_, err := c.Eval("")
		if !errors.Is(err, product.ErrSyntax) {
			t.Fatalf("Eval(\"\") error = %v, want ErrSyntax", err)
		}
	})

	t.Run("eksik ve yanlış sözdizimi errors.Is ile ErrSyntax'a eşittir: '2 3', '3 = 4', '2 +'", func(t *testing.T) {
		c := product.NewCalc()
		for _, line := range []string{"2 3", "3 = 4", "2 +"} {
			_, err := c.Eval(line)
			if !errors.Is(err, product.ErrSyntax) {
				t.Fatalf("Eval(%q) error = %v, want ErrSyntax", line, err)
			}
		}
	})
}

func TestCalcAnsAndState(t *testing.T) {
	t.Run("ans son başarılı Eval sonucunu verir: 3 sonrası 4 + ans eşittir 7", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "3", 3)
		mustEval(t, c, "4 + ans", 7)
	})

	t.Run("ans hata veren satırlardan etkilenmez: 3 sonrası 1 bölü 0 ErrDivZero, bad + ErrSyntax, ans 3", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "3", 3)
		mustErr(t, c, "1 / 0", product.ErrDivZero)
		mustErr(t, c, "bad +", product.ErrSyntax)
		mustEval(t, c, "ans", 3)
	})

	t.Run("hata veren atama değişkeni atamaz: x = 4 sonrası x = 1 bölü 0 ErrDivZero ve x hâlâ 4", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "x = 4", 4)
		mustErr(t, c, "x = 1 / 0", product.ErrDivZero)
		mustEval(t, c, "x", 4)
	})

	t.Run("ilk başarılı satırdan önce hata veren satır ans'ı ayarlamaz: z ErrUnknown ve sonra ans ErrUnknown", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "z", product.ErrUnknown)
		mustErr(t, c, "ans", product.ErrUnknown)
	})

	t.Run("her hesap makinesi kendi değişkenlerini ve ans değerini tutar: c1'de x atanınca c2'de x ErrUnknown ve c2 ans ErrUnknown", func(t *testing.T) {
		c1 := product.NewCalc()
		c2 := product.NewCalc()
		mustEval(t, c1, "x = 4", 4)
		mustErr(t, c2, "x", product.ErrUnknown)
		mustErr(t, c2, "ans", product.ErrUnknown)
	})

	t.Run("verilen örnekler çalışır: x = 4 eşittir 4, y = x * 2 + 1 eşittir 9, ans + 1 eşittir 10, 10 - 4 - 3 eşittir 3", func(t *testing.T) {
		c := product.NewCalc()
		mustEval(t, c, "x = 4", 4)
		mustEval(t, c, "y = x * 2 + 1", 9)
		mustEval(t, c, "ans + 1", 10)
		mustEval(t, c, "10 - 4 - 3", 3)
	})

	t.Run("hatalar errors.Is ile eşleşir: ErrSyntax, ErrDivZero ve ErrUnknown her biri kendi hatasıyla eşleşir", func(t *testing.T) {
		c := product.NewCalc()
		mustErr(t, c, "2 +", product.ErrSyntax)
		mustErr(t, c, "5 % 0", product.ErrDivZero)
		mustErr(t, c, "q", product.ErrUnknown)
	})
}
