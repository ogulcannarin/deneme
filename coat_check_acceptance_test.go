package product_test

import (
	"errors"
	"testing"

	"product"
)

func TestCoatCheck(t *testing.T) {
	t.Run(`NewCoatCheck(3) ile yeni garderopta Free() 3 dondurur`, func(t *testing.T) {
		c := product.NewCoatCheck(3)
		if got := c.Free(); got != 3 {
			t.Errorf(`Free() = %d, want 3`, got)
		}
	})

	t.Run(`Bos garderopta Leave en kucuk numarayi (1) ve nil hatayi dondurur`, func(t *testing.T) {
		c := product.NewCoatCheck(3)
		n, err := c.Leave(`ann`)
		if err != nil {
			t.Fatalf(`Leave error = %v, want nil`, err)
		}
		if n != 1 {
			t.Errorf(`Leave = %d, want 1`, n)
		}
	})

	t.Run(`Leave her seferinde en kucuk bos numarayi verir: 1, 2, 3 sirayla`, func(t *testing.T) {
		c := product.NewCoatCheck(3)
		for want := 1; want <= 3; want++ {
			n, err := c.Leave(`owner`)
			if err != nil {
				t.Fatalf(`Leave error = %v, want nil`, err)
			}
			if n != want {
				t.Errorf(`Leave = %d, want %d`, n, want)
			}
		}
	})

	t.Run(`NewCoatCheck(1) tek askili garderop: ikinci Leave product.ErrFull hatasi verir`, func(t *testing.T) {
		c := product.NewCoatCheck(1)
		if n, err := c.Leave(`a`); err != nil || n != 1 {
			t.Fatalf(`first Leave = (%d, %v), want (1, nil)`, n, err)
		}
		_, err := c.Leave(`b`)
		if !errors.Is(err, product.ErrFull) {
			t.Errorf(`second Leave error = %v, want ErrFull`, err)
		}
	})

	t.Run(`Tum askilar doluyken Leave product.ErrFull hatasi dondurur`, func(t *testing.T) {
		c := product.NewCoatCheck(2)
		c.Leave(`a`)
		c.Leave(`b`)
		_, err := c.Leave(`c`)
		if !errors.Is(err, product.ErrFull) {
			t.Errorf(`Leave on full cloakroom error = %v, want ErrFull`, err)
		}
	})

	t.Run(`Basarisiz Leave Free degerini degistirmez`, func(t *testing.T) {
		c := product.NewCoatCheck(1)
		c.Leave(`a`)
		c.Leave(`b`)
		if got := c.Free(); got != 0 {
			t.Errorf(`Free() after failed Leave = %d, want 0`, got)
		}
	})

	t.Run(`NewCoatCheck(4) ve iki Leave sonrasi Free kalan bos askilari (2) dondurur`, func(t *testing.T) {
		c := product.NewCoatCheck(4)
		c.Leave(`a`)
		c.Leave(`b`)
		if got := c.Free(); got != 2 {
			t.Errorf(`Free() = %d, want 2`, got)
		}
	})

	t.Run(`Tum askilar doluyken Free 0 dondurur`, func(t *testing.T) {
		c := product.NewCoatCheck(2)
		c.Leave(`a`)
		c.Leave(`b`)
		if got := c.Free(); got != 0 {
			t.Errorf(`Free() = %d, want 0`, got)
		}
	})

	t.Run(`PickUp, askidaki sahibi (ann) geri verir ve nil hata dondurur`, func(t *testing.T) {
		c := product.NewCoatCheck(2)
		c.Leave(`ann`)
		owner, err := c.PickUp(1)
		if err != nil {
			t.Fatalf(`PickUp error = %v, want nil`, err)
		}
		if owner != `ann` {
			t.Errorf(`PickUp owner = %q, want "ann"`, owner)
		}
	})

	t.Run(`PickUp askiyi bosaltir: ayni numarayi ikinci kez almak product.ErrEmptyHook verir`, func(t *testing.T) {
		c := product.NewCoatCheck(2)
		c.Leave(`ann`)
		c.PickUp(1)
		_, err := c.PickUp(1)
		if !errors.Is(err, product.ErrEmptyHook) {
			t.Errorf(`second PickUp error = %v, want ErrEmptyHook`, err)
		}
	})

	t.Run(`Bos askidan PickUp product.ErrEmptyHook hatasi dondurur`, func(t *testing.T) {
		c := product.NewCoatCheck(2)
		_, err := c.PickUp(1)
		if !errors.Is(err, product.ErrEmptyHook) {
			t.Errorf(`PickUp on empty hook error = %v, want ErrEmptyHook`, err)
		}
	})

	t.Run(`Basarisiz PickUp durumu degistirmez: Free ayni kalir`, func(t *testing.T) {
		c := product.NewCoatCheck(2)
		c.Leave(`a`)
		c.PickUp(2)
		if got := c.Free(); got != 1 {
			t.Errorf(`Free() after failed PickUp = %d, want 1`, got)
		}
	})

	t.Run(`PickUp sonrasi Free bosalan askiyla birlikte artar: 4 askida 2 dolu iken 1 bosalinca 3`, func(t *testing.T) {
		c := product.NewCoatCheck(4)
		c.Leave(`a`)
		c.Leave(`b`)
		c.PickUp(1)
		if got := c.Free(); got != 3 {
			t.Errorf(`Free() = %d, want 3`, got)
		}
	})

	t.Run(`Farkli sahipler dogru askilarda: PickUp(2) b, PickUp(1) a dondurur`, func(t *testing.T) {
		c := product.NewCoatCheck(2)
		c.Leave(`a`)
		c.Leave(`b`)
		if got, err := c.PickUp(2); err != nil || got != `b` {
			t.Errorf(`PickUp(2) = (%q, %v), want ("b", nil)`, got, err)
		}
		if got, err := c.PickUp(1); err != nil || got != `a` {
			t.Errorf(`PickUp(1) = (%q, %v), want ("a", nil)`, got, err)
		}
	})

	t.Run(`PickUp ile bosalan askiyi sonraki Leave yeniden kullanir`, func(t *testing.T) {
		c := product.NewCoatCheck(2)
		c.Leave(`a`)
		c.Leave(`b`)
		c.PickUp(1)
		if n, err := c.Leave(`c`); err != nil || n != 1 {
			t.Errorf(`Leave after PickUp(1) = (%d, %v), want (1, nil)`, n, err)
		}
	})

	t.Run(`Leave her zaman en kucuk bos numarayi secer: 3 ve 1 bosaltilinca sonraki Leave 1, sonra 3 verir`, func(t *testing.T) {
		c := product.NewCoatCheck(3)
		c.Leave(`a`)
		c.Leave(`b`)
		c.Leave(`c`)
		c.PickUp(3)
		c.PickUp(1)
		if n, err := c.Leave(`d`); err != nil || n != 1 {
			t.Errorf(`first Leave = (%d, %v), want (1, nil)`, n, err)
		}
		if n, err := c.Leave(`e`); err != nil || n != 3 {
			t.Errorf(`second Leave = (%d, %v), want (3, nil)`, n, err)
		}
	})

	t.Run(`Dolu garderopta PickUp sonrasi Leave yeniden basarili olur`, func(t *testing.T) {
		c := product.NewCoatCheck(1)
		c.Leave(`a`)
		if _, err := c.Leave(`b`); !errors.Is(err, product.ErrFull) {
			t.Fatalf(`Leave on full error = %v, want ErrFull`, err)
		}
		if owner, err := c.PickUp(1); err != nil || owner != `a` {
			t.Fatalf(`PickUp(1) = (%q, %v), want ("a", nil)`, owner, err)
		}
		if n, err := c.Leave(`c`); err != nil || n != 1 {
			t.Errorf(`Leave after PickUp = (%d, %v), want (1, nil)`, n, err)
		}
	})

	t.Run(`PickUp(0) ve PickUp(-1) product.ErrNoSuchHook hatasi dondurur`, func(t *testing.T) {
		c := product.NewCoatCheck(3)
		for _, no := range []int{0, -1} {
			_, err := c.PickUp(no)
			if !errors.Is(err, product.ErrNoSuchHook) {
				t.Errorf(`PickUp(%d) error = %v, want ErrNoSuchHook`, no, err)
			}
		}
	})

	t.Run(`NewCoatCheck(3) icin PickUp(4) product.ErrNoSuchHook hatasi dondurur`, func(t *testing.T) {
		c := product.NewCoatCheck(3)
		_, err := c.PickUp(4)
		if !errors.Is(err, product.ErrNoSuchHook) {
			t.Errorf(`PickUp(4) error = %v, want ErrNoSuchHook`, err)
		}
	})

	t.Run(`PickUp(hooks) gecerli son askidir: bosken ErrEmptyHook, doluyken sahibini dondurur`, func(t *testing.T) {
		c := product.NewCoatCheck(3)
		if _, err := c.PickUp(3); !errors.Is(err, product.ErrEmptyHook) {
			t.Fatalf(`PickUp(3) on empty error = %v, want ErrEmptyHook`, err)
		}
		c.Leave(`a`)
		c.Leave(`b`)
		c.Leave(`c`)
		if owner, err := c.PickUp(3); err != nil || owner != `c` {
			t.Errorf(`PickUp(3) = (%q, %v), want ("c", nil)`, owner, err)
		}
	})
}
