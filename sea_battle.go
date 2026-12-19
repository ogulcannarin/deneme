package product

import (
	"errors"
	"strings"
)

// Sentinel errors for the sea battle board.
var (
	ErrCell      = errors.New("invalid cell name")
	ErrPlacement = errors.New("invalid placement")
	ErrPhase     = errors.New("wrong phase")
	ErrRepeat    = errors.New("repeated shot")
)

const boardSize = 10

// Shot is the result of a Fire call.
type Shot struct {
	Hit  bool
	Sunk string
	Won  bool
}

type ship struct {
	name  string
	cells [][2]int // [row, col]
	hits  int
	sunk  bool
}

// Board is the board of one player.
type Board struct {
	started bool
	won     bool
	ships   []*ship
	owner   [boardSize][boardSize]int  // ship index + 1, 0 when empty
	shot    [boardSize][boardSize]bool // cell already fired at
	mark    [boardSize][boardSize]byte // 'o' miss, 'x' hit, 0 unknown
}

// NewBoard returns an empty board in the placing phase.
func NewBoard() *Board {
	return &Board{}
}

// parseCell converts a name such as "B7" or "J10" into row and column indexes.
func parseCell(s string) (int, int, bool) {
	if len(s) < 2 || len(s) > 3 {
		return 0, 0, false
	}
	if s[0] < 'A' || s[0] > 'J' {
		return 0, 0, false
	}
	col := int(s[0] - 'A')
	rest := s[1:]
	var row int
	switch {
	case rest == "10":
		row = 9
	case len(rest) == 1 && rest[0] >= '1' && rest[0] <= '9':
		row = int(rest[0] - '1')
	default:
		return 0, 0, false
	}
	return row, col, true
}

// Place puts a ship with its top/left end at at.
func (b *Board) Place(name, at string, size int, vertical bool) error {
	if b.started {
		return ErrPhase
	}
	r, c, ok := parseCell(at)
	if !ok {
		return ErrCell
	}
	if name == "" {
		return ErrPlacement
	}
	for _, s := range b.ships {
		if s.name == name {
			return ErrPlacement
		}
	}
	if size < 1 || size > 5 {
		return ErrPlacement
	}
	dr, dc := 0, 1
	if vertical {
		dr, dc = 1, 0
	}
	cells := make([][2]int, 0, size)
	for i := 0; i < size; i++ {
		rr, cc := r+i*dr, c+i*dc
		if rr >= boardSize || cc >= boardSize {
			return ErrPlacement
		}
		cells = append(cells, [2]int{rr, cc})
	}
	// Check the 3x3 neighbourhood of every new cell for other ships.
	for _, cell := range cells {
		for nr := cell[0] - 1; nr <= cell[0]+1; nr++ {
			for nc := cell[1] - 1; nc <= cell[1]+1; nc++ {
				if nr < 0 || nc < 0 || nr >= boardSize || nc >= boardSize {
					continue
				}
				if b.owner[nr][nc] != 0 {
					return ErrPlacement
				}
			}
		}
	}
	b.ships = append(b.ships, &ship{name: name, cells: cells})
	idx := len(b.ships)
	for _, cell := range cells {
		b.owner[cell[0]][cell[1]] = idx
	}
	return nil
}

// Start ends the placing phase.
func (b *Board) Start() error {
	if b.started {
		return ErrPhase
	}
	if len(b.ships) == 0 {
		return ErrPhase
	}
	b.started = true
	return nil
}

// Fire shoots at a cell.
func (b *Board) Fire(at string) (Shot, error) {
	if !b.started || b.won {
		return Shot{}, ErrPhase
	}
	r, c, ok := parseCell(at)
	if !ok {
		return Shot{}, ErrCell
	}
	if b.shot[r][c] {
		return Shot{}, ErrRepeat
	}
	b.shot[r][c] = true
	idx := b.owner[r][c]
	if idx == 0 {
		b.mark[r][c] = 'o'
		return Shot{}, nil
	}
	b.mark[r][c] = 'x'
	s := b.ships[idx-1]
	s.hits++
	res := Shot{Hit: true}
	if s.hits == len(s.cells) {
		s.sunk = true
		res.Sunk = s.name
	}
	all := true
	for _, sh := range b.ships {
		if !sh.sunk {
			all = false
			break
		}
	}
	if all {
		b.won = true
		res.Won = true
	}
	return res, nil
}

// Afloat returns the names of ships not yet sunk, in placing order.
func (b *Board) Afloat() []string {
	out := []string{}
	for _, s := range b.ships {
		if !s.sunk {
			out = append(out, s.name)
		}
	}
	return out
}

// Render shows the board as the opponent sees it.
func (b *Board) Render() string {
	var sb strings.Builder
	for r := 0; r < boardSize; r++ {
		if r > 0 {
			sb.WriteByte('\n')
		}
		for c := 0; c < boardSize; c++ {
			ch := byte('.')
			if idx := b.owner[r][c]; idx != 0 && b.ships[idx-1].sunk {
				ch = '#'
			} else if b.mark[r][c] != 0 {
				ch = b.mark[r][c]
			}
			sb.WriteByte(ch)
		}
	}
	return sb.String()
}
