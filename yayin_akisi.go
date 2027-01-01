package product

import (
	"errors"
	"sort"
)

// ErrOverlap is returned when a program would overlap another program,
// including programs that a live overrun would push into a fixed-time program.
var ErrOverlap = errors.New("programs overlap")

// ErrNotFound is returned when a named program does not exist.
var ErrNotFound = errors.New("program not found")

// ErrInvalid is returned for invalid program durations or overrun amounts.
var ErrInvalid = errors.New("invalid program")

// Program is a single broadcast item. It occupies the minutes [Start, Start+Duration).
// The end minute is not part of the program, so touching programs do not overlap.
type Program struct {
	Name     string
	Start    int
	Duration int
	Fixed    bool
}

// Schedule is a broadcast schedule. The zero value is an empty, usable schedule.
type Schedule struct {
	progs []Program // kept sorted by Start
}

func (p Program) end() int {
	return p.Start + p.Duration
}

func programsOverlap(a, b Program) bool {
	if a.Start == b.Start {
		return true
	}
	return a.Start < b.end() && b.Start < a.end()
}

// Add inserts p into the schedule. It returns ErrOverlap if p overlaps an
// existing program, and leaves the schedule unchanged in that case.
func (s *Schedule) Add(p Program) error {
	if p.Duration <= 0 {
		return ErrInvalid
	}
	for _, q := range s.progs {
		if programsOverlap(p, q) {
			return ErrOverlap
		}
	}
	next := make([]Program, 0, len(s.progs)+1)
	next = append(next, s.progs...)
	next = append(next, p)
	sort.SliceStable(next, func(i, j int) bool {
		return next[i].Start < next[j].Start
	})
	s.progs = next
	return nil
}

// Overrun extends the named program by extra minutes. Following non-fixed
// programs that would be overlapped are shifted later by the amount needed.
// If a shifted program would collide with a fixed-time program, Overrun returns
// ErrOverlap and the schedule is left unchanged.
func (s *Schedule) Overrun(name string, extra int) error {
	if extra < 0 {
		return ErrInvalid
	}
	idx := -1
	for i, q := range s.progs {
		if q.Name == name {
			idx = i
			break
		}
	}
	if idx < 0 {
		return ErrNotFound
	}
	if extra == 0 {
		return nil
	}

	work := make([]Program, len(s.progs))
	copy(work, s.progs)
	work[idx].Duration += extra
	prevEnd := work[idx].end()

	for j := idx + 1; j < len(work); j++ {
		q := &work[j]
		if q.Start >= prevEnd {
			break
		}
		if q.Fixed {
			return ErrOverlap
		}
		q.Start = prevEnd
		prevEnd = q.end()
	}

	s.progs = work
	return nil
}

// Programs returns a copy of all programs sorted by start time.
func (s *Schedule) Programs() []Program {
	out := make([]Program, len(s.progs))
	copy(out, s.progs)
	sort.SliceStable(out, func(i, j int) bool {
		return out[i].Start < out[j].Start
	})
	return out
}
