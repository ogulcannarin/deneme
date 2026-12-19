package product

import "errors"

// ErrRange is returned when an index or index range is outside the series or is inverted.
var ErrRange = errors.New("level_series: index range out of bounds")

// Series holds level measurements indexed from 0 and supports inclusive range
// add, range minimum (with smallest index), range sum and first-below queries.
// It is backed by a lazy segment tree, so each operation runs in O(log n).
type Series struct {
	n   int
	mn  []int
	idx []int
	sum []int
	lz  []int
}

// NewSeries creates a series holding a copy of values.
func NewSeries(values []int) *Series {
	s := &Series{n: len(values)}
	if s.n > 0 {
		size := 4 * s.n
		s.mn = make([]int, size)
		s.idx = make([]int, size)
		s.sum = make([]int, size)
		s.lz = make([]int, size)
		vals := make([]int, len(values))
		copy(vals, values)
		s.build(1, 0, s.n-1, vals)
	}
	return s
}

// Len returns the number of measurements in the series.
func (s *Series) Len() int {
	return s.n
}

// Add adds delta to every measurement in the inclusive range [from, to].
func (s *Series) Add(from, to, delta int) error {
	if !s.validRange(from, to) {
		return ErrRange
	}
	s.update(1, 0, s.n-1, from, to, delta)
	return nil
}

// Min returns the smallest value in [from, to] and the smallest index where it occurs.
func (s *Series) Min(from, to int) (value, index int, err error) {
	if !s.validRange(from, to) {
		return 0, 0, ErrRange
	}
	v, i, _ := s.qmin(1, 0, s.n-1, from, to)
	return v, i, nil
}

// Sum returns the sum of the values in the inclusive range [from, to].
func (s *Series) Sum(from, to int) (int, error) {
	if !s.validRange(from, to) {
		return 0, ErrRange
	}
	return s.qsum(1, 0, s.n-1, from, to), nil
}

// FirstBelow returns the index of the first measurement at or after from whose
// value is strictly less than limit, or -1 if there is none.
func (s *Series) FirstBelow(from, limit int) (int, error) {
	if from < 0 || from >= s.n {
		return 0, ErrRange
	}
	return s.first(1, 0, s.n-1, from, limit), nil
}

func (s *Series) validRange(from, to int) bool {
	return s.n > 0 && from >= 0 && from <= to && to < s.n
}

func (s *Series) build(node, l, r int, vals []int) {
	if l == r {
		s.mn[node] = vals[l]
		s.idx[node] = l
		s.sum[node] = vals[l]
		return
	}
	m := (l + r) / 2
	s.build(2*node, l, m, vals)
	s.build(2*node+1, m+1, r, vals)
	s.pull(node)
}

func (s *Series) pull(node int) {
	L := 2 * node
	R := L + 1
	s.sum[node] = s.sum[L] + s.sum[R]
	if s.mn[L] <= s.mn[R] {
		s.mn[node] = s.mn[L]
		s.idx[node] = s.idx[L]
	} else {
		s.mn[node] = s.mn[R]
		s.idx[node] = s.idx[R]
	}
}

func (s *Series) applyAdd(node, l, r, v int) {
	s.mn[node] += v
	s.sum[node] += v * (r - l + 1)
	s.lz[node] += v
}

func (s *Series) push(node, l, r int) {
	if s.lz[node] != 0 {
		m := (l + r) / 2
		s.applyAdd(2*node, l, m, s.lz[node])
		s.applyAdd(2*node+1, m+1, r, s.lz[node])
		s.lz[node] = 0
	}
}

func (s *Series) update(node, l, r, ql, qr, v int) {
	if qr < l || r < ql {
		return
	}
	if ql <= l && r <= qr {
		s.applyAdd(node, l, r, v)
		return
	}
	s.push(node, l, r)
	m := (l + r) / 2
	s.update(2*node, l, m, ql, qr, v)
	s.update(2*node+1, m+1, r, ql, qr, v)
	s.pull(node)
}

func (s *Series) qsum(node, l, r, ql, qr int) int {
	if qr < l || r < ql {
		return 0
	}
	if ql <= l && r <= qr {
		return s.sum[node]
	}
	s.push(node, l, r)
	m := (l + r) / 2
	return s.qsum(2*node, l, m, ql, qr) + s.qsum(2*node+1, m+1, r, ql, qr)
}

func (s *Series) qmin(node, l, r, ql, qr int) (int, int, bool) {
	if qr < l || r < ql {
		return 0, 0, false
	}
	if ql <= l && r <= qr {
		return s.mn[node], s.idx[node], true
	}
	s.push(node, l, r)
	m := (l + r) / 2
	lv, li, lok := s.qmin(2*node, l, m, ql, qr)
	rv, ri, rok := s.qmin(2*node+1, m+1, r, ql, qr)
	if !lok {
		return rv, ri, rok
	}
	if !rok {
		return lv, li, lok
	}
	if lv <= rv {
		return lv, li, true
	}
	return rv, ri, true
}

func (s *Series) first(node, l, r, from, limit int) int {
	if r < from || s.mn[node] >= limit {
		return -1
	}
	if l == r {
		return l
	}
	s.push(node, l, r)
	m := (l + r) / 2
	res := s.first(2*node, l, m, from, limit)
	if res != -1 {
		return res
	}
	return s.first(2*node+1, m+1, r, from, limit)
}
