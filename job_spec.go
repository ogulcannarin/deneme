package product

import "errors"

// ErrInvalidJob is returned for jobs with an empty ID or a priority outside 1..5.
var ErrInvalidJob = errors.New("invalid job")

// Job is a unit of work with a priority; higher numbers are served first.
type Job struct {
	ID       string
	Priority int
}

// Validate reports ErrInvalidJob when the ID is empty or the priority is not in 1..5.
func (j Job) Validate() error {
	if j.ID == "" {
		return ErrInvalidJob
	}
	if j.Priority < 1 || j.Priority > 5 {
		return ErrInvalidJob
	}
	return nil
}
