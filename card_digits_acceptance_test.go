package product_test

import (
"errors"
"product"
"testing"
)

func check(t *testing.T, in string, want bool) {
    t.Helper()
    if got := product.Valid(in); got != want {
        t.Errorf("Valid(%q) = %v, want %v", in, got, want)
    }
}

func checkDigit(t *testing.T, partial string, want int) {
    t.Helper()
    got, err := product.CheckDigit(partial)
    if err != nil {
        t.Errorf("CheckDigit(%q) error = %v, want nil", partial, err)
        return
    }
    if got != want {
        t.Errorf("CheckDigit(%q) = %d, want %d", partial, got, want)
    }
}

func checkBadDigits(t *testing.T, partial string) {
    t.Helper()
    _, err := product.CheckDigit(partial)
    if !errors.Is(err, product.ErrBadDigits) {
        t.Errorf("CheckDigit(%q) error = %v, want ErrBadDigits", partial, err)
    }
}

func TestValid(t *testing.T) {
    t.Run("Geçerli Luhn numarası true döner: 79927398713", func(t *testing.T) {
        check(t, "79927398713", true)
    })
    t.Run("Son rakamı değiştirilen numara false döner: 79927398710", func(t *testing.T) {
        check(t, "79927398710", false)
    })
    t.Run("Boşluklar yok sayılır: '7992 7398 713' geçerli sayılır", func(t *testing.T) {
        check(t, "7992 7398 713", true)
    })
    t.Run("Boşluklar çıkarıldıktan sonra kalan 1 karakter false döner: '5 '", func(t *testing.T) {
        check(t, "5 ", false)
    })
    t.Run("Boş metin false döner", func(t *testing.T) {
        check(t, "", false)
    })
    t.Run("Yalnız boşluklardan oluşan metin false döner", func(t *testing.T) {
        check(t, "   ", false)
    })
    t.Run("Tam 2 karakterli geçerli sayı true döner: 00", func(t *testing.T) {
        check(t, "00", true)
    })
    t.Run("Harf içeren giriş false döner: 4539a1488", func(t *testing.T) {
        check(t, "4539a1488", false)
    })
    t.Run("Nokta içeren giriş false döner: 79.92", func(t *testing.T) {
        check(t, "79.92", false)
    })
    t.Run("Çift basamak 5 iki katına çıkınca 10 olur, 9 çıkarılıp 1 kalır: 59 true", func(t *testing.T) {
        check(t, "59", true)
    })
    t.Run("Çift basamak 9 iki katına çıkınca 18 olur, 9 çıkarılıp 9 kalır: 91 true", func(t *testing.T) {
        check(t, "91", true)
    })
    t.Run("Çift basamak 1 iki katına çıkınca 2 olur, çıkarma yapılmaz: 18 true", func(t *testing.T) {
        check(t, "18", true)
    })
    t.Run("Çift basamak 4 iki katına çıkınca 8 olur, toplam 10'a bölünmezse false: 48 false", func(t *testing.T) {
        check(t, "48", false)
    })
    t.Run("Toplam 10'un katı değilse false döner: 12", func(t *testing.T) {
        check(t, "12", false)
    })
    t.Run("Uzun geçerli numara true döner: 4539 1488 0343 6467", func(t *testing.T) {
        check(t, "4539 1488 0343 6467", true)
    })
    t.Run("Uzun numaranın son rakamı değişince false döner: 4539 1488 0343 6468", func(t *testing.T) {
        check(t, "4539 1488 0343 6468", false)
    })
    t.Run("Tireli geçerli numara true döner: 4539-3195-0343-6467", func(t *testing.T) {
        check(t, "4539-3195-0343-6467", true)
    })
    t.Run("Tireli numaranın son rakamı değişince false döner: 4539-3195-0343-6468", func(t *testing.T) {
        check(t, "4539-3195-0343-6468", false)
    })
    t.Run("Tireler yok sayılır: '7992-7398-713' true döner", func(t *testing.T) {
        check(t, "7992-7398-713", true)
    })
    t.Run("Tire çıkarıldıktan sonra 1 karakter kalırsa false döner: '5-'", func(t *testing.T) {
        check(t, "5-", false)
    })
    t.Run("Tire çıkarıldıktan sonra 2 karakter kalırsa Luhn uygulanır: '1-8' true döner", func(t *testing.T) {
        check(t, "1-8", true)
    })
    t.Run("Tab, CR ve LF hâlâ yok sayılır: '7992\t7398\r\n713' true döner", func(t *testing.T) {
        check(t, "7992\t7398\r\n713", true)
    })
    t.Run("Tireli girişte harf false döner: '4539-a'", func(t *testing.T) {
        check(t, "4539-a", false)
    })
}

func TestCheckDigit(t *testing.T) {
    t.Run("Eksik son rakam hesaplanır: '7992739871' için 3 döner", func(t *testing.T) {
        checkDigit(t, "7992739871", 3)
    })
    t.Run("Boşluklu girişte eksik rakam hesaplanır: '4539 1488 0343 646' için 7 döner", func(t *testing.T) {
        checkDigit(t, "4539 1488 0343 646", 7)
    })
    t.Run("Tireli girişte eksik rakam hesaplanır: '4539-1488-0343-646' için 7 döner", func(t *testing.T) {
        checkDigit(t, "4539-1488-0343-646", 7)
    })
    t.Run("Sonuna eklenen rakam numarayı geçerli yapar: '12' için 5 döner", func(t *testing.T) {
        checkDigit(t, "12", 5)
    })
    t.Run("Sıfırlardan oluşan girişte 0 döner: '00' için 0 döner", func(t *testing.T) {
        checkDigit(t, "00", 0)
    })
    t.Run("Tab, CR ve LF yok sayılır: '12\t\r\n' için 5 döner", func(t *testing.T) {
        checkDigit(t, "12\t\r\n", 5)
    })
    t.Run("Hesaplanan rakam eklendiğinde Valid true döner: '4539 1488 0343 646' ile 7", func(t *testing.T) {
        partial := "4539 1488 0343 646"
        d, err := product.CheckDigit(partial)
        if err != nil {
            t.Fatalf("CheckDigit(%q) error = %v, want nil", partial, err)
        }
        check(t, partial+string(rune('0'+d)), true)
    })
    t.Run("Boş metin ErrBadDigits döner", func(t *testing.T) {
        checkBadDigits(t, "")
    })
    t.Run("Yalnız boşluklardan oluşan metin ErrBadDigits döner", func(t *testing.T) {
        checkBadDigits(t, "   ")
    })
    t.Run("Yalnız tirelerden oluşan metin ErrBadDigits döner: '--'", func(t *testing.T) {
        checkBadDigits(t, "--")
    })
    t.Run("Harf içeren giriş ErrBadDigits döner: '12a'", func(t *testing.T) {
        checkBadDigits(t, "12a")
    })
    t.Run("Nokta içeren giriş ErrBadDigits döner: '1.2'", func(t *testing.T) {
        checkBadDigits(t, "1.2")
    })
}
