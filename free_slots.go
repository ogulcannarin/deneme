package product

import (
    "errors"
    "sort"
)

// Interval is a half-open range [Start, End) in minutes of the day.
type Interval struct {
    Start, End int
}

var ErrInvalidInterval = errors.New("invalid busy interval")
var ErrInvalidWindow = errors.New("invalid window or length")
var ErrNoSlot = errors.New("no free slot")

// Merge joins overlapping or touching intervals and returns them sorted by start.
// The input slice is not modified.
func Merge(intervals []Interval) []Interval {
    if len(intervals) == 0 {
        return []Interval{}
    }
    s := make([]Interval, len(intervals))
    copy(s, intervals)
    sort.Slice(s, func(i, j int) bool {
        if s[i].Start != s[j].Start {
            return s[i].Start < s[j].Start
        }
        return s[i].End < s[j].End
    })
    out := []Interval{s[0]}
    for _, iv := range s[1:] {
        last := &out[len(out)-1]
        if iv.Start <= last.End {
            if iv.End > last.End {
                last.End = iv.End
            }
        } else {
            out = append(out, iv)
        }
    }
    return out
}

func checkWindow(dayStart, dayEnd int) error {
    if dayStart >= dayEnd {
        return ErrInvalidWindow
    }
    return nil
}

func checkBusy(busy [][]Interval) error {
    for _, list := range busy {
        for _, iv := range list {
            if iv.Start >= iv.End {
                return ErrInvalidInterval
            }
        }
    }
    return nil
}

// busyMerged clips all busy intervals to the window and merges them.
func busyMerged(busy [][]Interval, dayStart, dayEnd int) []Interval {
    var all []Interval
    for _, list := range busy {
        for _, iv := range list {
            s := iv.Start
            if s < dayStart {
                s = dayStart
            }
            e := iv.End
            if e > dayEnd {
                e = dayEnd
            }
            if s < e {
                all = append(all, Interval{s, e})
            }
        }
    }
    return Merge(all)
}

// freeGaps returns every maximal free interval inside the window.
func freeGaps(busy [][]Interval, dayStart, dayEnd int) []Interval {
    merged := busyMerged(busy, dayStart, dayEnd)
    out := []Interval{}
    cur := dayStart
    for _, m := range merged {
        if m.Start > cur {
            out = append(out, Interval{cur, m.Start})
        }
        if m.End > cur {
            cur = m.End
        }
    }
    if cur < dayEnd {
        out = append(out, Interval{cur, dayEnd})
    }
    return out
}

// FreeSlots returns every maximal interval in the window, free for everyone,
// whose length is at least minLen.
func FreeSlots(busy [][]Interval, dayStart, dayEnd, minLen int) ([]Interval, error) {
    if err := checkWindow(dayStart, dayEnd); err != nil {
        return nil, err
    }
    if minLen <= 0 {
        return nil, ErrInvalidWindow
    }
    if err := checkBusy(busy); err != nil {
        return nil, err
    }
    out := []Interval{}
    for _, g := range freeGaps(busy, dayStart, dayEnd) {
        if g.End-g.Start >= minLen {
            out = append(out, g)
        }
    }
    return out, nil
}

// EarliestSlot returns the earliest interval of exactly length minutes that is free for everyone.
func EarliestSlot(busy [][]Interval, dayStart, dayEnd, length int) (Interval, error) {
    if err := checkWindow(dayStart, dayEnd); err != nil {
        return Interval{}, err
    }
    if length <= 0 {
        return Interval{}, ErrInvalidWindow
    }
    if err := checkBusy(busy); err != nil {
        return Interval{}, err
    }
    for _, g := range freeGaps(busy, dayStart, dayEnd) {
        if g.End-g.Start >= length {
            return Interval{g.Start, g.Start + length}, nil
        }
    }
    return Interval{}, ErrNoSlot
}
