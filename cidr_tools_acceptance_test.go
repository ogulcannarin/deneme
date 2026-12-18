package product_test

import (
    "errors"
    "fmt"
    "testing"

    "product"
)

func eqStrs(a, b []string) bool {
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

func checkSummary(t *testing.T, got []string, err error, want []string) {
    t.Helper()
    if err != nil {
        t.Fatalf("error = %v; want nil", err)
    }
    if !eqStrs(got, want) {
        t.Errorf("result = %s; want %s", fmt.Sprint(got), fmt.Sprint(want))
    }
}

func checkErr(t *testing.T, err, want error) {
    t.Helper()
    if !errors.Is(err, want) {
        t.Errorf("error = %v; want %v", err, want)
    }
}

func TestParseAndFormatIPv4(t *testing.T) {
    t.Run("ParseIPv4 maps 10.0.0.5 to the big-endian integer 0x0A000005", func(t *testing.T) {
        got, err := product.ParseIPv4("10.0.0.5")
        if err != nil || got != 0x0A000005 {
            t.Errorf("ParseIPv4(10.0.0.5) = %#x, %v; want 0x0A000005, nil", got, err)
        }
    })
    t.Run("ParseIPv4 accepts 0.0.0.0 as 0 and 255.255.255.255 as 4294967295", func(t *testing.T) {
        a, err := product.ParseIPv4("0.0.0.0")
        if err != nil || a != 0 {
            t.Errorf("ParseIPv4(0.0.0.0) = %d, %v; want 0, nil", a, err)
        }
        b, err := product.ParseIPv4("255.255.255.255")
        if err != nil || b != 0xFFFFFFFF {
            t.Errorf("ParseIPv4(255.255.255.255) = %d, %v; want 4294967295, nil", b, err)
        }
    })
    t.Run("ParseIPv4 places octet 255 in each of the four byte positions", func(t *testing.T) {
        cases := []struct {
            s    string
            want uint32
        }{
            {"255.0.0.0", 0xFF000000},
            {"0.255.0.0", 0x00FF0000},
            {"0.0.255.0", 0x0000FF00},
            {"0.0.0.255", 0x000000FF},
        }
        for _, c := range cases {
            got, err := product.ParseIPv4(c.s)
            if err != nil || got != c.want {
                t.Errorf("ParseIPv4(%q) = %#x, %v; want %#x, nil", c.s, got, err, c.want)
            }
        }
    })
    t.Run("ParseIPv4 rejects text with fewer or more than four octets, and the empty string, with ErrBadAddress", func(t *testing.T) {
        for _, s := range []string{"", "1.2.3", "1.2.3.4.5", "10"} {
            _, err := product.ParseIPv4(s)
            checkErr(t, err, product.ErrBadAddress)
        }
    })
    t.Run("ParseIPv4 rejects an octet of 256 or more with ErrBadAddress", func(t *testing.T) {
        for _, s := range []string{"256.0.0.0", "1.2.3.256", "1.2.3.999"} {
            _, err := product.ParseIPv4(s)
            checkErr(t, err, product.ErrBadAddress)
        }
    })
    t.Run("ParseIPv4 rejects octets with leading zeros such as 01.2.3.4 and 10.0.00.1 with ErrBadAddress", func(t *testing.T) {
        for _, s := range []string{"01.2.3.4", "10.0.00.1", "1.2.3.007"} {
            _, err := product.ParseIPv4(s)
            checkErr(t, err, product.ErrBadAddress)
        }
    })
    t.Run("ParseIPv4 accepts the single digit octet 0 as in 0.10.0.0", func(t *testing.T) {
        got, err := product.ParseIPv4("0.10.0.0")
        if err != nil || got != 0x000A0000 {
            t.Errorf("ParseIPv4(0.10.0.0) = %#x, %v; want 0x000A0000, nil", got, err)
        }
    })
    t.Run("ParseIPv4 rejects spaces, signs, letters and empty octets with ErrBadAddress", func(t *testing.T) {
        for _, s := range []string{" 1.2.3.4", "1.2.3.4 ", "+1.2.3.4", "-1.2.3.4", "1.2.3.a", "1..2.3", "1.2.3.", ".1.2.3.4"} {
            _, err := product.ParseIPv4(s)
            checkErr(t, err, product.ErrBadAddress)
        }
    })
    t.Run("FormatIPv4 renders 0x0A000005 as 10.0.0.5 and 0xFFFFFFFF as 255.255.255.255", func(t *testing.T) {
        if s := product.FormatIPv4(0x0A000005); s != "10.0.0.5" {
            t.Errorf("FormatIPv4(0x0A000005) = %q; want 10.0.0.5", s)
        }
        if s := product.FormatIPv4(0xFFFFFFFF); s != "255.255.255.255" {
            t.Errorf("FormatIPv4(0xFFFFFFFF) = %q; want 255.255.255.255", s)
        }
    })
    t.Run("FormatIPv4 renders 0 as 0.0.0.0 and 0x00010203 as 0.1.2.3", func(t *testing.T) {
        if s := product.FormatIPv4(0); s != "0.0.0.0" {
            t.Errorf("FormatIPv4(0) = %q; want 0.0.0.0", s)
        }
        if s := product.FormatIPv4(0x00010203); s != "0.1.2.3" {
            t.Errorf("FormatIPv4(0x00010203) = %q; want 0.1.2.3", s)
        }
    })
    t.Run("ParseIPv4 reads back the text that FormatIPv4 produced for 192.168.1.254", func(t *testing.T) {
        s := product.FormatIPv4(0xC0A801FE)
        if s != "192.168.1.254" {
            t.Fatalf("FormatIPv4(0xC0A801FE) = %q; want 192.168.1.254", s)
        }
        back, err := product.ParseIPv4(s)
        if err != nil || back != 0xC0A801FE {
            t.Errorf("ParseIPv4(%q) = %#x, %v; want 0xC0A801FE, nil", s, back, err)
        }
    })
}

func TestPrefix(t *testing.T) {
    t.Run("ParsePrefix of 10.0.0.0 with 24 bits gives Addr 0x0A000000 and Bits 24", func(t *testing.T) {
        p, err := product.ParsePrefix("10.0.0.0/24")
        if err != nil {
            t.Fatalf("ParsePrefix(10.0.0.0/24) error = %v", err)
        }
        if p.Addr != 0x0A000000 || p.Bits != 24 {
            t.Errorf("ParsePrefix(10.0.0.0/24) = Addr %#x, Bits %d; want 0x0A000000, 24", p.Addr, p.Bits)
        }
    })
    t.Run("ParsePrefix accepts 0 bits with address 0.0.0.0 and 32 bits with address 10.0.0.5", func(t *testing.T) {
        p0, err := product.ParsePrefix("0.0.0.0/0")
        if err != nil || p0.Addr != 0 || p0.Bits != 0 {
            t.Errorf("ParsePrefix(0.0.0.0/0) = %+v, %v; want Addr 0, Bits 0, nil", p0, err)
        }
        p32, err := product.ParsePrefix("10.0.0.5/32")
        if err != nil || p32.Addr != 0x0A000005 || p32.Bits != 32 {
            t.Errorf("ParsePrefix(10.0.0.5/32) = %+v, %v; want Addr 0x0A000005, Bits 32, nil", p32, err)
        }
    })
    t.Run("ParsePrefix returns ErrBadPrefix for bits above 32, such as 33 and 40", func(t *testing.T) {
        for _, s := range []string{"10.0.0.0/33", "10.0.0.0/40"} {
            _, err := product.ParsePrefix(s)
            checkErr(t, err, product.ErrBadPrefix)
        }
    })
    t.Run("ParsePrefix returns ErrBadPrefix when the bits part is missing or empty", func(t *testing.T) {
        for _, s := range []string{"10.0.0.0", "10.0.0.0/"} {
            _, err := product.ParsePrefix(s)
            checkErr(t, err, product.ErrBadPrefix)
        }
    })
    t.Run("ParsePrefix returns ErrBadPrefix for bits with leading zeros, signs, letters, spaces or a second slash", func(t *testing.T) {
        for _, s := range []string{"10.0.0.0/024", "10.0.0.0/+8", "10.0.0.0/-1", "10.0.0.0/8x", "10.0.0.0/8/8", "10.0.0.0/ 8"} {
            _, err := product.ParsePrefix(s)
            checkErr(t, err, product.ErrBadPrefix)
        }
    })
    t.Run("ParsePrefix returns ErrHostBits when any host bit is set, e.g. 10.0.0.1 with 24 bits or 1.2.3.4 with 0 bits", func(t *testing.T) {
        for _, s := range []string{"10.0.0.1/24", "1.2.3.4/0", "10.0.0.1/31"} {
            _, err := product.ParsePrefix(s)
            checkErr(t, err, product.ErrHostBits)
        }
    })
    t.Run("ParsePrefix returns ErrBadAddress for a malformed address with a bits part, e.g. 300.0.0.0 with 8 bits", func(t *testing.T) {
        for _, s := range []string{"300.0.0.0/8", "010.0.0.0/8", "10.0.0/8"} {
            _, err := product.ParsePrefix(s)
            checkErr(t, err, product.ErrBadAddress)
        }
    })
    t.Run("Prefix String returns the canonical text that ParsePrefix accepted, such as 10.0.0.0 with 24 bits", func(t *testing.T) {
        p, err := product.ParsePrefix("10.0.0.0/24")
        if err != nil {
            t.Fatalf("ParsePrefix(10.0.0.0/24) error = %v", err)
        }
        if s := p.String(); s != "10.0.0.0/24" {
            t.Errorf("String() = %q; want 10.0.0.0/24", s)
        }
    })
    t.Run("Prefix String of 0.0.0.0 with 0 bits returns the canonical text with bits 0", func(t *testing.T) {
        p := product.Prefix{Addr: 0, Bits: 0}
        if s := p.String(); s != "0.0.0.0/0" {
            t.Errorf("String() = %q; want 0.0.0.0/0", s)
        }
    })
    t.Run("Prefix Contains is true for the first and last address of 10.0.0.0 with 24 bits", func(t *testing.T) {
        p := product.Prefix{Addr: 0x0A000000, Bits: 24}
        if !p.Contains(0x0A000000) || !p.Contains(0x0A0000FF) {
            t.Errorf("Contains of first or last address = false; want true")
        }
    })
    t.Run("Prefix Contains is false for the addresses just below and just above 10.0.0.0 with 24 bits", func(t *testing.T) {
        p := product.Prefix{Addr: 0x0A000000, Bits: 24}
        if p.Contains(0x09FFFFFF) || p.Contains(0x0A000100) {
            t.Errorf("Contains of neighbour addresses = true; want false")
        }
    })
    t.Run("Prefix Contains is true for every address when the prefix has 0 bits", func(t *testing.T) {
        p := product.Prefix{Addr: 0, Bits: 0}
        if !p.Contains(0) || !p.Contains(0xFFFFFFFF) {
            t.Errorf("Contains on 0.0.0.0 with 0 bits = false; want true for every address")
        }
    })
    t.Run("Prefix Contains is true only for the address itself when the prefix has 32 bits", func(t *testing.T) {
        p := product.Prefix{Addr: 0x0A000005, Bits: 32}
        if !p.Contains(0x0A000005) {
            t.Errorf("Contains(10.0.0.5) = false; want true")
        }
        if p.Contains(0x0A000004) || p.Contains(0x0A000006) {
            t.Errorf("Contains of neighbours = true; want false")
        }
    })
    t.Run("Prefix Size is 4294967296 for 0 bits, 256 for 24 bits, 2 for 31 bits and 1 for 32 bits", func(t *testing.T) {
        cases := []struct {
            p    product.Prefix
            want uint64
        }{
            {product.Prefix{Addr: 0, Bits: 0}, 4294967296},
            {product.Prefix{Addr: 0x0A000000, Bits: 24}, 256},
            {product.Prefix{Addr: 0x0A000000, Bits: 31}, 2},
            {product.Prefix{Addr: 0x0A000005, Bits: 32}, 1},
        }
        for _, c := range cases {
            if got := c.p.Size(); got != c.want {
                t.Errorf("Size(%+v) = %d; want %d", c.p, got, c.want)
            }
        }
    })
}

func TestSummarize(t *testing.T) {
    t.Run("Summarize of 10.0.0.5 to 10.0.0.10 returns 10.0.0.5 with 32 bits, 10.0.0.6 with 31 bits, 10.0.0.8 with 31 bits and 10.0.0.10 with 32 bits", func(t *testing.T) {
        got, err := product.Summarize("10.0.0.5", "10.0.0.10")
        checkSummary(t, got, err, []string{"10.0.0.5/32", "10.0.0.6/31", "10.0.0.8/31", "10.0.0.10/32"})
    })
    t.Run("Summarize of one address returns that address with 32 bits", func(t *testing.T) {
        got, err := product.Summarize("10.0.0.7", "10.0.0.7")
        checkSummary(t, got, err, []string{"10.0.0.7/32"})
    })
    t.Run("Summarize of 0.0.0.0 to 255.255.255.255 returns the single prefix 0.0.0.0 with 0 bits", func(t *testing.T) {
        got, err := product.Summarize("0.0.0.0", "255.255.255.255")
        checkSummary(t, got, err, []string{"0.0.0.0/0"})
    })
    t.Run("Summarize of 10.0.0.0 to 10.0.0.255 returns the single prefix 10.0.0.0 with 24 bits", func(t *testing.T) {
        got, err := product.Summarize("10.0.0.0", "10.0.0.255")
        checkSummary(t, got, err, []string{"10.0.0.0/24"})
    })
    t.Run("Summarize of 10.0.0.1 to 10.0.0.6 returns 10.0.0.1 with 32 bits, 10.0.0.2 with 31 bits, 10.0.0.4 with 31 bits and 10.0.0.6 with 32 bits", func(t *testing.T) {
        got, err := product.Summarize("10.0.0.1", "10.0.0.6")
        checkSummary(t, got, err, []string{"10.0.0.1/32", "10.0.0.2/31", "10.0.0.4/31", "10.0.0.6/32"})
    })
    t.Run("Summarize returns ErrRange when first is greater than last", func(t *testing.T) {
        _, err := product.Summarize("10.0.0.2", "10.0.0.1")
        checkErr(t, err, product.ErrRange)
    })
    t.Run("Summarize returns ErrBadAddress when first or last is not a valid IPv4 address", func(t *testing.T) {
        _, err := product.Summarize("10.0.0.x", "10.0.0.1")
        checkErr(t, err, product.ErrBadAddress)
        _, err = product.Summarize("10.0.0.1", "300.0.0.1")
        checkErr(t, err, product.ErrBadAddress)
        _, err = product.Summarize("", "10.0.0.1")
        checkErr(t, err, product.ErrBadAddress)
    })
    t.Run("Summarize of 255.255.255.255 to itself returns 255.255.255.255 with 32 bits", func(t *testing.T) {
        got, err := product.Summarize("255.255.255.255", "255.255.255.255")
        checkSummary(t, got, err, []string{"255.255.255.255/32"})
    })
    t.Run("Summarize of 0.0.0.0 to 0.0.0.1 returns 0.0.0.0 with 31 bits", func(t *testing.T) {
        got, err := product.Summarize("0.0.0.0", "0.0.0.1")
        checkSummary(t, got, err, []string{"0.0.0.0/31"})
    })
}

func TestAggregate(t *testing.T) {
    t.Run("Aggregate of 10.0.0.0 with 25 bits, 10.0.0.128 with 25 bits and 10.0.1.0 with 24 bits returns 10.0.0.0 with 23 bits", func(t *testing.T) {
        got, err := product.Aggregate([]string{"10.0.0.0/25", "10.0.0.128/25", "10.0.1.0/24"})
        checkSummary(t, got, err, []string{"10.0.0.0/23"})
    })
    t.Run("Aggregate of an empty list returns an empty result of length 0 and no error", func(t *testing.T) {
        got, err := product.Aggregate([]string{})
        if err != nil || len(got) != 0 {
            t.Errorf("Aggregate(empty) = %v, %v; want empty, nil", got, err)
        }
        got, err = product.Aggregate(nil)
        if err != nil || len(got) != 0 {
            t.Errorf("Aggregate(nil) = %v, %v; want empty, nil", got, err)
        }
    })
    t.Run("Aggregate of the same prefix twice returns that prefix once", func(t *testing.T) {
        got, err := product.Aggregate([]string{"10.0.0.0/24", "10.0.0.0/24"})
        checkSummary(t, got, err, []string{"10.0.0.0/24"})
    })
    t.Run("Aggregate drops a prefix contained in a larger prefix", func(t *testing.T) {
        got, err := product.Aggregate([]string{"10.0.0.0/16", "10.0.5.0/24"})
        checkSummary(t, got, err, []string{"10.0.0.0/16"})
    })
    t.Run("Aggregate merges two touching 32 bit addresses 10.0.0.0 and 10.0.0.1 into 10.0.0.0 with 31 bits", func(t *testing.T) {
        got, err := product.Aggregate([]string{"10.0.0.0/32", "10.0.0.1/32"})
        checkSummary(t, got, err, []string{"10.0.0.0/31"})
    })
    t.Run("Aggregate keeps adjacent addresses 10.0.0.1 and 10.0.0.2 separate because they share no parent prefix", func(t *testing.T) {
        got, err := product.Aggregate([]string{"10.0.0.1/32", "10.0.0.2/32"})
        checkSummary(t, got, err, []string{"10.0.0.1/32", "10.0.0.2/32"})
    })
    t.Run("Aggregate keeps two prefixes separated by a gap as two results", func(t *testing.T) {
        got, err := product.Aggregate([]string{"10.0.0.0/24", "10.0.2.0/24"})
        checkSummary(t, got, err, []string{"10.0.0.0/24", "10.0.2.0/24"})
    })
    t.Run("Aggregate of four 32 bit addresses 10.0.0.0 to 10.0.0.3 returns 10.0.0.0 with 30 bits", func(t *testing.T) {
        got, err := product.Aggregate([]string{"10.0.0.0/32", "10.0.0.1/32", "10.0.0.2/32", "10.0.0.3/32"})
        checkSummary(t, got, err, []string{"10.0.0.0/30"})
    })
    t.Run("Aggregate sorts unsorted input and returns ascending results", func(t *testing.T) {
        got, err := product.Aggregate([]string{"10.0.2.0/24", "10.0.0.0/24"})
        checkSummary(t, got, err, []string{"10.0.0.0/24", "10.0.2.0/24"})
    })
    t.Run("Aggregate of a single valid prefix returns that prefix unchanged", func(t *testing.T) {
        got, err := product.Aggregate([]string{"192.168.1.0/24"})
        checkSummary(t, got, err, []string{"192.168.1.0/24"})
    })
    t.Run("Aggregate of 0.0.0.0 with 1 bit and 128.0.0.0 with 1 bit returns 0.0.0.0 with 0 bits", func(t *testing.T) {
        got, err := product.Aggregate([]string{"0.0.0.0/1", "128.0.0.0/1"})
        checkSummary(t, got, err, []string{"0.0.0.0/0"})
    })
    t.Run("Aggregate of 0.0.0.0 with 0 bits and 10.0.0.0 with 8 bits returns 0.0.0.0 with 0 bits", func(t *testing.T) {
        got, err := product.Aggregate([]string{"0.0.0.0/0", "10.0.0.0/8"})
        checkSummary(t, got, err, []string{"0.0.0.0/0"})
    })
    t.Run("Aggregate of 255.255.255.255 with 32 bits returns that address with 32 bits", func(t *testing.T) {
        got, err := product.Aggregate([]string{"255.255.255.255/32"})
        checkSummary(t, got, err, []string{"255.255.255.255/32"})
    })
    t.Run("Aggregate returns ErrHostBits for a prefix with host bits set such as 10.0.0.1 with 24 bits", func(t *testing.T) {
        _, err := product.Aggregate([]string{"10.0.0.1/24"})
        checkErr(t, err, product.ErrHostBits)
        _, err = product.Aggregate([]string{"10.0.0.0/24", "10.0.0.1/24"})
        checkErr(t, err, product.ErrHostBits)
    })
    t.Run("Aggregate returns ErrBadPrefix for bits 33 or for a missing bits part", func(t *testing.T) {
        _, err := product.Aggregate([]string{"10.0.0.0/33"})
        checkErr(t, err, product.ErrBadPrefix)
        _, err = product.Aggregate([]string{"10.0.0.0"})
        checkErr(t, err, product.ErrBadPrefix)
    })
    t.Run("Aggregate returns ErrBadAddress for a malformed address such as 300.1.1.1 with 8 bits", func(t *testing.T) {
        _, err := product.Aggregate([]string{"300.1.1.1/8"})
        checkErr(t, err, product.ErrBadAddress)
    })
    t.Run("Aggregate returns the error of the first invalid entry in list order when several entries are invalid", func(t *testing.T) {
        _, err := product.Aggregate([]string{"10.0.0.0/24", "10.0.0.1/24", "bogus"})
        checkErr(t, err, product.ErrHostBits)
        _, err = product.Aggregate([]string{"300.0.0.0/8", "10.0.0.1/24"})
        checkErr(t, err, product.ErrBadAddress)
        _, err = product.Aggregate([]string{"10.0.0.0/33", "10.0.0.1/24"})
        checkErr(t, err, product.ErrBadPrefix)
    })
    t.Run("Aggregate of 10.0.0.0 with 25 bits, 10.0.0.128 with 26 bits and 10.0.0.192 with 26 bits returns 10.0.0.0 with 24 bits", func(t *testing.T) {
        got, err := product.Aggregate([]string{"10.0.0.0/25", "10.0.0.128/26", "10.0.0.192/26"})
        checkSummary(t, got, err, []string{"10.0.0.0/24"})
    })
}
