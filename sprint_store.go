package product

// move is one accepted movement of a story.
type move struct {
	day    int
	status Status
}

// storyRec keeps a story together with its accepted movement history.
type storyRec struct {
	story Story
	moves []move
}

// Sprint holds the stories and their history for a sprint of a fixed length.
type Sprint struct {
	days    int
	order   []string
	stories map[string]*storyRec
	lastDay int
}

// NewSprint creates a sprint with the given number of days (at least 1).
func NewSprint(days int) (*Sprint, error) {
	if days < 1 {
		return nil, ErrDay
	}
	return &Sprint{
		days:    days,
		stories: make(map[string]*storyRec),
	}, nil
}

// AddStory adds a new todo story with the given points.
func (s *Sprint) AddStory(id string, points int) error {
	if points < 1 || points > 100 {
		return ErrPoints
	}
	if _, ok := s.stories[id]; ok {
		return ErrDuplicate
	}
	rec := &storyRec{
		story: Story{ID: id, Points: points, Status: StatusTodo, DoneDay: -1},
	}
	s.stories[id] = rec
	s.order = append(s.order, id)
	return nil
}

// Move changes a story's status on the given sprint day.
// Checks run in order: story, day, transition. A rejected call changes nothing.
func (s *Sprint) Move(id string, to Status, day int) error {
	rec, ok := s.stories[id]
	if !ok {
		return ErrUnknown
	}
	if day < 0 || day >= s.days || day < s.lastDay {
		return ErrDay
	}
	if !CanMove(rec.story.Status, to) {
		return ErrTransition
	}
	rec.story.Status = to
	if to == StatusDone {
		rec.story.DoneDay = day
	} else {
		rec.story.DoneDay = -1
	}
	rec.moves = append(rec.moves, move{day: day, status: to})
	s.lastDay = day
	return nil
}

// Story returns a copy of the story with the given ID.
func (s *Sprint) Story(id string) (Story, bool) {
	rec, ok := s.stories[id]
	if !ok {
		return Story{}, false
	}
	return rec.story, true
}

// Stories returns copies of all stories in insertion order.
func (s *Sprint) Stories() []Story {
	out := make([]Story, 0, len(s.order))
	for _, id := range s.order {
		out = append(out, s.stories[id].story)
	}
	return out
}
