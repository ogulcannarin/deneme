package product

import (
	"errors"
	"strings"
	"unicode"
)

// Grid is a 9x9 Sudoku board; 0 marks an empty cell.
type Grid [9][9]int

var ErrFormat = errors.New("sudoku: invalid format")
var ErrUnsolvable = errors.New("sudoku: unsolvable puzzle")
var ErrMultiple = errors.New("sudoku: multiple solutions")

// Parse reads 81 cells row by row; whitespace is ignored, '.' and '0' mean empty.
func Parse(s string) (Grid, error) {
	var g Grid
	n := 0
	for _, r := range s {
		if unicode.IsSpace(r) {
			continue
		}
		if n >= 81 {
			return Grid{}, ErrFormat
		}
		var v int
		switch {
		case r >= '1' && r <= '9':
			v = int(r - '0')
		case r == '.' || r == '0':
			v = 0
		default:
			return Grid{}, ErrFormat
		}
		g[n/9][n%9] = v
		n++
	}
	if n != 81 {
		return Grid{}, ErrFormat
	}
	return g, nil
}

// String renders 9 rows of 9 characters, '.' for empty cells, no trailing newline.
func (g Grid) String() string {
	var b strings.Builder
	for r := 0; r < 9; r++ {
		if r > 0 {
			b.WriteByte('\n')
		}
		for c := 0; c < 9; c++ {
			v := g[r][c]
			if v == 0 {
				b.WriteByte('.')
			} else {
				b.WriteByte(byte('0' + v))
			}
		}
	}
	return b.String()
}

// Valid reports whether filled cells contain no repeated digit in any row, column or box
// and every cell holds a value in 0..9.
func (g Grid) Valid() bool {
	var rows, cols, boxes [9]uint16
	for r := 0; r < 9; r++ {
		for c := 0; c < 9; c++ {
			v := g[r][c]
			if v < 0 || v > 9 {
				return false
			}
			if v == 0 {
				continue
			}
			bit := uint16(1) << uint(v)
			b := (r/3)*3 + c/3
			if rows[r]&bit != 0 || cols[c]&bit != 0 || boxes[b]&bit != 0 {
				return false
			}
			rows[r] |= bit
			cols[c] |= bit
			boxes[b] |= bit
		}
	}
	return true
}

// Candidates returns the digits 1..9 (ascending) that may be written into the cell.
// A filled or out-of-range cell yields an empty slice.
func Candidates(g Grid, row, col int) []int {
	res := []int{}
	if row < 0 || row > 8 || col < 0 || col > 8 {
		return res
	}
	if g[row][col] != 0 {
		return res
	}
	var rowMask, colMask, boxMask uint16
	for i := 0; i < 9; i++ {
		if v := g[row][i]; v != 0 {
			rowMask |= uint16(1) << uint(v)
		}
		if v := g[i][col]; v != 0 {
			colMask |= uint16(1) << uint(v)
		}
	}
	br, bc := (row/3)*3, (col/3)*3
	for r := br; r < br+3; r++ {
		for c := bc; c < bc+3; c++ {
			if v := g[r][c]; v != 0 {
				boxMask |= uint16(1) << uint(v)
			}
		}
	}
	used := rowMask | colMask | boxMask
	for d := 1; d <= 9; d++ {
		if used&(uint16(1)<<uint(d)) == 0 {
			res = append(res, d)
		}
	}
	return res
}

// Solve returns the unique solution of g. g is not modified.
// Invalid or unsolvable puzzles give ErrUnsolvable; several solutions give ErrMultiple.
// On error the returned grid is the zero Grid.
func Solve(g Grid) (Grid, error) {
	if !g.Valid() {
		return Grid{}, ErrUnsolvable
	}
	s := &solver{g: g}
	for r := 0; r < 9; r++ {
		for c := 0; c < 9; c++ {
			if v := g[r][c]; v != 0 {
				s.mark(r, c, v)
			}
		}
	}
	s.search()
	switch {
	case s.count == 0:
		return Grid{}, ErrUnsolvable
	case s.count >= 2:
		return Grid{}, ErrMultiple
	}
	return s.first, nil
}

type solver struct {
	g                 Grid
	rows, cols, boxes [9]uint16
	count             int
	first             Grid
}

func (s *solver) mark(r, c, v int) {
	bit := uint16(1) << uint(v)
	b := (r/3)*3 + c/3
	s.rows[r] |= bit
	s.cols[c] |= bit
	s.boxes[b] |= bit
	s.g[r][c] = v
}

func (s *solver) unmark(r, c, v int) {
	bit := uint16(1) << uint(v)
	b := (r/3)*3 + c/3
	s.rows[r] &^= bit
	s.cols[c] &^= bit
	s.boxes[b] &^= bit
	s.g[r][c] = 0
}

func popcount9(m uint16) int {
	n := 0
	for m != 0 {
		m &= m - 1
		n++
	}
	return n
}

// search explores solutions, stopping once two are found. It returns true to stop.
func (s *solver) search() bool {
	best := -1
	bestCount := 10
	var bestMask uint16
	for i := 0; i < 81; i++ {
		r, c := i/9, i%9
		if s.g[r][c] != 0 {
			continue
		}
		b := (r/3)*3 + c/3
		m := ^(s.rows[r] | s.cols[c] | s.boxes[b]) & 0x3FE
		n := popcount9(m)
		if n == 0 {
			return false
		}
		if n < bestCount {
			best = i
			bestCount = n
			bestMask = m
			if n == 1 {
				break
			}
		}
	}
	if best < 0 {
		s.count++
		if s.count == 1 {
			s.first = s.g
		}
		return s.count >= 2
	}
	r, c := best/9, best%9
	for d := 1; d <= 9; d++ {
		if bestMask&(uint16(1)<<uint(d)) == 0 {
			continue
		}
		s.mark(r, c, d)
		stop := s.search()
		s.unmark(r, c, d)
		if stop {
			return true
		}
	}
	return false
}
