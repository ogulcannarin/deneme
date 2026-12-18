package product_test

import (
    "errors"
    "testing"

    "product"
)

var q = string(byte(34))

const stdDate = "10/Oct/2000:13:55:36 -0700"

func ln(date, req, status, bytes string) string {
    return "127.0.0.1 - frank [" + date + "] " + q + req + q + " " + status + " " + bytes
}

func mustParse(t *testing.T, l string) product.Entry {
    t.Helper()
    e, err := product.ParseLine(l)
    if err != nil {
        t.Fatalf("ParseLine(%q) error = %v, want nil", l, err)
    }
    return e
}

func mustReject(t *testing.T, l string) {
    t.Helper()
    _, err := product.ParseLine(l)
    if !errors.Is(err, product.ErrFormat) {
        t.Fatalf("ParseLine(%q) error = %v, want ErrFormat", l, err)
    }
}

func TestParseLine(t *testing.T) {
    t.Run("parses the example line into every Entry field", func(t *testing.T) {
        e := mustParse(t, `127.0.0.1 - frank [10/Oct/2000:13:55:36 -0700] "GET /apache_pb.gif HTTP/1.0" 200 2326`)
        if e.Host != "127.0.0.1" || e.Ident != "" || e.User != "frank" {
            t.Errorf("Host/Ident/User = %q/%q/%q", e.Host, e.Ident, e.User)
        }
        if e.Method != "GET" || e.Path != "/apache_pb.gif" || e.Proto != "HTTP/1.0" {
            t.Errorf("Method/Path/Proto = %q/%q/%q", e.Method, e.Path, e.Proto)
        }
        if e.Status != 200 || e.Bytes != 2326 {
            t.Errorf("Status/Bytes = %d/%d, want 200/2326", e.Status, e.Bytes)
        }
        if e.Unix != 971211336 {
            t.Errorf("Unix = %d, want 971211336", e.Unix)
        }
    })

    t.Run("IDENT and USER given as '-' become empty strings; other values are kept", func(t *testing.T) {
        e := mustParse(t, `h ident - [10/Oct/2000:13:55:36 -0700] "GET / HTTP/1.0" 200 1`)
        if e.Ident != "ident" || e.User != "" {
            t.Errorf("Ident/User = %q/%q, want \"ident\"/\"\"", e.Ident, e.User)
        }
        e = mustParse(t, `h - bob [10/Oct/2000:13:55:36 -0700] "GET / HTTP/1.0" 200 1`)
        if e.Ident != "" || e.User != "bob" {
            t.Errorf("Ident/User = %q/%q, want \"\"/\"bob\"", e.Ident, e.User)
        }
    })

    t.Run("BYTES '-' gives 0 and BYTES '0' gives 0", func(t *testing.T) {
        if e := mustParse(t, ln(stdDate, "GET / HTTP/1.0", "200", "-")); e.Bytes != 0 {
            t.Errorf("Bytes for '-' = %d, want 0", e.Bytes)
        }
        if e := mustParse(t, ln(stdDate, "GET / HTTP/1.0", "200", "0")); e.Bytes != 0 {
            t.Errorf("Bytes for '0' = %d, want 0", e.Bytes)
        }
    })

    t.Run("BYTES that are negative or not digits are rejected with ErrFormat", func(t *testing.T) {
        for _, b := range []string{"-1", "abc", "2.5", "1x"} {
            mustReject(t, ln(stdDate, "GET / HTTP/1.0", "200", b))
        }
    })

    t.Run("STATUS 100 and 599 are accepted and kept as given", func(t *testing.T) {
        if e := mustParse(t, ln(stdDate, "GET / HTTP/1.0", "100", "1")); e.Status != 100 {
            t.Errorf("Status = %d, want 100", e.Status)
        }
        if e := mustParse(t, ln(stdDate, "GET / HTTP/1.0", "599", "1")); e.Status != 599 {
            t.Errorf("Status = %d, want 599", e.Status)
        }
    })

    t.Run("STATUS 099, 600, 1000 and 20a are rejected with ErrFormat", func(t *testing.T) {
        for _, s := range []string{"099", "600", "1000", "20a"} {
            mustReject(t, ln(stdDate, "GET / HTTP/1.0", s, "1"))
        }
    })

    t.Run("each month abbreviation Jan to Dec in exact case is accepted", func(t *testing.T) {
        for _, m := range []string{"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"} {
            mustParse(t, ln("01/"+m+"/2000:00:00:00 +0000", "GET / HTTP/1.0", "200", "1"))
        }
    })

    t.Run("month names in other case or spelling are rejected with ErrFormat", func(t *testing.T) {
        for _, m := range []string{"oct", "OCT", "Sept", "Foo"} {
            mustReject(t, ln("10/"+m+"/2000:13:55:36 -0700", "GET / HTTP/1.0", "200", "1"))
        }
    })

    t.Run("day 00, day 32 in January, 31 in April and 30 in February are rejected with ErrFormat", func(t *testing.T) {
        for _, d := range []string{"00/Jan/2000", "32/Jan/2000", "31/Apr/2000", "30/Feb/2000"} {
            mustReject(t, ln(d+":00:00:00 +0000", "GET / HTTP/1.0", "200", "1"))
        }
    })

    t.Run("the last day of 31-day and 30-day months and of February 2023 are accepted", func(t *testing.T) {
        for _, d := range []string{"31/Jan/2000", "28/Feb/2023", "30/Apr/2000", "31/Dec/2000"} {
            mustParse(t, ln(d+":00:00:00 +0000", "GET / HTTP/1.0", "200", "1"))
        }
    })

    t.Run("29 February is accepted only in Gregorian leap years: 2000 and 2024 yes, 1900, 2023 and 2100 no", func(t *testing.T) {
        for _, d := range []string{"29/Feb/2000", "29/Feb/2024"} {
            mustParse(t, ln(d+":00:00:00 +0000", "GET / HTTP/1.0", "200", "1"))
        }
        for _, d := range []string{"29/Feb/1900", "29/Feb/2023", "29/Feb/2100"} {
            mustReject(t, ln(d+":00:00:00 +0000", "GET / HTTP/1.0", "200", "1"))
        }
    })

    t.Run("hours 00 and 23 are accepted; hour 24 is rejected with ErrFormat", func(t *testing.T) {
        mustParse(t, ln("10/Oct/2000:00:00:00 +0000", "GET / HTTP/1.0", "200", "1"))
        mustParse(t, ln("10/Oct/2000:23:59:59 +0000", "GET / HTTP/1.0", "200", "1"))
        mustReject(t, ln("10/Oct/2000:24:00:00 +0000", "GET / HTTP/1.0", "200", "1"))
    })

    t.Run("minutes and seconds 59 are accepted; 60 is rejected with ErrFormat", func(t *testing.T) {
        mustParse(t, ln("10/Oct/2000:10:59:00 +0000", "GET / HTTP/1.0", "200", "1"))
        mustParse(t, ln("10/Oct/2000:10:00:59 +0000", "GET / HTTP/1.0", "200", "1"))
        mustReject(t, ln("10/Oct/2000:10:60:00 +0000", "GET / HTTP/1.0", "200", "1"))
        mustReject(t, ln("10/Oct/2000:10:00:60 +0000", "GET / HTTP/1.0", "200", "1"))
    })

    t.Run("offsets +0000 and +2359 are accepted; +2400, +0060, unsigned and 3-digit offsets are rejected", func(t *testing.T) {
        mustParse(t, ln("10/Oct/2000:10:00:00 +0000", "GET / HTTP/1.0", "200", "1"))
        mustParse(t, ln("10/Oct/2000:10:00:00 +2359", "GET / HTTP/1.0", "200", "1"))
        for _, z := range []string{"+2400", "+0060", "0700", "-070"} {
            mustReject(t, ln("10/Oct/2000:10:00:00 "+z, "GET / HTTP/1.0", "200", "1"))
        }
    })

    t.Run("Unix of 1 March 2000 00:00:00 +0000 is 951868800", func(t *testing.T) {
        e := mustParse(t, ln("01/Mar/2000:00:00:00 +0000", "GET / HTTP/1.0", "200", "1"))
        if e.Unix != 951868800 {
            t.Errorf("Unix = %d, want 951868800", e.Unix)
        }
    })

    t.Run("the offset sign is applied: 01:00:00 +0100 and 00:00:00 -0100 give Unix 0 and 3600", func(t *testing.T) {
        if e := mustParse(t, ln("01/Jan/1970:01:00:00 +0100", "GET / HTTP/1.0", "200", "1")); e.Unix != 0 {
            t.Errorf("Unix = %d, want 0", e.Unix)
        }
        if e := mustParse(t, ln("01/Jan/1970:00:00:00 -0100", "GET / HTTP/1.0", "200", "1")); e.Unix != 3600 {
            t.Errorf("Unix = %d, want 3600", e.Unix)
        }
    })

    t.Run("1 January 1970 00:00:00 +0000 gives Unix 0 and 28 February 2100 to 1 March 2100 is one day apart", func(t *testing.T) {
        if e := mustParse(t, ln("01/Jan/1970:00:00:00 +0000", "GET / HTTP/1.0", "200", "1")); e.Unix != 0 {
            t.Errorf("Unix = %d, want 0", e.Unix)
        }
        a := mustParse(t, ln("28/Feb/2100:00:00:00 +0000", "GET / HTTP/1.0", "200", "1"))
        b := mustParse(t, ln("01/Mar/2100:00:00:00 +0000", "GET / HTTP/1.0", "200", "1"))
        if b.Unix-a.Unix != 86400 {
            t.Errorf("difference = %d, want 86400", b.Unix-a.Unix)
        }
    })

    t.Run("lines with wrong field count, missing brackets or quotes, or an empty line are rejected with ErrFormat", func(t *testing.T) {
        bad := []string{
            "",
            `127.0.0.1 - frank 10/Oct/2000:13:55:36 -0700 "GET / HTTP/1.0" 200 1`,
            `127.0.0.1 - frank [10/Oct/2000:13:55:36 -0700] GET / HTTP/1.0 200 1`,
            `127.0.0.1 - frank [10/Oct/2000:13:55:36 -0700] "GET / HTTP/1.0" 200`,
            `127.0.0.1 - frank [10/Oct/2000:13:55:36 -0700] "GET / HTTP/1.0" 200 1 extra`,
            `127.0.0.1 - frank [10/Oct/2000:13:55:36 -0700]`,
        }
        for _, l := range bad {
            mustReject(t, l)
        }
    })
}

func TestSummarize(t *testing.T) {
    base := []string{
        ln(stdDate, "GET /a HTTP/1.0", "200", "100"),
        ln(stdDate, "GET /b HTTP/1.0", "404", "-"),
        "garbage",
        ln(stdDate, "POST /a?x=1 HTTP/1.0", "201", "50"),
    }

    t.Run("Summarize Total counts all input lines and Invalid counts the rejected ones", func(t *testing.T) {
        r := product.Summarize(base, 10)
        if r.Total != 4 || r.Invalid != 1 {
            t.Errorf("Total/Invalid = %d/%d, want 4/1", r.Total, r.Invalid)
        }
    })

    t.Run("Summarize Bytes is the sum of the bytes of valid lines only", func(t *testing.T) {
        r := product.Summarize(base, 10)
        if r.Bytes != 150 {
            t.Errorf("Bytes = %d, want 150", r.Bytes)
        }
    })

    t.Run("Summarize Status counts valid lines by class key such as '2xx'; only occurring classes appear", func(t *testing.T) {
        r := product.Summarize(base, 10)
        if r.Status["2xx"] != 2 || r.Status["4xx"] != 1 || len(r.Status) != 2 {
            t.Errorf("Status = %v, want 2xx:2 4xx:1 only", r.Status)
        }
    })

    t.Run("Summarize cuts each path at the first '?' before counting hits", func(t *testing.T) {
        r := product.Summarize(base, 10)
        if len(r.TopPaths) != 2 || r.TopPaths[0] != (product.PathCount{Path: "/a", Hits: 2}) {
            t.Errorf("TopPaths = %v, want first /a with 2 hits", r.TopPaths)
        }
    })

    sorted := []string{
        ln(stdDate, "GET /z HTTP/1.0", "200", "1"),
        ln(stdDate, "GET /z HTTP/1.0", "200", "1"),
        ln(stdDate, "GET /z HTTP/1.0", "200", "1"),
        ln(stdDate, "GET /m HTTP/1.0", "200", "1"),
        ln(stdDate, "GET /m HTTP/1.0", "200", "1"),
        ln(stdDate, "GET /a HTTP/1.0", "200", "1"),
        ln(stdDate, "GET /a HTTP/1.0", "200", "1"),
        ln(stdDate, "GET /b HTTP/1.0", "200", "1"),
    }

    t.Run("Summarize sorts TopPaths by hits descending, then path ascending", func(t *testing.T) {
        r := product.Summarize(sorted, 10)
        want := []product.PathCount{{Path: "/z", Hits: 3}, {Path: "/a", Hits: 2}, {Path: "/m", Hits: 2}, {Path: "/b", Hits: 1}}
        if len(r.TopPaths) != len(want) {
            t.Fatalf("TopPaths = %v, want %v", r.TopPaths, want)
        }
        for i := range want {
            if r.TopPaths[i] != want[i] {
                t.Fatalf("TopPaths = %v, want %v", r.TopPaths, want)
            }
        }
    })

    t.Run("Summarize keeps at most topN TopPaths entries and keeps all when topN is larger", func(t *testing.T) {
        if r := product.Summarize(sorted, 2); len(r.TopPaths) != 2 || r.TopPaths[1].Path != "/a" {
            t.Errorf("topN 2: TopPaths = %v", r.TopPaths)
        }
        if r := product.Summarize(sorted, 4); len(r.TopPaths) != 4 {
            t.Errorf("topN 4: len = %d, want 4", len(r.TopPaths))
        }
        if r := product.Summarize(sorted, 10); len(r.TopPaths) != 4 {
            t.Errorf("topN 10: len = %d, want 4", len(r.TopPaths))
        }
    })

    t.Run("Summarize returns an empty non-nil TopPaths when topN is 0 or negative", func(t *testing.T) {
        for _, n := range []int{0, -1} {
            r := product.Summarize(sorted, n)
            if r.TopPaths == nil || len(r.TopPaths) != 0 {
                t.Errorf("topN %d: TopPaths = %v, want empty non-nil", n, r.TopPaths)
            }
        }
    })

    t.Run("Summarize sets First and Last to the smallest and largest Unix of valid lines", func(t *testing.T) {
        lines := []string{
            ln(stdDate, "GET / HTTP/1.0", "200", "1"),
            ln("01/Jan/1970:00:00:00 +0000", "GET / HTTP/1.0", "200", "1"),
            "garbage",
            ln(stdDate, "GET / HTTP/1.0", "200", "1"),
        }
        r := product.Summarize(lines, 5)
        if r.First != 0 || r.Last != 971211336 {
            t.Errorf("First/Last = %d/%d, want 0/971211336", r.First, r.Last)
        }
    })

    t.Run("Summarize sets First and Last to 0 and TopPaths to empty when no line is valid", func(t *testing.T) {
        r := product.Summarize([]string{"x", "y"}, 5)
        if r.Total != 2 || r.Invalid != 2 {
            t.Errorf("Total/Invalid = %d/%d, want 2/2", r.Total, r.Invalid)
        }
        if r.First != 0 || r.Last != 0 || len(r.TopPaths) != 0 {
            t.Errorf("First/Last/TopPaths = %d/%d/%v, want 0/0/empty", r.First, r.Last, r.TopPaths)
        }
    })
}
