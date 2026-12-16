package product_test

import (
    "errors"
    "testing"

    "product"
)

func mustClient(t *testing.T, id int, name, phone string) product.Client {
    t.Helper()
    c, err := product.NewClient(id, name, phone)
    if err != nil {
        t.Fatalf("NewClient(%d, %q, %q) hata verdi: %v", id, name, phone, err)
    }
    return c
}

func mustAdd(t *testing.T, r *product.ClientRepo, id int, name, phone string) {
    t.Helper()
    if err := r.Add(mustClient(t, id, name, phone)); err != nil {
        t.Fatalf("Add(%d) hata verdi: %v", id, err)
    }
}

func mustRegister(t *testing.T, s *product.ClientService, name, phone string) product.Client {
    t.Helper()
    c, err := s.Register(name, phone)
    if err != nil {
        t.Fatalf("Register(%q, %q) hata verdi: %v", name, phone, err)
    }
    return c
}

func wantBadClient(t *testing.T, id int, name, phone string) {
    t.Helper()
    _, err := product.NewClient(id, name, phone)
    if !errors.Is(err, product.ErrBadClient) {
        t.Errorf("NewClient(%d, %q, %q): ErrBadClient bekleniyordu, alinan %v", id, name, phone, err)
    }
}

func wantGoodClient(t *testing.T, id int, name, phone string) {
    t.Helper()
    if _, err := product.NewClient(id, name, phone); err != nil {
        t.Errorf("NewClient(%d, %q, %q) kabul etmeliydi, hata: %v", id, name, phone, err)
    }
}

func wantBadDump(t *testing.T, text string) {
    t.Helper()
    _, err := product.LoadClients(text)
    if !errors.Is(err, product.ErrBadDump) {
        t.Errorf("LoadClients(%q): ErrBadDump bekleniyordu, alinan %v", text, err)
    }
}

func idsOf(cs []product.Client) []int {
    ids := []int{}
    for _, c := range cs {
        ids = append(ids, c.ID)
    }
    return ids
}

func sameInts(a, b []int) bool {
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

func TestClientRecord(t *testing.T) {
    t.Run("NewClient geçerli id, ad ve telefonla Client döndürür; ID, Name ve Phone girdiye eşittir", func(t *testing.T) {
        c, err := product.NewClient(7, "Ayse Yilmaz", "+905551234567")
        if err != nil {
            t.Fatalf("beklenmeyen hata: %v", err)
        }
        if c.ID != 7 || c.Name != "Ayse Yilmaz" || c.Phone != "+905551234567" {
            t.Errorf("alinan Client %+v", c)
        }
    })
    t.Run("NewClient id 1'i ve boşluk içeren adı kabul eder", func(t *testing.T) {
        wantGoodClient(t, 1, "Ali Veli", "5551234")
    })
    t.Run("NewClient id 0 ve negatif id için ErrBadClient verir", func(t *testing.T) {
        wantBadClient(t, 0, "Ali", "5551234")
        wantBadClient(t, -1, "Ali", "5551234")
    })
    t.Run("NewClient boş ya da yalnız boşluklardan oluşan ad için ErrBadClient verir", func(t *testing.T) {
        for _, name := range []string{"", "   ", "\t \t"} {
            wantBadClient(t, 1, name, "5551234")
        }
    })
    t.Run("NewClient ad '|' karakteri içerdiğinde ErrBadClient verir", func(t *testing.T) {
        wantBadClient(t, 1, "Ali|Veli", "5551234")
    })
    t.Run("NewClient ad satır sonu içerdiğinde ErrBadClient verir", func(t *testing.T) {
        wantBadClient(t, 1, "Ali\nVeli", "5551234")
    })
    t.Run("NewClient telefonda 7 ve 15 rakamı, '+' isteğe bağlı olarak kabul eder", func(t *testing.T) {
        wantGoodClient(t, 1, "Ali", "+1234567")
        wantGoodClient(t, 1, "Ali", "1234567")
        wantGoodClient(t, 1, "Ali", "+123456789012345")
        wantGoodClient(t, 1, "Ali", "123456789012345")
    })
    t.Run("NewClient telefonda 6 ya da 16 rakam olduğunda ErrBadClient verir", func(t *testing.T) {
        wantBadClient(t, 1, "Ali", "123456")
        wantBadClient(t, 1, "Ali", "+123456")
        wantBadClient(t, 1, "Ali", "1234567890123456")
        wantBadClient(t, 1, "Ali", "+1234567890123456")
    })
    t.Run("NewClient telefon rakam olmayan karakter ya da birden fazla '+' içerdiğinde ErrBadClient verir", func(t *testing.T) {
        wantBadClient(t, 1, "Ali", "555-1234567")
        wantBadClient(t, 1, "Ali", "+12a4567890")
        wantBadClient(t, 1, "Ali", "++1234567")
        wantBadClient(t, 1, "Ali", "12+34567890")
    })
}

func TestClientRepo(t *testing.T) {
    t.Run("NewClientRepo boş depo verir: All boş, Dump boş metin", func(t *testing.T) {
        r := product.NewClientRepo()
        if n := len(r.All()); n != 0 {
            t.Errorf("All uzunluğu %d, beklenen 0", n)
        }
        if d := r.Dump(); d != "" {
            t.Errorf("Dump %q, beklenen boş metin", d)
        }
    })
    t.Run("Add sonrası Get aynı Client'ı döndürür", func(t *testing.T) {
        r := product.NewClientRepo()
        c := mustClient(t, 3, "Ali", "5551234")
        if err := r.Add(c); err != nil {
            t.Fatalf("Add hata verdi: %v", err)
        }
        got, err := r.Get(3)
        if err != nil {
            t.Fatalf("Get hata verdi: %v", err)
        }
        if got != c {
            t.Errorf("Get %+v, beklenen %+v", got, c)
        }
    })
    t.Run("Add aynı ID ile ikinci kez çağrılırsa ErrDuplicateClient verir ve ilk kayıt korunur", func(t *testing.T) {
        r := product.NewClientRepo()
        mustAdd(t, r, 1, "Ali", "5551234")
        err := r.Add(mustClient(t, 1, "Veli", "5559876"))
        if !errors.Is(err, product.ErrDuplicateClient) {
            t.Fatalf("ErrDuplicateClient bekleniyordu, alinan %v", err)
        }
        got, err := r.Get(1)
        if err != nil || got.Name != "Ali" {
            t.Errorf("ilk kayıt korunmadı: %+v, hata %v", got, err)
        }
    })
    t.Run("Get olmayan ID için ErrClientNotFound verir", func(t *testing.T) {
        r := product.NewClientRepo()
        _, err := r.Get(5)
        if !errors.Is(err, product.ErrClientNotFound) {
            t.Errorf("ErrClientNotFound bekleniyordu, alinan %v", err)
        }
    })
    t.Run("Update var olan kaydı aynı ID ile yeni değerlerle değiştirir", func(t *testing.T) {
        r := product.NewClientRepo()
        mustAdd(t, r, 1, "Ali", "5551234")
        if err := r.Update(mustClient(t, 1, "Veli", "5550000")); err != nil {
            t.Fatalf("Update hata verdi: %v", err)
        }
        got, err := r.Get(1)
        if err != nil {
            t.Fatalf("Get hata verdi: %v", err)
        }
        if got.Name != "Veli" || got.Phone != "5550000" {
            t.Errorf("Update sonrası kayıt %+v", got)
        }
    })
    t.Run("Update olmayan ID için ErrClientNotFound verir ve depoya kayıt eklemez", func(t *testing.T) {
        r := product.NewClientRepo()
        err := r.Update(mustClient(t, 9, "Ali", "5551234"))
        if !errors.Is(err, product.ErrClientNotFound) {
            t.Fatalf("ErrClientNotFound bekleniyordu, alinan %v", err)
        }
        if n := len(r.All()); n != 0 {
            t.Errorf("depo uzunluğu %d, beklenen 0", n)
        }
    })
    t.Run("Remove kaydı siler; sonrasında Get ErrClientNotFound verir", func(t *testing.T) {
        r := product.NewClientRepo()
        mustAdd(t, r, 1, "Ali", "5551234")
        if err := r.Remove(1); err != nil {
            t.Fatalf("Remove hata verdi: %v", err)
        }
        _, err := r.Get(1)
        if !errors.Is(err, product.ErrClientNotFound) {
            t.Errorf("Remove sonrası Get ErrClientNotFound bekleniyordu, alinan %v", err)
        }
    })
    t.Run("Remove olmayan ID için ErrClientNotFound verir", func(t *testing.T) {
        r := product.NewClientRepo()
        err := r.Remove(4)
        if !errors.Is(err, product.ErrClientNotFound) {
            t.Errorf("ErrClientNotFound bekleniyordu, alinan %v", err)
        }
    })
    t.Run("All kayıtları ID sırasıyla döndürür", func(t *testing.T) {
        r := product.NewClientRepo()
        mustAdd(t, r, 3, "Can", "5553333")
        mustAdd(t, r, 1, "Ali", "5551111")
        mustAdd(t, r, 2, "Veli", "5552222")
        if ids := idsOf(r.All()); !sameInts(ids, []int{1, 2, 3}) {
            t.Errorf("All ID sırası %v, beklenen [1 2 3]", ids)
        }
    })
    t.Run("Dump her kaydı id|ad|telefon satırı yapar, satırları ID sırasıyla yeni satır karakteriyle birleştirir ve sonda satır sonu bırakmaz", func(t *testing.T) {
        r := product.NewClientRepo()
        mustAdd(t, r, 2, "Ayse", "5559876")
        mustAdd(t, r, 1, "Ali", "5551234")
        want := "1|Ali|5551234\n2|Ayse|5559876"
        if d := r.Dump(); d != want {
            t.Errorf("Dump %q, beklenen %q", d, want)
        }
    })
    t.Run("LoadClients boş metinden boş depo üretir", func(t *testing.T) {
        r, err := product.LoadClients("")
        if err != nil {
            t.Fatalf("LoadClients hata verdi: %v", err)
        }
        if n := len(r.All()); n != 0 {
            t.Errorf("depo uzunluğu %d, beklenen 0", n)
        }
    })
    t.Run("LoadClients Dump çıktısını geri okur; yeniden Dump aynı metni verir", func(t *testing.T) {
        text := "1|Ali|5551234\n2|Ayse|5559876"
        r, err := product.LoadClients(text)
        if err != nil {
            t.Fatalf("LoadClients hata verdi: %v", err)
        }
        if n := len(r.All()); n != 2 {
            t.Errorf("depo uzunluğu %d, beklenen 2", n)
        }
        if d := r.Dump(); d != text {
            t.Errorf("Dump %q, beklenen %q", d, text)
        }
    })
    t.Run("LoadClients satırı 3 alan değilse ErrBadDump verir", func(t *testing.T) {
        wantBadDump(t, "1|Ali")
        wantBadDump(t, "1|Ali|5551234|x")
        wantBadDump(t, "12")
    })
    t.Run("LoadClients id tam sayı değilse ErrBadDump verir", func(t *testing.T) {
        wantBadDump(t, "x|Ali|5551234")
        wantBadDump(t, "1.5|Ali|5551234")
    })
    t.Run("LoadClients geçersiz kayıt içeriyorsa ErrBadDump verir", func(t *testing.T) {
        wantBadDump(t, "0|Ali|5551234")
        wantBadDump(t, "1| |5551234")
        wantBadDump(t, "1|Ali|abc")
    })
    t.Run("LoadClients tekrar eden ID içeriyorsa ErrBadDump verir", func(t *testing.T) {
        wantBadDump(t, "1|Ali|5551234\n1|Veli|5559876")
    })
}

func TestClientService(t *testing.T) {
    t.Run("NewClientService verilen depoyu kullanır; Register kaydı o depoya ekler", func(t *testing.T) {
        repo := product.NewClientRepo()
        svc := product.NewClientService(repo)
        c := mustRegister(t, svc, "Ali", "5551234")
        got, err := repo.Get(c.ID)
        if err != nil {
            t.Fatalf("Register sonrası Get hata verdi: %v", err)
        }
        if got.Name != "Ali" || got.Phone != "5551234" {
            t.Errorf("depodaki kayıt %+v", got)
        }
    })
    t.Run("Register boş depoda ID 1 verir", func(t *testing.T) {
        svc := product.NewClientService(product.NewClientRepo())
        c := mustRegister(t, svc, "Ali", "5551234")
        if c.ID != 1 {
            t.Errorf("ID %d, beklenen 1", c.ID)
        }
    })
    t.Run("Register yeni ID'yi en büyük mevcut ID artı 1 yapar", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 5, "Ali", "5551111")
        mustAdd(t, repo, 2, "Veli", "5552222")
        svc := product.NewClientService(repo)
        c := mustRegister(t, svc, "Can", "5553333")
        if c.ID != 6 {
            t.Errorf("ID %d, beklenen 6", c.ID)
        }
    })
    t.Run("Register ardışık kayıtlarda ID'yi bir artırır", func(t *testing.T) {
        svc := product.NewClientService(product.NewClientRepo())
        a := mustRegister(t, svc, "Ali", "5551234")
        b := mustRegister(t, svc, "Veli", "5552222")
        if a.ID != 1 || b.ID != 2 {
            t.Errorf("ID'ler %d ve %d, beklenen 1 ve 2", a.ID, b.ID)
        }
    })
    t.Run("Register kayıtlı bir telefonla ErrPhoneTaken verir", func(t *testing.T) {
        svc := product.NewClientService(product.NewClientRepo())
        mustRegister(t, svc, "Ali", "5551234")
        _, err := svc.Register("Veli", "5551234")
        if !errors.Is(err, product.ErrPhoneTaken) {
            t.Errorf("ErrPhoneTaken bekleniyordu, alinan %v", err)
        }
    })
    t.Run("Register geçersiz ad ya da telefonla ErrBadClient verir", func(t *testing.T) {
        svc := product.NewClientService(product.NewClientRepo())
        cases := [][2]string{{"", "5551234"}, {"Ali", "12"}, {"A|B", "5553333"}}
        for _, cs := range cases {
            _, err := svc.Register(cs[0], cs[1])
            if !errors.Is(err, product.ErrBadClient) {
                t.Errorf("Register(%q, %q): ErrBadClient bekleniyordu, alinan %v", cs[0], cs[1], err)
            }
        }
    })
    t.Run("Rename adı değiştirir, ID ve telefonu korur ve güncel Client'ı döndürür", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551234")
        svc := product.NewClientService(repo)
        c, err := svc.Rename(1, "Veli")
        if err != nil {
            t.Fatalf("Rename hata verdi: %v", err)
        }
        if c.ID != 1 || c.Name != "Veli" || c.Phone != "5551234" {
            t.Errorf("Rename dönüşü %+v", c)
        }
        got, err := repo.Get(1)
        if err != nil || got.Name != "Veli" {
            t.Errorf("depodaki kayıt %+v, hata %v", got, err)
        }
    })
    t.Run("Rename olmayan ID için ErrClientNotFound verir", func(t *testing.T) {
        svc := product.NewClientService(product.NewClientRepo())
        _, err := svc.Rename(4, "Veli")
        if !errors.Is(err, product.ErrClientNotFound) {
            t.Errorf("ErrClientNotFound bekleniyordu, alinan %v", err)
        }
    })
    t.Run("Rename geçersiz ad için ErrBadClient verir", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551234")
        svc := product.NewClientService(repo)
        if _, err := svc.Rename(1, ""); !errors.Is(err, product.ErrBadClient) {
            t.Errorf("boş ad: ErrBadClient bekleniyordu, alinan %v", err)
        }
        if _, err := svc.Rename(1, "A|B"); !errors.Is(err, product.ErrBadClient) {
            t.Errorf("'|' içeren ad: ErrBadClient bekleniyordu, alinan %v", err)
        }
    })
    t.Run("Search ön eki adın başıyla büyük ya da küçük harf farkı olmadan eşleştirir", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551111")
        mustAdd(t, repo, 2, "Alp", "5552222")
        mustAdd(t, repo, 3, "Ayla", "5553333")
        mustAdd(t, repo, 4, "Veli", "5554444")
        svc := product.NewClientService(repo)
        if ids := idsOf(svc.Search("AL")); !sameInts(ids, []int{1, 2}) {
            t.Errorf("Search(\"AL\") ID'leri %v, beklenen [1 2]", ids)
        }
        if ids := idsOf(svc.Search("ali")); !sameInts(ids, []int{1}) {
            t.Errorf("Search(\"ali\") ID'leri %v, beklenen [1]", ids)
        }
    })
    t.Run("Search eşleşenleri ada göre sıralar, eşit adlarda ID'ye göre sıralar", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 3, "Ali", "5551111")
        mustAdd(t, repo, 1, "Ali", "5552222")
        mustAdd(t, repo, 2, "Alp", "5553333")
        svc := product.NewClientService(repo)
        if ids := idsOf(svc.Search("Al")); !sameInts(ids, []int{1, 3, 2}) {
            t.Errorf("Search ID sırası %v, beklenen [1 3 2]", ids)
        }
    })
    t.Run("Search önek adın başında değilse eşleşme saymaz", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551111")
        mustAdd(t, repo, 2, "Mehmet Ali", "5552222")
        svc := product.NewClientService(repo)
        if ids := idsOf(svc.Search("Ali")); !sameInts(ids, []int{1}) {
            t.Errorf("Search ID'leri %v, beklenen [1]", ids)
        }
    })
    t.Run("Search eşleşme yoksa boş liste döndürür", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551111")
        svc := product.NewClientService(repo)
        if n := len(svc.Search("Zz")); n != 0 {
            t.Errorf("Search uzunluğu %d, beklenen 0", n)
        }
    })
    t.Run("Export deponun Dump çıktısını döndürür", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 2, "Ayse", "5559876")
        mustAdd(t, repo, 1, "Ali", "5551234")
        svc := product.NewClientService(repo)
        want := "1|Ali|5551234\n2|Ayse|5559876"
        if e := svc.Export(); e != want || e != repo.Dump() {
            t.Errorf("Export %q, beklenen %q", e, want)
        }
    })
    t.Run("Import metindeki kayıtlarla depoyu değiştirir; eski kayıtlar kalmaz", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Eski", "5550001")
        svc := product.NewClientService(repo)
        if err := svc.Import("2|Ayse|5559876\n3|Can|5550000"); err != nil {
            t.Fatalf("Import hata verdi: %v", err)
        }
        if ids := idsOf(repo.All()); !sameInts(ids, []int{2, 3}) {
            t.Errorf("depo ID'leri %v, beklenen [2 3]", ids)
        }
        if _, err := repo.Get(1); !errors.Is(err, product.ErrClientNotFound) {
            t.Errorf("eski kayıt için ErrClientNotFound bekleniyordu, alinan %v", err)
        }
    })
    t.Run("Import geçersiz metinle ErrBadDump verir ve depo değişmez", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551234")
        svc := product.NewClientService(repo)
        before := repo.Dump()
        err := svc.Import("2|Ayse|5559876\nbozuk")
        if !errors.Is(err, product.ErrBadDump) {
            t.Fatalf("ErrBadDump bekleniyordu, alinan %v", err)
        }
        if after := repo.Dump(); after != before {
            t.Errorf("depo değişti: %q, önce %q", after, before)
        }
    })
    t.Run("Import sonrası Export aynı metni verir", func(t *testing.T) {
        svc := product.NewClientService(product.NewClientRepo())
        text := "1|Ali|5551234\n2|Ayse|5559876"
        if err := svc.Import(text); err != nil {
            t.Fatalf("Import hata verdi: %v", err)
        }
        if e := svc.Export(); e != text {
            t.Errorf("Export %q, beklenen %q", e, text)
        }
    })
}

func TestClientSearchPhoneAndRemove(t *testing.T) {
    t.Run("Search telefon önekiyle eşleşen müşteriyi döndürür", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551234")
        mustAdd(t, repo, 2, "Veli", "5559876")
        mustAdd(t, repo, 3, "Can", "5440000")
        svc := product.NewClientService(repo)
        if ids := idsOf(svc.Search("5551")); !sameInts(ids, []int{1}) {
            t.Errorf("Search(\"5551\") ID'leri %v, beklenen [1]", ids)
        }
    })
    t.Run("Search '+' ile başlayan telefon önekini kayıtlı telefonun başıyla eşleştirir", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "+905551234567")
        mustAdd(t, repo, 2, "Veli", "5559876")
        svc := product.NewClientService(repo)
        if ids := idsOf(svc.Search("+90")); !sameInts(ids, []int{1}) {
            t.Errorf("Search(\"+90\") ID'leri %v, beklenen [1]", ids)
        }
    })
    t.Run("Search telefon önekinin başında olmayan eşleşmeyi saymaz", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "15551234")
        svc := product.NewClientService(repo)
        if ids := idsOf(svc.Search("555")); !sameInts(ids, []int{}) {
            t.Errorf("Search(\"555\") ID'leri %v, beklenen boş", ids)
        }
    })
    t.Run("Search adı ve telefonu aynı önekle eşleşen müşteriyi yalnızca bir kez döndürür", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "+90 Ali", "+905551234567")
        svc := product.NewClientService(repo)
        if ids := idsOf(svc.Search("+90")); !sameInts(ids, []int{1}) {
            t.Errorf("Search(\"+90\") ID'leri %v, beklenen [1]", ids)
        }
    })
    t.Run("Search telefonla eşleşenleri de ada göre, eşitlikte ID'ye göre sıralar", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Zeynep", "5550001")
        mustAdd(t, repo, 2, "Ali", "5557777")
        mustAdd(t, repo, 3, "Can", "5550002")
        mustAdd(t, repo, 4, "Ali", "5558888")
        svc := product.NewClientService(repo)
        if ids := idsOf(svc.Search("555")); !sameInts(ids, []int{2, 4, 3, 1}) {
            t.Errorf("Search ID sırası %v, beklenen [2 4 3 1]", ids)
        }
    })
    t.Run("Remove sonrası Search silinen müşteriyi döndürmez", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551234")
        mustAdd(t, repo, 2, "Veli", "5559876")
        svc := product.NewClientService(repo)
        if err := svc.Remove(1); err != nil {
            t.Fatalf("Remove hata verdi: %v", err)
        }
        if ids := idsOf(svc.Search("555")); !sameInts(ids, []int{2}) {
            t.Errorf("Search ID'leri %v, beklenen [2]", ids)
        }
    })
    t.Run("Remove verilen ID'li müşteriyi depodan siler ve nil hata döndürür", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551234")
        mustAdd(t, repo, 2, "Veli", "5559876")
        svc := product.NewClientService(repo)
        if err := svc.Remove(1); err != nil {
            t.Fatalf("Remove hata verdi: %v", err)
        }
        if ids := idsOf(repo.All()); !sameInts(ids, []int{2}) {
            t.Errorf("depo ID'leri %v, beklenen [2]", ids)
        }
    })
    t.Run("Remove ile silinen müşteri için Get ErrClientNotFound verir", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551234")
        svc := product.NewClientService(repo)
        if err := svc.Remove(1); err != nil {
            t.Fatalf("Remove hata verdi: %v", err)
        }
        if _, err := repo.Get(1); !errors.Is(err, product.ErrClientNotFound) {
            t.Errorf("ErrClientNotFound bekleniyordu, alinan %v", err)
        }
    })
    t.Run("Remove olmayan ID için ErrClientNotFound verir ve depoyu değiştirmez", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551234")
        svc := product.NewClientService(repo)
        if err := svc.Remove(7); !errors.Is(err, product.ErrClientNotFound) {
            t.Fatalf("ErrClientNotFound bekleniyordu, alinan %v", err)
        }
        if ids := idsOf(repo.All()); !sameInts(ids, []int{1}) {
            t.Errorf("depo ID'leri %v, beklenen [1]", ids)
        }
    })
    t.Run("Remove aynı müşteriyi ikinci kez silmeye çalışınca ErrClientNotFound verir", func(t *testing.T) {
        repo := product.NewClientRepo()
        mustAdd(t, repo, 1, "Ali", "5551234")
        svc := product.NewClientService(repo)
        if err := svc.Remove(1); err != nil {
            t.Fatalf("ilk Remove hata verdi: %v", err)
        }
        if err := svc.Remove(1); !errors.Is(err, product.ErrClientNotFound) {
            t.Errorf("ikinci Remove için ErrClientNotFound bekleniyordu, alinan %v", err)
        }
    })
}
