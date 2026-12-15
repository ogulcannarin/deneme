package product

import "errors"

// ErrDuplicate is returned when a job ID is already queued.
var ErrDuplicate = errors.New("duplicate job id")

// ErrEmpty is returned by Pop when the queue has no jobs.
var ErrEmpty = errors.New("queue is empty")

// Queue is a priority queue: highest priority pops first, ties in insertion order.
type Queue struct {
	items  []Job
	queued map[string]bool
}

// NewQueue returns a new empty queue.
func NewQueue() *Queue {
	return &Queue{queued: make(map[string]bool)}
}

// Push validates the job and adds it unless its ID is already queued.
func (q *Queue) Push(j Job) error {
	if err := j.Validate(); err != nil {
		return err
	}
	if q.queued == nil {
		q.queued = make(map[string]bool)
	}
	if q.queued[j.ID] {
		return ErrDuplicate
	}
	q.items = append(q.items, j)
	q.queued[j.ID] = true
	return nil
}

// Pop removes and returns the highest-priority job, earliest inserted on ties.
func (q *Queue) Pop() (Job, error) {
	best := -1
	for i, it := range q.items {
		if best < 0 || it.Priority > q.items[best].Priority {
			best = i
		}
	}
	if best < 0 {
		return Job{}, ErrEmpty
	}
	j := q.items[best]
	q.items = append(q.items[:best], q.items[best+1:]...)
	delete(q.queued, j.ID)
	return j, nil
}

// Len returns the number of queued jobs.
func (q *Queue) Len() int {
	return len(q.items)
}
