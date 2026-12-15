package product_test

import (
	"testing"

	"product"
)

func TestParseAmount(t *testing.T) {
	t.Run("'12' metni 1200 kuruş (Cents) değerini verir ve hata dönmez", func(t *testing.T) {
		c, err := product.ParseAmount("12")
		if err != nil {
			t.Fatalf("ParseAmount(\"12\") hata verdi: %v", err)
		}
		if c != 1200 {
			t.Errorf("ParseAmount(\"12\") = %d, 1200 bekleniyordu", int64(c))
		}
	})

	t.Run("'12.3' metni 1230 kuruş değerini verir (tek ondalık iki basamağa tamamlanır)", func(t *testing.T) {
		c, err := product.ParseAmount("12.3")
		if err != nil {
			t.Fatalf("ParseAmount(\"12.3\") hata verdi: %v", err)
		}
		if c != 1230 {
			t.Errorf("ParseAmount(\"12.3\") = %d, 1230 bekleniyordu", int64(c))
		}
	})

	t.Run("'12.34' metni 1234 kuruş değerini verir ve hata dönmez", func(t *testing.T) {
		c, err := product.ParseAmount("12.34")
		if err != nil {
			t.Fatalf("ParseAmount(\"12.34\") hata verdi: %v", err)
		}
		if c != 1234 {
			t.Errorf("ParseAmount(\"12.34\") = %d, 1234 bekleniyordu", int64(c))
		}
	})

	t.Run("'0' metni 0 kuruş değerini verir ve hata dönmez (sıfır kontrolü Wallet tarafındadır)", func(t *testing.T) {
		c, err := product.ParseAmount("0")
		if err != nil {
			t.Fatalf("ParseAmount(\"0\") hata verdi: %v", err)
		}
		if c != 0 {
			t.Errorf("ParseAmount(\"0\") = %d, 0 bekleniyordu", int64(c))
		}
	})

	t.Run("boş metin, işaretli metin, üç ondalık, virgül ayraçlı ve harf içeren metinler ErrBadAmount döndürür", func(t *testing.T) {
		inputs := []string{"", "-1", "+1", "1.234", "1,5", "abc", "1.2.3"}
		for _, s := range inputs {
			_, err := product.ParseAmount(s)
			if err != product.ErrBadAmount {
				t.Errorf("ParseAmount(%q) hatası = %v, ErrBadAmount bekleniyordu", s, err)
			}
		}
	})
}

func TestCentsString(t *testing.T) {
	t.Run("1234 kuruş '12.34' olarak yazılır", func(t *testing.T) {
		if got := product.Cents(1234).String(); got != "12.34" {
			t.Errorf("Cents(1234).String() = %q, \"12.34\" bekleniyordu", got)
		}
	})

	t.Run("5 kuruş her zaman iki ondalıkla '0.05' olarak yazılır", func(t *testing.T) {
		if got := product.Cents(5).String(); got != "0.05" {
			t.Errorf("Cents(5).String() = %q, \"0.05\" bekleniyordu", got)
		}
	})

	t.Run("0 kuruş '0.00' olarak yazılır", func(t *testing.T) {
		if got := product.Cents(0).String(); got != "0.00" {
			t.Errorf("Cents(0).String() = %q, \"0.00\" bekleniyordu", got)
		}
	})

	t.Run("1200 kuruş '12.00' olarak yazılır (tam tutar da iki ondalık gösterir)", func(t *testing.T) {
		if got := product.Cents(1200).String(); got != "12.00" {
			t.Errorf("Cents(1200).String() = %q, \"12.00\" bekleniyordu", got)
		}
	})
}

func TestWallet(t *testing.T) {
	t.Run("NewWallet yeni cüzdanı sıfır bakiyeyle döndürür", func(t *testing.T) {
		w := product.NewWallet()
		if w == nil {
			t.Fatalf("NewWallet nil döndürdü")
		}
		if b := w.Balance(); b != 0 {
			t.Errorf("yeni cüzdanın bakiyesi = %d, 0 bekleniyordu", int64(b))
		}
	})

	t.Run("Add('12.3') bakiyeyi 1230 kuruş artırır ve hata dönmez", func(t *testing.T) {
		w := product.NewWallet()
		if err := w.Add("12.3"); err != nil {
			t.Fatalf("Add(\"12.3\") hata verdi: %v", err)
		}
		if b := w.Balance(); b != 1230 {
			t.Errorf("Add(\"12.3\") sonrası bakiye = %d, 1230 bekleniyordu", int64(b))
		}
	})

	t.Run("iki Add çağrısı tutarları toplar (12 ve 12.34 ile bakiye 2434 olur)", func(t *testing.T) {
		w := product.NewWallet()
		if err := w.Add("12"); err != nil {
			t.Fatalf("Add(\"12\") hata verdi: %v", err)
		}
		if err := w.Add("12.34"); err != nil {
			t.Fatalf("Add(\"12.34\") hata verdi: %v", err)
		}
		if b := w.Balance(); b != 2434 {
			t.Errorf("iki Add sonrası bakiye = %d, 2434 bekleniyordu", int64(b))
		}
	})

	t.Run("Add('0') ve Add('0.00') sıfır tutar olduğu için ErrBadAmount döndürür ve bakiye değişmez", func(t *testing.T) {
		for _, s := range []string{"0", "0.00"} {
			w := product.NewWallet()
			if err := w.Add(s); err != product.ErrBadAmount {
				t.Errorf("Add(%q) hatası = %v, ErrBadAmount bekleniyordu", s, err)
			}
			if b := w.Balance(); b != 0 {
				t.Errorf("Add(%q) hatadan sonra bakiye = %d, 0 bekleniyordu", s, int64(b))
			}
		}
	})

	t.Run("Add biçimi bozuk bir metinle ErrBadAmount döndürür ve bakiye değişmez", func(t *testing.T) {
		w := product.NewWallet()
		if err := w.Add("1.234"); err != product.ErrBadAmount {
			t.Errorf("Add(\"1.234\") hatası = %v, ErrBadAmount bekleniyordu", err)
		}
		if b := w.Balance(); b != 0 {
			t.Errorf("Add hatadan sonra bakiye = %d, 0 bekleniyordu", int64(b))
		}
	})

	t.Run("Spend sıfır tutar için ErrBadAmount döndürür ve bakiye değişmez", func(t *testing.T) {
		w := product.NewWallet()
		if err := w.Add("5"); err != nil {
			t.Fatalf("Add(\"5\") hata verdi: %v", err)
		}
		if err := w.Spend("0.00"); err != product.ErrBadAmount {
			t.Errorf("Spend(\"0.00\") hatası = %v, ErrBadAmount bekleniyordu", err)
		}
		if b := w.Balance(); b != 500 {
			t.Errorf("Spend hatadan sonra bakiye = %d, 500 bekleniyordu", int64(b))
		}
	})

	t.Run("Spend biçimi bozuk bir metinle ErrBadAmount döndürür ve bakiye değişmez", func(t *testing.T) {
		w := product.NewWallet()
		if err := w.Add("5"); err != nil {
			t.Fatalf("Add(\"5\") hata verdi: %v", err)
		}
		if err := w.Spend("-1"); err != product.ErrBadAmount {
			t.Errorf("Spend(\"-1\") hatası = %v, ErrBadAmount bekleniyordu", err)
		}
		if b := w.Balance(); b != 500 {
			t.Errorf("Spend hatadan sonra bakiye = %d, 500 bekleniyordu", int64(b))
		}
	})

	t.Run("Spend bakiyeden küçük bir tutarı düşer ve hata dönmez (12 - 2.5 = 9.50)", func(t *testing.T) {
		w := product.NewWallet()
		if err := w.Add("12"); err != nil {
			t.Fatalf("Add(\"12\") hata verdi: %v", err)
		}
		if err := w.Spend("2.5"); err != nil {
			t.Fatalf("Spend(\"2.5\") hata verdi: %v", err)
		}
		if b := w.Balance(); b != 950 {
			t.Errorf("Spend sonrası bakiye = %d, 950 bekleniyordu", int64(b))
		}
	})

	t.Run("Spend tam bakiye kadar ise başarılı olur ve bakiye sıfır kalır", func(t *testing.T) {
		w := product.NewWallet()
		if err := w.Add("10"); err != nil {
			t.Fatalf("Add(\"10\") hata verdi: %v", err)
		}
		if err := w.Spend("10"); err != nil {
			t.Fatalf("Spend(\"10\") hata verdi: %v", err)
		}
		if b := w.Balance(); b != 0 {
			t.Errorf("tam bakiye harcandıktan sonra bakiye = %d, 0 bekleniyordu", int64(b))
		}
	})

	t.Run("Spend bakiyeden bir kuruş fazlaysa ErrInsufficient döndürür ve bakiye değişmez", func(t *testing.T) {
		w := product.NewWallet()
		if err := w.Add("10"); err != nil {
			t.Fatalf("Add(\"10\") hata verdi: %v", err)
		}
		if err := w.Spend("10.01"); err != product.ErrInsufficient {
			t.Errorf("Spend(\"10.01\") hatası = %v, ErrInsufficient bekleniyordu", err)
		}
		if b := w.Balance(); b != 1000 {
			t.Errorf("yetersiz harcama sonrası bakiye = %d, 1000 bekleniyordu", int64(b))
		}
	})

	t.Run("boş cüzdanda Spend('0.01') ErrInsufficient döndürür ve bakiye sıfır kalır", func(t *testing.T) {
		w := product.NewWallet()
		if err := w.Spend("0.01"); err != product.ErrInsufficient {
			t.Errorf("boş cüzdanda Spend(\"0.01\") hatası = %v, ErrInsufficient bekleniyordu", err)
		}
		if b := w.Balance(); b != 0 {
			t.Errorf("bakiye = %d, 0 bekleniyordu", int64(b))
		}
	})
}
