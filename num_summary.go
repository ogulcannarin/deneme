package product

import (
    "errors"
    "sort"
)

// ErrEmpty is returned when an input slice has no elements.
var ErrEmpty = errors.New("empty input")

// Median returns the median of xs. For an even number of elements it returns
// the mean of the two middle values. The input slice is not modified.
func Median(xs []float64) (float64, error) {
    if len(xs) == 0 {
        return 0, ErrEmpty
    }
    sorted := make([]float64, len(xs))
    copy(sorted, xs)
    sort.Float64s(sorted)
    n := len(sorted)
    if n%2 == 1 {
        return sorted[n/2], nil
    }
    return (sorted[n/2-1] + sorted[n/2]) / 2, nil
}

// Mode returns the most frequent value in xs. On a tie, the smallest value wins.
func Mode(xs []int) (int, error) {
    if len(xs) == 0 {
        return 0, ErrEmpty
    }
    counts := make(map[int]int, len(xs))
    for _, x := range xs {
        counts[x]++
    }
    best := 0
    bestCount := 0
    first := true
    for v, c := range counts {
        if first || c > bestCount || (c == bestCount && v < best) {
            best = v
            bestCount = c
            first = false
        }
    }
    return best, nil
}

// Range returns the maximum minus the minimum of xs.
func Range(xs []int) (int, error) {
    if len(xs) == 0 {
        return 0, ErrEmpty
    }
    lo, hi := xs[0], xs[0]
    for _, x := range xs[1:] {
        if x < lo {
            lo = x
        }
        if x > hi {
            hi = x
        }
    }
    return hi - lo, nil
}
