package product

import "errors"

// State is the circuit breaker state.
type State int

const (
	Closed State = iota
	Open
	HalfOpen
)

// String returns the textual name of the state.
func (s State) String() string {
	switch s {
	case Closed:
		return "closed"
	case Open:
		return "open"
	case HalfOpen:
		return "half-open"
	default:
		return "unknown"
	}
}

// ErrConfig is returned by New for a non-positive configuration value.
var ErrConfig = errors.New("invalid breaker configuration")

// Breaker is a time-driven circuit breaker. Time is supplied by the caller
// in milliseconds on every call and is never read from a real clock.
type Breaker struct {
	failureThreshold int
	halfOpenMax      int
	openFor          int64

	state    State
	failures int   // consecutive failures while Closed
	openedAt int64 // time of the most recent transition to Open

	inflight  int // permits granted in HalfOpen and not yet reported
	successes int // successful reports in HalfOpen

	opens    int
	rejected int
}

// New creates a breaker in the Closed state. All arguments must be positive.
func New(failureThreshold, halfOpenMax int, openFor int64) (*Breaker, error) {
	if failureThreshold <= 0 || halfOpenMax <= 0 || openFor <= 0 {
		return nil, ErrConfig
	}
	return &Breaker{
		failureThreshold: failureThreshold,
		halfOpenMax:      halfOpenMax,
		openFor:          openFor,
		state:            Closed,
	}, nil
}

// advance applies the time-based Open -> HalfOpen transition.
func (b *Breaker) advance(now int64) {
	if b.state == Open && now-b.openedAt >= b.openFor {
		b.state = HalfOpen
		b.inflight = 0
		b.successes = 0
	}
}

// trip moves the breaker to Open at time now.
func (b *Breaker) trip(now int64) {
	b.state = Open
	b.openedAt = now
	b.opens++
	b.inflight = 0
	b.successes = 0
}

// Allow reports whether a call may proceed at time now.
func (b *Breaker) Allow(now int64) bool {
	b.advance(now)
	switch b.state {
	case Closed:
		return true
	case Open:
		b.rejected++
		return false
	case HalfOpen:
		if b.inflight < b.halfOpenMax {
			b.inflight++
			return true
		}
		b.rejected++
		return false
	}
	return false
}

// Report records the outcome of a call at time now.
func (b *Breaker) Report(now int64, ok bool) {
	b.advance(now)
	switch b.state {
	case Closed:
		if ok {
			b.failures = 0
			return
		}
		b.failures++
		if b.failures >= b.failureThreshold {
			b.trip(now)
		}
	case Open:
		// ignored
	case HalfOpen:
		if b.inflight > 0 {
			b.inflight--
		}
		if !ok {
			b.trip(now)
			return
		}
		b.successes++
		if b.successes >= b.halfOpenMax {
			b.state = Closed
			b.failures = 0
			b.successes = 0
			b.inflight = 0
		}
	}
}

// State returns the current state at time now.
func (b *Breaker) State(now int64) State {
	b.advance(now)
	return b.state
}

// Stats returns how many times the breaker opened and how many times Allow
// returned false.
func (b *Breaker) Stats() (opens, rejected int) {
	return b.opens, b.rejected
}
