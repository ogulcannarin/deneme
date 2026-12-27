package product

import (
	"errors"
	"strconv"
)

// ErrInvalidPlayer is returned when a player number other than 1 or 2 is given.
var ErrInvalidPlayer = errors.New("geçersiz oyuncu")

// Score is a snapshot of the match state.
// Index 0 is player 1 and index 1 is player 2.
// Winner is 0 while the match is running, otherwise 1 or 2.
type Score struct {
	Sets     [2]int
	Games    [2]int
	Points   [2]string
	Winner   int
	Finished bool
}

// Match holds the state of a best-of-three tennis match.
type Match struct {
	sets      [2]int
	games     [2]int
	pts       [2]int // raw point counts in the current game or tiebreak
	tiebreak  bool
	winner    int // 0 = none, otherwise index+1
	finished  bool
}

// NewMatch creates a new match with all counters at zero.
func NewMatch() *Match {
	return &Match{}
}

// Score returns the current sets, games, point labels and result.
func (m *Match) Score() Score {
	s := Score{
		Sets:     m.sets,
		Games:    m.games,
		Winner:   m.winner,
		Finished: m.finished,
	}
	if m.tiebreak {
		s.Points = [2]string{strconv.Itoa(m.pts[0]), strconv.Itoa(m.pts[1])}
	} else {
		s.Points = [2]string{label(m.pts[0], m.pts[1]), label(m.pts[1], m.pts[0])}
	}
	return s
}

// label converts a raw point count into its Turkish label, given the opponent's count.
func label(p, o int) string {
	if p >= 3 && o >= 3 {
		switch {
		case p == o:
			return "Beraberlik"
		case p > o:
			return "Avantaj"
		default:
			return "40"
		}
	}
	switch p {
	case 0:
		return "0"
	case 1:
		return "15"
	case 2:
		return "30"
	default:
		return "40"
	}
}

// WinPoint records a point for player 1 or 2.
func (m *Match) WinPoint(player int) error {
	if player != 1 && player != 2 {
		return ErrInvalidPlayer
	}
	if m.finished {
		return nil
	}
	w := player - 1
	o := 1 - w
	m.pts[w]++

	if m.tiebreak {
		if m.pts[w] >= 7 && m.pts[w]-m.pts[o] >= 2 {
			m.winSet(w)
		}
		return nil
	}

	if m.pts[w] >= 4 && m.pts[w]-m.pts[o] >= 2 {
		m.winGame(w)
	}
	return nil
}

func (m *Match) winGame(w int) {
	o := 1 - w
	m.games[w]++
	m.pts = [2]int{0, 0}
	if m.games[w] >= 6 && m.games[w]-m.games[o] >= 2 {
		m.winSet(w)
		return
	}
	if m.games[0] == 6 && m.games[1] == 6 {
		m.tiebreak = true
	}
}

func (m *Match) winSet(w int) {
	m.sets[w]++
	m.games = [2]int{0, 0}
	m.pts = [2]int{0, 0}
	m.tiebreak = false
	if m.sets[w] >= 2 {
		m.finished = true
		m.winner = w + 1
	}
}
