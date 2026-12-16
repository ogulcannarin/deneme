package product

// Queue is a priority queue of jobs. Higher priority pops first; ties pop in
// insertion order.
type Queue struct {
	items []Job
	ids   map[string]struct{}
}

// NewQueue returns a new empty queue.
func NewQueue() *Queue {
	return &Queue{ids: make(map[string]struct{})}
}

// Push validates and adds a job. It returns ErrInvalidJob for an invalid job
// and ErrDuplicate if a job with the same ID is already queued. The queue is
// unchanged on error.
func (q *Queue) Push(j Job) error {
	if err := j.Validate(); err != nil {
		return err
	}
	if q.ids == nil {
		q.ids = make(map[string]struct{})
	}
	if _, ok := q.ids[j.ID]; ok {
		return ErrDuplicate
	}
	q.items = append(q.items, j)
	q.ids[j.ID] = struct{}{}
	return nil
}

// Pop removes and returns the highest-priority job, earliest pushed on ties.
// It returns Job{} and ErrEmpty when the queue is empty.
func (q *Queue) Pop() (Job, error) {
	if len(q.items) == 0 {
		return Job{}, ErrEmpty
	}
	best := 0
	for i := 1; i < len(q.items); i++ {
		if q.items[i].Priority > q.items[best].Priority {
			best = i
		}
	}
	j := q.items[best]
	q.items = append(q.items[:best], q.items[best+1:]...)
	delete(q.ids, j.ID)
	return j, nil
}

// Len returns the number of queued jobs.
func (q *Queue) Len() int {
	return len(q.items)
}
