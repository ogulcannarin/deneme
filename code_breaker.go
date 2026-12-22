package product

import (
	"errors"
	"strings"
)

// ErrCode is returned for a secret or guess that is not exactly four letters from RGBYOP.
var ErrCode = errors.New("invalid code")

// ErrOver is returned when a guess is made after the game has ended.
var ErrOver = errors.New("game over")

const palette = "RGBYOP"

// Result holds the number of exact and misplaced pegs.
type Result struct {
	Exact     int
	Misplaced int
}

func validCode(code string) bool {
	if len(code) != 4 {
		return false
	}
	for i := 0; i < len(code); i++ {
		if strings.IndexByte(palette, code[i]) < 0 {
			return false
		}
	}
	return true
}

// Score compares secret and guess and returns the Mastermind result.
func Score(secret, guess string) (Result, error) {
	if !validCode(secret) || !validCode(guess) {
		return Result{}, ErrCode
	}
	var res Result
	var secretCount, guessCount [6]int
	for i := 0; i < 4; i++ {
		if secret[i] == guess[i] {
			res.Exact++
		} else {
			secretCount[strings.IndexByte(palette, secret[i])]++
			guessCount[strings.IndexByte(palette, guess[i])]++
		}
	}
	for c := 0; c < 6; c++ {
		m := secretCount[c]
		if guessCount[c] < m {
			m = guessCount[c]
		}
		res.Misplaced += m
	}
	return res, nil
}

// Game is a Mastermind game with a fixed secret and a limited number of tries.
type Game struct {
	secret   string
	maxTries int
	history  []Result
	guesses  []string
	won      bool
}

// NewGame creates a game with the given secret code and maximum number of valid guesses.
func NewGame(secret string, maxTries int) (*Game, error) {
	if !validCode(secret) || maxTries < 1 {
		return nil, ErrCode
	}
	return &Game{secret: secret, maxTries: maxTries}, nil
}

// Over reports whether the game was won or no tries remain.
func (g *Game) Over() bool {
	return g.won || len(g.history) >= g.maxTries
}

// Won reports whether the secret was guessed.
func (g *Game) Won() bool {
	return g.won
}

// Guess makes a valid guess and returns its result. Invalid guesses do not use a try.
func (g *Game) Guess(guess string) (Result, error) {
	if g.Over() {
		return Result{}, ErrOver
	}
	res, err := Score(g.secret, guess)
	if err != nil {
		return Result{}, err
	}
	g.history = append(g.history, res)
	g.guesses = append(g.guesses, guess)
	if res.Exact == 4 {
		g.won = true
	}
	return res, nil
}

// History returns a copy of the results of all valid guesses, in order.
func (g *Game) History() []Result {
	out := make([]Result, len(g.history))
	copy(out, g.history)
	return out
}

// Remaining counts the candidate codes consistent with every guess so far.
func (g *Game) Remaining() int {
	if len(g.guesses) == 0 {
		return 1296
	}
	count := 0
	var buf [4]byte
	for a := 0; a < 6; a++ {
		for b := 0; b < 6; b++ {
			for c := 0; c < 6; c++ {
				for d := 0; d < 6; d++ {
					buf[0] = palette[a]
					buf[1] = palette[b]
					buf[2] = palette[c]
					buf[3] = palette[d]
					cand := string(buf[:])
					consistent := true
					for i, gs := range g.guesses {
						r, _ := Score(cand, gs)
						if r != g.history[i] {
							consistent = false
							break
						}
					}
					if consistent {
						count++
					}
				}
			}
		}
	}
	return count
}
