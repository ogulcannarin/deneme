package product_test

import (
	"errors"
	"strings"
	"testing"

	"product"
)

var nl = string([]byte{10})
var cr = string([]byte{13})
var csvHdr = "id,day,category,cents,note"

func lines(s ...string) string { return strings.Join(s, nl) }

func expectOK(t *testing.T, id int, day, cat string, cents int) {
	t.Helper()
	if _, err := product.NewOutlay(id, day, cat, cents, ""); err != nil {
		t.Errorf("NewOutlay(%d, %q, %q, %d) err=%v, want nil", id, day, cat, cents, err)
	}
}

func expectBad(t *testing.T, id int, day, cat string, cents int) {
	t.Helper()
	if _, err := product.NewOutlay(id, day, cat, cents, ""); !errors.Is(err, product.ErrBadOutlay) {
		t.Errorf("NewOutlay(%d, %q, %q, %d) err=%v, want ErrBadOutlay", id, day, cat, cents, err)
	}
}

func expectNoteBad(t *testing.T, note string) {
	t.Helper()
	if _, err := product.NewOutlay(1, "2024-03-05", "food", 100, note); !errors.Is(err, product.ErrBadOutlay) {
		t.Errorf("NewOutlay with note %q err=%v, want ErrBadOutlay", note, err)
	}
}

func expectNoteOK(t *testing.T, note string) {
	t.Helper()
	o, err := product.NewOutlay(1, "2024-03-05", "food", 100, note)
	if err != nil {
		t.Errorf("NewOutlay with note %q err=%v, want nil", note, err)
		return
	}
	if o.Note != note {
		t.Errorf("Note=%q, want %q", o.Note, note)
	}
}

func mustOutlayNote(t *testing.T, id int, day, cat string, cents int, note string) product.Outlay {
	t.Helper()
	o, err := product.NewOutlay(id, day, cat, cents, note)
	if err != nil {
		t.Fatalf("NewOutlay(%d, %q, %q, %d, %q) unexpected error: %v", id, day, cat, cents, note, err)
	}
	return o
}

func mustOutlay(t *testing.T, id int, day, cat string, cents int) product.Outlay {
	t.Helper()
	return mustOutlayNote(t, id, day, cat, cents, "")
}

func addAll(t *testing.T, r *product.OutlayRepo, list ...product.Outlay) {
	t.Helper()
	for _, o := range list {
		if err := r.Add(o); err != nil {
			t.Fatalf("Add(%d) unexpected error: %v", o.ID, err)
		}
	}
}

func mustRecord(t *testing.T, s *product.OutlayService, day, cat string, cents int) product.Outlay {
	t.Helper()
	o, err := s.Record(day, cat, cents, "")
	if err != nil {
		t.Fatalf("Record(%q, %q, %d) unexpected error: %v", day, cat, cents, err)
	}
	return o
}

func idsOf(list []product.Outlay) []int {
	out := []int{}
	for _, o := range list {
		out = append(out, o.ID)
	}
	return out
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

func TestOutlayRecord(t *testing.T) {
	t.Run("id 1 kabul edilir ve alanlar korunur", func(t *testing.T) {
		o, err := product.NewOutlay(1, "2024-03-05", "food", 100, "lunch")
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if o.ID != 1 || o.Day != "2024-03-05" || o.Category != "food" || o.Cents != 100 || o.Note != "lunch" {
			t.Errorf("got %+v", o)
		}
	})
	t.Run("id 0 ErrBadOutlay verir", func(t *testing.T) {
		expectBad(t, 0, "2024-03-05", "food", 100)
	})
	t.Run("id -1 ErrBadOutlay verir", func(t *testing.T) {
		expectBad(t, -1, "2024-03-05", "food", 100)
	})
	t.Run("gün 2024-01-01 ve 2024-12-31 kabul edilir (ay 01 ve 12 sınırları)", func(t *testing.T) {
		expectOK(t, 1, "2024-01-01", "food", 1)
		expectOK(t, 1, "2024-12-31", "food", 1)
	})
	t.Run("ay 00, 13 ve gün 00, 32 ErrBadOutlay verir", func(t *testing.T) {
		expectBad(t, 1, "2024-00-05", "food", 1)
		expectBad(t, 1, "2024-13-05", "food", 1)
		expectBad(t, 1, "2024-03-00", "food", 1)
		expectBad(t, 1, "2024-03-32", "food", 1)
	})
	t.Run("takvim denetimi yok: 2023-02-30 kabul edilir", func(t *testing.T) {
		expectOK(t, 1, "2023-02-30", "food", 1)
	})
	t.Run("gün YYYY-AA-GG biçimi dışındaki metinler ErrBadOutlay verir", func(t *testing.T) {
		expectBad(t, 1, "2024/03/05", "food", 1)
		expectBad(t, 1, "24-03-05", "food", 1)
		expectBad(t, 1, "2024-3-05", "food", 1)
		expectBad(t, 1, "2024-03-5", "food", 1)
		expectBad(t, 1, "20a4-03-05", "food", 1)
		expectBad(t, 1, "", "food", 1)
	})
	t.Run("kategori 'a' ve 'z' kabul edilir", func(t *testing.T) {
		expectOK(t, 1, "2024-03-05", "a", 1)
		expectOK(t, 1, "2024-03-05", "z", 1)
	})
	t.Run("boş kategori ve a-z dışı karakter içeren kategori ErrBadOutlay verir", func(t *testing.T) {
		expectBad(t, 1, "2024-03-05", "", 1)
		expectBad(t, 1, "2024-03-05", "Food", 1)
		expectBad(t, 1, "2024-03-05", "food1", 1)
		expectBad(t, 1, "2024-03-05", "food tax", 1)
	})
	t.Run("cents 1 kabul edilir", func(t *testing.T) {
		expectOK(t, 1, "2024-03-05", "food", 1)
	})
	t.Run("cents 0 ve negatif değer ErrBadOutlay verir", func(t *testing.T) {
		expectBad(t, 1, "2024-03-05", "food", 0)
		expectBad(t, 1, "2024-03-05", "food", -5)
	})
	t.Run("boş not kabul edilir ve Note boş metin olarak saklanır", func(t *testing.T) {
		o := mustOutlay(t, 1, "2024-03-05", "food", 100)
		if o.Note != "" {
			t.Errorf("Note=%q, want empty", o.Note)
		}
	})
	t.Run("not virgül içerirse ErrBadOutlay verir", func(t *testing.T) {
		expectNoteBad(t, "lunch, coffee")
	})
	t.Run("not LF satır sonu içerirse ErrBadOutlay verir", func(t *testing.T) {
		expectNoteBad(t, "a"+nl+"b")
	})
	t.Run("not CR satır sonu içerirse ErrBadOutlay verir", func(t *testing.T) {
		expectNoteBad(t, "a"+cr+"b")
		expectNoteBad(t, "a"+cr+nl+"b")
	})
	t.Run("not virgül ve satır sonu dışındaki karakterleri kabul eder ve aynen saklar", func(t *testing.T) {
		expectNoteOK(t, "öğle yemeği: 2 kişi! (iki) - tamam; ok")
	})
}

func TestOutlayRepo(t *testing.T) {
	t.Run("yeni depo boştur: All boş bir dilim döndürür", func(t *testing.T) {
		if n := len(product.NewOutlayRepo().All()); n != 0 {
			t.Errorf("All() len=%d, want 0", n)
		}
	})
	t.Run("Add edilen gider All içinde bulunur", func(t *testing.T) {
		r := product.NewOutlayRepo()
		addAll(t, r, mustOutlay(t, 1, "2024-03-05", "food", 100))
		all := r.All()
		if len(all) != 1 || all[0].ID != 1 || all[0].Cents != 100 {
			t.Errorf("All() = %+v, want the added outlay", all)
		}
	})
	t.Run("aynı ID ile Add ErrDuplicateOutlay verir", func(t *testing.T) {
		r := product.NewOutlayRepo()
		addAll(t, r, mustOutlay(t, 1, "2024-03-05", "food", 100))
		err := r.Add(mustOutlay(t, 1, "2024-03-06", "rent", 200))
		if !errors.Is(err, product.ErrDuplicateOutlay) {
			t.Errorf("Add duplicate err=%v, want ErrDuplicateOutlay", err)
		}
	})
	t.Run("Remove var olan ID'yi siler ve hata vermez", func(t *testing.T) {
		r := product.NewOutlayRepo()
		addAll(t, r, mustOutlay(t, 1, "2024-03-05", "food", 100))
		if err := r.Remove(1); err != nil {
			t.Fatalf("Remove(1) unexpected error: %v", err)
		}
		if n := len(r.All()); n != 0 {
			t.Errorf("after Remove len=%d, want 0", n)
		}
	})
	t.Run("Remove yoksa ErrOutlayNotFound verir", func(t *testing.T) {
		r := product.NewOutlayRepo()
		if err := r.Remove(9); !errors.Is(err, product.ErrOutlayNotFound) {
			t.Errorf("Remove(9) err=%v, want ErrOutlayNotFound", err)
		}
	})
	t.Run("All Day'e, eşitlikte ID'ye göre sıralar", func(t *testing.T) {
		r := product.NewOutlayRepo()
		addAll(t, r,
			mustOutlay(t, 1, "2024-03-05", "food", 100),
			mustOutlay(t, 2, "2024-01-10", "rent", 500),
			mustOutlay(t, 3, "2024-03-05", "food", 30))
		got := idsOf(r.All())
		if !sameInts(got, []int{2, 1, 3}) {
			t.Errorf("All() IDs=%v, want [2 1 3]", got)
		}
	})
	t.Run("ToCSV başlığı tam olarak id,day,category,cents,note, satırlar ID sırasında ve sonda satır sonu yok", func(t *testing.T) {
		r := product.NewOutlayRepo()
		addAll(t, r,
			mustOutlay(t, 2, "2024-03-01", "rent", 500),
			mustOutlayNote(t, 1, "2024-03-05", "food", 100, "lunch"))
		want := lines("id,day,category,cents,note", "1,2024-03-05,food,100,lunch", "2,2024-03-01,rent,500,")
		if got := r.ToCSV(); got != want {
			t.Errorf("ToCSV() = %q, want %q", got, want)
		}
	})
	t.Run("boş depo için ToCSV yalnızca başlık satırını verir", func(t *testing.T) {
		if got := product.NewOutlayRepo().ToCSV(); got != "id,day,category,cents,note" {
			t.Errorf("ToCSV() = %q, want header only", got)
		}
	})
	t.Run("FromCSV, ToCSV çıktısını aynı kayıtlara geri okur", func(t *testing.T) {
		r := product.NewOutlayRepo()
		addAll(t, r,
			mustOutlay(t, 1, "2024-03-05", "food", 100),
			mustOutlay(t, 2, "2024-01-10", "rent", 500),
			mustOutlay(t, 3, "2024-03-05", "food", 30))
		text := r.ToCSV()
		back, err := product.FromCSV(text)
		if err != nil {
			t.Fatalf("FromCSV unexpected error: %v", err)
		}
		if back.ToCSV() != text {
			t.Errorf("round trip ToCSV = %q, want %q", back.ToCSV(), text)
		}
		if n := len(back.All()); n != 3 {
			t.Errorf("round trip len=%d, want 3", n)
		}
	})
	t.Run("FromCSV ToCSV ile yazılan notları aynen geri okur", func(t *testing.T) {
		r := product.NewOutlayRepo()
		addAll(t, r,
			mustOutlayNote(t, 1, "2024-03-05", "food", 100, "lunch"),
			mustOutlayNote(t, 2, "2024-01-10", "rent", 500, ""),
			mustOutlayNote(t, 3, "2024-03-05", "food", 30, "a b;c"))
		back, err := product.FromCSV(r.ToCSV())
		if err != nil {
			t.Fatalf("FromCSV unexpected error: %v", err)
		}
		notes := map[int]string{}
		for _, o := range back.All() {
			notes[o.ID] = o.Note
		}
		if notes[1] != "lunch" || notes[2] != "" || notes[3] != "a b;c" || len(notes) != 3 {
			t.Errorf("notes after round trip = %v", notes)
		}
	})
	t.Run("FromCSV 5 sütunlu satırdaki notu Note alanına okur", func(t *testing.T) {
		back, err := product.FromCSV(lines(csvHdr, "7,2024-03-05,food,100,lunch"))
		if err != nil {
			t.Fatalf("FromCSV unexpected error: %v", err)
		}
		all := back.All()
		if len(all) != 1 || all[0].ID != 7 || all[0].Note != "lunch" {
			t.Errorf("All() = %+v, want ID 7 with note lunch", all)
		}
	})
	t.Run("eski 4 sütunlu başlık FromCSV ile ErrBadCSV verir", func(t *testing.T) {
		_, err := product.FromCSV(lines("id,day,category,cents", "1,2024-03-05,food,100"))
		if !errors.Is(err, product.ErrBadCSV) {
			t.Errorf("old header err=%v, want ErrBadCSV", err)
		}
	})
	t.Run("başlık farklıysa FromCSV ErrBadCSV verir", func(t *testing.T) {
		_, err := product.FromCSV(lines("ID,day,category,cents", "1,2024-03-05,food,100"))
		if !errors.Is(err, product.ErrBadCSV) {
			t.Errorf("err=%v, want ErrBadCSV", err)
		}
	})
	t.Run("satırda 4 veya 6 alan varsa ErrBadCSV verir", func(t *testing.T) {
		_, err := product.FromCSV(lines(csvHdr, "1,2024-03-05,food,100"))
		if !errors.Is(err, product.ErrBadCSV) {
			t.Errorf("4 fields err=%v, want ErrBadCSV", err)
		}
		_, err = product.FromCSV(lines(csvHdr, "1,2024-03-05,food,100,x,y"))
		if !errors.Is(err, product.ErrBadCSV) {
			t.Errorf("6 fields err=%v, want ErrBadCSV", err)
		}
	})
	t.Run("sayı alanı tam sayı değilse ErrBadCSV verir", func(t *testing.T) {
		_, err := product.FromCSV(lines(csvHdr, "x,2024-03-05,food,100,"))
		if !errors.Is(err, product.ErrBadCSV) {
			t.Errorf("non-integer id err=%v, want ErrBadCSV", err)
		}
		_, err = product.FromCSV(lines(csvHdr, "1,2024-03-05,food,1.5,"))
		if !errors.Is(err, product.ErrBadCSV) {
			t.Errorf("non-integer cents err=%v, want ErrBadCSV", err)
		}
	})
	t.Run("geçersiz kayıt içeren CSV ErrBadCSV verir", func(t *testing.T) {
		_, err := product.FromCSV(lines(csvHdr, "1,2024-03-05,Food,100,"))
		if !errors.Is(err, product.ErrBadCSV) {
			t.Errorf("bad category err=%v, want ErrBadCSV", err)
		}
		_, err = product.FromCSV(lines(csvHdr, "1,2024-13-05,food,100,"))
		if !errors.Is(err, product.ErrBadCSV) {
			t.Errorf("bad day err=%v, want ErrBadCSV", err)
		}
	})
	t.Run("tekrar eden id içeren CSV ErrBadCSV verir", func(t *testing.T) {
		_, err := product.FromCSV(lines(csvHdr, "1,2024-03-05,food,100,", "1,2024-03-06,rent,200,"))
		if !errors.Is(err, product.ErrBadCSV) {
			t.Errorf("repeated id err=%v, want ErrBadCSV", err)
		}
	})
}

func TestOutlayService(t *testing.T) {
	t.Run("NewOutlayService verilen depoyu Repo alanına koyar", func(t *testing.T) {
		repo := product.NewOutlayRepo()
		svc := product.NewOutlayService(repo)
		if svc.Repo != repo {
			t.Errorf("svc.Repo is not the given repository")
		}
	})
	t.Run("Record boş depoda ID 1 verir, sonra en büyük ID + 1 verir", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		if o := mustRecord(t, svc, "2024-03-05", "food", 100); o.ID != 1 {
			t.Errorf("first ID=%d, want 1", o.ID)
		}
		if o := mustRecord(t, svc, "2024-03-06", "food", 200); o.ID != 2 {
			t.Errorf("second ID=%d, want 2", o.ID)
		}
		addAll(t, svc.Repo, mustOutlay(t, 5, "2024-03-07", "rent", 300))
		if o := mustRecord(t, svc, "2024-03-08", "rent", 400); o.ID != 6 {
			t.Errorf("ID after 5 = %d, want 6", o.ID)
		}
	})
	t.Run("Record geçersiz gün, kategori veya cents için ErrBadOutlay verir", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		cases := []struct {
			day, cat string
			cents    int
		}{{"2024-13-05", "food", 100}, {"2024-03-05", "Food", 100}, {"2024-03-05", "food", 0}}
		for _, c := range cases {
			if _, err := svc.Record(c.day, c.cat, c.cents, ""); !errors.Is(err, product.ErrBadOutlay) {
				t.Errorf("Record(%q, %q, %d) err=%v, want ErrBadOutlay", c.day, c.cat, c.cents, err)
			}
		}
	})
	t.Run("Record kaydı depoya ekler", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		mustRecord(t, svc, "2024-03-05", "food", 100)
		all := svc.Repo.All()
		if len(all) != 1 || all[0].Day != "2024-03-05" || all[0].Category != "food" || all[0].Cents != 100 {
			t.Errorf("repo All() = %+v, want the recorded outlay", all)
		}
	})
	t.Run("Record notu depoya saklar ve döndürülen kayıt notu taşır", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		o, err := svc.Record("2024-03-05", "food", 100, "lunch")
		if err != nil {
			t.Fatalf("Record unexpected error: %v", err)
		}
		if o.Note != "lunch" {
			t.Errorf("returned Note=%q, want lunch", o.Note)
		}
		all := svc.Repo.All()
		if len(all) != 1 || all[0].Note != "lunch" {
			t.Errorf("repo All() = %+v, want note lunch", all)
		}
	})
	t.Run("Record geçersiz not için ErrBadOutlay verir", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		for _, note := range []string{"lunch, coffee", "a" + nl + "b"} {
			if _, err := svc.Record("2024-03-05", "food", 100, note); !errors.Is(err, product.ErrBadOutlay) {
				t.Errorf("Record with note %q err=%v, want ErrBadOutlay", note, err)
			}
		}
	})
	t.Run("MonthTotal ayın harcamalarının toplamını verir", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		mustRecord(t, svc, "2024-03-05", "food", 100)
		mustRecord(t, svc, "2024-03-20", "rent", 250)
		mustRecord(t, svc, "2024-04-01", "food", 999)
		total, err := svc.MonthTotal("2024-03")
		if err != nil || total != 350 {
			t.Errorf("MonthTotal(2024-03) = %d, %v; want 350, nil", total, err)
		}
	})
	t.Run("MonthTotal harcaması olmayan ay için 0 verir", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		mustRecord(t, svc, "2024-03-05", "food", 100)
		total, err := svc.MonthTotal("2024-07")
		if err != nil || total != 0 {
			t.Errorf("MonthTotal(2024-07) = %d, %v; want 0, nil", total, err)
		}
	})
	t.Run("MonthTotal biçimi YYYY-AA olmayan değerde ErrBadMonth verir", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		for _, m := range []string{"2024-3", "202403", "2024/03", ""} {
			if _, err := svc.MonthTotal(m); !errors.Is(err, product.ErrBadMonth) {
				t.Errorf("MonthTotal(%q) err=%v, want ErrBadMonth", m, err)
			}
		}
	})
	t.Run("MonthTotal ay 00 ve 13 için ErrBadMonth, 01 ve 12 kabul edilir", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		for _, m := range []string{"2024-00", "2024-13", "2024-99"} {
			if _, err := svc.MonthTotal(m); !errors.Is(err, product.ErrBadMonth) {
				t.Errorf("MonthTotal(%q) err=%v, want ErrBadMonth", m, err)
			}
		}
		for _, m := range []string{"2024-01", "2024-12"} {
			if _, err := svc.MonthTotal(m); err != nil {
				t.Errorf("MonthTotal(%q) err=%v, want nil", m, err)
			}
		}
	})
	t.Run("ByCategory kategori toplamlarını verir; harcaması olmayan kategori yer almaz", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		mustRecord(t, svc, "2024-03-05", "food", 100)
		mustRecord(t, svc, "2024-03-06", "food", 50)
		mustRecord(t, svc, "2024-03-07", "rent", 250)
		mustRecord(t, svc, "2024-04-01", "transport", 70)
		m, err := svc.ByCategory("2024-03")
		if err != nil {
			t.Fatalf("ByCategory unexpected error: %v", err)
		}
		if len(m) != 2 || m["food"] != 150 || m["rent"] != 250 {
			t.Errorf("ByCategory(2024-03) = %v, want map[food:150 rent:250]", m)
		}
	})
	t.Run("ByCategory boş ay için boş harita verir", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		mustRecord(t, svc, "2024-03-05", "food", 100)
		m, err := svc.ByCategory("2024-05")
		if err != nil || len(m) != 0 {
			t.Errorf("ByCategory(2024-05) = %v, %v; want empty map, nil", m, err)
		}
	})
	t.Run("ByCategory geçersiz ay için ErrBadMonth verir", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		for _, m := range []string{"2024-3", "2024-13"} {
			if _, err := svc.ByCategory(m); !errors.Is(err, product.ErrBadMonth) {
				t.Errorf("ByCategory(%q) err=%v, want ErrBadMonth", m, err)
			}
		}
	})
	t.Run("Largest Cents azalan, eşitlikte ID artan sıralar", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		addAll(t, svc.Repo,
			mustOutlay(t, 1, "2024-03-05", "food", 100),
			mustOutlay(t, 2, "2024-03-05", "food", 500),
			mustOutlay(t, 3, "2024-03-06", "rent", 500),
			mustOutlay(t, 4, "2024-03-07", "rent", 50))
		list, err := svc.Largest(4)
		if err != nil {
			t.Fatalf("Largest(4) unexpected error: %v", err)
		}
		if got := idsOf(list); !sameInts(got, []int{2, 3, 1, 4}) {
			t.Errorf("Largest(4) IDs=%v, want [2 3 1 4]", got)
		}
	})
	t.Run("Largest n, harcama sayısından büyükse hepsini döndürür", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		addAll(t, svc.Repo,
			mustOutlay(t, 1, "2024-03-05", "food", 100),
			mustOutlay(t, 2, "2024-03-05", "food", 500))
		list, err := svc.Largest(5)
		if err != nil {
			t.Fatalf("Largest(5) unexpected error: %v", err)
		}
		if got := idsOf(list); !sameInts(got, []int{2, 1}) {
			t.Errorf("Largest(5) IDs=%v, want [2 1]", got)
		}
	})
	t.Run("Largest(0) boş dilim döndürür", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		addAll(t, svc.Repo, mustOutlay(t, 1, "2024-03-05", "food", 100))
		list, err := svc.Largest(0)
		if err != nil || len(list) != 0 {
			t.Errorf("Largest(0) = %v, %v; want empty, nil", list, err)
		}
	})
	t.Run("Largest negatif n için ErrBadCount verir", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		if _, err := svc.Largest(-1); !errors.Is(err, product.ErrBadCount) {
			t.Errorf("Largest(-1) err=%v, want ErrBadCount", err)
		}
	})
	t.Run("Largest(2) dört kayıttan en büyük iki kaydı döndürür", func(t *testing.T) {
		svc := product.NewOutlayService(product.NewOutlayRepo())
		addAll(t, svc.Repo,
			mustOutlay(t, 1, "2024-03-05", "food", 100),
			mustOutlay(t, 2, "2024-03-05", "food", 500),
			mustOutlay(t, 3, "2024-03-06", "rent", 500),
			mustOutlay(t, 4, "2024-03-07", "rent", 50))
		list, err := svc.Largest(2)
		if err != nil {
			t.Fatalf("Largest(2) unexpected error: %v", err)
		}
		if got := idsOf(list); !sameInts(got, []int{2, 3}) {
			t.Errorf("Largest(2) IDs=%v, want [2 3]", got)
		}
	})
}
