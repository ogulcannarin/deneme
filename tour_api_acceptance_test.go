package product_test

import (
    "errors"
    "testing"

    "product"
)

func newSvc() *product.TourService { return product.NewTourService() }

func mustCreate(t *testing.T, s *product.TourService, name string, capacity int) int {
    t.Helper()
    id, err := s.Create(name, capacity)
    if err != nil {
        t.Fatalf("Create(%q, %d) hata verdi: %v", name, capacity, err)
    }
    return id
}

func mustBook(t *testing.T, s *product.TourService, id int, person string) {
    t.Helper()
    if err := s.Book(id, person); err != nil {
        t.Fatalf("Book(%d, %q) hata verdi: %v", id, person, err)
    }
}

func mustInfo(t *testing.T, s *product.TourService, id int) product.TourInfo {
    t.Helper()
    info, err := s.Info(id)
    if err != nil {
        t.Fatalf("Info(%d) hata verdi: %v", id, err)
    }
    return info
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

func hasError(t *testing.T, body map[string]any) {
    t.Helper()
    if _, ok := body["error"].(string); !ok {
        t.Errorf("hata govdesi error alaninda metin olmali: %v", body)
    }
}

func expectStatus(t *testing.T, got, want int) {
    t.Helper()
    if got != want {
        t.Errorf("durum kodu %d beklenirken %d geldi", want, got)
    }
}

func intField(t *testing.T, body map[string]any, key string) int {
    t.Helper()
    v, ok := body[key].(int)
    if !ok {
        t.Fatalf("%q alani int degil: %v", key, body[key])
    }
    return v
}

func TestCreate(t *testing.T) {
    t.Run("ilk kimlik 1 olur ve her yeni turda 1 artar", func(t *testing.T) {
        s := newSvc()
        for want := 1; want <= 3; want++ {
            if got := mustCreate(t, s, "Tur", 2); got != want {
                t.Errorf("kimlik %d beklenirken %d geldi", want, got)
            }
        }
    })
    t.Run("bos veya yalnizca bosluk olan ad ErrTourRule dondurur", func(t *testing.T) {
        s := newSvc()
        for _, name := range []string{"", "   ", "\t \n"} {
            if _, err := s.Create(name, 2); !errors.Is(err, product.ErrTourRule) {
                t.Errorf("ad %q icin ErrTourRule beklenirken %v geldi", name, err)
            }
        }
    })
    t.Run("kapasite 1den kucukse ErrTourRule dondurur", func(t *testing.T) {
        s := newSvc()
        for _, c := range []int{0, -1, -100} {
            if _, err := s.Create("Tur", c); !errors.Is(err, product.ErrTourRule) {
                t.Errorf("kapasite %d icin ErrTourRule beklenirken %v geldi", c, err)
            }
        }
    })
    t.Run("kapasite tam 1 kabul edilir", func(t *testing.T) {
        s := newSvc()
        if _, err := s.Create("Tur", 1); err != nil {
            t.Errorf("kapasite 1 icin hata beklenmiyordu: %v", err)
        }
    })
    t.Run("hatali Create kimlik sayacini ilerletmez", func(t *testing.T) {
        s := newSvc()
        if _, err := s.Create("", 2); !errors.Is(err, product.ErrTourRule) {
            t.Errorf("bos ad icin ErrTourRule beklenirken %v geldi", err)
        }
        if _, err := s.Create("Tur", 0); !errors.Is(err, product.ErrTourRule) {
            t.Errorf("kapasite 0 icin ErrTourRule beklenirken %v geldi", err)
        }
        if got := mustCreate(t, s, "Tur", 1); got != 1 {
            t.Errorf("hatali Create sonrasi kimlik 1 beklenirken %d geldi", got)
        }
    })
}

func TestBook(t *testing.T) {
    t.Run("olmayan tur icin Book ErrTourNotFound dondurur", func(t *testing.T) {
        s := newSvc()
        if err := s.Book(99, "Ali"); !errors.Is(err, product.ErrTourNotFound) {
            t.Errorf("ErrTourNotFound beklenirken %v geldi", err)
        }
    })
    t.Run("bos kisi adi ErrTourRule dondurur", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 2)
        if err := s.Book(id, ""); !errors.Is(err, product.ErrTourRule) {
            t.Errorf("ErrTourRule beklenirken %v geldi", err)
        }
    })
    t.Run("tur yoksa ve kisi adi bossa once ErrTourNotFound dondurur", func(t *testing.T) {
        s := newSvc()
        if err := s.Book(99, ""); !errors.Is(err, product.ErrTourNotFound) {
            t.Errorf("ErrTourNotFound beklenirken %v geldi", err)
        }
    })
    t.Run("dolu tur icin ErrTourRule dondurur", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 1)
        mustBook(t, s, id, "Ali")
        if err := s.Book(id, "Veli"); !errors.Is(err, product.ErrTourRule) {
            t.Errorf("dolu turda ErrTourRule beklenirken %v geldi", err)
        }
    })
    t.Run("kapasitenin son yeri kabul edilir", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 2)
        mustBook(t, s, id, "Ali")
        mustBook(t, s, id, "Veli")
        if info := mustInfo(t, s, id); info.Remaining != 0 {
            t.Errorf("kalan 0 beklenirken %d geldi", info.Remaining)
        }
    })
    t.Run("ayni kisi ikinci kez kaydedilemez ErrTourRule dondurur", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 5)
        mustBook(t, s, id, "Ali")
        if err := s.Book(id, "Ali"); !errors.Is(err, product.ErrTourRule) {
            t.Errorf("tekrar kayitta ErrTourRule beklenirken %v geldi", err)
        }
    })
    t.Run("hatali Book kayitlari degistirmez", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 1)
        mustBook(t, s, id, "Ali")
        _ = s.Book(id, "Veli")
        _ = s.Book(id, "Ali")
        info := mustInfo(t, s, id)
        if !sameStrings(info.Attendees, []string{"Ali"}) || info.Remaining != 0 {
            t.Errorf("hatali kayitlardan sonra katilimcilar [Ali] kalan 0 beklenirken %v, %d geldi", info.Attendees, info.Remaining)
        }
    })
}

func TestCancel(t *testing.T) {
    t.Run("olmayan tur icin Cancel ErrTourNotFound dondurur", func(t *testing.T) {
        s := newSvc()
        if err := s.Cancel(99, "Ali"); !errors.Is(err, product.ErrTourNotFound) {
            t.Errorf("ErrTourNotFound beklenirken %v geldi", err)
        }
    })
    t.Run("kayitli olmayan kisi icin Cancel ErrTourRule dondurur", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 2)
        if err := s.Cancel(id, "Ali"); !errors.Is(err, product.ErrTourRule) {
            t.Errorf("ErrTourRule beklenirken %v geldi", err)
        }
    })
    t.Run("kayitli kisi iptal edilir ve yeniden kaydedilebilir", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 1)
        mustBook(t, s, id, "Ali")
        if err := s.Cancel(id, "Ali"); err != nil {
            t.Fatalf("Cancel hata verdi: %v", err)
        }
        info := mustInfo(t, s, id)
        if info.Remaining != 1 || len(info.Attendees) != 0 {
            t.Errorf("iptalden sonra kalan 1 ve bos liste beklenirken %d, %v geldi", info.Remaining, info.Attendees)
        }
        mustBook(t, s, id, "Ali")
    })
    t.Run("iptalden sonra kalan katilimcilarin sirasi korunur", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 5)
        mustBook(t, s, id, "Ali")
        mustBook(t, s, id, "Veli")
        mustBook(t, s, id, "Ayse")
        if err := s.Cancel(id, "Veli"); err != nil {
            t.Fatalf("Cancel hata verdi: %v", err)
        }
        if info := mustInfo(t, s, id); !sameStrings(info.Attendees, []string{"Ali", "Ayse"}) {
            t.Errorf("katilimcilar [Ali Ayse] beklenirken %v geldi", info.Attendees)
        }
    })
    t.Run("ikinci iptal ErrTourRule dondurur", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 2)
        mustBook(t, s, id, "Ali")
        if err := s.Cancel(id, "Ali"); err != nil {
            t.Fatalf("ilk Cancel hata verdi: %v", err)
        }
        if err := s.Cancel(id, "Ali"); !errors.Is(err, product.ErrTourRule) {
            t.Errorf("ikinci iptalde ErrTourRule beklenirken %v geldi", err)
        }
    })
    t.Run("hatali Cancel kayitlari degistirmez", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 3)
        mustBook(t, s, id, "Ali")
        _ = s.Cancel(99, "Ali")
        _ = s.Cancel(id, "Veli")
        if info := mustInfo(t, s, id); !sameStrings(info.Attendees, []string{"Ali"}) || info.Remaining != 2 {
            t.Errorf("katilimcilar [Ali] kalan 2 beklenirken %v, %d geldi", info.Attendees, info.Remaining)
        }
    })
}

func TestInfo(t *testing.T) {
    t.Run("yeni turda Name Capacity Remaining ve bos katilimci listesi doner", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Kapadokya Turu", 5)
        info := mustInfo(t, s, id)
        if info.Name != "Kapadokya Turu" {
            t.Errorf("Name Kapadokya Turu beklenirken %q geldi", info.Name)
        }
        if info.Capacity != 5 || info.Remaining != 5 {
            t.Errorf("Capacity 5 ve Remaining 5 beklenirken %d, %d geldi", info.Capacity, info.Remaining)
        }
        if info.Attendees == nil || len(info.Attendees) != 0 {
            t.Errorf("bos ama nil olmayan katilimci listesi beklenirken %v geldi", info.Attendees)
        }
    })
    t.Run("katilimcilar kayit sirasiyla listelenir", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 5)
        mustBook(t, s, id, "Ali")
        mustBook(t, s, id, "Veli")
        mustBook(t, s, id, "Ayse")
        if info := mustInfo(t, s, id); !sameStrings(info.Attendees, []string{"Ali", "Veli", "Ayse"}) {
            t.Errorf("katilimcilar [Ali Veli Ayse] beklenirken %v geldi", info.Attendees)
        }
    })
    t.Run("Remaining kapasite eksi katilimci sayisina esittir", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 4)
        mustBook(t, s, id, "Ali")
        mustBook(t, s, id, "Veli")
        mustBook(t, s, id, "Ayse")
        if info := mustInfo(t, s, id); info.Remaining != 1 {
            t.Errorf("kalan 1 beklenirken %d geldi", info.Remaining)
        }
    })
    t.Run("olmayan tur icin Info ErrTourNotFound dondurur", func(t *testing.T) {
        s := newSvc()
        if _, err := s.Info(42); !errors.Is(err, product.ErrTourNotFound) {
            t.Errorf("ErrTourNotFound beklenirken %v geldi", err)
        }
    })
}

func TestRename(t *testing.T) {
    t.Run("Rename mevcut turun adini degistirir ve Info yeni adi doner", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Eski", 3)
        mustBook(t, s, id, "Ali")
        if err := s.Rename(id, "Yeni"); err != nil {
            t.Fatalf("Rename hata verdi: %v", err)
        }
        info := mustInfo(t, s, id)
        if info.Name != "Yeni" {
            t.Errorf("Name Yeni beklenirken %q geldi", info.Name)
        }
        if info.Capacity != 3 || !sameStrings(info.Attendees, []string{"Ali"}) {
            t.Errorf("kapasite 3 ve katilimci [Ali] beklenirken %d, %v geldi", info.Capacity, info.Attendees)
        }
    })
    t.Run("Rename olmayan tur icin ErrTourNotFound dondurur", func(t *testing.T) {
        s := newSvc()
        if err := s.Rename(99, "Yeni"); !errors.Is(err, product.ErrTourNotFound) {
            t.Errorf("ErrTourNotFound beklenirken %v geldi", err)
        }
    })
    t.Run("Rename bos veya yalnizca bosluk ad icin ErrTourRule dondurur ve ad degismez", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Eski", 2)
        for _, name := range []string{"", "   ", "\t \n"} {
            if err := s.Rename(id, name); !errors.Is(err, product.ErrTourRule) {
                t.Errorf("ad %q icin ErrTourRule beklenirken %v geldi", name, err)
            }
        }
        if info := mustInfo(t, s, id); info.Name != "Eski" {
            t.Errorf("ad Eski kalmaliyken %q geldi", info.Name)
        }
    })
    t.Run("Rename tur yoksa ve ad bossa once ErrTourNotFound dondurur", func(t *testing.T) {
        s := newSvc()
        if err := s.Rename(99, ""); !errors.Is(err, product.ErrTourNotFound) {
            t.Errorf("ErrTourNotFound beklenirken %v geldi", err)
        }
    })
}

func TestHandleCreate(t *testing.T) {
    t.Run("gecerli POST ile 201 ve sayisal id doner", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "POST", "/tours", map[string]string{"name": "Kapadokya", "capacity": "3"})
        expectStatus(t, status, 201)
        if id := intField(t, body, "id"); id != 1 {
            t.Errorf("id 1 beklenirken %d geldi", id)
        }
    })
    t.Run("ardisik POST kimlikleri 1 ve 2 olur", func(t *testing.T) {
        s := newSvc()
        product.HandleTour(s, "POST", "/tours", map[string]string{"name": "A", "capacity": "1"})
        status, body := product.HandleTour(s, "POST", "/tours", map[string]string{"name": "B", "capacity": "1"})
        expectStatus(t, status, 201)
        if id := intField(t, body, "id"); id != 2 {
            t.Errorf("id 2 beklenirken %d geldi", id)
        }
    })
    t.Run("eksik name veya capacity alani 400 dondurur", func(t *testing.T) {
        s := newSvc()
        for _, b := range []map[string]string{{"capacity": "3"}, {"name": "X"}} {
            status, body := product.HandleTour(s, "POST", "/tours", b)
            expectStatus(t, status, 400)
            hasError(t, body)
        }
    })
    t.Run("sayi olmayan kapasite 400 dondurur", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "POST", "/tours", map[string]string{"name": "X", "capacity": "abc"})
        expectStatus(t, status, 400)
        hasError(t, body)
    })
    t.Run("kapasite sifir veya negatifse 400 dondurur", func(t *testing.T) {
        s := newSvc()
        for _, c := range []string{"0", "-2"} {
            status, body := product.HandleTour(s, "POST", "/tours", map[string]string{"name": "X", "capacity": c})
            expectStatus(t, status, 400)
            hasError(t, body)
        }
    })
    t.Run("kapasite tam 1 ise 201 doner", func(t *testing.T) {
        s := newSvc()
        status, _ := product.HandleTour(s, "POST", "/tours", map[string]string{"name": "X", "capacity": "1"})
        expectStatus(t, status, 201)
    })
    t.Run("bos veya bosluk ad 400 dondurur", func(t *testing.T) {
        s := newSvc()
        for _, n := range []string{"", "   "} {
            status, body := product.HandleTour(s, "POST", "/tours", map[string]string{"name": n, "capacity": "2"})
            expectStatus(t, status, 400)
            hasError(t, body)
        }
    })
}

func TestHandleBook(t *testing.T) {
    t.Run("gecerli kisi kaydi 201 ve kalan sayisi dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 2)
        status, body := product.HandleTour(s, "POST", "/tours/1/bookings", map[string]string{"person": "Ali"})
        expectStatus(t, status, 201)
        if r := intField(t, body, "remaining"); r != 1 {
            t.Errorf("remaining 1 beklenirken %d geldi", r)
        }
    })
    t.Run("olmayan tur icin kayit istegi 404 dondurur", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "POST", "/tours/99/bookings", map[string]string{"person": "Ali"})
        expectStatus(t, status, 404)
        hasError(t, body)
    })
    t.Run("olmayan turda kisi eksikse 404 kazanir", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "POST", "/tours/99/bookings", map[string]string{})
        expectStatus(t, status, 404)
        hasError(t, body)
    })
    t.Run("mevcut turda kisi eksik veya bossa 409 dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 2)
        for _, b := range []map[string]string{{}, {"person": ""}} {
            status, body := product.HandleTour(s, "POST", "/tours/1/bookings", b)
            expectStatus(t, status, 409)
            hasError(t, body)
        }
    })
    t.Run("dolu tur icin kayit istegi 409 dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 1)
        product.HandleTour(s, "POST", "/tours/1/bookings", map[string]string{"person": "Ali"})
        status, body := product.HandleTour(s, "POST", "/tours/1/bookings", map[string]string{"person": "Veli"})
        expectStatus(t, status, 409)
        hasError(t, body)
    })
    t.Run("ayni kisinin ikinci kaydi 409 dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 5)
        product.HandleTour(s, "POST", "/tours/1/bookings", map[string]string{"person": "Ali"})
        status, body := product.HandleTour(s, "POST", "/tours/1/bookings", map[string]string{"person": "Ali"})
        expectStatus(t, status, 409)
        hasError(t, body)
    })
    t.Run("sayi olmayan tur kimligi kayit istegini 404 yapar", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "POST", "/tours/abc/bookings", map[string]string{"person": "Ali"})
        expectStatus(t, status, 404)
        hasError(t, body)
    })
}

func TestHandleCancel(t *testing.T) {
    t.Run("DELETE istegi yol sirasiyla tours, tur kimligi, bookings ve kisi adi olarak verilirse kayitli kisi silinir ve 200 ile kalan sayisi doner", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 2)
        mustBook(t, s, 1, "Ali")
        status, body := product.HandleTour(s, "DELETE", "/tours/1/bookings/Ali", nil)
        expectStatus(t, status, 200)
        if r := intField(t, body, "remaining"); r != 2 {
            t.Errorf("remaining 2 beklenirken %d geldi", r)
        }
    })
    t.Run("olmayan tur icin iptal istegi 404 dondurur", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "DELETE", "/tours/99/bookings/Ali", nil)
        expectStatus(t, status, 404)
        hasError(t, body)
    })
    t.Run("DELETE istegi yol sirasiyla tours, tur kimligi, bookings ve kisi adi olarak verilirse kayitli olmayan kisi icin 409 ve hata govdesi doner", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 2)
        status, body := product.HandleTour(s, "DELETE", "/tours/1/bookings/Ayse", nil)
        expectStatus(t, status, 409)
        hasError(t, body)
    })
    t.Run("sayi olmayan tur kimligi iptal istegini 404 yapar", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "DELETE", "/tours/x/bookings/Ali", nil)
        expectStatus(t, status, 404)
        hasError(t, body)
    })
}

func TestHandleGet(t *testing.T) {
    t.Run("GET ile 200 ve tum alanlar doner", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Kapadokya", 3)
        mustBook(t, s, 1, "Ali")
        mustBook(t, s, 1, "Veli")
        status, body := product.HandleTour(s, "GET", "/tours/1", nil)
        expectStatus(t, status, 200)
        if name, ok := body["name"].(string); !ok || name != "Kapadokya" {
            t.Errorf("name Kapadokya beklenirken %v geldi", body["name"])
        }
        if c := intField(t, body, "capacity"); c != 3 {
            t.Errorf("capacity 3 beklenirken %d geldi", c)
        }
        if r := intField(t, body, "remaining"); r != 1 {
            t.Errorf("remaining 1 beklenirken %d geldi", r)
        }
        if a, ok := body["attendees"].([]string); !ok || !sameStrings(a, []string{"Ali", "Veli"}) {
            t.Errorf("attendees [Ali Veli] beklenirken %v geldi", body["attendees"])
        }
    })
    t.Run("bos turda attendees bos liste olarak doner", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 2)
        _, body := product.HandleTour(s, "GET", "/tours/1", nil)
        if a, ok := body["attendees"].([]string); !ok || len(a) != 0 {
            t.Errorf("bos []string beklenirken %v geldi", body["attendees"])
        }
    })
    t.Run("olmayan tur icin GET 404 dondurur", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "GET", "/tours/99", nil)
        expectStatus(t, status, 404)
        hasError(t, body)
    })
    t.Run("sayi olmayan tur kimligi icin GET 404 dondurur", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "GET", "/tours/abc", nil)
        expectStatus(t, status, 404)
        hasError(t, body)
    })
}

func TestHandlePatch(t *testing.T) {
    t.Run("PATCH gecerli ad ile 200 ve GET govdesini yeni adla dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Eski", 3)
        mustBook(t, s, 1, "Ali")
        status, body := product.HandleTour(s, "PATCH", "/tours/1", map[string]string{"name": "Yeni"})
        expectStatus(t, status, 200)
        _, get := product.HandleTour(s, "GET", "/tours/1", nil)
        if name, ok := body["name"].(string); !ok || name != "Yeni" {
            t.Errorf("name Yeni beklenirken %v geldi", body["name"])
        }
        if name, ok := get["name"].(string); !ok || name != "Yeni" {
            t.Errorf("GET name Yeni beklenirken %v geldi", get["name"])
        }
        if c := intField(t, body, "capacity"); c != 3 {
            t.Errorf("capacity 3 beklenirken %d geldi", c)
        }
        if r := intField(t, body, "remaining"); r != 2 {
            t.Errorf("remaining 2 beklenirken %d geldi", r)
        }
        if a, ok := body["attendees"].([]string); !ok || !sameStrings(a, []string{"Ali"}) {
            t.Errorf("attendees [Ali] beklenirken %v geldi", body["attendees"])
        }
    })
    t.Run("PATCH olmayan tur icin 404 dondurur", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "PATCH", "/tours/99", map[string]string{"name": "Yeni"})
        expectStatus(t, status, 404)
        hasError(t, body)
    })
    t.Run("PATCH olmayan turda ad eksikse 404 kazanir", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "PATCH", "/tours/99", nil)
        expectStatus(t, status, 404)
        hasError(t, body)
    })
    t.Run("PATCH ad eksikse 400 ve hata govdesi dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Eski", 2)
        status, body := product.HandleTour(s, "PATCH", "/tours/1", map[string]string{})
        expectStatus(t, status, 400)
        hasError(t, body)
    })
    t.Run("PATCH bos veya bosluk ad icin 400 dondurur ve ad degismez", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Eski", 2)
        for _, n := range []string{"", "   "} {
            status, body := product.HandleTour(s, "PATCH", "/tours/1", map[string]string{"name": n})
            expectStatus(t, status, 400)
            hasError(t, body)
        }
        _, get := product.HandleTour(s, "GET", "/tours/1", nil)
        if name, ok := get["name"].(string); !ok || name != "Eski" {
            t.Errorf("ad Eski kalmaliyken %v geldi", get["name"])
        }
    })
    t.Run("PATCH sayi olmayan tur kimligi icin 404 dondurur", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "PATCH", "/tours/abc", map[string]string{"name": "Yeni"})
        expectStatus(t, status, 404)
        hasError(t, body)
    })
}

func TestHandleUnknown(t *testing.T) {
    t.Run("tanimsiz yontem ve yollar 404 dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 2)
        cases := []struct{ method, path string }{
            {"PUT", "/tours"},
            {"DELETE", "/tours"},
            {"POST", "/tours/1"},
            {"GET", "/tours/1/bookings"},
            {"DELETE", "/tours/1/bookings"},
            {"GET", "/other"},
        }
        for _, c := range cases {
            status, body := product.HandleTour(s, c.method, c.path, nil)
            if status != 404 {
                t.Errorf("%s %s icin 404 beklenirken %d geldi", c.method, c.path, status)
            }
            hasError(t, body)
        }
    })
}

func TestGroupBook(t *testing.T) {
    t.Run("grup kaydi tum kisileri verilen sirayla kaydeder ve kalan koltuk sayisini azaltir", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 5)
        if err := s.BookGroup(id, []string{"Ali", "Veli"}); err != nil {
            t.Fatalf("BookGroup hata verdi: %v", err)
        }
        info := mustInfo(t, s, id)
        if !sameStrings(info.Attendees, []string{"Ali", "Veli"}) || info.Remaining != 3 {
            t.Errorf("katilimcilar [Ali Veli] kalan 3 beklenirken %v, %d geldi", info.Attendees, info.Remaining)
        }
    })
    t.Run("grup kalan koltuklardan fazlaysa tamami ErrTourRule ile reddedilir ve kayitlar degismez", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 3)
        mustBook(t, s, id, "Ali")
        if err := s.BookGroup(id, []string{"Veli", "Ayse", "Can"}); !errors.Is(err, product.ErrTourRule) {
            t.Errorf("ErrTourRule beklenirken %v geldi", err)
        }
        info := mustInfo(t, s, id)
        if !sameStrings(info.Attendees, []string{"Ali"}) || info.Remaining != 2 {
            t.Errorf("katilimcilar [Ali] kalan 2 beklenirken %v, %d geldi", info.Attendees, info.Remaining)
        }
    })
    t.Run("grup tam kalan koltuk sayisi kadarsa kabul edilir", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 3)
        mustBook(t, s, id, "Ali")
        if err := s.BookGroup(id, []string{"Veli", "Ayse"}); err != nil {
            t.Fatalf("BookGroup hata verdi: %v", err)
        }
        if info := mustInfo(t, s, id); info.Remaining != 0 {
            t.Errorf("kalan 0 beklenirken %d geldi", info.Remaining)
        }
    })
    t.Run("grupta bos veya yalnizca bosluk olan ad varsa tamami ErrTourRule ile reddedilir ve kimse kaydedilmez", func(t *testing.T) {
        groups := [][]string{{"Ali", ""}, {"   ", "Veli"}}
        for _, g := range groups {
            s := newSvc()
            id := mustCreate(t, s, "Tur", 5)
            if err := s.BookGroup(id, g); !errors.Is(err, product.ErrTourRule) {
                t.Errorf("grup %q icin ErrTourRule beklenirken %v geldi", g, err)
            }
            info := mustInfo(t, s, id)
            if len(info.Attendees) != 0 || info.Remaining != 5 {
                t.Errorf("grup %q sonrasi bos liste ve kalan 5 beklenirken %v, %d geldi", g, info.Attendees, info.Remaining)
            }
        }
    })
    t.Run("grupta zaten kayitli bir kisi varsa tamami ErrTourRule ile reddedilir ve kimse kaydedilmez", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 5)
        mustBook(t, s, id, "Ali")
        if err := s.BookGroup(id, []string{"Veli", "Ali"}); !errors.Is(err, product.ErrTourRule) {
            t.Errorf("ErrTourRule beklenirken %v geldi", err)
        }
        if info := mustInfo(t, s, id); !sameStrings(info.Attendees, []string{"Ali"}) {
            t.Errorf("katilimcilar [Ali] beklenirken %v geldi", info.Attendees)
        }
    })
    t.Run("grupta ayni isim iki kez gecerse tamami ErrTourRule ile reddedilir ve kimse kaydedilmez", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 5)
        if err := s.BookGroup(id, []string{"Ali", "Veli", "Ali"}); !errors.Is(err, product.ErrTourRule) {
            t.Errorf("ErrTourRule beklenirken %v geldi", err)
        }
        if info := mustInfo(t, s, id); len(info.Attendees) != 0 || info.Remaining != 5 {
            t.Errorf("bos liste ve kalan 5 beklenirken %v, %d geldi", info.Attendees, info.Remaining)
        }
    })
    t.Run("olmayan tur icin BookGroup ErrTourNotFound dondurur", func(t *testing.T) {
        s := newSvc()
        if err := s.BookGroup(99, []string{"Ali"}); !errors.Is(err, product.ErrTourNotFound) {
            t.Errorf("ErrTourNotFound beklenirken %v geldi", err)
        }
    })
}

func TestGroupCancel(t *testing.T) {
    t.Run("grup iptali adi gecen tum kisileri siler ve digerlerinin sirasini korur", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 5)
        mustBook(t, s, id, "Ali")
        mustBook(t, s, id, "Veli")
        mustBook(t, s, id, "Ayse")
        mustBook(t, s, id, "Can")
        if err := s.CancelGroup(id, []string{"Veli", "Can"}); err != nil {
            t.Fatalf("CancelGroup hata verdi: %v", err)
        }
        info := mustInfo(t, s, id)
        if !sameStrings(info.Attendees, []string{"Ali", "Ayse"}) || info.Remaining != 3 {
            t.Errorf("katilimcilar [Ali Ayse] kalan 3 beklenirken %v, %d geldi", info.Attendees, info.Remaining)
        }
    })
    t.Run("grupta kayitli olmayan bir ad varsa hicbir kisi silinmez ve ErrTourRule dondurulur", func(t *testing.T) {
        s := newSvc()
        id := mustCreate(t, s, "Tur", 3)
        mustBook(t, s, id, "Ali")
        mustBook(t, s, id, "Veli")
        if err := s.CancelGroup(id, []string{"Ali", "Zeynep"}); !errors.Is(err, product.ErrTourRule) {
            t.Errorf("ErrTourRule beklenirken %v geldi", err)
        }
        if info := mustInfo(t, s, id); !sameStrings(info.Attendees, []string{"Ali", "Veli"}) {
            t.Errorf("katilimcilar [Ali Veli] beklenirken %v geldi", info.Attendees)
        }
    })
    t.Run("olmayan tur icin CancelGroup ErrTourNotFound dondurur", func(t *testing.T) {
        s := newSvc()
        if err := s.CancelGroup(99, []string{"Ali"}); !errors.Is(err, product.ErrTourNotFound) {
            t.Errorf("ErrTourNotFound beklenirken %v geldi", err)
        }
    })
}

func TestHandleGroup(t *testing.T) {
    t.Run("grup kayit istegi 201 ve kalan koltuk sayisini dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 3)
        status, body := product.HandleTour(s, "POST", "/tours/1/group-bookings", map[string]string{"people": "Ali,Veli"})
        expectStatus(t, status, 201)
        if r := intField(t, body, "remaining"); r != 1 {
            t.Errorf("remaining 1 beklenirken %d geldi", r)
        }
    })
    t.Run("grup kayit istegi people degerini virgulle boler ve isimleri oldugu gibi alir", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 3)
        status, _ := product.HandleTour(s, "POST", "/tours/1/group-bookings", map[string]string{"people": "Ali, Veli"})
        expectStatus(t, status, 201)
        _, get := product.HandleTour(s, "GET", "/tours/1", nil)
        if a, ok := get["attendees"].([]string); !ok || !sameStrings(a, []string{"Ali", " Veli"}) {
            t.Errorf("attendees [Ali  Veli] beklenirken %v geldi", get["attendees"])
        }
    })
    t.Run("grup kayit istegi olmayan veya sayi olmayan tur kimliginde 404 dondurur", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "POST", "/tours/99/group-bookings", map[string]string{"people": "Ali"})
        expectStatus(t, status, 404)
        hasError(t, body)
        status, body = product.HandleTour(s, "POST", "/tours/abc/group-bookings", map[string]string{"people": "Ali"})
        expectStatus(t, status, 404)
        hasError(t, body)
    })
    t.Run("grup kayit istegi kapasiteyi asarsa 409 dondurur ve kimse eklenmez", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 2)
        status, body := product.HandleTour(s, "POST", "/tours/1/group-bookings", map[string]string{"people": "Ali,Veli,Ayse"})
        expectStatus(t, status, 409)
        hasError(t, body)
        _, get := product.HandleTour(s, "GET", "/tours/1", nil)
        if a, _ := get["attendees"].([]string); len(a) != 0 {
            t.Errorf("katilimci olmamaliydi, %v geldi", get["attendees"])
        }
    })
    t.Run("grup kayit istegi tekrar eden isimde 409 dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 5)
        status, body := product.HandleTour(s, "POST", "/tours/1/group-bookings", map[string]string{"people": "Ali,Ali"})
        expectStatus(t, status, 409)
        hasError(t, body)
    })
    t.Run("grup kayit istegi people alani eksikse 409 ve hata govdesi dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 2)
        status, body := product.HandleTour(s, "POST", "/tours/1/group-bookings", map[string]string{})
        expectStatus(t, status, 409)
        hasError(t, body)
    })
    t.Run("DELETE group-bookings yoluyla grup iptal istegi 200 ve kalan koltuk sayisini dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 3)
        mustBook(t, s, 1, "Ali")
        mustBook(t, s, 1, "Veli")
        status, body := product.HandleTour(s, "DELETE", "/tours/1/group-bookings", map[string]string{"people": "Ali,Veli"})
        expectStatus(t, status, 200)
        if r := intField(t, body, "remaining"); r != 3 {
            t.Errorf("remaining 3 beklenirken %d geldi", r)
        }
    })
    t.Run("DELETE group-bookings yoluyla grup iptal istegi kayitli olmayan kisi icerirse 409 dondurur ve kayitlar degismez", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 3)
        mustBook(t, s, 1, "Ali")
        status, body := product.HandleTour(s, "DELETE", "/tours/1/group-bookings", map[string]string{"people": "Ali,Ayse"})
        expectStatus(t, status, 409)
        hasError(t, body)
        _, get := product.HandleTour(s, "GET", "/tours/1", nil)
        if a, ok := get["attendees"].([]string); !ok || !sameStrings(a, []string{"Ali"}) {
            t.Errorf("attendees [Ali] beklenirken %v geldi", get["attendees"])
        }
    })
    t.Run("grup iptal istegi olmayan veya sayi olmayan tur kimliginde 404 dondurur", func(t *testing.T) {
        s := newSvc()
        status, body := product.HandleTour(s, "DELETE", "/tours/99/group-bookings", map[string]string{"people": "Ali"})
        expectStatus(t, status, 404)
        hasError(t, body)
        status, body = product.HandleTour(s, "DELETE", "/tours/abc/group-bookings", map[string]string{"people": "Ali"})
        expectStatus(t, status, 404)
        hasError(t, body)
    })
    t.Run("DELETE group-bookings yoluyla grup iptal istegi people alani eksikse 409 dondurur", func(t *testing.T) {
        s := newSvc()
        mustCreate(t, s, "Tur", 2)
        status, body := product.HandleTour(s, "DELETE", "/tours/1/group-bookings", map[string]string{})
        expectStatus(t, status, 409)
        hasError(t, body)
    })
}
