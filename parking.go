package product

import (
	"errors"
	"sort"
)

// ErrInvalidCapacity is returned when a lot is created with a capacity below 1.
var ErrInvalidCapacity = errors.New("invalid capacity")

// ErrInvalidPlate is returned when an empty plate is given.
var ErrInvalidPlate = errors.New("invalid plate")

// ErrAlreadyInside is returned when a plate that is already inside tries to enter.
var ErrAlreadyInside = errors.New("already inside")

// ErrFull is returned when a vehicle tries to enter a full lot.
var ErrFull = errors.New("lot full")

// ErrNotInside is returned when a plate that is not inside tries to leave.
var ErrNotInside = errors.New("not inside")

// Lot is a parking lot with a fixed capacity that tracks the plates inside it.
type Lot struct {
	capacity int
	inside   map[string]struct{}
}

// NewLot creates a lot with the given capacity. Capacity must be at least 1.
func NewLot(capacity int) (*Lot, error) {
	if capacity < 1 {
		return nil, ErrInvalidCapacity
	}
	return &Lot{
		capacity: capacity,
		inside:   make(map[string]struct{}),
	}, nil
}

// Enter admits a vehicle with the given plate. On error the lot is unchanged.
func (l *Lot) Enter(plate string) error {
	if plate == "" {
		return ErrInvalidPlate
	}
	if _, ok := l.inside[plate]; ok {
		return ErrAlreadyInside
	}
	if len(l.inside) >= l.capacity {
		return ErrFull
	}
	l.inside[plate] = struct{}{}
	return nil
}

// Leave removes the vehicle with the given plate. On error the lot is unchanged.
func (l *Lot) Leave(plate string) error {
	if _, ok := l.inside[plate]; !ok {
		return ErrNotInside
	}
	delete(l.inside, plate)
	return nil
}

// Free returns the number of free spaces in the lot.
func (l *Lot) Free() int {
	return l.capacity - len(l.inside)
}

// Plates returns the plates currently inside, sorted in ascending byte order.
// It returns an empty, non-nil slice when the lot is empty.
func (l *Lot) Plates() []string {
	out := make([]string, 0, len(l.inside))
	for p := range l.inside {
		out = append(out, p)
	}
	sort.Strings(out)
	return out
}
