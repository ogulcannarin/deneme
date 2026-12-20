package product_test

import (
	"errors"
	"testing"

	"product"
)

var morseLetters = [][2]string{
	{"A", ".-"}, {"B", "-..."}, {"C", "-.-."}, {"D", "-.."}, {"E", "."},
	{"F", "..-."}, {"G", "--."}, {"H", "...."}, {"I", ".."}, {"J", ".---"},
	{"K", "-.-"}, {"L", ".-.."}, {"M", "--"}, {"N", "-."}, {"O", "---"},
	{"P", ".--."}, {"Q", "--.-"}, {"R", ".-."}, {"S", "..."}, {"T", "-"},
	{"U", "..-"}, {"V", "...-"}, {"W", ".--"}, {"X", "-..-"}, {"Y", "-.--"},
	{"Z", "--.."},
}

var morseDigits = [][2]string{
	{"0", "-----"}, {"1", ".----"}, {"2", "..---"}, {"3", "...--"}, {"4", "....-"},
	{"5", "....."}, {"6", "-...."}, {"7", "--..."}, {"8", "---.."}, {"9", "----."},
}

func TestEncode(t *testing.T) {
	t.Run("bos metin icin bos metin ve nil hata doner", func(t *testing.T) {
		got, err := product.Encode("")
		if err != nil {
			t.Fatalf("Encode(\"\") error: %v", err)
		}
		if got != "" {
			t.Errorf("Encode(\"\") = %q, want empty", got)
		}
	})
	t.Run("tek harf A .- olarak kodlanir", func(t *testing.T) {
		got, err := product.Encode("A")
		if err != nil || got != ".-" {
			t.Errorf("Encode(\"A\") = %q, %v; want \".-\", nil", got, err)
		}
	})
	t.Run("tum Ingilizce harfler standart uluslararasi Morse kodlariyla kodlanir", func(t *testing.T) {
		for _, p := range morseLetters {
			got, err := product.Encode(p[0])
			if err != nil || got != p[1] {
				t.Errorf("Encode(%q) = %q, %v; want %q", p[0], got, err, p[1])
			}
		}
	})
	t.Run("tum rakamlar 0 ile 9 standart Morse kodlariyla kodlanir", func(t *testing.T) {
		for _, p := range morseDigits {
			got, err := product.Encode(p[0])
			if err != nil || got != p[1] {
				t.Errorf("Encode(%q) = %q, %v; want %q", p[0], got, err, p[1])
			}
		}
	})
	t.Run("harfler arasinda tek bosluk, kelimeler arasinda bosluk-egik cizgi-bosluk ayiricisi kullanilir", func(t *testing.T) {
		got, err := product.Encode("SOS HELP")
		want := "... --- ... " + "/" + " .... . .-.. .--."
		if err != nil || got != want {
			t.Errorf("Encode(\"SOS HELP\") = %q, %v; want %q, nil", got, err, want)
		}
	})
	t.Run("kucuk ve buyuk harf ayni Morse ciktisini verir", func(t *testing.T) {
		lower, err1 := product.Encode("sos help")
		upper, err2 := product.Encode("SOS HELP")
		if err1 != nil || err2 != nil || lower != upper {
			t.Errorf("lower = %q (%v), upper = %q (%v); want equal", lower, err1, upper, err2)
		}
	})
	t.Run("taninmayan karakter ünlem isareti hata olarak ErrUnknownChar dondurur ve sonuc bostur", func(t *testing.T) {
		got, err := product.Encode("HELLO!")
		if !errors.Is(err, product.ErrUnknownChar) {
			t.Errorf("Encode(\"HELLO!\") error = %v; want ErrUnknownChar", err)
		}
		if got != "" {
			t.Errorf("Encode with error returned %q; want empty", got)
		}
	})
	t.Run("Turkce harf s-cedilli taninmayan karakter olarak ErrUnknownChar hatasi verir", func(t *testing.T) {
		_, err := product.Encode("ş")
		if !errors.Is(err, product.ErrUnknownChar) {
			t.Errorf("Encode(\"ş\") error = %v; want ErrUnknownChar", err)
		}
	})
}

func TestDecode(t *testing.T) {
	t.Run("bos kod icin bos metin ve nil hata doner", func(t *testing.T) {
		got, err := product.Decode("")
		if err != nil {
			t.Fatalf("Decode(\"\") error: %v", err)
		}
		if got != "" {
			t.Errorf("Decode(\"\") = %q, want empty", got)
		}
	})
	t.Run("tek kod .- degerini A harfine cevirir", func(t *testing.T) {
		got, err := product.Decode(".-")
		if err != nil || got != "A" {
			t.Errorf("Decode(\".-\") = %q, %v; want \"A\", nil", got, err)
		}
	})
	t.Run("tum harf kodlari buyuk harf olarak cozulur", func(t *testing.T) {
		for _, p := range morseLetters {
			got, err := product.Decode(p[1])
			if err != nil || got != p[0] {
				t.Errorf("Decode(%q) = %q, %v; want %q", p[1], got, err, p[0])
			}
		}
	})
	t.Run("tum rakam kodlari 0 ile 9 olarak cozulur", func(t *testing.T) {
		for _, p := range morseDigits {
			got, err := product.Decode(p[1])
			if err != nil || got != p[0] {
				t.Errorf("Decode(%q) = %q, %v; want %q", p[1], got, err, p[0])
			}
		}
	})
	t.Run("kelime ayiricisi bosluk-egik cizgi-bosluk kelimeleri tek bosluklu metne cevirir", func(t *testing.T) {
		code := "... --- ... " + "/" + " .... . .-.. .--."
		got, err := product.Decode(code)
		if err != nil || got != "SOS HELP" {
			t.Errorf("Decode(%q) = %q, %v; want \"SOS HELP\", nil", code, got, err)
		}
	})
	t.Run("tanimadigi Morse kodu ErrUnknownCode hatasi verir ve sonuc bostur", func(t *testing.T) {
		got, err := product.Decode("........")
		if !errors.Is(err, product.ErrUnknownCode) {
			t.Errorf("Decode(\"........\") error = %v; want ErrUnknownCode", err)
		}
		if got != "" {
			t.Errorf("Decode with error returned %q; want empty", got)
		}
	})
}

func TestRoundTrip(t *testing.T) {
	t.Run("Encode edilen metin Decode ile buyuk harfli ayni metne geri doner", func(t *testing.T) {
		code, err := product.Encode("Hello World 2024")
		if err != nil {
			t.Fatalf("Encode error: %v", err)
		}
		got, err := product.Decode(code)
		if err != nil || got != "HELLO WORLD 2024" {
			t.Errorf("Decode(Encode(...)) = %q, %v; want \"HELLO WORLD 2024\", nil", got, err)
		}
	})
	t.Run("bos metin Encode ve Decode ile bos metin olarak kalir", func(t *testing.T) {
		code, err := product.Encode("")
		if err != nil {
			t.Fatalf("Encode error: %v", err)
		}
		got, err := product.Decode(code)
		if err != nil || got != "" {
			t.Errorf("round trip of empty = %q, %v; want empty, nil", got, err)
		}
	})
}
