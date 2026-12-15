package product

import (
	"errors"
	"sort"
)

// ErrEmpty is returned when an operation receives an empty input slice.
var ErrEmpty = errors.New("empty input")

// Median returns the middle value of xs. For an even number of elements it
// returns the average of the two middle values. The input slice is not modified.
func Median(xs []float64) (float64, error) {
	if len(xs) == 0 {
		return 0, ErrEmpty
	}
	cp := make([]float64, len(xs))
	copy(cp, xs)
	sort.Float64s(cp)
	n := len(cp)
	if n%2 == 1 {
		return cp[n/2], nil
	}
	return (cp[n/2-1] + cp[n/2]) / 2, nil
}

// Mode returns the most frequent value in xs. On a tie the smallest value wins.
func Mode(xs []int) (int, error) {
	if len(xs) == 0 {
		return 0, ErrEmpty
	}
	counts := make(map[int]int, len(xs))
	for _, x := range xs {
		counts[x]++
	}
	best := 0
	bestCount := -1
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
	min, max := xs[0], xs[0]
	for _, x := range xs[1:] {
		if x < min {
			min = x
		}
		if x > max {
			max = x
		}
	}
	return max - min, nil
}
