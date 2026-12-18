package product

import (
	"errors"
	"sort"
	"strconv"
)

var (
	ErrConfig      = errors.New("config")
	ErrInvalidSeat = errors.New("invalid seat")
	ErrUnavailable = errors.New("unavailable")
	ErrUnknownHold = errors.New("unknown hold")
	ErrExpired     = errors.New("expired")
)

// pos is a 0-based seat position.
type pos struct {
	r, c int
}

// cell is the state of one seat.
type cell struct {
	sold   bool
	holdID string
}

type hold struct {
	id    string
	seats []pos
	end   int64
}

// Theater holds the seat map and the reservations.
type Theater struct {
	rows        int
	seatsPerRow int
	grid        [][]cell
	holds       map[string]*hold
	nextHold    int
}

// NewTheater creates a theater with rows (1-26) and seatsPerRow (1-99).
func NewTheater(rows, seatsPerRow int) (*Theater, error) {
	if rows < 1 || rows > 26 || seatsPerRow < 1 || seatsPerRow > 99 {
		return nil, ErrConfig
	}
	grid := make([][]cell, rows)
	for i := range grid {
		grid[i] = make([]cell, seatsPerRow)
	}
	return &Theater{
		rows:        rows,
		seatsPerRow: seatsPerRow,
		grid:        grid,
		holds:       make(map[string]*hold),
	}, nil
}

func (t *Theater) parseSeat(name string) (pos, error) {
	if len(name) < 2 {
		return pos{}, ErrInvalidSeat
	}
	letter := name[0]
	if letter < 'A' || letter > 'Z' {
		return pos{}, ErrInvalidSeat
	}
	digits := name[1:]
	if len(digits) > 3 || digits[0] == '0' {
		return pos{}, ErrInvalidSeat
	}
	for i := 0; i < len(digits); i++ {
		if digits[i] < '0' || digits[i] > '9' {
			return pos{}, ErrInvalidSeat
		}
	}
	n, err := strconv.Atoi(digits)
	if err != nil || n < 1 || n > t.seatsPerRow {
		return pos{}, ErrInvalidSeat
	}
	r := int(letter - 'A')
	if r >= t.rows {
		return pos{}, ErrInvalidSeat
	}
	return pos{r: r, c: n - 1}, nil
}

func seatName(p pos) string {
	return string(rune('A'+p.r)) + strconv.Itoa(p.c+1)
}

// activeHold reports whether the hold with the given id exists and is active at now.
func (t *Theater) activeHold(id string, now int64) bool {
	if id == "" {
		return false
	}
	h, ok := t.holds[id]
	return ok && now < h.end
}

func (t *Theater) free(p pos, now int64) bool {
	c := t.grid[p.r][p.c]
	return !c.sold && !t.activeHold(c.holdID, now)
}

// clearHold removes the hold's marks from its seats (only where still pointing at it).
func (t *Theater) clearHold(h *hold) {
	for _, p := range h.seats {
		if t.grid[p.r][p.c].holdID == h.id {
			t.grid[p.r][p.c].holdID = ""
		}
	}
}

// Hold reserves the seats until now+ttl (exclusive).
func (t *Theater) Hold(seats []string, now, ttl int64) (string, error) {
	if len(seats) == 0 || ttl <= 0 {
		return "", ErrInvalidSeat
	}
	ps := make([]pos, 0, len(seats))
	seen := make(map[pos]bool, len(seats))
	for _, s := range seats {
		p, err := t.parseSeat(s)
		if err != nil {
			return "", err
		}
		if seen[p] {
			return "", ErrInvalidSeat
		}
		seen[p] = true
		ps = append(ps, p)
	}
	for _, p := range ps {
		if !t.free(p, now) {
			return "", ErrUnavailable
		}
	}
	t.nextHold++
	id := "H" + strconv.Itoa(t.nextHold)
	for _, p := range ps {
		t.grid[p.r][p.c].holdID = id
	}
	t.holds[id] = &hold{id: id, seats: ps, end: now + ttl}
	return id, nil
}

// Confirm turns an active hold into sold seats.
func (t *Theater) Confirm(holdID string, now int64) error {
	h, ok := t.holds[holdID]
	if !ok {
		return ErrUnknownHold
	}
	if now >= h.end {
		t.clearHold(h)
		delete(t.holds, holdID)
		return ErrExpired
	}
	for _, p := range h.seats {
		t.grid[p.r][p.c].sold = true
		t.grid[p.r][p.c].holdID = ""
	}
	delete(t.holds, holdID)
	return nil
}

// Release cancels a hold.
func (t *Theater) Release(holdID string) error {
	h, ok := t.holds[holdID]
	if !ok {
		return ErrUnknownHold
	}
	t.clearHold(h)
	delete(t.holds, holdID)
	return nil
}

// Status returns "free", "held" or "sold" for a seat at time now.
func (t *Theater) Status(seat string, now int64) (string, error) {
	p, err := t.parseSeat(seat)
	if err != nil {
		return "", err
	}
	c := t.grid[p.r][p.c]
	switch {
	case c.sold:
		return "sold", nil
	case t.activeHold(c.holdID, now):
		return "held", nil
	default:
		return "free", nil
	}
}

// BestAvailable suggests n adjacent free seats in one row without holding them.
func (t *Theater) BestAvailable(n int, now int64) ([]string, error) {
	if n < 1 {
		return nil, ErrInvalidSeat
	}
	S := t.seatsPerRow
	if n > S {
		return nil, ErrUnavailable
	}
	rowOrder := make([]int, t.rows)
	for i := range rowOrder {
		rowOrder[i] = i
	}
	abs := func(x int) int {
		if x < 0 {
			return -x
		}
		return x
	}
	sort.SliceStable(rowOrder, func(a, b int) bool {
		return abs(2*rowOrder[a]-(t.rows-1)) < abs(2*rowOrder[b]-(t.rows-1))
	})
	for _, r := range rowOrder {
		bestS := -1
		bestScore := 0
		for s := 0; s+n <= S; s++ {
			ok := true
			for k := 0; k < n; k++ {
				if !t.free(pos{r: r, c: s + k}, now) {
					ok = false
					break
				}
			}
			if !ok {
				continue
			}
			score := abs(2*s + n - 1 - (S - 1))
			if bestS < 0 || score < bestScore {
				bestS = s
				bestScore = score
			}
		}
		if bestS >= 0 {
			res := make([]string, n)
			for k := 0; k < n; k++ {
				res[k] = seatName(pos{r: r, c: bestS + k})
			}
			return res, nil
		}
	}
	return nil, ErrUnavailable
}
