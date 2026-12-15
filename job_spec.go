package product

import "errors"

// ErrInvalidJob is returned for a job with an empty ID or a priority outside 1..5.
var ErrInvalidJob = errors.New("invalid job")

// ErrDuplicate is returned when a job with the same ID is already queued.
var ErrDuplicate = errors.New("duplicate job")

// ErrEmpty is returned by Pop when the queue has no jobs.
var ErrEmpty = errors.New("queue empty")

// Job is a unit of work with an ID and a priority (1 = lowest, 5 = highest).
type Job struct {
	ID       string
	Priority int
}

// Validate reports ErrInvalidJob if the ID is empty or the priority is not in 1..5.
func (j Job) Validate() error {
	if j.ID == "" {
		return ErrInvalidJob
	}
	if j.Priority < 1 || j.Priority > 5 {
		return ErrInvalidJob
	}
	return nil
}
