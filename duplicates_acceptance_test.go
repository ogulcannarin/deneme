package product_test

import (
	"fmt"
	"sort"
	"strings"
	"testing"

	"product"
)

// norm turns groups into a canonical string: names sorted inside each group,
// groups sorted, so the test does not depend on the order of the result.
func norm(groups [][]string) string {
	var lines []string
	for _, g := range groups {
		c := append([]string(nil), g...)
		sort.Strings(c)
		lines = append(lines, strings.Join(c, " "))
	}
	sort.Strings(lines)
	return strings.Join(lines, "|")
}

func check(t *testing.T, files map[string]string, want string) {
	t.Helper()
	got := norm(product.FindDuplicates(files))
	if got != want {
		t.Errorf("FindDuplicates groups = %q, want %q", got, want)
	}
}

func TestDuplicates(t *testing.T) {
	t.Run("two files with identical content form one group", func(t *testing.T) {
		check(t, map[string]string{"a": "x", "b": "x"}, "a b")
	})
	t.Run("three files with identical content form one group of three", func(t *testing.T) {
		check(t, map[string]string{"a": "q", "b": "q", "c": "q"}, "a b c")
	})
	t.Run("several groups each contain only the files with the same content", func(t *testing.T) {
		check(t, map[string]string{"a": "1", "b": "2", "c": "1", "d": "2", "e": "3"}, "a c|b d")
	})
	t.Run("files whose content is unique are not reported", func(t *testing.T) {
		check(t, map[string]string{"a": "1", "b": "1", "c": "2"}, "a b")
	})
	t.Run("a single file gives no group", func(t *testing.T) {
		check(t, map[string]string{"a": "tek"}, "")
	})
	t.Run("empty input gives no group", func(t *testing.T) {
		check(t, map[string]string{}, "")
	})
	t.Run("files with empty content are identical to each other", func(t *testing.T) {
		check(t, map[string]string{"a": "", "b": "", "c": "z"}, "a b")
	})
	t.Run("files of the same size with different content are not grouped", func(t *testing.T) {
		check(t, map[string]string{"a": "ab", "b": "ba"}, "")
		check(t, map[string]string{"a": "abc", "b": "abd"}, "")
	})
	t.Run("contents differing only in letter case are not identical", func(t *testing.T) {
		check(t, map[string]string{"a": "x", "b": "X"}, "")
	})
	t.Run("contents differing only by a trailing newline are not identical", func(t *testing.T) {
		check(t, map[string]string{"a": "x\n", "b": "x"}, "")
	})
	t.Run("identical content under different file names is grouped", func(t *testing.T) {
		check(t, map[string]string{"report.txt": "data", "copy_of_report": "data"}, "copy_of_report report.txt")
	})
	t.Run("identical binary content with NUL and multibyte bytes is grouped byte for byte", func(t *testing.T) {
		check(t, map[string]string{"a": "\x00\xffé", "b": "\x00\xffé", "c": "\x00\xff"}, "a b")
	})
	t.Run("only the same-content files are grouped when a third file differs in size", func(t *testing.T) {
		check(t, map[string]string{"a": "same", "b": "same", "c": "sam"}, "a b")
	})
	_ = fmt.Sprint
}
