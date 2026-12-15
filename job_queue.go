package product

// entry is a queued job together with its insertion sequence number.
type entry struct {
	job Job
	seq uint64
}

// Queue is a priority queue of jobs: highest priority first, FIFO among equal priorities.
type Queue struct {
	items []entry
	ids   map[string]struct{}
	seq   uint64
}

// NewQueue returns a new empty queue.
func NewQueue() *Queue {
	return &Queue{ids: make(map[string]struct{})}
}

// Push adds a valid job whose ID is not already queued.
func (q *Queue) Push(j Job) error {
	if err := j.Validate(); err != nil {
		return ErrInvalidJob
	}
	if q.ids == nil {
		q.ids = make(map[string]struct{})
	}
	if _, ok := q.ids[j.ID]; ok {
		return ErrDuplicate
	}
	q.seq++
	q.items = append(q.items, entry{job: j, seq: q.seq})
	q.ids[j.ID] = struct{}{}
	return nil
}

// Pop removes and returns the highest priority job (earliest pushed on ties).
// It returns ErrEmpty when the queue has no jobs.
func (q *Queue) Pop() (Job, error) {
	if len(q.items) == 0 {
		return Job{}, ErrEmpty
	}
	best := 0
	for i := 1; i < len(q.items); i++ {
		c := q.items[i]
		b := q.items[best]
		if c.job.Priority > b.job.Priority ||
			(c.job.Priority == b.job.Priority && c.seq < b.seq) {
			best = i
		}
	}
	j := q.items[best].job
	q.items = append(q.items[:best], q.items[best+1:]...)
	delete(q.ids, j.ID)
	return j, nil
}

// Len returns the number of jobs currently queued.
func (q *Queue) Len() int {
	return len(q.items)
}
