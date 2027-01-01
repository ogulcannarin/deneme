package product_test

import (
    "errors"
    "strings"
    "testing"

    "product"
)

var lf = string(rune(10))

func newSvc() (*product.SeminarService, *product.SeminarRepo) {
	r := product.NewSeminarRepo()
	return product.NewSeminarService(r), r
}

func openSem(t *testing.T, svc *product.SeminarService, code string, seats int) {
	t.Helper()
	if _, err := svc.Open(code, "Title "+code, seats); err != nil {
		t.Fatalf("Open(%q, %d) unexpected error: %v", code, seats, err)
	}
}

func TestSeminarRecord(t *testing.T) {
	t.Run("NewSeminar, üç büyük ASCII harf ve ardından üç rakamdan oluşan kodu kabul eder ve alanları olduğu gibi tutar", func(t *testing.T) {
		s, err := product.NewSeminar("MAT101", "Matematik", 30)
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if s.Code != "MAT101" || s.Title != "Matematik" || s.Seats != 30 {
			t.Errorf("got %+v, want Code MAT101, Title Matematik, Seats 30", s)
		}
	})

	t.Run("NewSeminar, sınır kodları AAA000 ve ZZZ999 kabul eder", func(t *testing.T) {
		for _, c := range []string{"AAA000", "ZZZ999"} {
			if _, err := product.NewSeminar(c, "T", 1); err != nil {
				t.Errorf("NewSeminar(%q) unexpected error: %v", c, err)
			}
		}
	})

	t.Run("NewSeminar, üç harf ve üç rakam biçiminde olmayan kodları ErrBadSeminar ile reddeder", func(t *testing.T) {
		bad := []string{"mat101", "MAT10", "MAT1010", "MA1101", "MATT01", "101MAT", "MAT1O1", "MÄT101", "MAT-01", ""}
		for _, c := range bad {
			_, err := product.NewSeminar(c, "T", 2)
			if !errors.Is(err, product.ErrBadSeminar) {
				t.Errorf("NewSeminar(%q) error = %v, want ErrBadSeminar", c, err)
			}
		}
	})

	t.Run("NewSeminar, boş başlığı ErrBadSeminar ile reddeder", func(t *testing.T) {
		_, err := product.NewSeminar("MAT101", "", 2)
		if !errors.Is(err, product.ErrBadSeminar) {
			t.Errorf("error = %v, want ErrBadSeminar", err)
		}
	})

	t.Run("NewSeminar, '|' veya satır sonu içeren başlığı ErrBadSeminar ile reddeder", func(t *testing.T) {
		bad := []string{"A|B", "A" + lf + "B", "|"}
		for _, title := range bad {
			_, err := product.NewSeminar("MAT101", title, 2)
			if !errors.Is(err, product.ErrBadSeminar) {
				t.Errorf("NewSeminar title %q error = %v, want ErrBadSeminar", title, err)
			}
		}
	})

	t.Run("NewSeminar, koltuk sayısı 1'den küçükse ErrBadSeminar ile reddeder ve 1'i kabul eder", func(t *testing.T) {
		for _, n := range []int{0, -1} {
			_, err := product.NewSeminar("MAT101", "T", n)
			if !errors.Is(err, product.ErrBadSeminar) {
				t.Errorf("NewSeminar seats=%d error = %v, want ErrBadSeminar", n, err)
			}
		}
		if _, err := product.NewSeminar("MAT101", "T", 1); err != nil {
			t.Errorf("NewSeminar seats=1 unexpected error: %v", err)
		}
	})
}

func TestSeminarRepo(t *testing.T) {
	t.Run("NewSeminarRepo boş bir depo verir: Codes boş, Snapshot boş metin döndürür", func(t *testing.T) {
		r := product.NewSeminarRepo()
		if n := len(r.Codes()); n != 0 {
			t.Errorf("Codes() has %d entries, want 0", n)
		}
		if s := r.Snapshot(); s != "" {
			t.Errorf("Snapshot() = %q, want empty string", s)
		}
	})

	t.Run("Add bir seminer saklar ve Get onu değiştirmeden döndürür", func(t *testing.T) {
		r := product.NewSeminarRepo()
		sem := mustSem(t, "MAT101", "Matematik", 30)
		if err := r.Add(sem); err != nil {
			t.Fatalf("Add unexpected error: %v", err)
		}
		got, err := r.Get("MAT101")
		if err != nil {
			t.Fatalf("Get unexpected error: %v", err)
		}
		if got != sem {
			t.Errorf("Get = %+v, want %+v", got, sem)
		}
	})

	t.Run("Add aynı kod varsa ErrDuplicateSeminar döndürür ve ilk seminer korunur", func(t *testing.T) {
		r := product.NewSeminarRepo()
		if err := r.Add(mustSem(t, "MAT101", "Matematik", 30)); err != nil {
			t.Fatalf("first Add unexpected error: %v", err)
		}
		err := r.Add(mustSem(t, "MAT101", "Fizik", 10))
		if !errors.Is(err, product.ErrDuplicateSeminar) {
			t.Fatalf("second Add error = %v, want ErrDuplicateSeminar", err)
		}
		got, _ := r.Get("MAT101")
		if got.Title != "Matematik" || got.Seats != 30 {
			t.Errorf("after duplicate, Get = %+v, want first seminar", got)
		}
	})

	t.Run("Get bilinmeyen kod için ErrSeminarNotFound döndürür", func(t *testing.T) {
		r := product.NewSeminarRepo()
		_, err := r.Get("MAT101")
		if !errors.Is(err, product.ErrSeminarNotFound) {
			t.Errorf("Get error = %v, want ErrSeminarNotFound", err)
		}
	})

	t.Run("Add, seminer kurallarını denetlemeden geçersiz bir seminer de saklar", func(t *testing.T) {
		r := product.NewSeminarRepo()
		raw := product.Seminar{Code: "bad", Title: "", Seats: 0}
		if err := r.Add(raw); err != nil {
			t.Fatalf("Add unexpected error: %v", err)
		}
		got, err := r.Get("bad")
		if err != nil || got != raw {
			t.Errorf("Get = %+v, %v; want %+v, nil", got, err, raw)
		}
	})

	t.Run("Codes tüm kodları artan sırada döndürür", func(t *testing.T) {
		r := product.NewSeminarRepo()
		for _, c := range []string{"ZZZ999", "MAT101", "AAA000"} {
			if err := r.Add(mustSem(t, c, "T", 2)); err != nil {
				t.Fatalf("Add(%q) unexpected error: %v", c, err)
			}
		}
		got := r.Codes()
		want := []string{"AAA000", "MAT101", "ZZZ999"}
		if len(got) != len(want) {
			t.Fatalf("Codes() = %v, want %v", got, want)
		}
		for i := range want {
			if got[i] != want[i] {
				t.Errorf("Codes() = %v, want %v", got, want)
				break
			}
		}
	})

	t.Run("Students, öğrencisi olmayan seminer için boş liste döndürür", func(t *testing.T) {
		r := product.NewSeminarRepo()
		_ = r.Add(mustSem(t, "MAT101", "T", 2))
		got, err := r.Students("MAT101")
		if err != nil {
			t.Fatalf("Students unexpected error: %v", err)
		}
		if len(got) != 0 {
			t.Errorf("Students = %v, want empty list", got)
		}
	})

	t.Run("Students, saklanan öğrencileri artan sırada döndürür", func(t *testing.T) {
		r := product.NewSeminarRepo()
		_ = r.Add(mustSem(t, "MAT101", "T", 5))
		if err := r.SetStudents("MAT101", []string{"zeynep", "ali", "mehmet"}); err != nil {
			t.Fatalf("SetStudents unexpected error: %v", err)
		}
		got, err := r.Students("MAT101")
		if err != nil {
			t.Fatalf("Students unexpected error: %v", err)
		}
		want := []string{"ali", "mehmet", "zeynep"}
		if len(got) != len(want) {
			t.Fatalf("Students = %v, want %v", got, want)
		}
		for i := range want {
			if got[i] != want[i] {
				t.Errorf("Students = %v, want %v", got, want)
				break
			}
		}
	})

	t.Run("Students ve SetStudents, bilinmeyen seminer için ErrSeminarNotFound döndürür", func(t *testing.T) {
		r := product.NewSeminarRepo()
		_, err := r.Students("MAT101")
		if !errors.Is(err, product.ErrSeminarNotFound) {
			t.Errorf("Students error = %v, want ErrSeminarNotFound", err)
		}
		err = r.SetStudents("MAT101", []string{"ali"})
		if !errors.Is(err, product.ErrSeminarNotFound) {
			t.Errorf("SetStudents error = %v, want ErrSeminarNotFound", err)
		}
	})

	t.Run("SetStudents mevcut öğrenci listesini değiştirir", func(t *testing.T) {
		r := product.NewSeminarRepo()
		_ = r.Add(mustSem(t, "MAT101", "T", 5))
		_ = r.SetStudents("MAT101", []string{"ali", "veli"})
		if err := r.SetStudents("MAT101", []string{"ayse"}); err != nil {
			t.Fatalf("second SetStudents unexpected error: %v", err)
		}
		got, _ := r.Students("MAT101")
		if len(got) != 1 || got[0] != "ayse" {
			t.Errorf("Students = %v, want [ayse]", got)
		}
	})

	t.Run("Snapshot, her seminer için koda göre sıralı CODE|seats|title|students satırı yazar", func(t *testing.T) {
		r := product.NewSeminarRepo()
		_ = r.Add(mustSem(t, "MAT101", "Math", 2))
		_ = r.Add(mustSem(t, "AAA101", "Algo", 3))
		_ = r.SetStudents("AAA101", []string{"veli", "ali"})
		got := r.Snapshot()
		want := "AAA101|3|Algo|ali,veli" + lf + "MAT101|2|Math|"
		if got != want {
			t.Errorf("Snapshot() = %q, want %q", got, want)
		}
	})

	t.Run("Snapshot, öğrencisi olmayan seminerde öğrenci alanını boş bırakır", func(t *testing.T) {
		r := product.NewSeminarRepo()
		_ = r.Add(mustSem(t, "MAT101", "Math", 2))
		got := r.Snapshot()
		if got != "MAT101|2|Math|" {
			t.Errorf("Snapshot() = %q, want %q", got, "MAT101|2|Math|")
		}
	})

	t.Run("RestoreSeminars, Snapshot metninden aynı veriyi geri kurar", func(t *testing.T) {
		r := product.NewSeminarRepo()
		_ = r.Add(mustSem(t, "MAT101", "Math", 2))
		_ = r.Add(mustSem(t, "AAA101", "Algo", 3))
		_ = r.SetStudents("AAA101", []string{"veli", "ali"})
		text := r.Snapshot()
		back, err := product.RestoreSeminars(text)
		if err != nil {
			t.Fatalf("RestoreSeminars unexpected error: %v", err)
		}
		if back.Snapshot() != text {
			t.Errorf("restored Snapshot() = %q, want %q", back.Snapshot(), text)
		}
		st, err := back.Students("AAA101")
		if err != nil || len(st) != 2 || st[0] != "ali" || st[1] != "veli" {
			t.Errorf("restored Students = %v, %v; want [ali veli]", st, err)
		}
	})

	t.Run("RestoreSeminars, boş metinden boş bir depo verir", func(t *testing.T) {
		back, err := product.RestoreSeminars("")
		if err != nil {
			t.Fatalf("RestoreSeminars(\"\") unexpected error: %v", err)
		}
		if n := len(back.Codes()); n != 0 {
			t.Errorf("Codes() has %d entries, want 0", n)
		}
	})

	t.Run("RestoreSeminars, alan sayısı 4 olmayan satırda ErrBadSnapshot döndürür", func(t *testing.T) {
		bad := []string{"MAT101|2|Math", "MAT101|2|Math|a|b"}
		for _, text := range bad {
			_, err := product.RestoreSeminars(text)
			if !errors.Is(err, product.ErrBadSnapshot) {
				t.Errorf("RestoreSeminars(%q) error = %v, want ErrBadSnapshot", text, err)
			}
		}
	})

	t.Run("RestoreSeminars, koltuk sayısı tam sayı değilse ErrBadSnapshot döndürür", func(t *testing.T) {
		_, err := product.RestoreSeminars("MAT101|x|Math|")
		if !errors.Is(err, product.ErrBadSnapshot) {
			t.Errorf("error = %v, want ErrBadSnapshot", err)
		}
	})

	t.Run("RestoreSeminars, geçersiz seminer içeren satırda ErrBadSnapshot döndürür", func(t *testing.T) {
		bad := []string{"MAT101|0|Math|", "mat101|2|Math|", "MAT101|2||"}
		for _, text := range bad {
			_, err := product.RestoreSeminars(text)
			if !errors.Is(err, product.ErrBadSnapshot) {
				t.Errorf("RestoreSeminars(%q) error = %v, want ErrBadSnapshot", text, err)
			}
		}
	})

	t.Run("RestoreSeminars, tekrarlanan kodda ErrBadSnapshot döndürür", func(t *testing.T) {
		text := "MAT101|2|Math|" + lf + "MAT101|3|Other|"
		_, err := product.RestoreSeminars(text)
		if !errors.Is(err, product.ErrBadSnapshot) {
			t.Errorf("error = %v, want ErrBadSnapshot", err)
		}
	})
}

func mustSem(t *testing.T, code, title string, seats int) product.Seminar {
	t.Helper()
	s, err := product.NewSeminar(code, title, seats)
	if err != nil {
		t.Fatalf("NewSeminar(%q,%q,%d) unexpected error: %v", code, title, seats, err)
	}
	return s
}

func TestSeminarService(t *testing.T) {
	t.Run("NewSeminarService, depoyu sarar ve Open seminer oluşturup depoya ekler", func(t *testing.T) {
		svc, r := newSvc()
		sem, err := svc.Open("MAT101", "Matematik", 3)
		if err != nil {
			t.Fatalf("Open unexpected error: %v", err)
		}
		if sem.Code != "MAT101" || sem.Title != "Matematik" || sem.Seats != 3 {
			t.Errorf("Open returned %+v", sem)
		}
		got, err := r.Get("MAT101")
		if err != nil || got != sem {
			t.Errorf("repository Get = %+v, %v; want %+v", got, err, sem)
		}
	})

	t.Run("Open geçersiz alanlarda ErrBadSeminar döndürür ve hiçbir şey eklemez", func(t *testing.T) {
		svc, r := newSvc()
		_, err := svc.Open("bad", "Matematik", 2)
		if !errors.Is(err, product.ErrBadSeminar) {
			t.Errorf("Open error = %v, want ErrBadSeminar", err)
		}
		if n := len(r.Codes()); n != 0 {
			t.Errorf("repository has %d seminars after failed Open, want 0", n)
		}
	})

	t.Run("Enroll, seminer yoksa ErrSeminarNotFound döndürür", func(t *testing.T) {
		svc, _ := newSvc()
		err := svc.Enroll("MAT101", "ali")
		if !errors.Is(err, product.ErrSeminarNotFound) {
			t.Errorf("Enroll error = %v, want ErrSeminarNotFound", err)
		}
	})

	t.Run("Enroll, boş öğrenci adını veya ',', '|' ya da satır sonu içeren adı ErrSeminarRule ile reddeder", func(t *testing.T) {
		svc, _ := newSvc()
		openSem(t, svc, "MAT101", 5)
		bad := []string{"", "a,b", "a|b", "a" + lf + "b"}
		for _, st := range bad {
			err := svc.Enroll("MAT101", st)
			if !errors.Is(err, product.ErrSeminarRule) {
				t.Errorf("Enroll student %q error = %v, want ErrSeminarRule", st, err)
			}
		}
		if n := len(svc.Schedule("a")); n != 0 {
			t.Errorf("rejected enrollments left schedule entries")
		}
	})

	t.Run("Enroll, öğrenciyi kaydeder; Students ve Schedule bunu gösterir", func(t *testing.T) {
		svc, r := newSvc()
		openSem(t, svc, "MAT101", 5)
		if err := svc.Enroll("MAT101", "ali"); err != nil {
			t.Fatalf("Enroll unexpected error: %v", err)
		}
		st, err := r.Students("MAT101")
		if err != nil || len(st) != 1 || st[0] != "ali" {
			t.Errorf("Students = %v, %v; want [ali]", st, err)
		}
		sched := svc.Schedule("ali")
		if len(sched) != 1 || sched[0] != "MAT101" {
			t.Errorf("Schedule = %v, want [MAT101]", sched)
		}
	})

	t.Run("Enroll, öğrenci zaten kayıtlıysa ErrSeminarRule döndürür", func(t *testing.T) {
		svc, _ := newSvc()
		openSem(t, svc, "MAT101", 5)
		_ = svc.Enroll("MAT101", "ali")
		err := svc.Enroll("MAT101", "ali")
		if !errors.Is(err, product.ErrSeminarRule) {
			t.Errorf("second Enroll error = %v, want ErrSeminarRule", err)
		}
	})

	t.Run("Enroll, koltuk sayısı kadar öğrenciyi kabul eder ve fazlasını ErrSeminarRule ile reddeder", func(t *testing.T) {
		svc, _ := newSvc()
		openSem(t, svc, "MAT101", 2)
		if err := svc.Enroll("MAT101", "ali"); err != nil {
			t.Fatalf("first Enroll unexpected error: %v", err)
		}
		if err := svc.Enroll("MAT101", "veli"); err != nil {
			t.Fatalf("second Enroll (exactly full) unexpected error: %v", err)
		}
		err := svc.Enroll("MAT101", "ayse")
		if !errors.Is(err, product.ErrSeminarRule) {
			t.Errorf("third Enroll error = %v, want ErrSeminarRule", err)
		}
	})

	t.Run("Enroll, bir öğrenci üç seminere kayıtlıyken dördüncüyü ErrSeminarRule ile reddeder, üçüncüyü kabul eder", func(t *testing.T) {
		svc, _ := newSvc()
		for _, c := range []string{"AAA101", "BBB101", "CCC101", "DDD101"} {
			openSem(t, svc, c, 5)
		}
		for _, c := range []string{"AAA101", "BBB101"} {
			if err := svc.Enroll(c, "ali"); err != nil {
				t.Fatalf("Enroll(%q) unexpected error: %v", c, err)
			}
		}
		if err := svc.Enroll("CCC101", "ali"); err != nil {
			t.Fatalf("third seminar Enroll unexpected error: %v", err)
		}
		err := svc.Enroll("DDD101", "ali")
		if !errors.Is(err, product.ErrSeminarRule) {
			t.Errorf("fourth seminar Enroll error = %v, want ErrSeminarRule", err)
		}
		if n := len(svc.Schedule("ali")); n != 3 {
			t.Errorf("Schedule has %d seminars, want 3", n)
		}
	})

	t.Run("Drop, seminer yoksa ErrSeminarNotFound döndürür", func(t *testing.T) {
		svc, _ := newSvc()
		err := svc.Drop("MAT101", "ali")
		if !errors.Is(err, product.ErrSeminarNotFound) {
			t.Errorf("Drop error = %v, want ErrSeminarNotFound", err)
		}
	})

	t.Run("Drop, öğrenci kayıtlı değilse ErrSeminarRule döndürür", func(t *testing.T) {
		svc, _ := newSvc()
		openSem(t, svc, "MAT101", 5)
		err := svc.Drop("MAT101", "ali")
		if !errors.Is(err, product.ErrSeminarRule) {
			t.Errorf("Drop error = %v, want ErrSeminarRule", err)
		}
	})

	t.Run("Drop kaydı kaldırır; boş koltuk ve program bunu yansıtır", func(t *testing.T) {
		svc, _ := newSvc()
		openSem(t, svc, "MAT101", 2)
		_ = svc.Enroll("MAT101", "ali")
		_ = svc.Enroll("MAT101", "veli")
		if err := svc.Drop("MAT101", "ali"); err != nil {
			t.Fatalf("Drop unexpected error: %v", err)
		}
		free, err := svc.FreeSeats("MAT101")
		if err != nil || free != 1 {
			t.Errorf("FreeSeats = %d, %v; want 1, nil", free, err)
		}
		if n := len(svc.Schedule("ali")); n != 0 {
			t.Errorf("Schedule(ali) has %d entries after Drop, want 0", n)
		}
	})

	t.Run("Schedule, öğrencinin seminer kodlarını sıralı döndürür", func(t *testing.T) {
		svc, _ := newSvc()
		for _, c := range []string{"ZZZ101", "AAA101", "MMM101"} {
			openSem(t, svc, c, 5)
			if err := svc.Enroll(c, "ali"); err != nil {
				t.Fatalf("Enroll(%q) unexpected error: %v", c, err)
			}
		}
		got := svc.Schedule("ali")
		want := []string{"AAA101", "MMM101", "ZZZ101"}
		if len(got) != len(want) {
			t.Fatalf("Schedule = %v, want %v", got, want)
		}
		for i := range want {
			if got[i] != want[i] {
				t.Errorf("Schedule = %v, want %v", got, want)
				break
			}
		}
	})

	t.Run("Schedule, hiçbir seminer olmayan öğrenci için boş liste döndürür", func(t *testing.T) {
		svc, _ := newSvc()
		openSem(t, svc, "MAT101", 5)
		if n := len(svc.Schedule("ali")); n != 0 {
			t.Errorf("Schedule(ali) has %d entries, want 0", n)
		}
	})

	t.Run("FreeSeats, koltuk sayısından kayıtlı öğrenci sayısını çıkarır", func(t *testing.T) {
		svc, _ := newSvc()
		openSem(t, svc, "MAT101", 4)
		_ = svc.Enroll("MAT101", "ali")
		_ = svc.Enroll("MAT101", "veli")
		free, err := svc.FreeSeats("MAT101")
		if err != nil || free != 2 {
			t.Errorf("FreeSeats = %d, %v; want 2, nil", free, err)
		}
	})

	t.Run("FreeSeats, bilinmeyen seminer için ErrSeminarNotFound döndürür", func(t *testing.T) {
		svc, _ := newSvc()
		_, err := svc.FreeSeats("MAT101")
		if !errors.Is(err, product.ErrSeminarNotFound) {
			t.Errorf("FreeSeats error = %v, want ErrSeminarNotFound", err)
		}
	})
}

func sameList(a, b []string) bool {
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

func TestSeminarTransfer(t *testing.T) {
	t.Run("Transfer, öğrenciyi from seminerinden çıkarıp to seminerine ekler; her iki seminerin listesi buna göre değişir", func(t *testing.T) {
		svc, r := newSvc()
		openSem(t, svc, "MAT101", 3)
		openSem(t, svc, "FIZ101", 3)
		_ = svc.Enroll("MAT101", "ali")
		if err := svc.Transfer("ali", "MAT101", "FIZ101"); err != nil {
			t.Fatalf("Transfer unexpected error: %v", err)
		}
		from, _ := r.Students("MAT101")
		to, _ := r.Students("FIZ101")
		if len(from) != 0 {
			t.Errorf("from students = %v, want empty", from)
		}
		if !sameList(to, []string{"ali"}) {
			t.Errorf("to students = %v, want [ali]", to)
		}
		sched := svc.Schedule("ali")
		if !sameList(sched, []string{"FIZ101"}) {
			t.Errorf("Schedule = %v, want [FIZ101]", sched)
		}
	})

	t.Run("Transfer, from seminerinde kayıtlı olmayan öğrenci için ErrSeminarRule döndürür ve hiçbir kaydı değiştirmez", func(t *testing.T) {
		svc, r := newSvc()
		openSem(t, svc, "MAT101", 3)
		openSem(t, svc, "FIZ101", 3)
		err := svc.Transfer("ali", "MAT101", "FIZ101")
		if !errors.Is(err, product.ErrSeminarRule) {
			t.Errorf("Transfer error = %v, want ErrSeminarRule", err)
		}
		to, _ := r.Students("FIZ101")
		if len(to) != 0 {
			t.Errorf("to students = %v, want empty", to)
		}
	})

	t.Run("Transfer, from seminarı yoksa ErrSeminarNotFound döndürür", func(t *testing.T) {
		svc, _ := newSvc()
		openSem(t, svc, "FIZ101", 3)
		err := svc.Transfer("ali", "MAT101", "FIZ101")
		if !errors.Is(err, product.ErrSeminarNotFound) {
			t.Errorf("Transfer error = %v, want ErrSeminarNotFound", err)
		}
	})

	t.Run("Transfer, to seminarı yoksa ErrSeminarNotFound döndürür ve from kaydı değişmez", func(t *testing.T) {
		svc, r := newSvc()
		openSem(t, svc, "MAT101", 3)
		_ = svc.Enroll("MAT101", "ali")
		err := svc.Transfer("ali", "MAT101", "FIZ101")
		if !errors.Is(err, product.ErrSeminarNotFound) {
			t.Errorf("Transfer error = %v, want ErrSeminarNotFound", err)
		}
		from, _ := r.Students("MAT101")
		if !sameList(from, []string{"ali"}) {
			t.Errorf("from students = %v, want [ali]", from)
		}
	})

	t.Run("Transfer, öğrenci to seminerinde zaten kayıtlıysa ErrSeminarRule döndürür ve hiçbir kayıt değişmez", func(t *testing.T) {
		svc, r := newSvc()
		openSem(t, svc, "MAT101", 3)
		openSem(t, svc, "FIZ101", 3)
		_ = svc.Enroll("MAT101", "ali")
		_ = svc.Enroll("FIZ101", "ali")
		err := svc.Transfer("ali", "MAT101", "FIZ101")
		if !errors.Is(err, product.ErrSeminarRule) {
			t.Errorf("Transfer error = %v, want ErrSeminarRule", err)
		}
		from, _ := r.Students("MAT101")
		to, _ := r.Students("FIZ101")
		if !sameList(from, []string{"ali"}) || !sameList(to, []string{"ali"}) {
			t.Errorf("students changed: from %v, to %v", from, to)
		}
	})

	t.Run("Transfer, to seminerinin koltukları doluysa ErrSeminarRule döndürür ve hiçbir kayıt değişmez", func(t *testing.T) {
		svc, r := newSvc()
		openSem(t, svc, "MAT101", 3)
		openSem(t, svc, "FIZ101", 1)
		_ = svc.Enroll("MAT101", "ali")
		_ = svc.Enroll("FIZ101", "veli")
		err := svc.Transfer("ali", "MAT101", "FIZ101")
		if !errors.Is(err, product.ErrSeminarRule) {
			t.Errorf("Transfer error = %v, want ErrSeminarRule", err)
		}
		from, _ := r.Students("MAT101")
		to, _ := r.Students("FIZ101")
		if !sameList(from, []string{"ali"}) || !sameList(to, []string{"veli"}) {
			t.Errorf("students changed: from %v, to %v", from, to)
		}
	})

	t.Run("Transfer, to seminerinde tam bir boş koltuk varken taşımayı kabul eder", func(t *testing.T) {
		svc, r := newSvc()
		openSem(t, svc, "MAT101", 3)
		openSem(t, svc, "FIZ101", 2)
		_ = svc.Enroll("MAT101", "ali")
		_ = svc.Enroll("FIZ101", "veli")
		if err := svc.Transfer("ali", "MAT101", "FIZ101"); err != nil {
			t.Fatalf("Transfer unexpected error: %v", err)
		}
		to, _ := r.Students("FIZ101")
		if !sameList(to, []string{"ali", "veli"}) {
			t.Errorf("to students = %v, want [ali veli]", to)
		}
	})

	t.Run("Transfer, from ve to aynı seminer olduğunda ErrSeminarRule döndürür ve kayıt değişmez", func(t *testing.T) {
		svc, r := newSvc()
		openSem(t, svc, "MAT101", 3)
		_ = svc.Enroll("MAT101", "ali")
		err := svc.Transfer("ali", "MAT101", "MAT101")
		if !errors.Is(err, product.ErrSeminarRule) {
			t.Errorf("Transfer error = %v, want ErrSeminarRule", err)
		}
		st, _ := r.Students("MAT101")
		if !sameList(st, []string{"ali"}) {
			t.Errorf("students = %v, want [ali]", st)
		}
	})

	t.Run("Transfer, öğrenci üç seminere kayıtlıyken taşımayı kabul eder ve kayıt sayısı üç olarak kalır", func(t *testing.T) {
		svc, _ := newSvc()
		for _, c := range []string{"AAA101", "BBB101", "CCC101", "DDD101"} {
			openSem(t, svc, c, 5)
		}
		for _, c := range []string{"AAA101", "BBB101", "CCC101"} {
			if err := svc.Enroll(c, "ali"); err != nil {
				t.Fatalf("Enroll(%q) unexpected error: %v", c, err)
			}
		}
		if err := svc.Transfer("ali", "CCC101", "DDD101"); err != nil {
			t.Fatalf("Transfer unexpected error: %v", err)
		}
		sched := svc.Schedule("ali")
		if !sameList(sched, []string{"AAA101", "BBB101", "DDD101"}) {
			t.Errorf("Schedule = %v, want [AAA101 BBB101 DDD101]", sched)
		}
	})

	t.Run("Transfer, hiçbir seminer yoksa ve öğrenci hiçbir yerde kayıtlı değilse ErrSeminarNotFound döndürür", func(t *testing.T) {
		svc, _ := newSvc()
		err := svc.Transfer("ali", "MAT101", "FIZ101")
		if !errors.Is(err, product.ErrSeminarNotFound) {
			t.Errorf("Transfer error = %v, want ErrSeminarNotFound", err)
		}
	})

	t.Run("Transfer, from yoksa öğrenci to seminerinde kayıtlı olsa bile ErrSeminarNotFound döndürür", func(t *testing.T) {
		svc, _ := newSvc()
		openSem(t, svc, "FIZ101", 3)
		_ = svc.Enroll("FIZ101", "ali")
		err := svc.Transfer("ali", "MAT101", "FIZ101")
		if !errors.Is(err, product.ErrSeminarNotFound) {
			t.Errorf("Transfer error = %v, want ErrSeminarNotFound", err)
		}
	})
}

func enrollAll(t *testing.T, svc *product.SeminarService, code string, students ...string) {
    t.Helper()
    for _, st := range students {
        if err := svc.Enroll(code, st); err != nil {
            t.Fatalf("Enroll(%q, %q) unexpected error: %v", code, st, err)
        }
    }
}

func TestSeminarCancel(t *testing.T) {
    t.Run("Cancel, iptal edilen seminerin kodunu depodan kaldırır; Get, Codes ve Snapshot onu içermez", func(t *testing.T) {
        svc, r := newSvc()
        openSem(t, svc, "MAT101", 3)
        openSem(t, svc, "FIZ101", 3)
        if _, err := svc.Cancel("MAT101", "FIZ101"); err != nil {
            t.Fatalf("Cancel unexpected error: %v", err)
        }
        if _, err := r.Get("MAT101"); !errors.Is(err, product.ErrSeminarNotFound) {
            t.Errorf("Get error = %v, want ErrSeminarNotFound", err)
        }
        if codes := r.Codes(); !sameList(codes, []string{"FIZ101"}) {
            t.Errorf("Codes() = %v, want [FIZ101]", codes)
        }
        if snap := r.Snapshot(); strings.Contains(snap, "MAT101") {
            t.Errorf("Snapshot() = %q still contains MAT101", snap)
        }
    })

    t.Run("Cancel, hedefte yeterli koltuk varsa tüm öğrencileri hedefe ekler, boş liste döndürür ve iptal edilen seminerdeki öğrencileri kaldırır", func(t *testing.T) {
        svc, r := newSvc()
        openSem(t, svc, "MAT101", 2)
        openSem(t, svc, "FIZ101", 5)
        enrollAll(t, svc, "MAT101", "veli", "ali")
        unplaced, err := svc.Cancel("MAT101", "FIZ101")
        if err != nil {
            t.Fatalf("Cancel unexpected error: %v", err)
        }
        if len(unplaced) != 0 {
            t.Errorf("unplaced = %v, want empty", unplaced)
        }
        st, err := r.Students("FIZ101")
        if err != nil || !sameList(st, []string{"ali", "veli"}) {
            t.Errorf("FIZ101 students = %v, %v; want [ali veli]", st, err)
        }
        if sched := svc.Schedule("ali"); !sameList(sched, []string{"FIZ101"}) {
            t.Errorf("Schedule(ali) = %v, want [FIZ101]", sched)
        }
    })

    t.Run("Cancel, hedefte az boş koltuk varsa öğrencileri ad sırasıyla yerleştirir ve yerleşemeyenleri sıralı liste olarak döndürür", func(t *testing.T) {
        svc, r := newSvc()
        openSem(t, svc, "MAT101", 3)
        openSem(t, svc, "FIZ101", 2)
        enrollAll(t, svc, "MAT101", "zeynep", "ali", "mehmet")
        unplaced, err := svc.Cancel("MAT101", "FIZ101")
        if err != nil {
            t.Fatalf("Cancel unexpected error: %v", err)
        }
        if !sameList(unplaced, []string{"zeynep"}) {
            t.Errorf("unplaced = %v, want [zeynep]", unplaced)
        }
        st, _ := r.Students("FIZ101")
        if !sameList(st, []string{"ali", "mehmet"}) {
            t.Errorf("FIZ101 students = %v, want [ali mehmet]", st)
        }
    })

    t.Run("Cancel, birden fazla yerleşemeyen öğrenciyi ad sırasına göre sıralı olarak döndürür", func(t *testing.T) {
        svc, r := newSvc()
        openSem(t, svc, "MAT101", 4)
        openSem(t, svc, "FIZ101", 1)
        enrollAll(t, svc, "MAT101", "zeynep", "mehmet", "ayse", "ali")
        unplaced, err := svc.Cancel("MAT101", "FIZ101")
        if err != nil {
            t.Fatalf("Cancel unexpected error: %v", err)
        }
        if !sameList(unplaced, []string{"ayse", "mehmet", "zeynep"}) {
            t.Errorf("unplaced = %v, want [ayse mehmet zeynep]", unplaced)
        }
        st, _ := r.Students("FIZ101")
        if !sameList(st, []string{"ali"}) {
            t.Errorf("FIZ101 students = %v, want [ali]", st)
        }
    })

    t.Run("Cancel, hedefte boş koltuk yoksa tüm öğrencileri yerleşemeyenler listesine koyar ve hedefin kaydını değiştirmez", func(t *testing.T) {
        svc, r := newSvc()
        openSem(t, svc, "MAT101", 2)
        openSem(t, svc, "FIZ101", 1)
        enrollAll(t, svc, "MAT101", "ali", "veli")
        enrollAll(t, svc, "FIZ101", "ayse")
        unplaced, err := svc.Cancel("MAT101", "FIZ101")
        if err != nil {
            t.Fatalf("Cancel unexpected error: %v", err)
        }
        if !sameList(unplaced, []string{"ali", "veli"}) {
            t.Errorf("unplaced = %v, want [ali veli]", unplaced)
        }
        st, _ := r.Students("FIZ101")
        if !sameList(st, []string{"ayse"}) {
            t.Errorf("FIZ101 students = %v, want [ayse]", st)
        }
        if codes := r.Codes(); !sameList(codes, []string{"FIZ101"}) {
            t.Errorf("Codes() = %v, want [FIZ101]", codes)
        }
    })

    t.Run("Cancel, hedef seminer yoksa öğrencisi olmayan seminerde bile ErrSeminarNotFound döndürür ve iptal edilen seminer değişmez", func(t *testing.T) {
        svc, r := newSvc()
        openSem(t, svc, "MAT101", 2)
        _, err := svc.Cancel("MAT101", "FIZ101")
        if !errors.Is(err, product.ErrSeminarNotFound) {
            t.Errorf("Cancel error = %v, want ErrSeminarNotFound", err)
        }
        if _, err := r.Get("MAT101"); err != nil {
            t.Errorf("MAT101 should still exist, Get error = %v", err)
        }
    })

    t.Run("Cancel, iptal edilecek seminer yoksa ErrSeminarNotFound döndürür ve depo değişmez", func(t *testing.T) {
        svc, r := newSvc()
        openSem(t, svc, "FIZ101", 2)
        _, err := svc.Cancel("MAT101", "FIZ101")
        if !errors.Is(err, product.ErrSeminarNotFound) {
            t.Errorf("Cancel error = %v, want ErrSeminarNotFound", err)
        }
        if codes := r.Codes(); !sameList(codes, []string{"FIZ101"}) {
            t.Errorf("Codes() = %v, want [FIZ101]", codes)
        }
    })

    t.Run("Cancel, hedef olarak iptal edilen seminerin kendisi verilirse ErrSeminarRule döndürür ve hiçbir kayıt değişmez", func(t *testing.T) {
        svc, r := newSvc()
        openSem(t, svc, "MAT101", 3)
        enrollAll(t, svc, "MAT101", "ali")
        _, err := svc.Cancel("MAT101", "MAT101")
        if !errors.Is(err, product.ErrSeminarRule) {
            t.Errorf("Cancel error = %v, want ErrSeminarRule", err)
        }
        st, err := r.Students("MAT101")
        if err != nil || !sameList(st, []string{"ali"}) {
            t.Errorf("MAT101 students = %v, %v; want [ali]", st, err)
        }
    })

    t.Run("Cancel, hedef seminer daha önce iptal edilmişse ErrSeminarNotFound döndürür ve iptal edilen seminer ile öğrencileri değişmez", func(t *testing.T) {
        svc, r := newSvc()
        openSem(t, svc, "MAT101", 3)
        openSem(t, svc, "FIZ101", 3)
        openSem(t, svc, "KIM101", 3)
        enrollAll(t, svc, "MAT101", "ali")
        if _, err := svc.Cancel("FIZ101", "KIM101"); err != nil {
            t.Fatalf("first Cancel unexpected error: %v", err)
        }
        _, err := svc.Cancel("MAT101", "FIZ101")
        if !errors.Is(err, product.ErrSeminarNotFound) {
            t.Errorf("Cancel error = %v, want ErrSeminarNotFound", err)
        }
        st, err := r.Students("MAT101")
        if err != nil || !sameList(st, []string{"ali"}) {
            t.Errorf("MAT101 students = %v, %v; want [ali]", st, err)
        }
        if codes := r.Codes(); !sameList(codes, []string{"KIM101", "MAT101"}) {
            t.Errorf("Codes() = %v, want [KIM101 MAT101]", codes)
        }
    })

    t.Run("Cancel, hedefte zaten kayıtlı olan öğrenci yeni koltuk kullanmadan yerleşmiş sayılır ve yerleşemeyenlerde listelenmez", func(t *testing.T) {
        svc, r := newSvc()
        openSem(t, svc, "MAT101", 3)
        openSem(t, svc, "FIZ101", 2)
        enrollAll(t, svc, "MAT101", "ali", "ayse")
        enrollAll(t, svc, "FIZ101", "ayse")
        unplaced, err := svc.Cancel("MAT101", "FIZ101")
        if err != nil {
            t.Fatalf("Cancel unexpected error: %v", err)
        }
        if len(unplaced) != 0 {
            t.Errorf("unplaced = %v, want empty", unplaced)
        }
        st, _ := r.Students("FIZ101")
        if !sameList(st, []string{"ali", "ayse"}) {
            t.Errorf("FIZ101 students = %v, want [ali ayse]", st)
        }
    })

    t.Run("Cancel, öğrencisi olmayan seminerin iptali hata vermeden tamamlanır ve boş liste döndürür", func(t *testing.T) {
        svc, r := newSvc()
        openSem(t, svc, "MAT101", 2)
        openSem(t, svc, "FIZ101", 2)
        unplaced, err := svc.Cancel("MAT101", "FIZ101")
        if err != nil {
            t.Fatalf("Cancel unexpected error: %v", err)
        }
        if len(unplaced) != 0 {
            t.Errorf("unplaced = %v, want empty", unplaced)
        }
        if codes := r.Codes(); !sameList(codes, []string{"FIZ101"}) {
            t.Errorf("Codes() = %v, want [FIZ101]", codes)
        }
    })
}
