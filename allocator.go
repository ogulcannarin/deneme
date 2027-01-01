package product

import "errors"

// ErrInvalidHandle is returned for unknown or already freed handles.
var ErrInvalidHandle = errors.New("invalid handle")

// ErrNoSpace is returned when the request cannot be satisfied even after compaction.
var ErrNoSpace = errors.New("no space")

// ErrInvalidSize is returned for a non-positive allocation size.
var ErrInvalidSize = errors.New("invalid size")

// Handle identifies a live allocation. Handles stay valid across compaction.
type Handle int

type segment struct {
	h    Handle
	off  int
	size int
}

// Allocator manages a fixed-size region. Live segments are kept sorted by offset.
type Allocator struct {
	capacity int
	segs     []*segment
	byHandle map[Handle]*segment
	next     Handle
}

// New creates an allocator over a region of the given capacity.
func New(capacity int) *Allocator {
	if capacity < 0 {
		capacity = 0
	}
	return &Allocator{
		capacity: capacity,
		byHandle: make(map[Handle]*segment),
		next:     1,
	}
}

// gaps calls fn for each free gap as (start, length) in offset order.
func (a *Allocator) gaps(fn func(start, length int) bool) {
	prev := 0
	for _, s := range a.segs {
		if s.off-prev > 0 {
			if !fn(prev, s.off-prev) {
				return
			}
		}
		prev = s.off + s.size
	}
	if a.capacity-prev > 0 {
		fn(prev, a.capacity-prev)
	}
}

// LargestFree returns the size of the largest contiguous free block.
func (a *Allocator) LargestFree() int {
	best := 0
	a.gaps(func(_, length int) bool {
		if length > best {
			best = length
		}
		return true
	})
	return best
}

func (a *Allocator) totalFree() int {
	used := 0
	for _, s := range a.segs {
		used += s.size
	}
	return a.capacity - used
}

// findGap returns the start offset of the first gap able to hold size, or -1.
func (a *Allocator) findGap(size int) int {
	found := -1
	a.gaps(func(start, length int) bool {
		if length >= size {
			found = start
			return false
		}
		return true
	})
	return found
}

// compact shifts all live segments toward offset zero, preserving their order.
func (a *Allocator) compact() {
	run := 0
	for _, s := range a.segs {
		s.off = run
		run += s.size
	}
}

// Alloc reserves a block of the given size and returns its handle.
// If the free space is fragmented, occupied blocks are shifted to make room.
func (a *Allocator) Alloc(size int) (Handle, error) {
	if size <= 0 {
		return 0, ErrInvalidSize
	}
	if size > a.capacity || a.totalFree() < size {
		return 0, ErrNoSpace
	}
	start := a.findGap(size)
	if start < 0 {
		a.compact()
		start = a.findGap(size)
		if start < 0 {
			return 0, ErrNoSpace
		}
	}
	s := &segment{h: a.next, off: start, size: size}
	a.next++

	// insert keeping segs sorted by offset
	idx := len(a.segs)
	for i, o := range a.segs {
		if o.off > start {
			idx = i
			break
		}
	}
	a.segs = append(a.segs, nil)
	copy(a.segs[idx+1:], a.segs[idx:])
	a.segs[idx] = s
	a.byHandle[s.h] = s
	return s.h, nil
}

// Free releases the block identified by h.
func (a *Allocator) Free(h Handle) error {
	s, ok := a.byHandle[h]
	if !ok {
		return ErrInvalidHandle
	}
	delete(a.byHandle, h)
	for i, o := range a.segs {
		if o == s {
			a.segs = append(a.segs[:i], a.segs[i+1:]...)
			break
		}
	}
	return nil
}

// Offset returns the current offset of the live block identified by h.
func (a *Allocator) Offset(h Handle) (int, error) {
	s, ok := a.byHandle[h]
	if !ok {
		return 0, ErrInvalidHandle
	}
	return s.off, nil
}
