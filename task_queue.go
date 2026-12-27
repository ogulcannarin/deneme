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

// bestIndex returns the index of the highest-priority job, earliest pushed on
// ties. Items are kept in insertion order, so the first maximum wins. It must
// only be called on a non-empty queue.
func (q *Queue) bestIndex() int {
	best := 0
	for i := 1; i < len(q.items); i++ {
		if q.items[i].Priority > q.items[best].Priority {
			best = i
		}
	}
	return best
}

// Pop removes and returns the highest-priority job, earliest pushed on ties.
// It returns Job{} and ErrEmpty when the queue is empty.
func (q *Queue) Pop() (Job, error) {
	if len(q.items) == 0 {
		return Job{}, ErrEmpty
	}
	best := q.bestIndex()
	j := q.items[best]
	q.items = append(q.items[:best], q.items[best+1:]...)
	delete(q.ids, j.ID)
	return j, nil
}

// Peek returns the job Pop would return, without removing it. It returns
// Job{} and ErrEmpty when the queue is empty.
func (q *Queue) Peek() (Job, error) {
	if len(q.items) == 0 {
		return Job{}, ErrEmpty
	}
	return q.items[q.bestIndex()], nil
}

// Remove removes the queued job with the given ID. It returns ErrNotQueued if
// no such job is queued. The order of the remaining jobs is preserved.
func (q *Queue) Remove(id string) error {
	for i := range q.items {
		if q.items[i].ID == id {
			q.items = append(q.items[:i], q.items[i+1:]...)
			delete(q.ids, id)
			return nil
		}
	}
	return ErrNotQueued
}

// SetPriority changes the priority of the queued job with the given ID. The
// job keeps its original insertion position among jobs of the new priority.
// It returns ErrInvalidJob if the priority is outside 1-10 (the queue is
// unchanged), and ErrNotQueued if no job with that ID is queued.
func (q *Queue) SetPriority(id string, priority int) error {
	if err := (Job{ID: id, Priority: priority}).Validate(); err != nil {
		return err
	}
	for i := range q.items {
		if q.items[i].ID == id {
			q.items[i].Priority = priority
			return nil
		}
	}
	return ErrNotQueued
}

// Len returns the number of queued jobs.
func (q *Queue) Len() int {
	return len(q.items)
}
