package product_test

import (
    "product"
    "testing"
)

func checkInitials(t *testing.T, in, want string) {
    t.Helper()
    if got := product.Initials(in); got != want {
        t.Errorf("Initials(%q) = %q, want %q", in, got, want)
    }
}

func TestInitials(t *testing.T) {
    t.Run("Initials doğrudan çağrıldığında ahmet can yılmaz için ACY döndürür", func(t *testing.T) {
        if got := product.Initials("ahmet can yılmaz"); got != "ACY" {
            t.Errorf("Initials(ahmet can yılmaz) = %q, want ACY", got)
        }
    })

    t.Run("ahmet can yılmaz girişi ACY döndürür", func(t *testing.T) {
        checkInitials(t, "ahmet can yılmaz", "ACY")
    })

    t.Run("ilknur öztürk girişi İÖ döndürür (i -> İ, ö -> Ö)", func(t *testing.T) {
        checkInitials(t, "ilknur öztürk", "İÖ")
    })

    t.Run("ışıl çelik girişi IÇ döndürür (ı -> I, ç -> Ç)", func(t *testing.T) {
        checkInitials(t, "ışıl çelik", "IÇ")
    })

    t.Run("kelimeler arasında birden çok boşluk olsa da her kelimenin baş harfi bir kez alınır: ahmet   can    yılmaz -> ACY", func(t *testing.T) {
        checkInitials(t, "ahmet   can    yılmaz", "ACY")
    })

    t.Run("baştaki ve sondaki boşluklar baş harf üretmez: \"  ahmet can yılmaz  \" -> ACY", func(t *testing.T) {
        checkInitials(t, "  ahmet can yılmaz  ", "ACY")
    })

    t.Run("boş metin için Initials boş string \"\" döndürür", func(t *testing.T) {
        checkInitials(t, "", "")
    })

    t.Run("yalnız boşluklardan oluşan metin için Initials boş string \"\" döndürür", func(t *testing.T) {
        checkInitials(t, "   ", "")
    })

    t.Run("tek kelime için yalnız o kelimenin baş harfi büyük harfle döner: irem -> İ", func(t *testing.T) {
        checkInitials(t, "irem", "İ")
    })

    t.Run("baş harf ı ise Türkçe kurallarla I olur: ırmak -> I", func(t *testing.T) {
        checkInitials(t, "ırmak", "I")
    })

    t.Run("ü, ğ ve ş baş harfleri Ü, Ğ ve Ş olur: güneş ünal şule -> GÜŞ", func(t *testing.T) {
        checkInitials(t, "güneş ünal şule", "GÜŞ")
    })

    t.Run("ğ baş harfi Ğ olur: ğaffar -> Ğ", func(t *testing.T) {
        checkInitials(t, "ğaffar", "Ğ")
    })

    t.Run("ç ve ö baş harfleri Ç ve Ö olur: çiğdem özkan -> ÇÖ", func(t *testing.T) {
        checkInitials(t, "çiğdem özkan", "ÇÖ")
    })

    t.Run("baş harfler kelimelerin girişteki sırasıyla birleştirilir: zeynep ali -> ZA", func(t *testing.T) {
        checkInitials(t, "zeynep ali", "ZA")
    })

    t.Run("tek harfli kelimeler de birer baş harf üretir: a b c -> ABC", func(t *testing.T) {
        checkInitials(t, "a b c", "ABC")
    })

    t.Run("zaten büyük harfle başlayan kelimeler aynı büyük harfi verir: Ahmet Can -> AC", func(t *testing.T) {
        checkInitials(t, "Ahmet Can", "AC")
    })

    t.Run("zaten büyük İ ile başlayan kelime İ döndürür: İsmail -> İ", func(t *testing.T) {
        checkInitials(t, "İsmail", "İ")
    })
}
