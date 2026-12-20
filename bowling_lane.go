package product

import "errors"

// Sentinel errors returned by Lane methods.
var (
	ErrPlayer   = errors.New("bad player")
	ErrPins     = errors.New("bad pins")
	ErrFinished = errors.New("game finished")
)

// Frame is one frame of a player's game.
type Frame struct {
	Rolls []int
	Ready bool
	Total int
}

// Lane is a bowling lane shared by several players who take turns frame by frame.
type Lane struct {
	names []string
	index map[string]int
	rolls [][]int
}

// frameInfo describes one frame as parsed from a player's flat list of rolls.
type frameInfo struct {
	start    int   // index of the frame's first roll in the player's flat list
	rolls    []int // the frame's own rolls (including tenth-frame bonus rolls)
	complete bool  // the frame's own rolls are finished (and bonus rolls for the tenth)
}

// NewLane creates a lane for the given players, who play in the given order.
func NewLane(players []string) (*Lane, error) {
	if len(players) == 0 {
		return nil, ErrPlayer
	}
	idx := make(map[string]int, len(players))
	names := make([]string, 0, len(players))
	for _, n := range players {
		if n == "" {
			return nil, ErrPlayer
		}
		if _, dup := idx[n]; dup {
			return nil, ErrPlayer
		}
		idx[n] = len(names)
		names = append(names, n)
	}
	return &Lane{names: names, index: idx, rolls: make([][]int, len(names))}, nil
}

// parseFrames splits a player's flat roll list into frames.
// It returns the started frames (the last one may be incomplete), the
// current frame index (0-based, 10 when all frames are done), the ball number
// within that frame (1-based, 0 when done), the pins standing before the next
// ball, and whether the player has finished all ten frames.
func parseFrames(rolls []int) (fs []frameInfo, cur, ball, standing int, done bool) {
	idx := 0
	for f := 0; f < 9; f++ {
		if idx >= len(rolls) {
			return fs, f, 1, 10, false
		}
		r1 := rolls[idx]
		if r1 == 10 {
			fs = append(fs, frameInfo{start: idx, rolls: rolls[idx : idx+1], complete: true})
			idx++
			continue
		}
		if idx+1 >= len(rolls) {
			fs = append(fs, frameInfo{start: idx, rolls: rolls[idx:], complete: false})
			return fs, f, 2, 10 - r1, false
		}
		fs = append(fs, frameInfo{start: idx, rolls: rolls[idx : idx+2], complete: true})
		idx += 2
	}
	// Tenth frame.
	if idx >= len(rolls) {
		return fs, 9, 1, 10, false
	}
	start := idx
	standing = 10
	var pins []int
	for {
		if len(pins) == 2 && pins[0] != 10 && pins[0]+pins[1] != 10 {
			break
		}
		if len(pins) == 3 {
			break
		}
		if idx >= len(rolls) {
			fs = append(fs, frameInfo{start: start, rolls: rolls[start:idx], complete: false})
			return fs, 9, len(pins) + 1, standing, false
		}
		r := rolls[idx]
		idx++
		pins = append(pins, r)
		standing -= r
		if standing == 0 {
			standing = 10
		}
	}
	fs = append(fs, frameInfo{start: start, rolls: rolls[start:idx], complete: true})
	return fs, 10, 0, 0, true
}

// scoreFrames builds the public Frame values for a player's rolls.
func scoreFrames(rolls []int) []Frame {
	fs, _, _, _, _ := parseFrames(rolls)
	out := make([]Frame, 0, len(fs))
	total := 0
	ok := true
	for i, f := range fs {
		fr := Frame{Rolls: append([]int(nil), f.rolls...)}
		ready := f.complete
		own := 0
		for _, r := range f.rolls {
			own += r
		}
		score := own
		if ready && i < 9 {
			if len(f.rolls) == 1 && f.rolls[0] == 10 {
				// strike: needs the next two rolls
				if f.start+2 < len(rolls) {
					score += rolls[f.start+1] + rolls[f.start+2]
				} else {
					ready = false
				}
			} else if own == 10 {
				// spare: needs the next roll
				if f.start+2 < len(rolls) {
					score += rolls[f.start+2]
				} else {
					ready = false
				}
			}
		}
		if ready && ok {
			total += score
			fr.Ready = true
			fr.Total = total
		} else {
			ok = false
		}
		out = append(out, fr)
	}
	return out
}

// turn returns the index of the player whose ball is next, with that player's
// current frame, ball and pins standing. ok is false when the game is over.
func (l *Lane) turn() (p, cur, ball, standing int, ok bool) {
	best := -1
	bestCur, bestBall, bestStanding := 0, 0, 0
	for i := range l.names {
		_, c, b, s, done := parseFrames(l.rolls[i])
		if done {
			continue
		}
		if best < 0 || c < bestCur {
			best, bestCur, bestBall, bestStanding = i, c, b, s
		}
	}
	if best < 0 {
		return -1, 0, 0, 0, false
	}
	return best, bestCur, bestBall, bestStanding, true
}

// Roll records a roll by the player whose turn it is.
func (l *Lane) Roll(pins int) error {
	if l.Finished() {
		return ErrFinished
	}
	p, _, _, standing, ok := l.turn()
	if !ok {
		return ErrFinished
	}
	if pins < 0 || pins > standing {
		return ErrPins
	}
	l.rolls[p] = append(l.rolls[p], pins)
	return nil
}

// Current returns the player to roll next, the 1-based frame and the 1-based
// ball within that frame. When the game is over it returns "", 0, 0.
func (l *Lane) Current() (string, int, int) {
	p, cur, ball, _, ok := l.turn()
	if !ok {
		return "", 0, 0
	}
	return l.names[p], cur + 1, ball
}

// Frames returns the frames the named player has started, with their scores.
func (l *Lane) Frames(name string) ([]Frame, error) {
	i, ok := l.index[name]
	if !ok {
		return nil, ErrPlayer
	}
	return scoreFrames(l.rolls[i]), nil
}

// Leaders returns the players whose last ready Total is highest, in player order.
func (l *Lane) Leaders() []string {
	scores := make([]int, len(l.names))
	best := 0
	for i := range l.names {
		last := 0
		for _, fr := range scoreFrames(l.rolls[i]) {
			if fr.Ready {
				last = fr.Total
			}
		}
		scores[i] = last
		if i == 0 || last > best {
			best = last
		}
	}
	out := make([]string, 0, len(l.names))
	for i, s := range scores {
		if s == best {
			out = append(out, l.names[i])
		}
	}
	return out
}

// Finished reports whether every player has completed all ten frames.
func (l *Lane) Finished() bool {
	for i := range l.names {
		_, _, _, _, done := parseFrames(l.rolls[i])
		if !done {
			return false
		}
	}
	return true
}
