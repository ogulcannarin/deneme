package product

import "errors"

// ErrInvalidJob is returned when a job has an empty ID or a priority outside 1-5.
var ErrInvalidJob = errors.New("invalid job")

// ErrDuplicate is returned when a job with the same ID is already queued.
var ErrDuplicate = errors.New("duplicate job")

// ErrEmpty is returned when popping from an empty queue.
var ErrEmpty = errors.New("queue is empty")

// Job is a unit of work with an ID and a priority (higher is more urgent).
type Job struct {
	ID       string
	Priority int
}

// Validate reports ErrInvalidJob when the ID is empty or the priority is not in 1-5.
// A whitespace-only ID is not considered invalid.
func (j Job) Validate() error {
	if j.ID == "" || j.Priority < 1 || j.Priority > 5 {
		return ErrInvalidJob
	}
	return nil
}
