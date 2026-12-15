package product_test

import (
    "math"
    "testing"

    "product"
)

func TestShift(t *testing.T) {
    t.Run(`Shift harfleri k kadar ileri kaydırır: abc, k=1 ile bcd olur`, func(t *testing.T) {
        if got := product.Shift(`abc`, 1); got != `bcd` {
            t.Errorf(`Shift(abc, 1) = %q, want %q`, got, `bcd`)
        }
    })

    t.Run(`Shift Z'den sonra A'ya, z'den sonra a'ya sarar: XYZ ve xyz, k=3 ile ABC ve abc olur`, func(t *testing.T) {
        if got := product.Shift(`XYZ`, 3); got != `ABC` {
            t.Errorf(`Shift(XYZ, 3) = %q, want %q`, got, `ABC`)
        }
        if got := product.Shift(`xyz`, 3); got != `abc` {
            t.Errorf(`Shift(xyz, 3) = %q, want %q`, got, `abc`)
        }
    })

    t.Run(`Shift büyük ve küçük harf durumunu korur: Hello, k=13 ile Uryyb olur`, func(t *testing.T) {
        if got := product.Shift(`Hello`, 13); got != `Uryyb` {
            t.Errorf(`Shift(Hello, 13) = %q, want %q`, got, `Uryyb`)
        }
    })

    t.Run(`Shift İngilizce harf olmayan karakterleri değiştirmez: 'a1 b-2!é', k=1 ile 'b1 c-2!é' olur`, func(t *testing.T) {
        if got := product.Shift(`a1 b-2!é`, 1); got != `b1 c-2!é` {
            t.Errorf(`Shift(a1 b-2!é, 1) = %q, want %q`, got, `b1 c-2!é`)
        }
    })

    t.Run(`Shift k=0 iken metni değiştirmez: 'Hello, World!' aynı kalır`, func(t *testing.T) {
        if got := product.Shift(`Hello, World!`, 0); got != `Hello, World!` {
            t.Errorf(`Shift(Hello, World!, 0) = %q, want %q`, got, `Hello, World!`)
        }
    })

    t.Run(`Shift negatif k'yı doğru uygular: abc, k=-1 ile zab olur`, func(t *testing.T) {
        if got := product.Shift(`abc`, -1); got != `zab` {
            t.Errorf(`Shift(abc, -1) = %q, want %q`, got, `zab`)
        }
    })

    t.Run(`Shift k=26 ve k=-26 iken metni değiştirmez: Hello aynı kalır`, func(t *testing.T) {
        if got := product.Shift(`Hello`, 26); got != `Hello` {
            t.Errorf(`Shift(Hello, 26) = %q, want %q`, got, `Hello`)
        }
        if got := product.Shift(`Hello`, -26); got != `Hello` {
            t.Errorf(`Shift(Hello, -26) = %q, want %q`, got, `Hello`)
        }
    })

    t.Run(`Shift k=27 ile k=1 aynı sonucu verir: abc, k=27 ile bcd olur`, func(t *testing.T) {
        if got := product.Shift(`abc`, 27); got != `bcd` {
            t.Errorf(`Shift(abc, 27) = %q, want %q`, got, `bcd`)
        }
    })

    t.Run(`Shift k=-27 ile k=-1 aynı sonucu verir: bcd, k=-27 ile abc olur`, func(t *testing.T) {
        if got := product.Shift(`bcd`, -27); got != `abc` {
            t.Errorf(`Shift(bcd, -27) = %q, want %q`, got, `abc`)
        }
    })

    t.Run(`Shift math.MinInt ve math.MaxInt için mod 26 sonucunu verir: a, MinInt ile s, MaxInt ile h olur`, func(t *testing.T) {
        if got := product.Shift(`a`, math.MinInt); got != `s` {
            t.Errorf(`Shift(a, MinInt) = %q, want %q`, got, `s`)
        }
        if got := product.Shift(`a`, math.MaxInt); got != `h` {
            t.Errorf(`Shift(a, MaxInt) = %q, want %q`, got, `h`)
        }
    })
}

func TestUnshift(t *testing.T) {
    t.Run(`Unshift Shift'in tersidir: Uryyb, k=13 ile Hello olur`, func(t *testing.T) {
        if got := product.Unshift(`Uryyb`, 13); got != `Hello` {
            t.Errorf(`Unshift(Uryyb, 13) = %q, want %q`, got, `Hello`)
        }
    })

    t.Run(`Unshift harf olmayan karakterleri ve harf durumunu korur: 'b1 c-2!é', k=1 ile 'a1 b-2!é' olur`, func(t *testing.T) {
        if got := product.Unshift(`b1 c-2!é`, 1); got != `a1 b-2!é` {
            t.Errorf(`Unshift(b1 c-2!é, 1) = %q, want %q`, got, `a1 b-2!é`)
        }
    })

    t.Run(`Unshift A'dan önce Z'ye, a'dan önce z'ye sarar: ABC k=3 ile XYZ, abc k=1 ile zab olur`, func(t *testing.T) {
        if got := product.Unshift(`ABC`, 3); got != `XYZ` {
            t.Errorf(`Unshift(ABC, 3) = %q, want %q`, got, `XYZ`)
        }
        if got := product.Unshift(`abc`, 1); got != `zab` {
            t.Errorf(`Unshift(abc, 1) = %q, want %q`, got, `zab`)
        }
    })

    t.Run(`Unshift negatif ve 26'dan büyük k için Shift'in tersini verir: zab k=-27 ile abc, abc k=27 ile zab olur`, func(t *testing.T) {
        if got := product.Unshift(`zab`, -27); got != `abc` {
            t.Errorf(`Unshift(zab, -27) = %q, want %q`, got, `abc`)
        }
        if got := product.Unshift(`abc`, 27); got != `zab` {
            t.Errorf(`Unshift(abc, 27) = %q, want %q`, got, `zab`)
        }
    })
}

func TestRoundTrip(t *testing.T) {
    t.Run(`Unshift(Shift(t, k), k) her metin ve k için t'ye eşittir`, func(t *testing.T) {
        texts := []string{`Hello, World!`, `The quick brown fox 123`, `zZaA-yY`, `a1 b-2!é ü`, `XYZxyz`}
        ks := []int{0, 1, 13, 25, 26, 27, -1, -26, -27, 100, -100, math.MaxInt, math.MinInt}
        for _, s := range texts {
            for _, k := range ks {
                if got := product.Unshift(product.Shift(s, k), k); got != s {
                    t.Errorf(`Unshift(Shift(%q, %d), %d) = %q, want %q`, s, k, k, got, s)
                }
            }
        }
    })
}
