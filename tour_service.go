package product

import (
	"errors"
	"strings"
)

// ErrTourNotFound is returned when a tour id does not exist.
var ErrTourNotFound = errors.New("tour not found")

// ErrTourRule is returned when a tour business rule is violated.
var ErrTourRule = errors.New("tour rule violated")

// TourInfo describes a tour and its attendees.
type TourInfo struct {
	Name      string
	Capacity  int
	Remaining int
	Attendees []string
}

type tour struct {
	name      string
	capacity  int
	attendees []string
}

// TourService keeps tours and their bookings in memory.
type TourService struct {
	tours  map[int]*tour
	nextID int
}

// NewTourService returns an empty tour service.
func NewTourService() *TourService {
	return &TourService{tours: make(map[int]*tour), nextID: 1}
}

// Create registers a new tour and returns its id.
func (s *TourService) Create(name string, capacity int) (int, error) {
	if strings.TrimSpace(name) == "" || capacity < 1 {
		return 0, ErrTourRule
	}
	if s.tours == nil {
		s.tours = make(map[int]*tour)
	}
	if s.nextID < 1 {
		s.nextID = 1
	}
	id := s.nextID
	s.nextID++
	s.tours[id] = &tour{name: name, capacity: capacity}
	return id, nil
}

func (s *TourService) get(id int) (*tour, error) {
	t, ok := s.tours[id]
	if !ok {
		return nil, ErrTourNotFound
	}
	return t, nil
}

// Rename changes the name of an existing tour. Existence is checked first,
// then the new name must not be empty or whitespace-only.
func (s *TourService) Rename(id int, name string) error {
	t, err := s.get(id)
	if err != nil {
		return err
	}
	if strings.TrimSpace(name) == "" {
		return ErrTourRule
	}
	t.name = name
	return nil
}

// Book registers a person on a tour.
func (s *TourService) Book(id int, person string) error {
	t, err := s.get(id)
	if err != nil {
		return err
	}
	if strings.TrimSpace(person) == "" {
		return ErrTourRule
	}
	if len(t.attendees) >= t.capacity {
		return ErrTourRule
	}
	for _, a := range t.attendees {
		if a == person {
			return ErrTourRule
		}
	}
	t.attendees = append(t.attendees, person)
	return nil
}

// BookGroup registers all people or none of them. Every name must be non-blank,
// no name may repeat within the group or already be registered, and the group
// must fit in the remaining seats. Nothing changes if any check fails.
func (s *TourService) BookGroup(id int, people []string) error {
	t, err := s.get(id)
	if err != nil {
		return err
	}
	seen := make(map[string]bool, len(people))
	for _, p := range people {
		if strings.TrimSpace(p) == "" {
			return ErrTourRule
		}
		if seen[p] {
			return ErrTourRule
		}
		seen[p] = true
		for _, a := range t.attendees {
			if a == p {
				return ErrTourRule
			}
		}
	}
	if len(people) > t.capacity-len(t.attendees) {
		return ErrTourRule
	}
	t.attendees = append(t.attendees, people...)
	return nil
}

// Cancel removes a registered person from a tour, keeping the order of the others.
func (s *TourService) Cancel(id int, person string) error {
	t, err := s.get(id)
	if err != nil {
		return err
	}
	idx := -1
	for i, a := range t.attendees {
		if a == person {
			idx = i
			break
		}
	}
	if idx < 0 {
		return ErrTourRule
	}
	remaining := make([]string, 0, len(t.attendees)-1)
	remaining = append(remaining, t.attendees[:idx]...)
	remaining = append(remaining, t.attendees[idx+1:]...)
	t.attendees = remaining
	return nil
}

// CancelGroup removes all named people or none of them. Every name must be
// registered and no name may repeat within the group.
func (s *TourService) CancelGroup(id int, people []string) error {
	t, err := s.get(id)
	if err != nil {
		return err
	}
	remove := make(map[int]bool, len(people))
	named := make(map[string]bool, len(people))
	for _, p := range people {
		if named[p] {
			return ErrTourRule
		}
		named[p] = true
		idx := -1
		for i, a := range t.attendees {
			if a == p {
				idx = i
				break
			}
		}
		if idx < 0 {
			return ErrTourRule
		}
		remove[idx] = true
	}
	kept := make([]string, 0, len(t.attendees)-len(people))
	for i, a := range t.attendees {
		if !remove[i] {
			kept = append(kept, a)
		}
	}
	t.attendees = kept
	return nil
}

// Info returns the details of a tour.
func (s *TourService) Info(id int) (TourInfo, error) {
	t, err := s.get(id)
	if err != nil {
		return TourInfo{}, err
	}
	attendees := make([]string, len(t.attendees))
	copy(attendees, t.attendees)
	return TourInfo{
		Name:      t.name,
		Capacity:  t.capacity,
		Remaining: t.capacity - len(t.attendees),
		Attendees: attendees,
	}, nil
}
