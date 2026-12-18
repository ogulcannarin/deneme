package product

import "errors"

var (
	ErrConfig       = errors.New("invalid configuration")
	ErrBadColumn    = errors.New("bad column")
	ErrColumnFull   = errors.New("column full")
	ErrGameOver     = errors.New("game over")
	ErrNothingToUndo = errors.New("nothing to undo")
)

type move struct {
	row, col, player int
}

// Game is a Connect Four style game engine with configurable board size
// and number of connecting stones needed to win.
type Game struct {
	rows, cols, connect int
	grid                [][]int
	turn                int
	winner              int
	filled              int
	history             []move
}

// NewGame creates a new game. Player 1 starts.
func NewGame(rows, cols, connect int) (*Game, error) {
	if connect < 2 || rows < 1 || cols < 1 {
		return nil, ErrConfig
	}
	max := rows
	if cols > max {
		max = cols
	}
	if connect > max {
		return nil, ErrConfig
	}
	grid := make([][]int, rows)
	for r := range grid {
		grid[r] = make([]int, cols)
	}
	return &Game{
		rows:    rows,
		cols:    cols,
		connect: connect,
		grid:    grid,
		turn:    1,
	}, nil
}

func (g *Game) over() bool {
	return g.winner != 0 || g.filled == g.rows*g.cols
}

// lowestEmpty returns the lowest empty row in column col, or -1 if full.
func (g *Game) lowestEmpty(col int) int {
	for r := g.rows - 1; r >= 0; r-- {
		if g.grid[r][col] == 0 {
			return r
		}
	}
	return -1
}

// wins reports whether the stone of player p at (r, c) makes a line of
// at least connect stones. The grid must already contain that stone.
func (g *Game) wins(r, c, p int) bool {
	dirs := [4][2]int{{0, 1}, {1, 0}, {1, 1}, {1, -1}}
	for _, d := range dirs {
		count := 1
		for _, sign := range []int{1, -1} {
			for k := 1; ; k++ {
				nr := r + sign*k*d[0]
				nc := c + sign*k*d[1]
				if nr < 0 || nr >= g.rows || nc < 0 || nc >= g.cols || g.grid[nr][nc] != p {
					break
				}
				count++
			}
		}
		if count >= g.connect {
			return true
		}
	}
	return false
}

// Drop places a stone for the current player in column col.
func (g *Game) Drop(col int) (int, error) {
	if g.over() {
		return -1, ErrGameOver
	}
	if col < 0 || col >= g.cols {
		return -1, ErrBadColumn
	}
	r := g.lowestEmpty(col)
	if r < 0 {
		return -1, ErrColumnFull
	}
	p := g.turn
	g.grid[r][col] = p
	g.filled++
	g.history = append(g.history, move{row: r, col: col, player: p})
	if g.wins(r, col, p) {
		g.winner = p
	}
	g.turn = 3 - p
	return r, nil
}

// Undo reverts the last move.
func (g *Game) Undo() error {
	if len(g.history) == 0 {
		return ErrNothingToUndo
	}
	last := g.history[len(g.history)-1]
	g.history = g.history[:len(g.history)-1]
	g.grid[last.row][last.col] = 0
	g.filled--
	g.turn = last.player
	g.winner = 0
	return nil
}

// Turn returns the player to move (1 or 2).
func (g *Game) Turn() int {
	return g.turn
}

// Winner returns the winning player, or 0 if there is none yet.
func (g *Game) Winner() int {
	return g.winner
}

// IsDraw reports whether the board is full with no winner.
func (g *Game) IsDraw() bool {
	return g.winner == 0 && g.filled == g.rows*g.cols
}

// Board returns rows from top to bottom: '.' empty, 'X' player 1, 'O' player 2.
func (g *Game) Board() []string {
	out := make([]string, g.rows)
	for r := 0; r < g.rows; r++ {
		b := make([]byte, g.cols)
		for c := 0; c < g.cols; c++ {
			switch g.grid[r][c] {
			case 1:
				b[c] = 'X'
			case 2:
				b[c] = 'O'
			default:
				b[c] = '.'
			}
		}
		out[r] = string(b)
	}
	return out
}

// ValidMoves returns the columns where a stone can be dropped, ascending.
func (g *Game) ValidMoves() []int {
	moves := make([]int, 0, g.cols)
	if g.over() {
		return moves
	}
	for c := 0; c < g.cols; c++ {
		if g.lowestEmpty(c) >= 0 {
			moves = append(moves, c)
		}
	}
	return moves
}

// winsAt reports whether player p would win by dropping in column c.
func (g *Game) winsAt(c, p int) bool {
	r := g.lowestEmpty(c)
	if r < 0 {
		return false
	}
	g.grid[r][c] = p
	w := g.wins(r, c, p)
	g.grid[r][c] = 0
	return w
}

// BestMove suggests a column for the player to move. Returns -1 if the game is over.
func (g *Game) BestMove() int {
	if g.over() {
		return -1
	}
	valid := g.ValidMoves()
	p := g.turn
	opp := 3 - p

	for _, c := range valid {
		if g.winsAt(c, p) {
			return c
		}
	}
	for _, c := range valid {
		if g.winsAt(c, opp) {
			return c
		}
	}
	center := float64(g.cols-1) / 2.0
	best := -1
	bestDist := 0.0
	for _, c := range valid {
		d := float64(c) - center
		if d < 0 {
			d = -d
		}
		if best == -1 || d < bestDist {
			best = c
			bestDist = d
		}
	}
	return best
}
