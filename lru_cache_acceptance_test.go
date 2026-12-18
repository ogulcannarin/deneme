package product_test

import (
	"errors"
	"fmt"
	"testing"

	"product"
)

func newStr(t *testing.T, capacity int) *product.Cache[string, int] {
	t.Helper()
	c, err := product.New[string, int](capacity)
	if err != nil {
		t.Fatalf("New(%d) returned error %v", capacity, err)
	}
	return c
}

func put(t *testing.T, c *product.Cache[string, int], k string, v int, now, ttl int64) {
	t.Helper()
	if err := c.Put(k, v, now, ttl); err != nil {
		t.Fatalf("Put(%q, %d, %d, %d) returned error %v", k, v, now, ttl, err)
	}
}

func record(c *product.Cache[string, int]) *[]string {
	var got []string
	c.SetOnEvict(func(k string, v int, r string) {
		got = append(got, fmt.Sprintf("%s:%d:%s", k, v, r))
	})
	return &got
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

func TestNew(t *testing.T) {
	t.Run("New with capacity 0 returns ErrCapacity and a nil cache", func(t *testing.T) {
		c, err := product.New[string, int](0)
		if !errors.Is(err, product.ErrCapacity) {
			t.Errorf("New(0) error = %v, want ErrCapacity", err)
		}
		if c != nil {
			t.Errorf("New(0) returned a non-nil cache")
		}
	})
	t.Run("New with capacity -1 returns ErrCapacity", func(t *testing.T) {
		_, err := product.New[string, int](-1)
		if !errors.Is(err, product.ErrCapacity) {
			t.Errorf("New(-1) error = %v, want ErrCapacity", err)
		}
	})
	t.Run("New with capacity 1 returns a usable empty cache", func(t *testing.T) {
		c := newStr(t, 1)
		if n := c.Len(0); n != 0 {
			t.Errorf("Len(0) = %d, want 0", n)
		}
	})
}

func TestPut(t *testing.T) {
	t.Run("Put with ttl -1 returns ErrTTL and leaves existing and new entries unchanged", func(t *testing.T) {
		c := newStr(t, 2)
		put(t, c, "a", 1, 0, 0)
		if err := c.Put("a", 2, 0, -1); !errors.Is(err, product.ErrTTL) {
			t.Errorf("Put with ttl -1 error = %v, want ErrTTL", err)
		}
		if err := c.Put("b", 5, 0, -1); !errors.Is(err, product.ErrTTL) {
			t.Errorf("Put new key with ttl -1 error = %v, want ErrTTL", err)
		}
		if v, ok := c.Peek("a", 0); !ok || v != 1 {
			t.Errorf("Peek(a) = %d, %v; want 1, true", v, ok)
		}
		if n := c.Len(0); n != 1 {
			t.Errorf("Len(0) = %d, want 1", n)
		}
	})
	t.Run("Put with ttl 0 stores an entry that never expires", func(t *testing.T) {
		c := newStr(t, 2)
		put(t, c, "a", 7, 0, 0)
		if v, ok := c.Peek("a", int64(1)<<62); !ok || v != 7 {
			t.Errorf("Peek(a, far future) = %d, %v; want 7, true", v, ok)
		}
	})
	t.Run("An entry put at time 10 with ttl 3 is live at time 12 and expired at time 13", func(t *testing.T) {
		c := newStr(t, 2)
		put(t, c, "a", 1, 10, 3)
		if _, ok := c.Peek("a", 12); !ok {
			t.Errorf("Peek(a, 12) reported absent, want live")
		}
		if _, ok := c.Peek("a", 13); ok {
			t.Errorf("Peek(a, 13) reported live, want expired")
		}
		if n := c.Len(13); n != 0 {
			t.Errorf("Len(13) = %d, want 0", n)
		}
	})
	t.Run("Re-putting a live key replaces its value", func(t *testing.T) {
		c := newStr(t, 2)
		put(t, c, "a", 1, 0, 0)
		put(t, c, "a", 2, 0, 0)
		if v, ok := c.Peek("a", 0); !ok || v != 2 {
			t.Errorf("Peek(a) = %d, %v; want 2, true", v, ok)
		}
		if n := c.Len(0); n != 1 {
			t.Errorf("Len(0) = %d, want 1", n)
		}
	})
	t.Run("Re-putting a live key replaces its expiry time", func(t *testing.T) {
		c := newStr(t, 2)
		put(t, c, "a", 1, 0, 2)
		put(t, c, "a", 2, 1, 10)
		if v, ok := c.Peek("a", 5); !ok || v != 2 {
			t.Errorf("Peek(a, 5) = %d, %v; want 2, true", v, ok)
		}
		if _, ok := c.Peek("a", 11); ok {
			t.Errorf("Peek(a, 11) reported live, want expired (expiry 11)")
		}
	})
	t.Run("Re-putting a live key with ttl 0 makes it never expire", func(t *testing.T) {
		c := newStr(t, 2)
		put(t, c, "a", 1, 0, 2)
		put(t, c, "a", 1, 1, 0)
		if _, ok := c.Peek("a", 100); !ok {
			t.Errorf("Peek(a, 100) reported absent, want live")
		}
	})
	t.Run("Re-putting a live key makes it most recent and evicts nothing", func(t *testing.T) {
		c := newStr(t, 2)
		got := record(c)
		put(t, c, "a", 1, 0, 0)
		put(t, c, "b", 2, 0, 0)
		put(t, c, "a", 10, 0, 0)
		if len(*got) != 0 {
			t.Errorf("callback calls = %v, want none", *got)
		}
		if !sameList(c.Keys(0), []string{"a", "b"}) {
			t.Errorf("Keys(0) = %v, want [a b]", c.Keys(0))
		}
		put(t, c, "c", 3, 0, 0)
		if !sameList(*got, []string{"b:2:capacity"}) {
			t.Errorf("callback calls = %v, want [b:2:capacity]", *got)
		}
	})
	t.Run("A new key in a full cache evicts the least recent entry with reason capacity; Get recency and Keys order follow the request example", func(t *testing.T) {
		c := newStr(t, 2)
		got := record(c)
		put(t, c, "a", 1, 0, 0)
		put(t, c, "b", 2, 0, 0)
		c.Get("a", 1)
		put(t, c, "c", 3, 2, 0)
		if !sameList(*got, []string{"b:2:capacity"}) {
			t.Errorf("callback calls = %v, want [b:2:capacity]", *got)
		}
		if !sameList(c.Keys(3), []string{"c", "a"}) {
			t.Errorf("Keys(3) = %v, want [c a]", c.Keys(3))
		}
	})
	t.Run("A new key in a cache that is not full evicts nothing", func(t *testing.T) {
		c := newStr(t, 3)
		got := record(c)
		put(t, c, "a", 1, 0, 0)
		put(t, c, "b", 2, 0, 0)
		if len(*got) != 0 {
			t.Errorf("callback calls = %v, want none", *got)
		}
		if n := c.Len(0); n != 2 {
			t.Errorf("Len(0) = %d, want 2", n)
		}
	})
	t.Run("A new key in a full cache removes expired entries first with reason expired and evicts no live entry", func(t *testing.T) {
		c := newStr(t, 2)
		got := record(c)
		put(t, c, "x", 1, 0, 0)
		put(t, c, "y", 2, 0, 1)
		put(t, c, "z", 3, 5, 0)
		if !sameList(*got, []string{"y:2:expired"}) {
			t.Errorf("callback calls = %v, want [y:2:expired]", *got)
		}
		if !sameList(c.Keys(5), []string{"z", "x"}) {
			t.Errorf("Keys(5) = %v, want [z x]", c.Keys(5))
		}
	})
	t.Run("Several expired entries removed by one Put are reported least recent first", func(t *testing.T) {
		c := newStr(t, 3)
		got := record(c)
		put(t, c, "a", 1, 0, 1)
		put(t, c, "b", 2, 0, 1)
		put(t, c, "c", 3, 0, 0)
		put(t, c, "d", 4, 5, 0)
		if !sameList(*got, []string{"a:1:expired", "b:2:expired"}) {
			t.Errorf("callback calls = %v, want [a:1:expired b:2:expired]", *got)
		}
		if !sameList(c.Keys(5), []string{"d", "c"}) {
			t.Errorf("Keys(5) = %v, want [d c]", c.Keys(5))
		}
	})
	t.Run("Re-putting an expired key into a full cache removes expired entries as a new key and stores the new value", func(t *testing.T) {
		c := newStr(t, 2)
		got := record(c)
		put(t, c, "a", 1, 0, 1)
		put(t, c, "b", 2, 0, 0)
		put(t, c, "a", 9, 5, 0)
		if !sameList(*got, []string{"a:1:expired"}) {
			t.Errorf("callback calls = %v, want [a:1:expired]", *got)
		}
		if v, ok := c.Peek("a", 5); !ok || v != 9 {
			t.Errorf("Peek(a, 5) = %d, %v; want 9, true", v, ok)
		}
		if !sameList(c.Keys(5), []string{"a", "b"}) {
			t.Errorf("Keys(5) = %v, want [a b]", c.Keys(5))
		}
	})
}

func TestGet(t *testing.T) {
	t.Run("Get on a live key returns its value and true", func(t *testing.T) {
		c := newStr(t, 2)
		put(t, c, "a", 7, 0, 0)
		if v, ok := c.Get("a", 0); !ok || v != 7 {
			t.Errorf("Get(a) = %d, %v; want 7, true", v, ok)
		}
	})
	t.Run("Get on a missing key returns the zero value and false", func(t *testing.T) {
		c := newStr(t, 2)
		if v, ok := c.Get("zz", 0); ok || v != 0 {
			t.Errorf("Get(zz) = %d, %v; want 0, false", v, ok)
		}
	})
	t.Run("Get on an expired key at its exact expiry time returns false, removes it with reason expired and counts a miss", func(t *testing.T) {
		c := newStr(t, 2)
		got := record(c)
		put(t, c, "a", 1, 0, 1)
		if v, ok := c.Get("a", 1); ok || v != 0 {
			t.Errorf("Get(a, 1) = %d, %v; want 0, false", v, ok)
		}
		if !sameList(*got, []string{"a:1:expired"}) {
			t.Errorf("callback calls = %v, want [a:1:expired]", *got)
		}
		if h, m := c.Stats(); h != 0 || m != 1 {
			t.Errorf("Stats() = %d, %d; want 0, 1", h, m)
		}
		if n := c.Len(1); n != 0 {
			t.Errorf("Len(1) = %d, want 0", n)
		}
	})
}

func TestPeek(t *testing.T) {
	t.Run("Peek returns the value of a live key and zero false for a missing key", func(t *testing.T) {
		c := newStr(t, 2)
		put(t, c, "a", 4, 0, 0)
		if v, ok := c.Peek("a", 0); !ok || v != 4 {
			t.Errorf("Peek(a) = %d, %v; want 4, true", v, ok)
		}
		if v, ok := c.Peek("zz", 0); ok || v != 0 {
			t.Errorf("Peek(zz) = %d, %v; want 0, false", v, ok)
		}
	})
	t.Run("Peek does not change recency", func(t *testing.T) {
		c := newStr(t, 2)
		got := record(c)
		put(t, c, "a", 1, 0, 0)
		put(t, c, "b", 2, 0, 0)
		c.Peek("a", 0)
		put(t, c, "c", 3, 0, 0)
		if !sameList(*got, []string{"a:1:capacity"}) {
			t.Errorf("callback calls = %v, want [a:1:capacity]", *got)
		}
		if !sameList(c.Keys(0), []string{"c", "b"}) {
			t.Errorf("Keys(0) = %v, want [c b]", c.Keys(0))
		}
	})
	t.Run("Peek does not change hits and misses", func(t *testing.T) {
		c := newStr(t, 2)
		put(t, c, "a", 1, 0, 0)
		c.Peek("a", 0)
		c.Peek("zz", 0)
		if h, m := c.Stats(); h != 0 || m != 0 {
			t.Errorf("Stats() = %d, %d; want 0, 0", h, m)
		}
	})
}

func TestDelete(t *testing.T) {
	t.Run("Delete on a live key returns true, removes it and does not call the callback", func(t *testing.T) {
		c := newStr(t, 2)
		got := record(c)
		put(t, c, "a", 1, 0, 0)
		if !c.Delete("a", 0) {
			t.Errorf("Delete(a) = false, want true")
		}
		if len(*got) != 0 {
			t.Errorf("callback calls = %v, want none", *got)
		}
		if n := c.Len(0); n != 0 {
			t.Errorf("Len(0) = %d, want 0", n)
		}
	})
	t.Run("Delete on a missing key returns false", func(t *testing.T) {
		c := newStr(t, 2)
		if c.Delete("zz", 0) {
			t.Errorf("Delete(zz) = true, want false")
		}
	})
	t.Run("Delete on an expired key returns false", func(t *testing.T) {
		c := newStr(t, 2)
		put(t, c, "a", 1, 0, 1)
		if c.Delete("a", 1) {
			t.Errorf("Delete(a, 1) = true, want false for an expired entry")
		}
	})
}

func TestLenAndKeys(t *testing.T) {
	t.Run("Len counts only live entries at the given time", func(t *testing.T) {
		c := newStr(t, 3)
		put(t, c, "a", 1, 0, 0)
		put(t, c, "b", 2, 0, 2)
		if n := c.Len(1); n != 2 {
			t.Errorf("Len(1) = %d, want 2", n)
		}
		if n := c.Len(2); n != 1 {
			t.Errorf("Len(2) = %d, want 1", n)
		}
	})
	t.Run("Keys lists live keys most recent first", func(t *testing.T) {
		c := newStr(t, 3)
		put(t, c, "a", 1, 0, 0)
		put(t, c, "b", 2, 0, 0)
		put(t, c, "c", 3, 0, 0)
		c.Get("a", 0)
		if !sameList(c.Keys(0), []string{"a", "c", "b"}) {
			t.Errorf("Keys(0) = %v, want [a c b]", c.Keys(0))
		}
	})
	t.Run("Keys omits expired entries", func(t *testing.T) {
		c := newStr(t, 3)
		put(t, c, "a", 1, 0, 1)
		put(t, c, "b", 2, 0, 0)
		if !sameList(c.Keys(1), []string{"b"}) {
			t.Errorf("Keys(1) = %v, want [b]", c.Keys(1))
		}
	})
	t.Run("Keys on an empty cache has length zero", func(t *testing.T) {
		c := newStr(t, 3)
		if n := len(c.Keys(0)); n != 0 {
			t.Errorf("len(Keys(0)) = %d, want 0", n)
		}
	})
}

func TestSentinelErrors(t *testing.T) {
	t.Run("New with capacity 0 returns the exported sentinel ErrCapacity", func(t *testing.T) {
		_, err := product.New[string, int](0)
		if !errors.Is(err, product.ErrCapacity) {
			t.Errorf("New(0) error = %v, want ErrCapacity", err)
		}
	})
	t.Run("Put with ttl -1 returns the exported sentinel ErrTTL", func(t *testing.T) {
		c := newStr(t, 1)
		if err := c.Put("a", 1, 0, -1); !errors.Is(err, product.ErrTTL) {
			t.Errorf("Put with ttl -1 error = %v, want ErrTTL", err)
		}
	})
}

func TestStatsAndCallback(t *testing.T) {
	t.Run("Stats counts Get hits and misses", func(t *testing.T) {
		c := newStr(t, 2)
		put(t, c, "a", 1, 0, 0)
		c.Get("a", 0)
		c.Get("a", 0)
		c.Get("zz", 0)
		if h, m := c.Stats(); h != 2 || m != 1 {
			t.Errorf("Stats() = %d, %d; want 2, 1", h, m)
		}
	})
	t.Run("A cache with no callback set still evicts on capacity", func(t *testing.T) {
		c := newStr(t, 1)
		put(t, c, "a", 1, 0, 0)
		put(t, c, "b", 2, 0, 0)
		if !sameList(c.Keys(0), []string{"b"}) {
			t.Errorf("Keys(0) = %v, want [b]", c.Keys(0))
		}
	})
	t.Run("Capacity 1 keeps only the most recent entry and reports the previous one with reason capacity", func(t *testing.T) {
		c := newStr(t, 1)
		got := record(c)
		put(t, c, "a", 1, 0, 0)
		put(t, c, "b", 2, 0, 0)
		if !sameList(*got, []string{"a:1:capacity"}) {
			t.Errorf("callback calls = %v, want [a:1:capacity]", *got)
		}
		if !sameList(c.Keys(0), []string{"b"}) {
			t.Errorf("Keys(0) = %v, want [b]", c.Keys(0))
		}
	})
}
