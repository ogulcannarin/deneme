package product_test

import (
	"errors"
	"testing"

	"product"
)

func checkValid(t *testing.T, s string, want product.Plate) {
	t.Helper()
	got, err := product.ParsePlate(s)
	if err != nil {
		t.Errorf("ParsePlate(%q) error = %v, want plate %+v", s, err, want)
		return
	}
	if got != want {
		t.Errorf("ParsePlate(%q) = %+v, want %+v", s, got, want)
	}
}

func checkInvalid(t *testing.T, s string) {
	t.Helper()
	_, err := product.ParsePlate(s)
	if !errors.Is(err, product.ErrPlate) {
		t.Errorf("ParsePlate(%q) error = %v, want ErrPlate", s, err)
	}
}

func TestParsePlate(t *testing.T) {
	t.Run("spaces and hyphens are removed before checking the plate", func(t *testing.T) {
		want := product.Plate{Province: 34, Letters: "AB", Number: "123"}
		checkValid(t, "34 AB 123", want)
		checkValid(t, "34-AB-123", want)
		checkValid(t, "34--AB  123", want)
	})

	t.Run("every whitespace character including tab and newline is removed", func(t *testing.T) {
		checkValid(t, "34\tAB\n123", product.Plate{Province: 34, Letters: "AB", Number: "123"})
	})

	t.Run("lower-case letters a-z are converted to upper case", func(t *testing.T) {
		checkValid(t, "07-ab-1234", product.Plate{Province: 7, Letters: "AB", Number: "1234"})
	})

	t.Run("other characters after cleaning make the input invalid", func(t *testing.T) {
		for _, s := range []string{"34 AB 123.", "34 AB 1_23", "34 AB 1+23", "34 AB 12\u00e93"} {
			checkInvalid(t, s)
		}
	})

	t.Run("input must be two-digit province, letter group, then digit group", func(t *testing.T) {
		for _, s := range []string{"34AB", "AB 123", "3 AB 123", "234 AB 123", "", "34 123", "34 AB 12 3A"} {
			checkInvalid(t, s)
		}
	})

	t.Run("province code from 01 to 81 inclusive is accepted and 00 and 82 rejected", func(t *testing.T) {
		checkValid(t, "01 A 1234", product.Plate{Province: 1, Letters: "A", Number: "1234"})
		checkValid(t, "81 A 1234", product.Plate{Province: 81, Letters: "A", Number: "1234"})
		checkInvalid(t, "00 A 1234")
		checkInvalid(t, "82 A 1234")
	})

	t.Run("letters A to Z are accepted except Q W and X", func(t *testing.T) {
		checkValid(t, "34 A 1234", product.Plate{Province: 34, Letters: "A", Number: "1234"})
		checkValid(t, "34 Z 1234", product.Plate{Province: 34, Letters: "Z", Number: "1234"})
		checkValid(t, "34 P 1234", product.Plate{Province: 34, Letters: "P", Number: "1234"})
		for _, s := range []string{"34 Q 1234", "34 W 1234", "34 X 1234", "34 QA 123", "34 AX 123"} {
			checkInvalid(t, s)
		}
	})

	t.Run("Turkish letters are rejected", func(t *testing.T) {
		for _, x := range []string{"\u00c7", "\u011e", "\u0130", "\u00d6", "\u015e", "\u00dc", "\u00e7", "\u011f", "\u0131", "\u00f6", "\u015f", "\u00fc"} {
			checkInvalid(t, "34 "+x+" 1234")
		}
		checkInvalid(t, "34 A\u015e 123")
	})

	t.Run("one letter group requires exactly 4 digits", func(t *testing.T) {
		checkValid(t, "34 A 1234", product.Plate{Province: 34, Letters: "A", Number: "1234"})
		checkInvalid(t, "34 A 123")
		checkInvalid(t, "34 A 12345")
	})

	t.Run("two letter group requires 3 or 4 digits", func(t *testing.T) {
		checkValid(t, "34 AB 123", product.Plate{Province: 34, Letters: "AB", Number: "123"})
		checkValid(t, "34 AB 1234", product.Plate{Province: 34, Letters: "AB", Number: "1234"})
		checkInvalid(t, "34 AB 12")
		checkInvalid(t, "34 AB 12345")
	})

	t.Run("three letter group requires 2 or 3 digits", func(t *testing.T) {
		checkValid(t, "34 ABC 12", product.Plate{Province: 34, Letters: "ABC", Number: "12"})
		checkValid(t, "34 ABC 123", product.Plate{Province: 34, Letters: "ABC", Number: "123"})
		checkInvalid(t, "34 ABC 1")
		checkInvalid(t, "34 ABC 1234")
	})

	t.Run("digit group must not start with 0", func(t *testing.T) {
		for _, s := range []string{"34 AB 0123", "34 A 0123", "34 ABC 01", "34 AB 0"} {
			checkInvalid(t, s)
		}
		checkValid(t, "34 AB 1023", product.Plate{Province: 34, Letters: "AB", Number: "1023"})
		checkValid(t, "34 ABC 10", product.Plate{Province: 34, Letters: "ABC", Number: "10"})
	})

	t.Run("four letter group is rejected", func(t *testing.T) {
		checkInvalid(t, "34 ABCD 12")
		checkInvalid(t, "34 ABCD 1234")
	})

	t.Run("every invalid input gives an error that wraps ErrPlate", func(t *testing.T) {
		for _, s := range []string{"", "34 AB 0123", "34 QA 123", "34 \u00c7 1234", "34 A 123", "3 AB 123", "34 ABCD 12", "34 AB 1+23"} {
			_, err := product.ParsePlate(s)
			if !errors.Is(err, product.ErrPlate) {
				t.Errorf("ParsePlate(%q) error = %v, want an error wrapping ErrPlate", s, err)
			}
		}
	})

	t.Run("valid input gives Plate with Province Letters and Number", func(t *testing.T) {
		checkValid(t, "34 ABC 123", product.Plate{Province: 34, Letters: "ABC", Number: "123"})
		checkValid(t, "07-ab-1234", product.Plate{Province: 7, Letters: "AB", Number: "1234"})
	})

	t.Run("examples 34 AB 0123 and 34 QA 123 are rejected with ErrPlate", func(t *testing.T) {
		for _, s := range []string{"34 AB 0123", "34 QA 123"} {
			_, err := product.ParsePlate(s)
			if !errors.Is(err, product.ErrPlate) {
				t.Errorf("ParsePlate(%q) error = %v, want an error wrapping ErrPlate", s, err)
			}
		}
	})
}

func TestPlateString(t *testing.T) {
	t.Run("String gives two-digit province, letters and digits separated by single spaces", func(t *testing.T) {
		cases := []struct {
			p    product.Plate
			want string
		}{
			{product.Plate{Province: 6, Letters: "A", Number: "1234"}, "06 A 1234"},
			{product.Plate{Province: 34, Letters: "ABC", Number: "123"}, "34 ABC 123"},
			{product.Plate{Province: 7, Letters: "AB", Number: "1234"}, "07 AB 1234"},
		}
		for _, c := range cases {
			if got := c.p.String(); got != c.want {
				t.Errorf("String() of %+v = %q, want %q", c.p, got, c.want)
			}
		}
	})

	t.Run("String of a parsed plate gives the canonical form", func(t *testing.T) {
		p, err := product.ParsePlate("07-ab-1234")
		if err != nil {
			t.Fatalf("ParsePlate error = %v", err)
		}
		if got := p.String(); got != "07 AB 1234" {
			t.Errorf("String() = %q, want %q", got, "07 AB 1234")
		}
		q, err := product.ParsePlate("34 abc 12")
		if err != nil {
			t.Fatalf("ParsePlate error = %v", err)
		}
		if got := q.String(); got != "34 ABC 12" {
			t.Errorf("String() = %q, want %q", got, "34 ABC 12")
		}
	})
}

func TestSameVehicle(t *testing.T) {
	t.Run("SameVehicle returns true for the same plate in different spellings", func(t *testing.T) {
		for _, pair := range [][2]string{{"34 AB 123", "34-ab-123"}, {"34 AB 123", "34 AB 123"}} {
			got, err := product.SameVehicle(pair[0], pair[1])
			if err != nil {
				t.Fatalf("SameVehicle(%q, %q) error = %v", pair[0], pair[1], err)
			}
			if !got {
				t.Errorf("SameVehicle(%q, %q) = false, want true", pair[0], pair[1])
			}
		}
	})

	t.Run("SameVehicle returns false for different valid plates", func(t *testing.T) {
		for _, pair := range [][2]string{{"34 AB 123", "34 AB 1234"}, {"34 AB 123", "35 AB 123"}, {"34 AB 123", "34 AC 123"}} {
			got, err := product.SameVehicle(pair[0], pair[1])
			if err != nil {
				t.Fatalf("SameVehicle(%q, %q) error = %v", pair[0], pair[1], err)
			}
			if got {
				t.Errorf("SameVehicle(%q, %q) = true, want false", pair[0], pair[1])
			}
		}
	})

	t.Run("SameVehicle returns ErrPlate when either string is invalid", func(t *testing.T) {
		for _, pair := range [][2]string{{"34 AB 0123", "34 AB 123"}, {"34 AB 123", "34 QA 123"}, {"", "34 AB 123"}} {
			_, err := product.SameVehicle(pair[0], pair[1])
			if !errors.Is(err, product.ErrPlate) {
				t.Errorf("SameVehicle(%q, %q) error = %v, want an error wrapping ErrPlate", pair[0], pair[1], err)
			}
		}
	})
}
