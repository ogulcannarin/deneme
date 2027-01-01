package product

import (
	"errors"
	"sort"
	"strconv"
	"strings"
)

var (
	// ErrOutlayNotFound is returned when an ID is not in the repository.
	ErrOutlayNotFound = errors.New("outlay not found")
	// ErrDuplicateOutlay is returned when adding an ID that already exists.
	ErrDuplicateOutlay = errors.New("duplicate outlay")
	// ErrBadCSV is returned when CSV text cannot be read back.
	ErrBadCSV = errors.New("bad csv")
)

const csvHeader = "id,day,category,cents,note"

// OutlayRepo is an in-memory store of outlays keyed by ID.
type OutlayRepo struct {
	items map[int]Outlay
}

// NewOutlayRepo returns an empty repository.
func NewOutlayRepo() *OutlayRepo {
	return &OutlayRepo{items: make(map[int]Outlay)}
}

// Add stores an outlay; duplicate IDs are rejected.
func (r *OutlayRepo) Add(o Outlay) error {
	if r.items == nil {
		r.items = make(map[int]Outlay)
	}
	if _, ok := r.items[o.ID]; ok {
		return ErrDuplicateOutlay
	}
	r.items[o.ID] = o
	return nil
}

// Remove deletes the outlay with the given ID.
func (r *OutlayRepo) Remove(id int) error {
	if _, ok := r.items[id]; !ok {
		return ErrOutlayNotFound
	}
	delete(r.items, id)
	return nil
}

// All returns outlays sorted by Day, then ID.
func (r *OutlayRepo) All() []Outlay {
	out := make([]Outlay, 0, len(r.items))
	for _, o := range r.items {
		out = append(out, o)
	}
	sort.Slice(out, func(i, j int) bool {
		if out[i].Day != out[j].Day {
			return out[i].Day < out[j].Day
		}
		return out[i].ID < out[j].ID
	})
	return out
}

// byID returns outlays sorted by ID.
func (r *OutlayRepo) byID() []Outlay {
	out := make([]Outlay, 0, len(r.items))
	for _, o := range r.items {
		out = append(out, o)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].ID < out[j].ID })
	return out
}

// maxID returns the largest ID in the repository, or 0 when empty.
func (r *OutlayRepo) maxID() int {
	max := 0
	for id := range r.items {
		if id > max {
			max = id
		}
	}
	return max
}

// ToCSV renders the header and one line per outlay in ID order, without a trailing newline.
func (r *OutlayRepo) ToCSV() string {
	lines := []string{csvHeader}
	for _, o := range r.byID() {
		lines = append(lines, strconv.Itoa(o.ID)+","+o.Day+","+o.Category+","+strconv.Itoa(o.Cents)+","+o.Note)
	}
	return strings.Join(lines, "\n")
}

// FromCSV reads text produced by ToCSV back into a repository.
func FromCSV(text string) (*OutlayRepo, error) {
	lines := strings.Split(text, "\n")
	if strings.TrimSuffix(lines[0], "\r") != csvHeader {
		return nil, ErrBadCSV
	}
	repo := NewOutlayRepo()
	for _, line := range lines[1:] {
		line = strings.TrimSuffix(line, "\r")
		fields := strings.Split(line, ",")
		if len(fields) != 5 {
			return nil, ErrBadCSV
		}
		id, err := strconv.Atoi(fields[0])
		if err != nil {
			return nil, ErrBadCSV
		}
		cents, err := strconv.Atoi(fields[3])
		if err != nil {
			return nil, ErrBadCSV
		}
		o, err := NewOutlay(id, fields[1], fields[2], cents, fields[4])
		if err != nil {
			return nil, ErrBadCSV
		}
		if err := repo.Add(o); err != nil {
			return nil, ErrBadCSV
		}
	}
	return repo, nil
}
