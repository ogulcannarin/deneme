package product

import "errors"

// ErrConfig is returned for invalid clock configuration.
var ErrConfig = errors.New("invalid clock config")

// ErrFlag is returned when a flag has fallen and the clock can no longer act.
var ErrFlag = errors.New("flag has fallen")

// ErrState is returned when an operation is not valid in the current state.
var ErrState = errors.New("invalid clock state")

const (
	sideWhite = 0
	sideBlack = 1
)

var sideNames = [2]string{"white", "black"}

// Clock is a two-sided chess clock driven entirely by caller-supplied time (ms).
//
// rem holds each side's remaining time as of the start of its current move
// (for the side on move, before that move's consumption). think accumulates
// the thinking time of the current move that has been settled by a pause.
// turnStart is the time the current running segment began.
type Clock struct {
	base  int64
	bonus int64
	mode  string

	rem   [2]int64
	moves [2]int

	started   bool
	paused    bool
	running   int // -1 when no side is on move
	turnStart int64
	think     int64

	flag string
}

// NewClock creates a clock with base time and bonus (ms) in the given mode.
func NewClock(base, bonus int64, mode string) (*Clock, error) {
	if base <= 0 || bonus < 0 {
		return nil, ErrConfig
	}
	switch mode {
	case "fischer", "delay", "bronstein":
	default:
		return nil, ErrConfig
	}
	c := &Clock{
		base:    base,
		bonus:   bonus,
		mode:    mode,
		running: -1,
	}
	c.rem[sideWhite] = base
	c.rem[sideBlack] = base
	return c, nil
}

func sideIndex(side string) int {
	switch side {
	case "white":
		return sideWhite
	case "black":
		return sideBlack
	}
	return -1
}

// consume returns how much of the thinking time d is deducted from the clock.
func (c *Clock) consume(d int64) int64 {
	if d < 0 {
		d = 0
	}
	if c.mode == "delay" {
		if d > c.bonus {
			return d - c.bonus
		}
		return 0
	}
	return d
}

// elapsed returns the total thinking time of the current move at time now.
func (c *Clock) elapsed(now int64) int64 {
	e := c.think
	if c.running >= 0 && !c.paused && c.started {
		if now > c.turnStart {
			e += now - c.turnStart
		}
	}
	return e
}

// remainingAt returns the remaining time of side index s at time now.
func (c *Clock) remainingAt(s int, now int64) int64 {
	if s == c.running {
		v := c.rem[s] - c.consume(c.elapsed(now))
		if v < 0 {
			return 0
		}
		return v
	}
	return c.rem[s]
}

// check latches the flag if the running side's time has run out by now.
func (c *Clock) check(now int64) {
	if c.flag != "" || c.running < 0 {
		return
	}
	if c.remainingAt(c.running, now) <= 0 {
		c.rem[c.running] = 0
		c.flag = sideNames[c.running]
	}
}

// Start starts the white clock.
func (c *Clock) Start(now int64) error {
	if c.started {
		return ErrState
	}
	c.started = true
	c.running = sideWhite
	c.turnStart = now
	c.think = 0
	return nil
}

// Press ends the current move of the side on move and starts the opponent's clock.
func (c *Clock) Press(now int64) error {
	c.check(now)
	if c.flag != "" {
		return ErrFlag
	}
	if !c.started || c.paused {
		return ErrState
	}
	mover := c.running
	d := c.elapsed(now)
	v := c.rem[mover] - c.consume(d)
	if v < 0 {
		v = 0
	}
	switch c.mode {
	case "fischer":
		v += c.bonus
	case "bronstein":
		add := d
		if c.bonus < add {
			add = c.bonus
		}
		if add < 0 {
			add = 0
		}
		v += add
	}
	c.rem[mover] = v
	c.moves[mover]++
	c.running = 1 - mover
	c.turnStart = now
	c.think = 0
	c.paused = false
	return nil
}

// Pause stops the running clock without deducting the paused time.
func (c *Clock) Pause(now int64) error {
	c.check(now)
	if c.flag != "" {
		return ErrFlag
	}
	if !c.started || c.paused {
		return ErrState
	}
	if now > c.turnStart {
		c.think += now - c.turnStart
	}
	c.paused = true
	return nil
}

// Resume continues the paused move.
func (c *Clock) Resume(now int64) error {
	c.check(now)
	if c.flag != "" {
		return ErrFlag
	}
	if !c.started || !c.paused {
		return ErrState
	}
	c.turnStart = now
	c.paused = false
	return nil
}

// Remaining returns the remaining time of side at time now, never below 0.
func (c *Clock) Remaining(side string, now int64) int64 {
	s := sideIndex(side)
	if s < 0 {
		return 0
	}
	return c.remainingAt(s, now)
}

// Flagged returns the name of the side whose flag has fallen, or "".
func (c *Clock) Flagged(now int64) string {
	c.check(now)
	return c.flag
}

// Moves returns the number of completed moves by side.
func (c *Clock) Moves(side string) int {
	s := sideIndex(side)
	if s < 0 {
		return 0
	}
	return c.moves[s]
}
