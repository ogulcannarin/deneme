package product

import (
    "errors"
    "math"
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

// Mode returns the most frequent value in xs. On a tie, the value that appears
// first in the input wins.
func Mode(xs []int) (int, error) {
    if len(xs) == 0 {
        return 0, ErrEmpty
    }
    counts := make(map[int]int, len(xs))
    for _, x := range xs {
        counts[x]++
    }
    // Scan the input in order; the first value reaching the maximal count
    // is the one whose first occurrence is earliest among the tied values.
    best := xs[0]
    bestCount := 0
    for _, x := range xs {
        if counts[x] > bestCount {
            best = x
            bestCount = counts[x]
        }
    }
    return best, nil
}

// Mean returns the arithmetic mean of xs.
func Mean(xs []float64) (float64, error) {
    if len(xs) == 0 {
        return 0, ErrEmpty
    }
    sum := 0.0
    for _, x := range xs {
        sum += x
    }
    return sum / float64(len(xs)), nil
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

// Percentile returns the nearest-rank p-th percentile of xs: the smallest
// value such that at least p percent of the values are at or below it. The
// result is always one of the input values. The input slice is not modified.
// An empty input returns ErrEmpty. The rank is clamped to the valid range.
func Percentile(xs []float64, p float64) (float64, error) {
    if len(xs) == 0 {
        return 0, ErrEmpty
    }
    sorted := make([]float64, len(xs))
    copy(sorted, xs)
    sort.Float64s(sorted)
    n := len(sorted)
    // Multiply before dividing so boundary ranks such as p=25, n=4 are exact.
    rank := int(math.Ceil(p * float64(n) / 100))
    if rank < 1 {
        rank = 1
    }
    if rank > n {
        rank = n
    }
    return sorted[rank-1], nil
}
