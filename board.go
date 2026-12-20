package product

import "errors"

// ErrInvalidDirection is returned by Move for an unknown direction.
var ErrInvalidDirection = errors.New("invalid direction")

// Direction is a slide direction on the board.
type Direction int

const (
	Up Direction = iota
	Down
	Left
	Right
)

// Random is the source of randomness used by Spawn.
type Random interface {
	Intn(n int) int
}

// Board is a 4x4 2048 board. A zero value is an empty board.
type Board struct {
	Cells [4][4]int
}

// lineIndexes returns, for each of the four lines in the given direction,
// the cell coordinates ordered from the side the tiles slide toward.
func lineIndexes(dir Direction) ([4][4][2]int, bool) {
	var res [4][4][2]int
	switch dir {
	case Left:
		for r := 0; r < 4; r++ {
			for k := 0; k < 4; k++ {
				res[r][k] = [2]int{r, k}
			}
		}
	case Right:
		for r := 0; r < 4; r++ {
			for k := 0; k < 4; k++ {
				res[r][k] = [2]int{r, 3 - k}
			}
		}
	case Up:
		for c := 0; c < 4; c++ {
			for k := 0; k < 4; k++ {
				res[c][k] = [2]int{k, c}
			}
		}
	case Down:
		for c := 0; c < 4; c++ {
			for k := 0; k < 4; k++ {
				res[c][k] = [2]int{3 - k, c}
			}
		}
	default:
		return res, false
	}
	return res, true
}

// slideLine compacts and merges one line toward index 0. Each tile merges at
// most once per move.
func slideLine(in [4]int) ([4]int, int) {
	var list []int
	for _, v := range in {
		if v != 0 {
			list = append(list, v)
		}
	}
	var out [4]int
	gain := 0
	n := 0
	for i := 0; i < len(list); {
		if i+1 < len(list) && list[i] == list[i+1] {
			merged := list[i] * 2
			out[n] = merged
			gain += merged
			i += 2
		} else {
			out[n] = list[i]
			i++
		}
		n++
	}
	return out, gain
}

// Move slides and merges the board in the given direction. It returns whether
// the board changed, the score gained, and an error for an invalid direction
// (in which case the board is left unchanged).
func (b *Board) Move(dir Direction) (bool, int, error) {
	idx, ok := lineIndexes(dir)
	if !ok {
		return false, 0, ErrInvalidDirection
	}
	next := b.Cells
	totalGain := 0
	for l := 0; l < 4; l++ {
		var in [4]int
		for k := 0; k < 4; k++ {
			p := idx[l][k]
			in[k] = b.Cells[p[0]][p[1]]
		}
		out, gain := slideLine(in)
		totalGain += gain
		for k := 0; k < 4; k++ {
			p := idx[l][k]
			next[p[0]][p[1]] = out[k]
		}
	}
	moved := next != b.Cells
	if moved {
		b.Cells = next
	}
	return moved, totalGain, nil
}

// Spawn places a new tile (2 with probability 9/10, otherwise 4) in a random
// empty cell. The position is chosen with Intn(number of empty cells) over the
// empty cells in row-major order; the value is chosen with Intn(10). It returns
// false and does not use rnd when the board is full.
func (b *Board) Spawn(rnd Random) bool {
	type pos struct{ r, c int }
	var empty []pos
	for r := 0; r < 4; r++ {
		for c := 0; c < 4; c++ {
			if b.Cells[r][c] == 0 {
				empty = append(empty, pos{r, c})
			}
		}
	}
	if len(empty) == 0 {
		return false
	}
	i := rnd.Intn(len(empty))
	if i < 0 {
		i = 0
	}
	if i >= len(empty) {
		i = len(empty) - 1
	}
	value := 2
	if rnd.Intn(10) == 0 {
		value = 4
	}
	b.Cells[empty[i].r][empty[i].c] = value
	return true
}

// Over reports whether the board is full and has no equal adjacent tiles.
func (b *Board) Over() bool {
	for r := 0; r < 4; r++ {
		for c := 0; c < 4; c++ {
			v := b.Cells[r][c]
			if v == 0 {
				return false
			}
			if c+1 < 4 && b.Cells[r][c+1] == v {
				return false
			}
			if r+1 < 4 && b.Cells[r+1][c] == v {
				return false
			}
		}
	}
	return true
}
