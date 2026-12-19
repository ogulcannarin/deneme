package product

import "errors"

var ErrConfig = errors.New("invalid clock config")
var ErrState = errors.New("invalid clock state")
var ErrFlag = errors.New("flag fallen")

const (
    modeFischer   = "fischer"
    modeDelay     = "delay"
    modeBronstein = "bronstein"
)

var sideNames = [2]string{"white", "black"}

// Clock is a chess clock driven entirely by caller-supplied millisecond times.
type Clock struct {
    base      int64
    bonus     int64
    mode      string
    remaining [2]int64 // stored remaining time per side (valid when not live)
    moves     int
    started   bool
    paused    bool
    run       int   // index of side on move
    moveStart int64 // remaining time of the mover at the start of the move
    moveElapsed int64 // thinking time accumulated in this move before current segment
    segStart  int64 // start time of current running segment
    flagged   string
}

// NewClock creates a clock with both sides starting at base milliseconds.
func NewClock(base, bonus int64, mode string) (*Clock, error) {
    if base <= 0 || bonus < 0 {
        return nil, ErrConfig
    }
    switch mode {
    case modeFischer, modeDelay, modeBronstein:
    default:
        return nil, ErrConfig
    }
    c := &Clock{base: base, bonus: bonus, mode: mode}
    c.remaining[0] = base
    c.remaining[1] = base
    return c, nil
}

func sideIndex(side string) (int, bool) {
    switch side {
    case "white":
        return 0, true
    case "black":
        return 1, true
    }
    return 0, false
}

// deduct returns the amount subtracted from the mover's time for thinking time el.
func (c *Clock) deduct(el int64) int64 {
    if c.mode == modeDelay {
        if el-c.bonus > 0 {
            return el - c.bonus
        }
        return 0
    }
    return el
}

// tick settles the running side's clock at now; sets the flag if time ran out.
func (c *Clock) tick(now int64) {
    if !c.started || c.paused || c.flagged != "" {
        return
    }
    el := c.moveElapsed + now - c.segStart
    v := c.moveStart - c.deduct(el)
    if v <= 0 {
        c.remaining[c.run] = 0
        c.flagged = sideNames[c.run]
        c.paused = true
        return
    }
    c.remaining[c.run] = v
}

// Start starts white's clock.
func (c *Clock) Start(now int64) error {
    if c.started {
        return ErrState
    }
    c.started = true
    c.run = 0
    c.moveStart = c.remaining[0]
    c.moveElapsed = 0
    c.segStart = now
    c.paused = false
    return nil
}

// Press ends the mover's turn and starts the opponent's clock.
func (c *Clock) Press(now int64) error {
    if c.flagged != "" {
        return ErrFlag
    }
    if !c.started || c.paused {
        return ErrState
    }
    c.tick(now)
    if c.flagged != "" {
        return ErrFlag
    }
    d := c.moveElapsed + now - c.segStart
    v := c.moveStart - c.deduct(d)
    switch c.mode {
    case modeFischer:
        v += c.bonus
    case modeBronstein:
        if d < c.bonus {
            v += d
        } else {
            v += c.bonus
        }
    }
    c.remaining[c.run] = v
    c.moves++
    c.run = 1 - c.run
    c.moveStart = c.remaining[c.run]
    c.moveElapsed = 0
    c.segStart = now
    return nil
}

// Pause stops the running clock.
func (c *Clock) Pause(now int64) error {
    if c.flagged != "" {
        return ErrFlag
    }
    if !c.started {
        return ErrState
    }
    c.tick(now)
    if c.flagged != "" {
        return ErrFlag
    }
    if c.paused {
        return ErrState
    }
    c.moveElapsed += now - c.segStart
    c.remaining[c.run] = c.moveStart - c.deduct(c.moveElapsed)
    c.paused = true
    return nil
}

// Resume continues a paused clock.
func (c *Clock) Resume(now int64) error {
    if c.flagged != "" {
        return ErrFlag
    }
    if !c.started {
        return ErrState
    }
    c.tick(now)
    if c.flagged != "" {
        return ErrFlag
    }
    if !c.paused {
        return ErrState
    }
    c.paused = false
    c.segStart = now
    return nil
}

// Remaining returns the remaining time of side at now, never below 0.
func (c *Clock) Remaining(side string, now int64) int64 {
    idx, ok := sideIndex(side)
    if !ok {
        return 0
    }
    c.tick(now)
    if c.flagged != "" {
        if c.flagged == side {
            return 0
        }
        return c.remaining[idx]
    }
    if c.started && !c.paused && idx == c.run {
        el := c.moveElapsed + now - c.segStart
        v := c.moveStart - c.deduct(el)
        if v < 0 {
            v = 0
        }
        return v
    }
    v := c.remaining[idx]
    if v < 0 {
        v = 0
    }
    return v
}

// Flagged returns the name of the side whose flag has fallen at now, or "".
func (c *Clock) Flagged(now int64) string {
    c.tick(now)
    return c.flagged
}

// Moves returns the number of completed moves; side is ignored.
func (c *Clock) Moves(side string) int {
    return c.moves
}
