package product

import (
	"errors"
	"sort"
)

// ErrEmpty is returned when a function receives an empty input slice.
var ErrEmpty = errors.New("empty input")

// Median returns the median of xs. For an even number of elements it returns
// the mean of the two middle values. The input slice is not modified.
func Median(xs []float64) (float64, error) {
	if len(xs) == 0 {
		return 0, ErrEmpty
	}
	s := make([]float64, len(xs))
	copy(s, xs)
	sort.Float64s(s)
	n := len(s)
	if n%2 == 1 {
		return s[n/2], nil
	}
	return (s[n/2-1] + s[n/2]) / 2, nil
}

// Mode returns the most frequently occurring value in xs. On a tie the
// smallest of the tied values is returned.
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

// Range returns the largest value minus the smallest value in xs.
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
