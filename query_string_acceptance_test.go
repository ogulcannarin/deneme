package product_test

import (
	"errors"
	"testing"

	"product"
)

func mustParse(t *testing.T, q string) product.Values {
	t.Helper()
	v, err := product.ParseQuery(q)
	if err != nil {
		t.Fatalf("ParseQuery(%q) hata verdi: %v", q, err)
	}
	return v
}

func same(got []string, want ...string) bool {
	if len(got) != len(want) {
		return false
	}
	for i := range got {
		if got[i] != want[i] {
			return false
		}
	}
	return true
}

func TestParseQuery(t *testing.T) {
	t.Run("tek baştaki '?' atılır, ikinci '?' veriye dahil olur", func(t *testing.T) {
		v := mustParse(t, "??a=1")
		if !same(v["?a"], "1") || len(v) != 1 {
			t.Errorf("got %v", v)
		}
	})
	t.Run("'?' olmayan metin de aynen ayrıştırılır", func(t *testing.T) {
		v := mustParse(t, "a=1")
		if !same(v["a"], "1") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("boş metin ve yalnız '?' boş Values verir ve hata yoktur", func(t *testing.T) {
		for _, q := range []string{"", "?"} {
			v, err := product.ParseQuery(q)
			if err != nil {
				t.Errorf("ParseQuery(%q) hata verdi: %v", q, err)
			}
			if len(v) != 0 {
				t.Errorf("ParseQuery(%q) = %v, boş olmalı", q, v)
			}
		}
	})
	t.Run("boş parçalar atlanır ('&&', baştaki ve sondaki '&')", func(t *testing.T) {
		v := mustParse(t, "&a=1&&b=2&")
		if len(v) != 2 || !same(v["a"], "1") || !same(v["b"], "2") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("parça ilk '='ten bölünür; sonraki '=' değerin parçasıdır", func(t *testing.T) {
		v := mustParse(t, "a=b=c")
		if !same(v["a"], "b=c") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("'=' olmayan parçanın değeri \"\" dir", func(t *testing.T) {
		v := mustParse(t, "debug")
		if !same(v["debug"], "") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("'a=' biçimindeki değer boş dizedir", func(t *testing.T) {
		v := mustParse(t, "a=")
		if !same(v["a"], "") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("'=' ile başlayan parça (anahtarsız) ErrEmptyKey verir", func(t *testing.T) {
		if _, err := product.ParseQuery("=x"); !errors.Is(err, product.ErrEmptyKey) {
			t.Errorf("ParseQuery(\"=x\") hata = %v, ErrEmptyKey bekleniyor", err)
		}
	})
	t.Run("anahtar ve değerde '+' boşluğa çevrilir", func(t *testing.T) {
		v := mustParse(t, "go+lang=x+y")
		if !same(v["go lang"], "x y") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("%XX büyük ve küçük harfli onaltılık hanelerle çözülür", func(t *testing.T) {
		v := mustParse(t, "a=%2f&b=%2F&c=%41")
		if !same(v["a"], "/") || !same(v["b"], "/") || !same(v["c"], "A") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("%XX anahtarda da çözülür", func(t *testing.T) {
		v := mustParse(t, "a%20b=1")
		if !same(v["a b"], "1") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("çözülmüş '&' ve '=' değerin parçası olur, parçalara bölünmez", func(t *testing.T) {
		v := mustParse(t, "a=b%26c%3Dd")
		if len(v) != 1 || !same(v["a"], "b&c=d") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("kodlanmış çok baytlı UTF-8 çözülür", func(t *testing.T) {
		v := mustParse(t, "a=%C3%A9")
		if !same(v["a"], "é") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("eksik '%' dizisi ErrEscape verir", func(t *testing.T) {
		for _, q := range []string{"a=%4", "a=%", "a=b%", "%"} {
			if _, err := product.ParseQuery(q); !errors.Is(err, product.ErrEscape) {
				t.Errorf("ParseQuery(%q) hata = %v, ErrEscape bekleniyor", q, err)
			}
		}
	})
	t.Run("geçersiz onaltılık hane ErrEscape verir", func(t *testing.T) {
		for _, q := range []string{"a=%zz", "a=%4g", "a=%G1", "a=%1G"} {
			if _, err := product.ParseQuery(q); !errors.Is(err, product.ErrEscape) {
				t.Errorf("ParseQuery(%q) hata = %v, ErrEscape bekleniyor", q, err)
			}
		}
	})
	t.Run("çözülen baytlar geçerli UTF-8 değilse ErrEscape verir", func(t *testing.T) {
		for _, q := range []string{"a=%FF", "a=%C3", "%C3=1"} {
			if _, err := product.ParseQuery(q); !errors.Is(err, product.ErrEscape) {
				t.Errorf("ParseQuery(%q) hata = %v, ErrEscape bekleniyor", q, err)
			}
		}
	})
	t.Run("anahtar sonundaki '[]' atılır ve değerler sırasıyla tutulur", func(t *testing.T) {
		v := mustParse(t, "tag[]=a&tag[]=b")
		if len(v) != 1 || !same(v["tag"], "a", "b") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("kodlanmış '%5B%5D' de çözümden sonra atılır", func(t *testing.T) {
		v := mustParse(t, "tag%5B%5D=a")
		if !same(v["tag"], "a") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("yalnız bir '[]' atılır", func(t *testing.T) {
		v := mustParse(t, "a[][]=x")
		if !same(v["a[]"], "x") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("'[]' atıldıktan sonra anahtar boşsa ErrEmptyKey verir", func(t *testing.T) {
		for _, q := range []string{"[]=x", "%5B%5D=x"} {
			if _, err := product.ParseQuery(q); !errors.Is(err, product.ErrEmptyKey) {
				t.Errorf("ParseQuery(%q) hata = %v, ErrEmptyKey bekleniyor", q, err)
			}
		}
	})
	t.Run("aynı anahtarın değerleri geliş sırasıyla tutulur", func(t *testing.T) {
		v := mustParse(t, "t=3&t=1&t=2")
		if !same(v["t"], "3", "1", "2") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("farklı anahtarlar ayrı tutulur ve değerleri karışmaz", func(t *testing.T) {
		v := mustParse(t, "a=1&b=2&a=3")
		if len(v) != 2 || !same(v["a"], "1", "3") || !same(v["b"], "2") {
			t.Errorf("got %v", v)
		}
	})
}

func TestGet(t *testing.T) {
	t.Run("anahtar yoksa Get \"\" döndürür", func(t *testing.T) {
		v := mustParse(t, "a=1")
		if got := v.Get("b"); got != "" {
			t.Errorf("Get(\"b\") = %q, \"\" bekleniyor", got)
		}
		if got := product.Values(nil).Get("a"); got != "" {
			t.Errorf("nil Get = %q, \"\" bekleniyor", got)
		}
	})
	t.Run("Get aynı anahtarın ilk değerini döndürür", func(t *testing.T) {
		v := mustParse(t, "a=1&a=2")
		if got := v.Get("a"); got != "1" {
			t.Errorf("Get = %q, \"1\" bekleniyor", got)
		}
	})
	t.Run("değeri boş olan anahtarda Get \"\" döndürür", func(t *testing.T) {
		v := mustParse(t, "a")
		if got := v.Get("a"); got != "" {
			t.Errorf("Get = %q, \"\" bekleniyor", got)
		}
	})
}

func TestInt(t *testing.T) {
	t.Run("tam sayı değerleri (-5, 0, 42, -0) doğru okunur", func(t *testing.T) {
		cases := map[string]int{"-5": -5, "0": 0, "42": 42, "-0": 0}
		for s, want := range cases {
			v := mustParse(t, "n="+s)
			got, err := v.Int("n")
			if err != nil || got != want {
				t.Errorf("Int(%q) = %d, %v; %d, nil bekleniyor", s, got, err, want)
			}
		}
	})
	t.Run("işaret ve rakam dışı değerlerde ErrNotInt verir", func(t *testing.T) {
		for _, q := range []string{"n=", "n=-", "n=%2B5", "n=5x", "n=%205", "n=1.5", "n=--5", "n=1e3", "n=abc"} {
			v := mustParse(t, q)
			if _, err := v.Int("n"); !errors.Is(err, product.ErrNotInt) {
				t.Errorf("%q: Int hata = %v, ErrNotInt bekleniyor", q, err)
			}
		}
	})
	t.Run("anahtar yoksa Int ErrMissing verir", func(t *testing.T) {
		v := mustParse(t, "a=1")
		if _, err := v.Int("n"); !errors.Is(err, product.ErrMissing) {
			t.Errorf("Int hata = %v, ErrMissing bekleniyor", err)
		}
	})
	t.Run("Int yalnız ilk değeri kullanır", func(t *testing.T) {
		v := mustParse(t, "n=7&n=x")
		if got, err := v.Int("n"); err != nil || got != 7 {
			t.Errorf("Int = %d, %v; 7, nil bekleniyor", got, err)
		}
		w := mustParse(t, "n=x&n=7")
		if _, err := w.Int("n"); !errors.Is(err, product.ErrNotInt) {
			t.Errorf("Int hata = %v, ErrNotInt bekleniyor", err)
		}
	})
}

func TestBool(t *testing.T) {
	t.Run("1, true, yes, on büyük-küçük harf duyarsız true verir", func(t *testing.T) {
		for _, s := range []string{"1", "true", "yes", "on", "TRUE", "Yes", "ON", "tRuE"} {
			v := mustParse(t, "b="+s)
			if got, err := v.Bool("b"); err != nil || !got {
				t.Errorf("Bool(%q) = %v, %v; true, nil bekleniyor", s, got, err)
			}
		}
	})
	t.Run("0, false, no, off büyük-küçük harf duyarsız false verir", func(t *testing.T) {
		for _, s := range []string{"0", "false", "no", "off", "FALSE", "No", "Off", "fAlSe"} {
			v := mustParse(t, "b="+s)
			if got, err := v.Bool("b"); err != nil || got {
				t.Errorf("Bool(%q) = %v, %v; false, nil bekleniyor", s, got, err)
			}
		}
	})
	t.Run("tanınmayan ya da boş değerlerde ErrNotBool verir", func(t *testing.T) {
		for _, q := range []string{"b=", "b=2", "b=maybe", "b=truex", "b=%20true"} {
			v := mustParse(t, q)
			if _, err := v.Bool("b"); !errors.Is(err, product.ErrNotBool) {
				t.Errorf("%q: Bool hata = %v, ErrNotBool bekleniyor", q, err)
			}
		}
	})
	t.Run("anahtar yoksa Bool ErrMissing verir", func(t *testing.T) {
		v := mustParse(t, "a=1")
		if _, err := v.Bool("b"); !errors.Is(err, product.ErrMissing) {
			t.Errorf("Bool hata = %v, ErrMissing bekleniyor", err)
		}
	})
	t.Run("Bool yalnız ilk değeri kullanır", func(t *testing.T) {
		v := mustParse(t, "b=no&b=yes")
		if got, err := v.Bool("b"); err != nil || got {
			t.Errorf("Bool = %v, %v; false, nil bekleniyor", got, err)
		}
	})
}

func TestEncode(t *testing.T) {
	t.Run("nil ya da boş Values için Encode \"\" döndürür", func(t *testing.T) {
		if got := product.Encode(nil); got != "" {
			t.Errorf("Encode(nil) = %q", got)
		}
		if got := product.Encode(product.Values{}); got != "" {
			t.Errorf("Encode(boş) = %q", got)
		}
	})
	t.Run("anahtarlar bayt sırasına göre alfabetik yazılır", func(t *testing.T) {
		v := mustParse(t, "b=1&a=2&B=3&c=4")
		if got := product.Encode(v); got != "B=3&a=2&b=1&c=4" {
			t.Errorf("Encode = %q", got)
		}
	})
	t.Run("bir anahtarın değerleri sakladıkları sırayla yazılır", func(t *testing.T) {
		v := mustParse(t, "t=2&t=1")
		if got := product.Encode(v); got != "t=2&t=1" {
			t.Errorf("Encode = %q", got)
		}
	})
	t.Run("değer listesi boş olan anahtar hiçbir çift yazmaz", func(t *testing.T) {
		v := product.Values{"a": {}, "b": {"1"}}
		if got := product.Encode(v); got != "b=1" {
			t.Errorf("Encode = %q, \"b=1\" bekleniyor", got)
		}
	})
	t.Run("A-Z a-z 0-9 - _ . ~ olduğu gibi yazılır", func(t *testing.T) {
		v := product.Values{"AZaz09-_.~": {"AZaz09-_.~"}}
		if got := product.Encode(v); got != "AZaz09-_.~=AZaz09-_.~" {
			t.Errorf("Encode = %q", got)
		}
	})
	t.Run("boşluk '+' olarak yazılır", func(t *testing.T) {
		v := product.Values{"a b": {"c d"}}
		if got := product.Encode(v); got != "a+b=c+d" {
			t.Errorf("Encode = %q", got)
		}
	})
	t.Run("diğer baytlar büyük harfli onaltılık %XX olarak yazılır", func(t *testing.T) {
		v := product.Values{"k": {"+&=/%[]"}}
		if got := product.Encode(v); got != "k=%2B%26%3D%2F%25%5B%5D" {
			t.Errorf("Encode = %q", got)
		}
	})
	t.Run("çok baytlı UTF-8 karakterin her baytı %XX yazılır", func(t *testing.T) {
		v := product.Values{"a": {"é"}}
		if got := product.Encode(v); got != "a=%C3%A9" {
			t.Errorf("Encode = %q", got)
		}
	})
	t.Run("anahtar ve değer birlikte kodlanır", func(t *testing.T) {
		v := product.Values{"tag[]": {"b&c"}}
		if got := product.Encode(v); got != "tag%5B%5D=b%26c" {
			t.Errorf("Encode = %q", got)
		}
	})
	t.Run("boş değer 'anahtar=' olarak yazılır", func(t *testing.T) {
		v := product.Values{"debug": {""}}
		if got := product.Encode(v); got != "debug=" {
			t.Errorf("Encode = %q", got)
		}
	})
}

func TestExample(t *testing.T) {
	t.Run("örnek ParseQuery sonucu q, tag, page ve debug değerlerini verir", func(t *testing.T) {
		v := mustParse(t, "?q=go+lang&tag[]=a&tag[]=b%26c&page=2&debug")
		if len(v) != 4 || !same(v["q"], "go lang") || !same(v["tag"], "a", "b&c") || !same(v["page"], "2") || !same(v["debug"], "") {
			t.Errorf("got %v", v)
		}
	})
	t.Run("örnek sonucun Encode çıktısı tam olarak debug=&page=2&q=go+lang&tag=a&tag=b%26c", func(t *testing.T) {
		v := mustParse(t, "?q=go+lang&tag[]=a&tag[]=b%26c&page=2&debug")
		if got := product.Encode(v); got != "debug=&page=2&q=go+lang&tag=a&tag=b%26c" {
			t.Errorf("Encode = %q", got)
		}
	})
}

func TestSentinels(t *testing.T) {
	t.Run("ErrEscape ParseQuery'den, ErrEmptyKey ayrı bir hata olarak döner", func(t *testing.T) {
		_, err := product.ParseQuery("a=%")
		if !errors.Is(err, product.ErrEscape) || errors.Is(err, product.ErrEmptyKey) {
			t.Errorf("ParseQuery(\"a=%%\") hata = %v, ErrEscape bekleniyor", err)
		}
		_, err = product.ParseQuery("[]=x")
		if !errors.Is(err, product.ErrEmptyKey) || errors.Is(err, product.ErrEscape) {
			t.Errorf("ParseQuery(\"[]=x\") hata = %v, ErrEmptyKey bekleniyor", err)
		}
	})
	t.Run("ErrMissing, ErrNotInt, ErrNotBool birbirinden ayrıdır", func(t *testing.T) {
		v := mustParse(t, "a=x")
		_, e1 := v.Int("n")
		if !errors.Is(e1, product.ErrMissing) || errors.Is(e1, product.ErrNotInt) {
			t.Errorf("Int eksik anahtar hata = %v, ErrMissing bekleniyor", e1)
		}
		_, e2 := v.Int("a")
		if !errors.Is(e2, product.ErrNotInt) || errors.Is(e2, product.ErrMissing) {
			t.Errorf("Int(\"x\") hata = %v, ErrNotInt bekleniyor", e2)
		}
		_, e3 := v.Bool("a")
		if !errors.Is(e3, product.ErrNotBool) || errors.Is(e3, product.ErrNotInt) || errors.Is(e3, product.ErrMissing) {
			t.Errorf("Bool(\"x\") hata = %v, ErrNotBool bekleniyor", e3)
		}
	})
}
