package product

import "errors"

// ErrEmptyHook is returned when a hook has no coat to hand back.
var ErrEmptyHook = errors.New("hook is empty")

// ErrFull is returned when every hook is occupied.
var ErrFull = errors.New("no free hook")

// ErrNoSuchHook is returned when a hook number is outside 1..hooks.
var ErrNoSuchHook = errors.New("no such hook")

// CoatCheck is a cloakroom with numbered hooks starting at 1.
type CoatCheck struct {
	hooks  []string
	filled []bool
}

// NewCoatCheck creates a cloakroom with the given number of hooks.
// A negative count is treated as zero.
func NewCoatCheck(hooks int) *CoatCheck {
	if hooks < 0 {
		hooks = 0
	}
	return &CoatCheck{
		hooks:  make([]string, hooks),
		filled: make([]bool, hooks),
	}
}

// Leave hangs a coat for owner on the smallest-numbered empty hook and
// returns that hook number. It returns ErrFull if no hook is free.
func (c *CoatCheck) Leave(owner string) (int, error) {
	for i, f := range c.filled {
		if !f {
			c.filled[i] = true
			c.hooks[i] = owner
			return i + 1, nil
		}
	}
	return 0, ErrFull
}

// PickUp returns the owner of the coat on hook no and empties that hook.
// It returns ErrNoSuchHook if no is outside 1..hooks, and ErrEmptyHook if
// the hook is empty.
func (c *CoatCheck) PickUp(no int) (string, error) {
	if no < 1 || no > len(c.hooks) {
		return "", ErrNoSuchHook
	}
	i := no - 1
	if !c.filled[i] {
		return "", ErrEmptyHook
	}
	owner := c.hooks[i]
	c.hooks[i] = ""
	c.filled[i] = false
	return owner, nil
}

// Free reports how many hooks are currently empty.
func (c *CoatCheck) Free() int {
	n := 0
	for _, f := range c.filled {
		if !f {
			n++
		}
	}
	return n
}
