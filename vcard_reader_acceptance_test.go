package product_test

import (
	"errors"
	"strings"
	"testing"
	"unicode/utf8"

	"product"
)

func readOK(t *testing.T, text string) []product.Card {
	t.Helper()
	cards, err := product.ReadCards(text)
	if err != nil {
		t.Fatalf("ReadCards hata verdi: %v", err)
	}
	return cards
}

func oneCard(t *testing.T, text string) product.Card {
	t.Helper()
	cards := readOK(t, text)
	if len(cards) != 1 {
		t.Fatalf("1 kart bekleniyor, alınan %d", len(cards))
	}
	return cards[0]
}

func expectFormat(t *testing.T, text string) {
	t.Helper()
	_, err := product.ReadCards(text)
	if !errors.Is(err, product.ErrFormat) {
		t.Errorf("ErrFormat bekleniyor, alınan: %v", err)
	}
}

func physLines(s string) []string {
	var out []string
	for _, l := range strings.Split(s, "\r\n") {
		if l != "" {
			out = append(out, l)
		}
	}
	return out
}

func TestReadCards(t *testing.T) {
	t.Run("CRLF ve LF satır sonları aynı kartı verir", func(t *testing.T) {
		a := oneCard(t, "BEGIN:VCARD\r\nFN:Ali\r\nEND:VCARD\r\n")
		b := oneCard(t, "BEGIN:VCARD\nFN:Ali\nEND:VCARD\n")
		if a.Name != "Ali" || b.Name != "Ali" {
			t.Errorf("Name Ali bekleniyor, alınan %q ve %q", a.Name, b.Name)
		}
	})
	t.Run("boşlukla başlayan satır öncekinin devamıdır ve yalnız ilk boşluk atılır", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nFN:Ali\nNOTE:abc\n  def\nEND:VCARD\n")
		if c.Note != "abc def" {
			t.Errorf("Note \"abc def\" bekleniyor, alınan %q", c.Note)
		}
	})
	t.Run("sekmeyle başlayan satır da öncekinin devamıdır", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nFN:Ali\nNOTE:abc\n\tdef\nEND:VCARD\n")
		if c.Note != "abcdef" {
			t.Errorf("Note \"abcdef\" bekleniyor, alınan %q", c.Note)
		}
	})
	t.Run("boş satırlar atlanır ve hata değildir", func(t *testing.T) {
		cards := readOK(t, "\n\nBEGIN:VCARD\n\nFN:Ali\n\nEND:VCARD\n\n")
		if len(cards) != 1 || cards[0].Name != "Ali" {
			t.Errorf("1 kart, Name Ali bekleniyor, alınan %v", cards)
		}
	})
	t.Run("ad ve parametre adları büyük ve küçük harf fark etmeden eşleşir", func(t *testing.T) {
		c := oneCard(t, "begin:vcard\nfn:Ali\ntel;type=cell:555\nemail:a@x\nend:vcard\n")
		if c.Name != "Ali" || len(c.Phones) != 1 || c.Phones[0].Kind != "cell" || c.Phones[0].Number != "555" {
			t.Errorf("Name Ali, Phones[0] {cell 555} bekleniyor, alınan %+v", c)
		}
		if len(c.Emails) != 1 || c.Emails[0] != "a@x" {
			t.Errorf("Emails [a@x] bekleniyor, alınan %v", c.Emails)
		}
	})
	t.Run("item1.TEL gibi grup önekleri noktaya kadar atılır", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nFN:Ali\nitem1.TEL;TYPE=home:555\nITEM2.EMAIL:a@x\nEND:VCARD\n")
		if len(c.Phones) != 1 || c.Phones[0].Kind != "home" || c.Phones[0].Number != "555" {
			t.Errorf("Phones [{home 555}] bekleniyor, alınan %+v", c.Phones)
		}
		if len(c.Emails) != 1 || c.Emails[0] != "a@x" {
			t.Errorf("Emails [a@x] bekleniyor, alınan %v", c.Emails)
		}
	})
	t.Run("çift tırnak içindeki iki nokta ve noktalı virgül ayırıcı sayılmaz", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nFN;X-A=\"a:b;c\":Ali\nTEL;X-B=\"1;2:3\":555\nEND:VCARD\n")
		if c.Name != "Ali" {
			t.Errorf("Name Ali bekleniyor, alınan %q", c.Name)
		}
		if len(c.Phones) != 1 || c.Phones[0].Number != "555" {
			t.Errorf("Phones[0].Number 555 bekleniyor, alınan %+v", c.Phones)
		}
	})
	t.Run("TYPE virgüle kadarki ilk değerle küçük harfli olarak Kind olur", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nFN:Ali\nTEL;TYPE=WORK,HOME:1\nTEL;PREF=1;type=Cell:2\nEND:VCARD\n")
		if len(c.Phones) != 2 || c.Phones[0].Kind != "work" || c.Phones[1].Kind != "cell" {
			t.Errorf("Kinds [work cell] bekleniyor, alınan %+v", c.Phones)
		}
	})
	t.Run("TYPE parametresi yoksa Kind boştur", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nFN:Ali\nTEL:555\nTEL;PREF=1:666\nEND:VCARD\n")
		if len(c.Phones) != 2 || c.Phones[0].Kind != "" || c.Phones[1].Kind != "" {
			t.Errorf("iki telefonun Kind alanı boş bekleniyor, alınan %+v", c.Phones)
		}
	})
	t.Run("birden fazla kart sırasıyla döndürülür", func(t *testing.T) {
		cards := readOK(t, "BEGIN:VCARD\nFN:A\nEND:VCARD\nBEGIN:VCARD\nFN:B\nEND:VCARD\n")
		if len(cards) != 2 || cards[0].Name != "A" || cards[1].Name != "B" {
			t.Errorf("kartlar [A B] bekleniyor, alınan %v", cards)
		}
	})
	t.Run("FN Name, BDAY Birthday ve NOTE Note alanlarına yazılır", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nFN:Ali Veli\nBDAY:1990-01-02\nNOTE:hi\nEND:VCARD\n")
		if c.Name != "Ali Veli" || c.Birthday != "1990-01-02" || c.Note != "hi" {
			t.Errorf("Name Ali Veli, Birthday 1990-01-02, Note hi bekleniyor, alınan %+v", c)
		}
	})
	t.Run("TEL ve EMAIL değerleri sırayla Phones ve Emails listesine eklenir", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nFN:Ali\nTEL:1\nTEL:2\nEMAIL:a@x\nEMAIL:b@x\nEND:VCARD\n")
		if len(c.Phones) != 2 || c.Phones[0].Number != "1" || c.Phones[1].Number != "2" {
			t.Errorf("Phones numaraları [1 2] bekleniyor, alınan %+v", c.Phones)
		}
		if len(c.Emails) != 2 || c.Emails[0] != "a@x" || c.Emails[1] != "b@x" {
			t.Errorf("Emails [a@x b@x] bekleniyor, alınan %v", c.Emails)
		}
	})
	t.Run("tanınmayan özellikler VERSION ve ADR yok sayılır", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nVERSION:3.0\nFN:Ali\nADR:;;x\nUID:1\nEND:VCARD\n")
		if c.Name != "Ali" || len(c.Phones) != 0 || len(c.Emails) != 0 || c.Birthday != "" || c.Note != "" {
			t.Errorf("yalnız Name Ali bekleniyor, alınan %+v", c)
		}
	})
	t.Run("FN ve NOTE değerlerinde \\n satır sonu, \\, virgül, \\; noktalı virgül, \\\\ ters bölü olur", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nFN:A\\,B\\;C\\\\D\\nE\nNOTE:x\\,y\\;z\\\\w\\nq\nEND:VCARD\n")
		if c.Name != "A,B;C\\D\nE" {
			t.Errorf("Name %q bekleniyor, alınan %q", "A,B;C\\D\nE", c.Name)
		}
		if c.Note != "x,y;z\\w\nq" {
			t.Errorf("Note %q bekleniyor, alınan %q", "x,y;z\\w\nq", c.Note)
		}
	})
	t.Run("BDAY değeri kaçış çözülmeden olduğu gibi alınır", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nFN:Ali\nBDAY:a\\,b\\nc\nEND:VCARD\n")
		if c.Birthday != "a\\,b\\nc" {
			t.Errorf("Birthday ham metin bekleniyor, alınan %q", c.Birthday)
		}
	})
	t.Run("değerdeki ikinci iki nokta içeriğin parçasıdır", func(t *testing.T) {
		c := oneCard(t, "BEGIN:VCARD\nFN:Ali\nNOTE:a:b\nEND:VCARD\n")
		if c.Note != "a:b" {
			t.Errorf("Note \"a:b\" bekleniyor, alınan %q", c.Note)
		}
	})
	t.Run("boş metin hata değildir ve kart döndürmez", func(t *testing.T) {
		cards, err := product.ReadCards("")
		if err != nil {
			t.Fatalf("boş metin için hata beklenmiyor: %v", err)
		}
		if len(cards) != 0 {
			t.Errorf("0 kart bekleniyor, alınan %d", len(cards))
		}
	})
}

func TestReadCardErrors(t *testing.T) {
	t.Run("kart dışındaki satır ErrFormat verir", func(t *testing.T) {
		expectFormat(t, "FN:Ali\nBEGIN:VCARD\nFN:B\nEND:VCARD\n")
	})
	t.Run("tek başına END:VCARD satırı ErrFormat verir", func(t *testing.T) {
		expectFormat(t, "END:VCARD\n")
	})
	t.Run("iç içe BEGIN ErrFormat verir", func(t *testing.T) {
		expectFormat(t, "BEGIN:VCARD\nFN:A\nBEGIN:VCARD\nFN:B\nEND:VCARD\nEND:VCARD\n")
	})
	t.Run("eksik END ErrFormat verir", func(t *testing.T) {
		expectFormat(t, "BEGIN:VCARD\nFN:Ali\n")
	})
	t.Run("iki noktası olmayan satır ErrFormat verir", func(t *testing.T) {
		expectFormat(t, "BEGIN:VCARD\nFN:Ali\nJUNK\nEND:VCARD\n")
	})
	t.Run("FN'siz kart ErrFormat verir", func(t *testing.T) {
		expectFormat(t, "BEGIN:VCARD\nEMAIL:a@x\nEND:VCARD\n")
	})
	t.Run("değeri boş FN ile kart ErrFormat verir", func(t *testing.T) {
		expectFormat(t, "BEGIN:VCARD\nFN:\nEND:VCARD\n")
	})
}

func TestWriteCard(t *testing.T) {
	t.Run("minimal kart BEGIN, VERSION, FN, END satırlarını CRLF ile yazar", func(t *testing.T) {
		out := product.WriteCard(product.Card{Name: "Ali"})
		want := "BEGIN:VCARD\r\nVERSION:3.0\r\nFN:Ali\r\nEND:VCARD\r\n"
		if out != want {
			t.Errorf("%q bekleniyor, alınan %q", want, out)
		}
	})
	t.Run("tam kart satırları BEGIN, VERSION, FN, TEL, EMAIL, BDAY, NOTE, END sırasında yazılır", func(t *testing.T) {
		out := product.WriteCard(product.Card{
			Name:     "Ali Veli",
			Phones:   []product.Phone{{Kind: "cell", Number: "555"}, {Kind: "", Number: "666"}},
			Emails:   []string{"a@x.com"},
			Birthday: "1990-01-02",
			Note:     "hi",
		})
		want := "BEGIN:VCARD\r\nVERSION:3.0\r\nFN:Ali Veli\r\nTEL;TYPE=cell:555\r\nTEL:666\r\nEMAIL:a@x.com\r\nBDAY:1990-01-02\r\nNOTE:hi\r\nEND:VCARD\r\n"
		if out != want {
			t.Errorf("%q bekleniyor, alınan %q", want, out)
		}
	})
	t.Run("türü boş telefon TEL:<numara>, türlü telefon TEL;TYPE=<tür>:<numara> olarak yazılır", func(t *testing.T) {
		out := product.WriteCard(product.Card{Name: "Ali", Phones: []product.Phone{{Kind: "cell", Number: "555"}, {Number: "666"}}})
		if !strings.Contains(out, "TEL;TYPE=cell:555\r\n") || !strings.Contains(out, "TEL:666\r\n") {
			t.Errorf("TEL;TYPE=cell:555 ve TEL:666 satırları bekleniyor, alınan %q", out)
		}
	})
	t.Run("boş BDAY ve NOTE alanları yazılmaz", func(t *testing.T) {
		out := product.WriteCard(product.Card{Name: "Ali"})
		if strings.Contains(out, "BDAY") || strings.Contains(out, "NOTE") {
			t.Errorf("BDAY ve NOTE yazılmamalı, alınan %q", out)
		}
	})
	t.Run("numarası boş telefon ve adresi boş e-posta atlanır", func(t *testing.T) {
		out := product.WriteCard(product.Card{Name: "Ali", Phones: []product.Phone{{Kind: "cell", Number: ""}}, Emails: []string{""}})
		want := "BEGIN:VCARD\r\nVERSION:3.0\r\nFN:Ali\r\nEND:VCARD\r\n"
		if out != want {
			t.Errorf("%q bekleniyor, alınan %q", want, out)
		}
	})
	t.Run("FN ve NOTE değerleri virgül, noktalı virgül, ters bölü ve satır sonu için kaçışlanır", func(t *testing.T) {
		out := product.WriteCard(product.Card{Name: "A,B;C\\D\nE", Note: "x,y;z\\w\nq"})
		if !strings.Contains(out, "FN:A\\,B\\;C\\\\D\\nE\r\n") {
			t.Errorf("kaçışlı FN satırı bekleniyor, alınan %q", out)
		}
		if !strings.Contains(out, "NOTE:x\\,y\\;z\\\\w\\nq\r\n") {
			t.Errorf("kaçışlı NOTE satırı bekleniyor, alınan %q", out)
		}
	})
}

func TestFolding(t *testing.T) {
	t.Run("75 bayta tam sığan satır bölünmez", func(t *testing.T) {
		out := product.WriteCard(product.Card{Name: "Ali", Note: strings.Repeat("a", 70)})
		if !strings.Contains(out, "NOTE:"+strings.Repeat("a", 70)+"\r\n") {
			t.Errorf("75 baytlık NOTE satırı bölünmeden yazılmalı, alınan %q", out)
		}
		if strings.Contains(out, "\r\n ") {
			t.Errorf("hiçbir satır bölünmemeli, alınan %q", out)
		}
	})
	t.Run("75 baytı aşan satır CRLF ve bir boşlukla bölünür", func(t *testing.T) {
		out := product.WriteCard(product.Card{Name: "Ali", Note: strings.Repeat("a", 71)})
		if !strings.Contains(out, "\r\n a") {
			t.Errorf("76 baytlık satır CRLF ve boşlukla bölünmeli, alınan %q", out)
		}
	})
	t.Run("uzun satırların hiçbiri 75 baytı geçmez ve okuma aynı değeri verir", func(t *testing.T) {
		name := strings.Repeat("x", 200)
		out := product.WriteCard(product.Card{Name: name})
		lines := physLines(out)
		if len(lines) < 3 {
			t.Fatalf("en az 3 satır bekleniyor, alınan %d", len(lines))
		}
		for _, l := range lines {
			if len(l) > 75 {
				t.Errorf("satır 75 bayttan uzun (%d): %q", len(l), l)
			}
		}
		c := oneCard(t, out)
		if c.Name != name {
			t.Errorf("Name aynen geri okunmalı, uzunluk %d bekleniyor, alınan %d", len(name), len(c.Name))
		}
	})
	t.Run("UTF-8 çok baytlı karakter bölünmez", func(t *testing.T) {
		name := strings.Repeat("ş", 60)
		out := product.WriteCard(product.Card{Name: name})
		for _, l := range physLines(out) {
			if len(l) > 75 {
				t.Errorf("satır 75 bayttan uzun (%d)", len(l))
			}
			if !utf8.ValidString(l) {
				t.Errorf("satır geçerli UTF-8 değil: %q", l)
			}
		}
		c := oneCard(t, out)
		if c.Name != name {
			t.Errorf("Name aynen geri okunmalı, alınan %q", c.Name)
		}
	})
}

func TestRoundTrip(t *testing.T) {
	t.Run("WriteCard çıktısı ReadCards ile aynı kartı verir", func(t *testing.T) {
		card := product.Card{
			Name:     "A,B;C\\D\nE",
			Phones:   []product.Phone{{Kind: "cell", Number: "555"}, {Number: "666"}},
			Emails:   []string{"a@x.com", "b@x.com"},
			Birthday: "1990-01-02",
			Note:     "x,y;z\\w\nq",
		}
		got := oneCard(t, product.WriteCard(card))
		if got.Name != card.Name || got.Birthday != card.Birthday || got.Note != card.Note {
			t.Errorf("alanlar aynen dönmeli, alınan %+v", got)
		}
		if len(got.Phones) != 2 || got.Phones[0] != card.Phones[0] || got.Phones[1] != card.Phones[1] {
			t.Errorf("Phones %+v bekleniyor, alınan %+v", card.Phones, got.Phones)
		}
		if len(got.Emails) != 2 || got.Emails[0] != "a@x.com" || got.Emails[1] != "b@x.com" {
			t.Errorf("Emails %v bekleniyor, alınan %v", card.Emails, got.Emails)
		}
	})
}
