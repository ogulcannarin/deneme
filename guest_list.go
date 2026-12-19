package product

import "errors"

// Sentinel errors returned by GuestList methods.
var ErrInput = errors.New("invalid input")
var ErrNoRoom = errors.New("no room")
var ErrUnknown = errors.New("unknown party")

// Party is a named group with a number of places.
type Party struct {
	Name string
	Size int
}

// GuestList tracks confirmed and waiting parties against a capacity.
// Invariant: no waiting party fits into the currently free places.
type GuestList struct {
	capacity  int
	confirmed []Party
	waiting   []Party
}

// NewGuestList creates an empty list with the given capacity (must be >= 1).
func NewGuestList(capacity int) (*GuestList, error) {
	if capacity < 1 {
		return nil, ErrInput
	}
	return &GuestList{capacity: capacity}, nil
}

// taken returns the number of places held by confirmed parties.
func (g *GuestList) taken() int {
	t := 0
	for _, p := range g.confirmed {
		t += p.Size
	}
	return t
}

// Free returns the number of unoccupied places.
func (g *GuestList) Free() int {
	return g.capacity - g.taken()
}

// nameExists reports whether the name is on either list.
func (g *GuestList) nameExists(name string) bool {
	return g.indexConfirmed(name) >= 0 || g.indexWaiting(name) >= 0
}

func (g *GuestList) indexConfirmed(name string) int {
	for i, p := range g.confirmed {
		if p.Name == name {
			return i
		}
	}
	return -1
}

func (g *GuestList) indexWaiting(name string) int {
	for i, p := range g.waiting {
		if p.Name == name {
			return i
		}
	}
	return -1
}

// Join adds a party. It is confirmed if it fits the free places, otherwise
// it is appended to the waiting list.
func (g *GuestList) Join(name string, size int) (bool, error) {
	if name == "" {
		return false, ErrInput
	}
	if g.nameExists(name) {
		return false, ErrInput
	}
	if size < 1 || size > g.capacity {
		return false, ErrInput
	}
	if size <= g.Free() {
		g.confirmed = append(g.confirmed, Party{Name: name, Size: size})
		return true, nil
	}
	g.waiting = append(g.waiting, Party{Name: name, Size: size})
	return false, nil
}

// promote makes one front-to-back pass over the waiting list, confirming
// every party that fits the places still free. It returns the promoted names.
func (g *GuestList) promote() []string {
	promoted := []string{}
	free := g.Free()
	var rest []Party
	for _, p := range g.waiting {
		if p.Size <= free {
			g.confirmed = append(g.confirmed, p)
			free -= p.Size
			promoted = append(promoted, p.Name)
		} else {
			rest = append(rest, p)
		}
	}
	g.waiting = rest
	return promoted
}

// Leave removes a party from either list. Removing a confirmed party frees
// places and may promote waiting parties.
func (g *GuestList) Leave(name string) ([]string, error) {
	if i := g.indexConfirmed(name); i >= 0 {
		g.confirmed = append(g.confirmed[:i:i], g.confirmed[i+1:]...)
		return g.promote(), nil
	}
	if i := g.indexWaiting(name); i >= 0 {
		g.waiting = append(g.waiting[:i:i], g.waiting[i+1:]...)
		return []string{}, nil
	}
	return nil, ErrUnknown
}

// Resize changes the size of a confirmed or waiting party.
func (g *GuestList) Resize(name string, size int) ([]string, error) {
	if size < 1 || size > g.capacity {
		return nil, ErrInput
	}
	if i := g.indexConfirmed(name); i >= 0 {
		delta := size - g.confirmed[i].Size
		if delta > 0 && delta > g.Free() {
			return nil, ErrNoRoom
		}
		g.confirmed[i].Size = size
		if delta < 0 {
			return g.promote(), nil
		}
		return []string{}, nil
	}
	if i := g.indexWaiting(name); i >= 0 {
		if size <= g.Free() {
			p := Party{Name: name, Size: size}
			g.waiting = append(g.waiting[:i:i], g.waiting[i+1:]...)
			g.confirmed = append(g.confirmed, p)
			return []string{name}, nil
		}
		g.waiting[i].Size = size
		return []string{}, nil
	}
	return nil, ErrUnknown
}

// SetCapacity changes the total capacity and promotes waiting parties that
// now fit.
func (g *GuestList) SetCapacity(c int) ([]string, error) {
	if c < 1 {
		return nil, ErrInput
	}
	if c < g.taken() {
		return nil, ErrNoRoom
	}
	g.capacity = c
	return g.promote(), nil
}

// Confirmed returns a copy of the confirmed parties in confirmation order.
func (g *GuestList) Confirmed() []Party {
	out := make([]Party, len(g.confirmed))
	copy(out, g.confirmed)
	return out
}

// Waiting returns a copy of the waiting parties in waiting-list order.
func (g *GuestList) Waiting() []Party {
	out := make([]Party, len(g.waiting))
	copy(out, g.waiting)
	return out
}
