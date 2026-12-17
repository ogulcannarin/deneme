package product_test

import (
    "errors"
    "testing"

    "product"
)

func shortenOK(t *testing.T, s *product.RedirectService, url, code string) string {
    t.Helper()
    got, err := s.Shorten(url, code)
    if err != nil {
        t.Fatalf("Shorten(%q, %q) hata verdi: %v", url, code, err)
    }
    return got
}

func wantErr(t *testing.T, err, want error) {
    t.Helper()
    if !errors.Is(err, want) {
        t.Fatalf("hata = %v, beklenen %v", err, want)
    }
}

func wantErrorBody(t *testing.T, body map[string]any) {
    t.Helper()
    msg, ok := body["error"].(string)
    if !ok || msg == "" {
        t.Fatalf("hata gövdesi error alanında boş olmayan metin taşımalı: %v", body)
    }
}

func wantStatus(t *testing.T, got, want int) {
    t.Helper()
    if got != want {
        t.Fatalf("durum = %d, beklenen %d", got, want)
    }
}

func expectBadCode(t *testing.T, code string) {
    t.Helper()
    s := product.NewRedirectService()
    _, err := s.Shorten("https://example.com", code)
    wantErr(t, err, product.ErrBadLink)
}

func expectGoodCode(t *testing.T, code string) {
    t.Helper()
    s := product.NewRedirectService()
    got := shortenOK(t, s, "https://example.com", code)
    if got != code {
        t.Errorf("kod = %q, beklenen %q", got, code)
    }
}

func TestShorten(t *testing.T) {
    t.Run("http ile başlayan adres kabul edilir ve kodu döner", func(t *testing.T) {
        s := product.NewRedirectService()
        got := shortenOK(t, s, "http://example.com", "abc")
        if got != "abc" {
            t.Errorf("kod = %q, beklenen abc", got)
        }
    })
    t.Run("https ile başlayan adres kabul edilir", func(t *testing.T) {
        s := product.NewRedirectService()
        got := shortenOK(t, s, "https://example.com", "xyz")
        if got != "xyz" {
            t.Errorf("kod = %q, beklenen xyz", got)
        }
    })
    t.Run("http veya https ile başlamayan adres ErrBadLink verir", func(t *testing.T) {
        s := product.NewRedirectService()
        for _, u := range []string{"ftp://example.com", "example.com", "www.example.com", " http://example.com"} {
            _, err := s.Shorten(u, "")
            wantErr(t, err, product.ErrBadLink)
        }
    })
    t.Run("boş adres ErrBadLink verir", func(t *testing.T) {
        s := product.NewRedirectService()
        _, err := s.Shorten("", "abc")
        wantErr(t, err, product.ErrBadLink)
    })
    t.Run("3 karakterlik kod kabul edilir", func(t *testing.T) {
        expectGoodCode(t, "abc")
    })
    t.Run("12 karakterlik kod kabul edilir", func(t *testing.T) {
        expectGoodCode(t, "abcdefghijkl")
    })
    t.Run("2 karakterlik kod ErrBadLink verir", func(t *testing.T) {
        expectBadCode(t, "ab")
    })
    t.Run("13 karakterlik kod ErrBadLink verir", func(t *testing.T) {
        expectBadCode(t, "abcdefghijklm")
    })
    t.Run("büyük harf içeren kod ErrBadLink verir", func(t *testing.T) {
        expectBadCode(t, "Abcd")
    })
    t.Run("tire içeren kod ErrBadLink verir", func(t *testing.T) {
        expectBadCode(t, "ab-cd")
    })
    t.Run("alt çizgi içeren kod ErrBadLink verir", func(t *testing.T) {
        expectBadCode(t, "ab_cd")
    })
    t.Run("yalnız rakamlardan oluşan kod kabul edilir (090)", func(t *testing.T) {
        expectGoodCode(t, "090")
    })
    t.Run("kullanımdaki kod ErrBadLink verir", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        _, err := s.Shorten("https://b.example", "abc")
        wantErr(t, err, product.ErrBadLink)
    })
    t.Run("boş kod verilince lnk1 üretilir", func(t *testing.T) {
        s := product.NewRedirectService()
        got := shortenOK(t, s, "https://a.example", "")
        if got != "lnk1" {
            t.Errorf("kod = %q, beklenen lnk1", got)
        }
    })
    t.Run("boş kod verilince sırayla lnk2 ve lnk3 üretilir", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "")
        got2 := shortenOK(t, s, "https://b.example", "")
        got3 := shortenOK(t, s, "https://c.example", "")
        if got2 != "lnk2" {
            t.Errorf("ikinci kod = %q, beklenen lnk2", got2)
        }
        if got3 != "lnk3" {
            t.Errorf("üçüncü kod = %q, beklenen lnk3", got3)
        }
    })
    t.Run("elle verilen lnk1 atlanarak boş kod lnk2 üretir", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "lnk1")
        got := shortenOK(t, s, "https://b.example", "")
        if got != "lnk2" {
            t.Errorf("kod = %q, beklenen lnk2", got)
        }
    })
}

func TestResolveHitsURLRemove(t *testing.T) {
    t.Run("Resolve saklanan adresi döndürür", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        url, err := s.Resolve("abc")
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if url != "https://a.example" {
            t.Errorf("adres = %q, beklenen https://a.example", url)
        }
    })
    t.Run("Resolve her çağrıda tıklamayı 1 artırır", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        if _, err := s.Resolve("abc"); err != nil {
            t.Fatalf("ilk Resolve hata verdi: %v", err)
        }
        if _, err := s.Resolve("abc"); err != nil {
            t.Fatalf("ikinci Resolve hata verdi: %v", err)
        }
        h, err := s.Hits("abc")
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if h != 2 {
            t.Errorf("tıklama = %d, beklenen 2", h)
        }
    })
    t.Run("bilinmeyen kod için Resolve ErrCodeNotFound verir", func(t *testing.T) {
        s := product.NewRedirectService()
        _, err := s.Resolve("yok")
        wantErr(t, err, product.ErrCodeNotFound)
    })
    t.Run("Remove sonrası Resolve ErrCodeNotFound verir", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        if err := s.Remove("abc"); err != nil {
            t.Fatalf("Remove hata verdi: %v", err)
        }
        _, err := s.Resolve("abc")
        wantErr(t, err, product.ErrCodeNotFound)
    })
    t.Run("URL saklanan adresi döndürür ve tıklamayı artırmaz", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        for i := 0; i < 2; i++ {
            url, err := s.URL("abc")
            if err != nil {
                t.Fatalf("beklenmeyen hata: %v", err)
            }
            if url != "https://a.example" {
                t.Errorf("adres = %q, beklenen https://a.example", url)
            }
        }
        h, err := s.Hits("abc")
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if h != 0 {
            t.Errorf("URL sonrası tıklama = %d, beklenen 0", h)
        }
    })
    t.Run("bilinmeyen kod için URL ErrCodeNotFound verir", func(t *testing.T) {
        s := product.NewRedirectService()
        _, err := s.URL("yok")
        wantErr(t, err, product.ErrCodeNotFound)
    })
    t.Run("yeni kodun tıklama sayısı 0 döner", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        h, err := s.Hits("abc")
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if h != 0 {
            t.Errorf("tıklama = %d, beklenen 0", h)
        }
    })
    t.Run("Hits iki tıklamadan sonra 2 döner ve çağrı sayıyı değiştirmez", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        s.Resolve("abc")
        s.Resolve("abc")
        for i := 0; i < 2; i++ {
            h, err := s.Hits("abc")
            if err != nil {
                t.Fatalf("beklenmeyen hata: %v", err)
            }
            if h != 2 {
                t.Errorf("tıklama = %d, beklenen 2", h)
            }
        }
    })
    t.Run("bilinmeyen kod için Hits ErrCodeNotFound verir", func(t *testing.T) {
        s := product.NewRedirectService()
        _, err := s.Hits("yok")
        wantErr(t, err, product.ErrCodeNotFound)
    })
    t.Run("Remove kodu siler", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        if err := s.Remove("abc"); err != nil {
            t.Fatalf("Remove hata verdi: %v", err)
        }
        _, err := s.URL("abc")
        wantErr(t, err, product.ErrCodeNotFound)
    })
    t.Run("bilinmeyen kod için Remove ErrCodeNotFound verir", func(t *testing.T) {
        s := product.NewRedirectService()
        err := s.Remove("yok")
        wantErr(t, err, product.ErrCodeNotFound)
    })
}

func TestHandleRedirect(t *testing.T) {
    t.Run("POST kod verilince 201 ve verilen kod döner", func(t *testing.T) {
        s := product.NewRedirectService()
        status, body := product.HandleRedirect(s, "POST", "/links", map[string]string{"url": "https://a.example", "code": "abc"})
        wantStatus(t, status, 201)
        if body["code"] != "abc" {
            t.Errorf("code = %v, beklenen abc", body["code"])
        }
    })
    t.Run("POST kod verilmezse 201 ve lnk1 döner", func(t *testing.T) {
        s := product.NewRedirectService()
        status, body := product.HandleRedirect(s, "POST", "/links", map[string]string{"url": "https://a.example"})
        wantStatus(t, status, 201)
        if body["code"] != "lnk1" {
            t.Errorf("code = %v, beklenen lnk1", body["code"])
        }
    })
    t.Run("POST url eksikken 400 ve metin dolu error alanı döner", func(t *testing.T) {
        s := product.NewRedirectService()
        status, body := product.HandleRedirect(s, "POST", "/links", map[string]string{"code": "abc"})
        wantStatus(t, status, 400)
        wantErrorBody(t, body)
    })
    t.Run("POST geçersiz adresle 400 döner", func(t *testing.T) {
        s := product.NewRedirectService()
        status, body := product.HandleRedirect(s, "POST", "/links", map[string]string{"url": "ftp://a.example"})
        wantStatus(t, status, 400)
        wantErrorBody(t, body)
    })
    t.Run("POST geçersiz kodla 400 döner", func(t *testing.T) {
        s := product.NewRedirectService()
        status, body := product.HandleRedirect(s, "POST", "/links", map[string]string{"url": "https://a.example", "code": "ab"})
        wantStatus(t, status, 400)
        wantErrorBody(t, body)
    })
    t.Run("POST kullanımdaki kodla 400 döner", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        status, body := product.HandleRedirect(s, "POST", "/links", map[string]string{"url": "https://b.example", "code": "abc"})
        wantStatus(t, status, 400)
        wantErrorBody(t, body)
    })
    t.Run("GET kod 302 ve location adresi döner", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        status, body := product.HandleRedirect(s, "GET", "/links/abc", nil)
        wantStatus(t, status, 302)
        if body["location"] != "https://a.example" {
            t.Errorf("location = %v, beklenen https://a.example", body["location"])
        }
    })
    t.Run("GET ile bir tıklama sayılır", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        product.HandleRedirect(s, "GET", "/links/abc", nil)
        h, err := s.Hits("abc")
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if h != 1 {
            t.Errorf("tıklama = %d, beklenen 1", h)
        }
    })
    t.Run("GET bilinmeyen kod 404 ve error alanı döner", func(t *testing.T) {
        s := product.NewRedirectService()
        status, body := product.HandleRedirect(s, "GET", "/links/yok", nil)
        wantStatus(t, status, 404)
        wantErrorBody(t, body)
    })
    t.Run("stats 200, url ve int hits döner", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        status, body := product.HandleRedirect(s, "GET", "/links/abc/stats", nil)
        wantStatus(t, status, 200)
        if body["url"] != "https://a.example" {
            t.Errorf("url = %v, beklenen https://a.example", body["url"])
        }
        hits, ok := body["hits"].(int)
        if !ok {
            t.Fatalf("hits int değil: %T", body["hits"])
        }
        if hits != 0 {
            t.Errorf("hits = %d, beklenen 0", hits)
        }
    })
    t.Run("stats tıklamayı saymaz", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        for i := 0; i < 2; i++ {
            status, body := product.HandleRedirect(s, "GET", "/links/abc/stats", nil)
            wantStatus(t, status, 200)
            if body["hits"] != 0 {
                t.Errorf("hits = %v, beklenen 0", body["hits"])
            }
        }
        h, err := s.Hits("abc")
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if h != 0 {
            t.Errorf("tıklama = %d, beklenen 0", h)
        }
    })
    t.Run("stats bilinmeyen kod 404 döner", func(t *testing.T) {
        s := product.NewRedirectService()
        status, body := product.HandleRedirect(s, "GET", "/links/yok/stats", nil)
        wantStatus(t, status, 404)
        wantErrorBody(t, body)
    })
    t.Run("DELETE 200 ve {deleted: kod} gövdesi döner, kod silinir", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        status, body := product.HandleRedirect(s, "DELETE", "/links/abc", nil)
        wantStatus(t, status, 200)
        if body["deleted"] != "abc" {
            t.Errorf("deleted = %v, beklenen abc", body["deleted"])
        }
        if len(body) != 1 {
            t.Errorf("gövde anahtar sayısı = %d, beklenen 1", len(body))
        }
        _, err := s.URL("abc")
        wantErr(t, err, product.ErrCodeNotFound)
    })
    t.Run("DELETE bilinmeyen kod 404 ve error alanı döner", func(t *testing.T) {
        s := product.NewRedirectService()
        status, body := product.HandleRedirect(s, "DELETE", "/links/yok", nil)
        wantStatus(t, status, 404)
        wantErrorBody(t, body)
    })
    t.Run("tanımsız yöntem ve yollar 404 döner ve hata metni taşır", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        cases := []struct{ method, path string }{
            {"PUT", "/links"},
            {"GET", "/links"},
            {"GET", "/diger"},
            {"POST", "/links/abc"},
            {"DELETE", "/links"},
            {"GET", "/links/abc/diger"},
        }
        for _, c := range cases {
            status, body := product.HandleRedirect(s, c.method, c.path, nil)
            wantStatus(t, status, 404)
            wantErrorBody(t, body)
        }
    })
    t.Run("stats gövdesi tam olarak code, url ve hits anahtarlarını taşır", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        status, body := product.HandleRedirect(s, "GET", "/links/abc/stats", nil)
        wantStatus(t, status, 200)
        if len(body) != 3 {
            t.Errorf("gövde anahtar sayısı = %d, beklenen 3: %v", len(body), body)
        }
        if body["code"] != "abc" {
            t.Errorf("code = %v, beklenen abc", body["code"])
        }
        if body["url"] != "https://a.example" {
            t.Errorf("url = %v, beklenen https://a.example", body["url"])
        }
        if _, ok := body["hits"].(int); !ok {
            t.Errorf("hits int değil: %T", body["hits"])
        }
    })
    t.Run("stats bir tıklamadan sonra hits 1 döner ve tıklamayı artırmaz", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        product.HandleRedirect(s, "GET", "/links/abc", nil)
        for i := 0; i < 2; i++ {
            status, body := product.HandleRedirect(s, "GET", "/links/abc/stats", nil)
            wantStatus(t, status, 200)
            if body["hits"] != 1 {
                t.Errorf("hits = %v, beklenen 1", body["hits"])
            }
        }
        h, err := s.Hits("abc")
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if h != 1 {
            t.Errorf("tıklama = %d, beklenen 1", h)
        }
    })
    t.Run("DELETE sonrası stats 404 ve error alanı döner", func(t *testing.T) {
        s := product.NewRedirectService()
        shortenOK(t, s, "https://a.example", "abc")
        product.HandleRedirect(s, "DELETE", "/links/abc", nil)
        status, body := product.HandleRedirect(s, "GET", "/links/abc/stats", nil)
        wantStatus(t, status, 404)
        wantErrorBody(t, body)
    })
}
