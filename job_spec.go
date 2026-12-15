package product

import "errors"

// ErrDuplicate is returned by Push when a job with the same ID is already queued.
var ErrDuplicate = errors.New("duplicate job")

// ErrEmpty is returned by Pop when the queue has no jobs.
var ErrEmpty = errors.New("queue empty")

// ErrInvalidJob is returned when a job has an empty ID or a priority outside 1-5.
var ErrInvalidJob = errors.New("invalid job")

// Job is a unit of work with a priority. Higher numbers are more urgent.
type Job struct {
	ID       string
	Priority int
}

// Validate reports ErrInvalidJob when the ID is empty or the priority is not in 1..5.
func (j Job) Validate() error {
	if j.ID == "" || j.Priority < 1 || j.Priority > 5 {
		return ErrInvalidJob
	}
	return nil
}
