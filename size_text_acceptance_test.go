package product_test

import (
	"testing"

	"product"
)

func check(t *testing.T, bytes int64, want string) {
	t.Helper()
	if got := product.HumanSize(bytes); got != want {
		t.Errorf("HumanSize(%d) = %q, want %q", bytes, got, want)
	}
}

func TestHumanSize(t *testing.T) {
	t.Run("HumanSize(512) returns \"512 B\": a size below 1024 bytes is the integer followed by a space and \"B\"", func(t *testing.T) {
		if got := product.HumanSize(512); got != "512 B" {
			t.Errorf("HumanSize(512) = %q, want %q", got, "512 B")
		}
	})
	t.Run("zero bytes is shown as 0 B", func(t *testing.T) { check(t, 0, "0 B") })
	t.Run("one byte is shown as 1 B", func(t *testing.T) { check(t, 1, "1 B") })
	t.Run("1023 bytes is the largest size shown in bytes as 1023 B", func(t *testing.T) { check(t, 1023, "1023 B") })
	t.Run("1024 bytes is shown as 1,0 KB", func(t *testing.T) { check(t, 1024, "1,0 KB") })
	t.Run("1536 bytes is shown as 1,5 KB", func(t *testing.T) { check(t, 1536, "1,5 KB") })
	t.Run("1048576 bytes is shown as 1,0 MB", func(t *testing.T) { check(t, 1048576, "1,0 MB") })
	t.Run("1073741824 bytes is shown as 1,0 GB", func(t *testing.T) { check(t, 1073741824, "1,0 GB") })
	t.Run("1099511627776 bytes is shown as 1,0 TB", func(t *testing.T) { check(t, 1099511627776, "1,0 TB") })
	t.Run("1649267441664 bytes is shown as 1,5 TB", func(t *testing.T) { check(t, 1649267441664, "1,5 TB") })
	t.Run("1024 TB is shown in TB as 1024,0 TB because no larger unit exists", func(t *testing.T) { check(t, 1125899906842624, "1024,0 TB") })
	t.Run("the largest int64 size is shown in TB as 8388608,0 TB", func(t *testing.T) { check(t, 9223372036854775807, "8388608,0 TB") })
	t.Run("1048575 bytes rounds to 1024,0 KB and keeps the KB unit chosen from the exact value", func(t *testing.T) { check(t, 1048575, "1024,0 KB") })
	t.Run("1073741823 bytes rounds to 1024,0 MB and keeps the MB unit chosen from the exact value", func(t *testing.T) { check(t, 1073741823, "1024,0 MB") })
	t.Run("1100 bytes is rounded to the nearest tenth as 1,1 KB not truncated", func(t *testing.T) { check(t, 1100, "1,1 KB") })
	t.Run("1075 bytes is rounded down to the nearest tenth as 1,0 KB", func(t *testing.T) { check(t, 1075, "1,0 KB") })
}
