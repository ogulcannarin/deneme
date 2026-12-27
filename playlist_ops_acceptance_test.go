package product_test

import (
    "errors"
    "testing"

    "product"
)

func mk(t *testing.T, title, artist string, secs int) product.Song {
    t.Helper()
    s, err := product.NewSong(title, artist, secs)
    if err != nil {
        t.Fatalf("NewSong(%q, %q, %d) hata verdi: %v", title, artist, secs, err)
    }
    return s
}

func build(t *testing.T, songs ...product.Song) *product.Playlist {
    t.Helper()
    p := product.NewPlaylist()
    for _, s := range songs {
        if err := p.Add(s); err != nil {
            t.Fatalf("Add(%q) hata verdi: %v", s.Title, err)
        }
    }
    return p
}

func sameStrings(a, b []string) bool {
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

func TestSong(t *testing.T) {
    t.Run("NewSong geçerli girdiyle Title, Artist ve Seconds alanlarını argümanlara eşitler", func(t *testing.T) {
        s, err := product.NewSong("Yol", "Ali", 185)
        if err != nil {
            t.Fatalf("geçerli şarkı için hata: %v", err)
        }
        if s.Title != "Yol" || s.Artist != "Ali" || s.Seconds != 185 {
            t.Errorf("alanlar yanlış: %+v", s)
        }
    })

    t.Run("NewSong başlık boşken ErrBadSong döndürür", func(t *testing.T) {
        _, err := product.NewSong("", "Ali", 185)
        if !errors.Is(err, product.ErrBadSong) {
            t.Errorf("ErrBadSong bekleniyordu, alınan: %v", err)
        }
    })

    t.Run("NewSong sanatçı boşken ErrBadSong döndürür", func(t *testing.T) {
        _, err := product.NewSong("Yol", "", 185)
        if !errors.Is(err, product.ErrBadSong) {
            t.Errorf("ErrBadSong bekleniyordu, alınan: %v", err)
        }
    })

    t.Run("NewSong saniye 0 iken ErrBadSong döndürür", func(t *testing.T) {
        _, err := product.NewSong("Yol", "Ali", 0)
        if !errors.Is(err, product.ErrBadSong) {
            t.Errorf("ErrBadSong bekleniyordu, alınan: %v", err)
        }
    })

    t.Run("NewSong saniye 1 iken hata vermeden şarkıyı kabul eder", func(t *testing.T) {
        s, err := product.NewSong("Yol", "Ali", 1)
        if err != nil {
            t.Fatalf("saniye 1 için hata: %v", err)
        }
        if s.Seconds != 1 {
            t.Errorf("Seconds 1 bekleniyordu, alınan %d", s.Seconds)
        }
    })

    t.Run("Length 185 saniye için \"3:05\" döndürür", func(t *testing.T) {
        s := mk(t, "Yol", "Ali", 185)
        if got := s.Length(); got != "3:05" {
            t.Errorf("Length() = %q, beklenen \"3:05\"", got)
        }
    })

    t.Run("Length 1 saniye için \"0:01\" döndürür", func(t *testing.T) {
        s := mk(t, "Yol", "Ali", 1)
        if got := s.Length(); got != "0:01" {
            t.Errorf("Length() = %q, beklenen \"0:01\"", got)
        }
    })

    t.Run("Length 60 saniye için \"1:00\" döndürür", func(t *testing.T) {
        s := mk(t, "Yol", "Ali", 60)
        if got := s.Length(); got != "1:00" {
            t.Errorf("Length() = %q, beklenen \"1:00\"", got)
        }
    })
}

func TestPlaylist(t *testing.T) {
    t.Run("NewPlaylist boş liste döndürür", func(t *testing.T) {
        p := product.NewPlaylist()
        if p == nil {
            t.Fatalf("NewPlaylist nil döndürdü")
        }
        if n := len(p.Titles()); n != 0 {
            t.Errorf("boş listenin başlık sayısı 0 bekleniyordu, alınan %d", n)
        }
        if got := p.TotalLength(); got != "0:00" {
            t.Errorf("boş listenin TotalLength() = %q, beklenen \"0:00\"", got)
        }
    })

    t.Run("Add listeye şarkıyı sona ekler", func(t *testing.T) {
        p := product.NewPlaylist()
        if err := p.Add(mk(t, "A", "x", 60)); err != nil {
            t.Fatalf("Add hata verdi: %v", err)
        }
        if err := p.Add(mk(t, "B", "x", 60)); err != nil {
            t.Fatalf("Add hata verdi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "B"}) {
            t.Errorf("Titles() = %v, beklenen [A B]", got)
        }
    })

    t.Run("Add aynı başlık ve sanatçıya sahip şarkıda ErrDuplicateSong döndürür", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60))
        err := p.Add(mk(t, "A", "x", 90))
        if !errors.Is(err, product.ErrDuplicateSong) {
            t.Errorf("ErrDuplicateSong bekleniyordu, alınan: %v", err)
        }
    })

    t.Run("Add aynı başlıklı ama farklı sanatçılı şarkıya izin verir", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60))
        if err := p.Add(mk(t, "A", "y", 60)); err != nil {
            t.Fatalf("farklı sanatçılı aynı başlık reddedildi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "A"}) {
            t.Errorf("Titles() = %v, beklenen [A A]", got)
        }
    })

    t.Run("Add yinelenen şarkı hatasında liste değişmez", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60))
        _ = p.Add(mk(t, "A", "x", 60))
        if got := p.Titles(); !sameStrings(got, []string{"A", "B"}) {
            t.Errorf("hatalı Add sonrası Titles() = %v, beklenen [A B]", got)
        }
    })

    t.Run("Remove başlığa sahip ilk şarkıyı çıkarır", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60), mk(t, "A", "y", 60))
        if err := p.Remove("A"); err != nil {
            t.Fatalf("Remove hata verdi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"B"}) {
            t.Errorf("Titles() = %v, beklenen [B]", got)
        }
    })

    t.Run("Remove aynı başlıklı tüm şarkıları çıkarır ve kalanların sırasını korur", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60), mk(t, "A", "y", 60), mk(t, "C", "x", 60), mk(t, "A", "z", 60))
        if err := p.Remove("A"); err != nil {
            t.Fatalf("Remove hata verdi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"B", "C"}) {
            t.Errorf("Titles() = %v, beklenen [B C]", got)
        }
    })

    t.Run("Remove olmayan başlıkta ErrSongNotFound döndürür", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60))
        err := p.Remove("Z")
        if !errors.Is(err, product.ErrSongNotFound) {
            t.Errorf("ErrSongNotFound bekleniyordu, alınan: %v", err)
        }
    })

    t.Run("Remove hata durumunda listeyi değiştirmez", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60))
        _ = p.Remove("Z")
        if got := p.Titles(); !sameStrings(got, []string{"A", "B"}) {
            t.Errorf("hatalı Remove sonrası Titles() = %v, beklenen [A B]", got)
        }
    })

    t.Run("Insert i=0 şarkıyı listenin başına koyar ve diğerlerini kaydırır", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60))
        if err := p.Insert(0, mk(t, "C", "x", 60)); err != nil {
            t.Fatalf("Insert(0) hata verdi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"C", "A", "B"}) {
            t.Errorf("Titles() = %v, beklenen [C A B]", got)
        }
    })

    t.Run("Insert ortadaki i konumuna şarkıyı koyar ve sonrakileri kaydırır", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60), mk(t, "C", "x", 60))
        if err := p.Insert(1, mk(t, "D", "x", 60)); err != nil {
            t.Fatalf("Insert(1) hata verdi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "D", "B", "C"}) {
            t.Errorf("Titles() = %v, beklenen [A D B C]", got)
        }
    })

    t.Run("Insert i listedeki uzunluğa eşitken şarkıyı sona ekler", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60))
        if err := p.Insert(2, mk(t, "C", "x", 60)); err != nil {
            t.Fatalf("Insert(2) hata verdi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "B", "C"}) {
            t.Errorf("Titles() = %v, beklenen [A B C]", got)
        }
    })

    t.Run("Insert boş listede i=0 ile şarkıyı ekler", func(t *testing.T) {
        p := product.NewPlaylist()
        if err := p.Insert(0, mk(t, "A", "x", 60)); err != nil {
            t.Fatalf("Insert(0) boş listede hata verdi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A"}) {
            t.Errorf("Titles() = %v, beklenen [A]", got)
        }
    })

    t.Run("Insert negatif i için ErrBadIndex döndürür ve liste değişmez", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60))
        err := p.Insert(-1, mk(t, "C", "x", 60))
        if !errors.Is(err, product.ErrBadIndex) {
            t.Errorf("ErrBadIndex bekleniyordu, alınan: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "B"}) {
            t.Errorf("hatalı Insert sonrası Titles() = %v, beklenen [A B]", got)
        }
    })

    t.Run("Insert uzunluktan bir fazla i için ErrBadIndex döndürür ve liste değişmez", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60))
        err := p.Insert(3, mk(t, "C", "x", 60))
        if !errors.Is(err, product.ErrBadIndex) {
            t.Errorf("ErrBadIndex bekleniyordu, alınan: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "B"}) {
            t.Errorf("hatalı Insert sonrası Titles() = %v, beklenen [A B]", got)
        }
    })

    t.Run("Insert aynı başlık ve sanatçılı şarkıda ErrDuplicateSong döndürür ve liste değişmez", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60))
        err := p.Insert(1, mk(t, "A", "x", 90))
        if !errors.Is(err, product.ErrDuplicateSong) {
            t.Errorf("ErrDuplicateSong bekleniyordu, alınan: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "B"}) {
            t.Errorf("hatalı Insert sonrası Titles() = %v, beklenen [A B]", got)
        }
    })

    t.Run("Insert aynı başlıklı ama farklı sanatçılı şarkıyı kabul eder", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60))
        if err := p.Insert(0, mk(t, "A", "y", 60)); err != nil {
            t.Fatalf("farklı sanatçılı aynı başlık reddedildi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "A"}) {
            t.Errorf("Titles() = %v, beklenen [A A]", got)
        }
    })

    t.Run("Move şarkıyı from konumundan to konumuna taşır", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60), mk(t, "C", "x", 60), mk(t, "D", "x", 60))
        if err := p.Move(0, 2); err != nil {
            t.Fatalf("Move(0, 2) hata verdi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"B", "C", "A", "D"}) {
            t.Errorf("Move(0, 2) sonrası Titles() = %v, beklenen [B C A D]", got)
        }
    })

    t.Run("Move sondaki şarkıyı başa taşıyabilir", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60), mk(t, "C", "x", 60), mk(t, "D", "x", 60))
        if err := p.Move(3, 0); err != nil {
            t.Fatalf("Move(3, 0) hata verdi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"D", "A", "B", "C"}) {
            t.Errorf("Move(3, 0) sonrası Titles() = %v, beklenen [D A B C]", got)
        }
    })

    t.Run("Move from ve to geçersizken ErrBadIndex döndürür ve liste değişmez", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60), mk(t, "C", "x", 60))
        err := p.Move(5, 7)
        if !errors.Is(err, product.ErrBadIndex) {
            t.Errorf("ErrBadIndex bekleniyordu, alınan: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "B", "C"}) {
            t.Errorf("hatalı Move sonrası Titles() = %v, beklenen [A B C]", got)
        }
    })

    t.Run("Move yalnızca from geçersizken ErrBadIndex döndürür ve liste değişmez", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60), mk(t, "C", "x", 60))
        err := p.Move(3, 0)
        if !errors.Is(err, product.ErrBadIndex) {
            t.Errorf("ErrBadIndex bekleniyordu, alınan: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "B", "C"}) {
            t.Errorf("hatalı Move sonrası Titles() = %v, beklenen [A B C]", got)
        }
    })

    t.Run("Move yalnızca to geçersizken ErrBadIndex döndürür ve liste değişmez", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60), mk(t, "C", "x", 60))
        err := p.Move(0, 3)
        if !errors.Is(err, product.ErrBadIndex) {
            t.Errorf("ErrBadIndex bekleniyordu, alınan: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "B", "C"}) {
            t.Errorf("hatalı Move sonrası Titles() = %v, beklenen [A B C]", got)
        }
    })

    t.Run("Move boş listede ErrBadIndex döndürür", func(t *testing.T) {
        p := product.NewPlaylist()
        err := p.Move(0, 0)
        if !errors.Is(err, product.ErrBadIndex) {
            t.Errorf("ErrBadIndex bekleniyordu, alınan: %v", err)
        }
    })

    t.Run("Move son konuma geçerli sınır değeri olarak kabul edilir", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 60), mk(t, "C", "x", 60))
        if err := p.Move(0, 2); err != nil {
            t.Fatalf("Move(0, 2) son konum için hata verdi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"B", "C", "A"}) {
            t.Errorf("Titles() = %v, beklenen [B C A]", got)
        }
    })

    t.Run("Titles listedeki başlıkları sıra ile döndürür", func(t *testing.T) {
        p := build(t, mk(t, "C", "x", 60), mk(t, "A", "x", 60), mk(t, "B", "x", 60))
        if got := p.Titles(); !sameStrings(got, []string{"C", "A", "B"}) {
            t.Errorf("Titles() = %v, beklenen [C A B]", got)
        }
    })

    t.Run("Titles boş listede boş dilim döndürür", func(t *testing.T) {
        p := product.NewPlaylist()
        if n := len(p.Titles()); n != 0 {
            t.Errorf("boş listede Titles() uzunluğu 0 bekleniyordu, alınan %d", n)
        }
    })

    t.Run("TotalLength toplamı 3599 saniye iken \"59:59\" döndürür", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 3599))
        if got := p.TotalLength(); got != "59:59" {
            t.Errorf("TotalLength() = %q, beklenen \"59:59\"", got)
        }
    })

    t.Run("TotalLength toplamı 750 saniye iken \"12:30\" döndürür", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 150), mk(t, "B", "x", 600))
        if got := p.TotalLength(); got != "12:30" {
            t.Errorf("TotalLength() = %q, beklenen \"12:30\"", got)
        }
    })

    t.Run("TotalLength toplamı 3600 saniye iken \"1:00:00\" döndürür", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 3600))
        if got := p.TotalLength(); got != "1:00:00" {
            t.Errorf("TotalLength() = %q, beklenen \"1:00:00\"", got)
        }
    })

    t.Run("TotalLength toplamı 3723 saniye iken \"1:02:03\" döndürür", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 3000), mk(t, "B", "x", 723))
        if got := p.TotalLength(); got != "1:02:03" {
            t.Errorf("TotalLength() = %q, beklenen \"1:02:03\"", got)
        }
    })
}

func TestFirstWithin(t *testing.T) {
    t.Run("FirstWithin boş listede boş liste döndürür", func(t *testing.T) {
        p := product.NewPlaylist()
        got := p.FirstWithin(100)
        if got == nil {
            t.Fatalf("FirstWithin nil döndürdü")
        }
        if n := len(got.Titles()); n != 0 {
            t.Errorf("boş listede sonuç uzunluğu 0 bekleniyordu, alınan %d", n)
        }
    })

    t.Run("FirstWithin bütçe 0 iken hiç şarkı almaz", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60))
        if n := len(p.FirstWithin(0).Titles()); n != 0 {
            t.Errorf("bütçe 0 iken sonuç uzunluğu 0 bekleniyordu, alınan %d", n)
        }
    })

    t.Run("FirstWithin toplam tam bütçeye eşitken tüm şarkıları alır", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 40))
        if got := p.FirstWithin(100).Titles(); !sameStrings(got, []string{"A", "B"}) {
            t.Errorf("FirstWithin(100) = %v, beklenen [A B]", got)
        }
    })

    t.Run("FirstWithin tek şarkı tam bütçeye eşitken o şarkıyı alır", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60))
        if got := p.FirstWithin(60).Titles(); !sameStrings(got, []string{"A"}) {
            t.Errorf("FirstWithin(60) = %v, beklenen [A]", got)
        }
    })

    t.Run("FirstWithin ilk şarkı bütçeyi aşıyorsa boş liste döndürür", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60))
        if n := len(p.FirstWithin(59).Titles()); n != 0 {
            t.Errorf("FirstWithin(59) sonuç uzunluğu 0 bekleniyordu, alınan %d", n)
        }
    })

    t.Run("FirstWithin ilk sığmayan şarkıda durur ve sonraki sığan şarkıları almaz", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 200), mk(t, "C", "x", 10))
        if got := p.FirstWithin(100).Titles(); !sameStrings(got, []string{"A"}) {
            t.Errorf("FirstWithin(100) = %v, beklenen [A]", got)
        }
    })

    t.Run("FirstWithin sonuç orijinal sıradaki şarkıların başlangıç parçasıdır", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 30), mk(t, "B", "x", 30), mk(t, "C", "x", 30), mk(t, "D", "x", 30))
        if got := p.FirstWithin(70).Titles(); !sameStrings(got, []string{"A", "B"}) {
            t.Errorf("FirstWithin(70) = %v, beklenen [A B]", got)
        }
    })

    t.Run("FirstWithin sonucun TotalLength değeri bütçeyi aşmaz", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 30), mk(t, "C", "x", 50))
        if got := p.FirstWithin(100).TotalLength(); got != "1:30" {
            t.Errorf("FirstWithin(100).TotalLength() = %q, beklenen \"1:30\"", got)
        }
    })

    t.Run("FirstWithin saniye birimini Song.Seconds ile aynı kabul eder", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 3599), mk(t, "B", "x", 1))
        if got := p.FirstWithin(3599).Titles(); !sameStrings(got, []string{"A"}) {
            t.Errorf("FirstWithin(3599) = %v, beklenen [A]", got)
        }
    })

    t.Run("FirstWithin orijinal listeyi değiştirmez", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 30), mk(t, "C", "x", 50))
        _ = p.FirstWithin(90)
        if got := p.Titles(); !sameStrings(got, []string{"A", "B", "C"}) {
            t.Errorf("FirstWithin sonrası Titles() = %v, beklenen [A B C]", got)
        }
        if got := p.TotalLength(); got != "2:20" {
            t.Errorf("FirstWithin sonrası TotalLength() = %q, beklenen \"2:20\"", got)
        }
    })

    t.Run("FirstWithin dönen listeye eklenen şarkı orijinal listeyi etkilemez", func(t *testing.T) {
        p := build(t, mk(t, "A", "x", 60), mk(t, "B", "x", 30))
        r := p.FirstWithin(100)
        if err := r.Add(mk(t, "C", "x", 5)); err != nil {
            t.Fatalf("sonuca Add hata verdi: %v", err)
        }
        if got := p.Titles(); !sameStrings(got, []string{"A", "B"}) {
            t.Errorf("orijinal Titles() = %v, beklenen [A B]", got)
        }
    })
}
