package product_test

import (
    "errors"
    "testing"

    "product"
)

func spansEqual(a, b []product.Span) bool {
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

func checkSpans(t *testing.T, header string, size int64, want []product.Span) {
    t.Helper()
    got, err := product.ParseRange(header, size)
    if err != nil {
        t.Fatalf("ParseRange(%q, %d) returned error %v", header, size, err)
    }
    if !spansEqual(got, want) {
        t.Fatalf("ParseRange(%q, %d) = %v, want %v", header, size, got, want)
    }
}

func checkErr(t *testing.T, header string, size int64, target error) {
    t.Helper()
    got, err := product.ParseRange(header, size)
    if !errors.Is(err, target) {
        t.Fatalf("ParseRange(%q, %d) = %v, error %v, want error %v", header, size, got, err, target)
    }
}

func checkCoalesce(t *testing.T, in []product.Span, gap int64, want []product.Span) {
    t.Helper()
    got := product.Coalesce(in, gap)
    if got == nil || !spansEqual(got, want) {
        t.Fatalf("Coalesce(%v, %d) = %v, want %v", in, gap, got, want)
    }
}

func TestParseRange(t *testing.T) {
    t.Run("ParseRange reports ErrSyntax for items=0-1 and that error is not ErrUnsatisfiable", func(t *testing.T) {
        _, err := product.ParseRange("items=0-1", 1000)
        if !errors.Is(err, product.ErrSyntax) || errors.Is(err, product.ErrUnsatisfiable) {
            t.Errorf("ParseRange(items=0-1) error = %v, want ErrSyntax", err)
        }
    })
    t.Run("bytes=0-99 on a 1000-byte file gives the span {0,99}", func(t *testing.T) {
        checkSpans(t, "bytes=0-99", 1000, []product.Span{{0, 99}})
    })
    t.Run("a-b with b past the end is cut to the last byte: bytes=900-1500 on 1000 gives {900,999}", func(t *testing.T) {
        checkSpans(t, "bytes=900-1500", 1000, []product.Span{{900, 999}})
    })
    t.Run("a-b ending on the last byte is kept: bytes=999-999 on 1000 gives {999,999}", func(t *testing.T) {
        checkSpans(t, "bytes=999-999", 1000, []product.Span{{999, 999}})
    })
    t.Run("a-: bytes=200- on 1000 gives the span {200,999}", func(t *testing.T) {
        checkSpans(t, "bytes=200-", 1000, []product.Span{{200, 999}})
    })
    t.Run("a-: bytes=999- on 1000 gives the span {999,999}", func(t *testing.T) {
        checkSpans(t, "bytes=999-", 1000, []product.Span{{999, 999}})
    })
    t.Run("-n gives the last n bytes: bytes=-50 on 1000 gives {950,999}", func(t *testing.T) {
        checkSpans(t, "bytes=-50", 1000, []product.Span{{950, 999}})
    })
    t.Run("-n larger than the file gives the whole file: bytes=-5000 on 1000 gives {0,999}", func(t *testing.T) {
        checkSpans(t, "bytes=-5000", 1000, []product.Span{{0, 999}})
    })
    t.Run("-n equal to the file size gives the whole file: bytes=-1000 on 1000 gives {0,999}", func(t *testing.T) {
        checkSpans(t, "bytes=-1000", 1000, []product.Span{{0, 999}})
    })
    t.Run("-1 gives only the last byte: bytes=-1 on 1000 gives {999,999}", func(t *testing.T) {
        checkSpans(t, "bytes=-1", 1000, []product.Span{{999, 999}})
    })
    t.Run("an a- element starting at the file size is dropped: bytes=1000- on 1000 is ErrUnsatisfiable", func(t *testing.T) {
        checkErr(t, "bytes=1000-", 1000, product.ErrUnsatisfiable)
    })
    t.Run("an a-b element starting at the file size is dropped: bytes=1000-1005 on 1000 is ErrUnsatisfiable", func(t *testing.T) {
        checkErr(t, "bytes=1000-1005", 1000, product.ErrUnsatisfiable)
    })
    t.Run("-0 is dropped: bytes=-0 on 1000 is ErrUnsatisfiable", func(t *testing.T) {
        checkErr(t, "bytes=-0", 1000, product.ErrUnsatisfiable)
    })
    t.Run("-0 is dropped while other elements stay: bytes=0-5,-0 on 1000 gives {0,5}", func(t *testing.T) {
        checkSpans(t, "bytes=0-5,-0", 1000, []product.Span{{0, 5}})
    })
    t.Run("header order is kept and spans are not merged: bytes=10-19,0-9,5-12 on 1000 gives {10,19},{0,9},{5,12}", func(t *testing.T) {
        checkSpans(t, "bytes=10-19,0-9,5-12", 1000, []product.Span{{10, 19}, {0, 9}, {5, 12}})
    })
    t.Run("elements starting past the end are dropped and others kept: bytes=2000-3000,0-1 on 1000 gives {0,1}", func(t *testing.T) {
        checkSpans(t, "bytes=2000-3000,0-1", 1000, []product.Span{{0, 1}})
    })
    t.Run("ErrUnsatisfiable when every element starts past the end: bytes=1000-,2000-2001 on 1000", func(t *testing.T) {
        checkErr(t, "bytes=1000-,2000-2001", 1000, product.ErrUnsatisfiable)
    })
    t.Run("a size of 0 makes every range unsatisfiable: bytes=0- on 0 is ErrUnsatisfiable", func(t *testing.T) {
        checkErr(t, "bytes=0-", 0, product.ErrUnsatisfiable)
    })
    t.Run("the unit is matched in any letter case: BYTES=0-1, Bytes=0-1 and bytes=0-1 each give {0,1}", func(t *testing.T) {
        checkSpans(t, "BYTES=0-1", 1000, []product.Span{{0, 1}})
        checkSpans(t, "Bytes=0-1", 1000, []product.Span{{0, 1}})
        checkSpans(t, "bytes=0-1", 1000, []product.Span{{0, 1}})
    })
    t.Run("a unit other than bytes is ErrSyntax: items=0-1", func(t *testing.T) {
        checkErr(t, "items=0-1", 1000, product.ErrSyntax)
    })
    t.Run("a missing equals sign is ErrSyntax: bytes0-1", func(t *testing.T) {
        checkErr(t, "bytes0-1", 1000, product.ErrSyntax)
    })
    t.Run("spaces and tabs around each list element are allowed: bytes= 0-1 , TAB 5-6 TAB gives {0,1},{5,6}", func(t *testing.T) {
        checkSpans(t, "bytes= 0-1 , \t5-6\t", 1000, []product.Span{{0, 1}, {5, 6}})
    })
    t.Run("spaces inside a list element are ErrSyntax: bytes=1 - 2 and bytes=1 2-3", func(t *testing.T) {
        checkErr(t, "bytes=1 - 2", 1000, product.ErrSyntax)
        checkErr(t, "bytes=1 2-3", 1000, product.ErrSyntax)
    })
    t.Run("spaces and tabs around the whole header value are allowed: space-tab bytes=0-1 tab-space gives {0,1}", func(t *testing.T) {
        checkSpans(t, " \tbytes=0-1 \t", 1000, []product.Span{{0, 1}})
    })
    t.Run("empty list elements are ignored: bytes=0-1,,5-6 gives {0,1},{5,6}", func(t *testing.T) {
        checkSpans(t, "bytes=0-1,,5-6", 1000, []product.Span{{0, 1}, {5, 6}})
    })
    t.Run("empty list elements at the start and end are ignored: bytes=,0-1, gives {0,1}", func(t *testing.T) {
        checkSpans(t, "bytes=,0-1,", 1000, []product.Span{{0, 1}})
    })
    t.Run("bytes= with no real list element is ErrSyntax", func(t *testing.T) {
        checkErr(t, "bytes=", 1000, product.ErrSyntax)
    })
    t.Run("bytes=,, with no real list element is ErrSyntax", func(t *testing.T) {
        checkErr(t, "bytes=,,", 1000, product.ErrSyntax)
    })
    t.Run("a lone dash is ErrSyntax: bytes=-", func(t *testing.T) {
        checkErr(t, "bytes=-", 1000, product.ErrSyntax)
    })
    t.Run("start greater than end is ErrSyntax: bytes=5-2 on 1000", func(t *testing.T) {
        checkErr(t, "bytes=5-2", 1000, product.ErrSyntax)
    })
    t.Run("start greater than end is ErrSyntax even past the file end: bytes=5000-4000 on 1000", func(t *testing.T) {
        checkErr(t, "bytes=5000-4000", 1000, product.ErrSyntax)
    })
    t.Run("a syntax error beats unsatisfiable: bytes=1000-,abc on 1000 is ErrSyntax", func(t *testing.T) {
        checkErr(t, "bytes=1000-,abc", 1000, product.ErrSyntax)
    })
    t.Run("other characters are ErrSyntax: bytes=0-1x and bytes=a-1 on 1000", func(t *testing.T) {
        checkErr(t, "bytes=0-1x", 1000, product.ErrSyntax)
        checkErr(t, "bytes=a-1", 1000, product.ErrSyntax)
    })
    t.Run("a number that does not fit int64 as an end is ErrSyntax: bytes=0-9223372036854775808 on 1000", func(t *testing.T) {
        checkErr(t, "bytes=0-9223372036854775808", 1000, product.ErrSyntax)
    })
    t.Run("a number that does not fit int64 as a start is ErrSyntax: bytes=9223372036854775808- on 1000", func(t *testing.T) {
        checkErr(t, "bytes=9223372036854775808-", 1000, product.ErrSyntax)
    })
    t.Run("the largest int64 end is accepted and cut to the file: bytes=0-9223372036854775807 on 1000 gives {0,999}", func(t *testing.T) {
        checkSpans(t, "bytes=0-9223372036854775807", 1000, []product.Span{{0, 999}})
    })
}

func TestCoalesce(t *testing.T) {
    t.Run("overlapping spans are merged: {0,10} and {5,20} with gap 0 give {0,20}", func(t *testing.T) {
        checkCoalesce(t, []product.Span{{0, 10}, {5, 20}}, 0, []product.Span{{0, 20}})
    })
    t.Run("touching spans are merged with gap 0: {0,9} and {10,19} give {0,19}", func(t *testing.T) {
        checkCoalesce(t, []product.Span{{0, 9}, {10, 19}}, 0, []product.Span{{0, 19}})
    })
    t.Run("spans separated by one byte are not merged with gap 0: {0,9} and {11,19} stay two spans", func(t *testing.T) {
        checkCoalesce(t, []product.Span{{0, 9}, {11, 19}}, 0, []product.Span{{0, 9}, {11, 19}})
    })
    t.Run("spans with exactly gap bytes between them are merged: {0,9} and {12,19} with gap 2 give {0,19}", func(t *testing.T) {
        checkCoalesce(t, []product.Span{{0, 9}, {12, 19}}, 2, []product.Span{{0, 19}})
    })
    t.Run("spans with more than gap bytes between them are not merged: {0,9} and {13,19} with gap 2 stay two spans", func(t *testing.T) {
        checkCoalesce(t, []product.Span{{0, 9}, {13, 19}}, 2, []product.Span{{0, 9}, {13, 19}})
    })
    t.Run("unsorted input is sorted by start: {20,25} and {0,5} with gap 0 give {0,5},{20,25}", func(t *testing.T) {
        checkCoalesce(t, []product.Span{{20, 25}, {0, 5}}, 0, []product.Span{{0, 5}, {20, 25}})
    })
    t.Run("a contained span does not shrink the merged span: {0,50} and {10,20} give {0,50}", func(t *testing.T) {
        checkCoalesce(t, []product.Span{{0, 50}, {10, 20}}, 0, []product.Span{{0, 50}})
    })
    t.Run("a chain of touching spans merges into one: {0,1},{2,3},{4,5} with gap 0 give {0,5}", func(t *testing.T) {
        checkCoalesce(t, []product.Span{{0, 1}, {2, 3}, {4, 5}}, 0, []product.Span{{0, 5}})
    })
    t.Run("a single span is returned unchanged: {3,7} with gap 0 gives {3,7}", func(t *testing.T) {
        checkCoalesce(t, []product.Span{{3, 7}}, 0, []product.Span{{3, 7}})
    })
    t.Run("the input slice is not changed by Coalesce", func(t *testing.T) {
        in := []product.Span{{20, 25}, {0, 5}, {4, 9}}
        orig := []product.Span{{20, 25}, {0, 5}, {4, 9}}
        product.Coalesce(in, 0)
        if !spansEqual(in, orig) {
            t.Errorf("input changed to %v, want %v", in, orig)
        }
    })
}

func TestContentRange(t *testing.T) {
    t.Run("ContentRange of {0,99} on a 1000-byte file gives the text bytes 0-99 followed by the size 1000", func(t *testing.T) {
        got := product.ContentRange(product.Span{Start: 0, End: 99}, 1000)
        if got != "bytes 0-99/1000" {
            t.Errorf("ContentRange = %q, want %q", got, "bytes 0-99/1000")
        }
    })
    t.Run("ContentRange of {950,999} on a 1000-byte file gives the text bytes 950-999 followed by the size 1000", func(t *testing.T) {
        got := product.ContentRange(product.Span{Start: 950, End: 999}, 1000)
        if got != "bytes 950-999/1000" {
            t.Errorf("ContentRange = %q, want %q", got, "bytes 950-999/1000")
        }
    })
}

func TestSlice(t *testing.T) {
    digits10 := []byte("0123456789")
    t.Run("an empty header gives the whole data as one part with status 200", func(t *testing.T) {
        parts, status := product.Slice(digits10, "")
        if status != 200 {
            t.Fatalf("Slice(\"\") status = %d, want 200", status)
        }
        if len(parts) != 1 || string(parts[0]) != "0123456789" {
            t.Fatalf("Slice(\"\") returned %d parts, want one part 0123456789", len(parts))
        }
    })
    t.Run("a syntax error header gives the whole data as one part with status 200: bytes=5-2", func(t *testing.T) {
        parts, status := product.Slice(digits10, "bytes=5-2")
        if status != 200 {
            t.Fatalf("Slice(bytes=5-2) status = %d, want 200", status)
        }
        if len(parts) != 1 || string(parts[0]) != "0123456789" {
            t.Fatalf("Slice(bytes=5-2) returned %d parts, want one part 0123456789", len(parts))
        }
    })
    t.Run("a header with the unit and no real element gives the whole data with status 200: bytes=", func(t *testing.T) {
        parts, status := product.Slice(digits10, "bytes=")
        if status != 200 {
            t.Fatalf("Slice(bytes=) status = %d, want 200", status)
        }
        if len(parts) != 1 || string(parts[0]) != "0123456789" {
            t.Fatalf("Slice(bytes=) returned %d parts, want one part 0123456789", len(parts))
        }
    })
    t.Run("an unsatisfiable header gives no parts and status 416: bytes=10- on 10 bytes", func(t *testing.T) {
        parts, status := product.Slice(digits10, "bytes=10-")
        if status != 416 {
            t.Fatalf("Slice(bytes=10-) status = %d, want 416", status)
        }
        if len(parts) != 0 {
            t.Fatalf("Slice(bytes=10-) returned %d parts, want none", len(parts))
        }
    })
    t.Run("a satisfiable header gives status 206 and the requested bytes: bytes=2-4 gives 234", func(t *testing.T) {
        parts, status := product.Slice(digits10, "bytes=2-4")
        if status != 206 {
            t.Fatalf("Slice(bytes=2-4) status = %d, want 206", status)
        }
        if len(parts) != 1 || string(parts[0]) != "234" {
            t.Fatalf("Slice(bytes=2-4) returned %d parts, want one part 234", len(parts))
        }
    })
    t.Run("several spans come back in sorted coalesced order: bytes=8-9,0-2,3-5 gives 012345 and 89", func(t *testing.T) {
        parts, status := product.Slice(digits10, "bytes=8-9,0-2,3-5")
        if status != 206 {
            t.Fatalf("Slice(bytes=8-9,0-2,3-5) status = %d, want 206", status)
        }
        if len(parts) != 2 || string(parts[0]) != "012345" || string(parts[1]) != "89" {
            t.Fatalf("Slice(bytes=8-9,0-2,3-5) returned %d parts, want 012345 and 89", len(parts))
        }
    })
    t.Run("a suffix range gives the last bytes: bytes=-3 gives 789", func(t *testing.T) {
        parts, status := product.Slice(digits10, "bytes=-3")
        if status != 206 {
            t.Fatalf("Slice(bytes=-3) status = %d, want 206", status)
        }
        if len(parts) != 1 || string(parts[0]) != "789" {
            t.Fatalf("Slice(bytes=-3) returned %d parts, want one part 789", len(parts))
        }
    })
    t.Run("overlapping spans are merged in Slice: bytes=0-4,2-6 gives 0123456", func(t *testing.T) {
        parts, status := product.Slice(digits10, "bytes=0-4,2-6")
        if status != 206 {
            t.Fatalf("Slice(bytes=0-4,2-6) status = %d, want 206", status)
        }
        if len(parts) != 1 || string(parts[0]) != "0123456" {
            t.Fatalf("Slice(bytes=0-4,2-6) returned %d parts, want one part 0123456", len(parts))
        }
    })
}
