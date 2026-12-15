package product

// entry stores a queued job together with its insertion sequence number.
type entry struct {
	job Job
	seq uint64
}

// Queue is a priority queue: higher Priority pops first, ties pop in insertion order.
type Queue struct {
	items []entry
	ids   map[string]struct{}
	seq   uint64
}

// NewQueue returns an empty queue.
func NewQueue() *Queue {
	return &Queue{ids: make(map[string]struct{})}
}

// Push adds a valid, non-duplicate job. Validation is checked first.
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
	q.ids[j.ID] = struct{}{}
	q.items = append(q.items, entry{job: j, seq: q.seq})
	q.seq++
	return nil
}

// Pop removes and returns the highest-priority job, earliest inserted on ties.
// On an empty queue it returns the zero Job and ErrEmpty.
func (q *Queue) Pop() (Job, error) {
	if len(q.items) == 0 {
		return Job{}, ErrEmpty
	}
	best := 0
	for i := 1; i < len(q.items); i++ {
		if q.items[i].job.Priority > q.items[best].job.Priority {
			best = i
		}
	}
	j := q.items[best].job
	q.items = append(q.items[:best], q.items[best+1:]...)
	delete(q.ids, j.ID)
	return j, nil
}

// Len returns the number of queued jobs.
func (q *Queue) Len() int {
	return len(q.items)
}
