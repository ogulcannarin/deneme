package product

// statusAt returns the status of a record at the end of the given day.
func statusAt(rec *storyRec, day int) Status {
	st := StatusTodo
	for _, m := range rec.moves {
		if m.day <= day {
			st = m.status
		} else {
			break
		}
	}
	return st
}

// Burndown returns, for each sprint day, the total points of stories not done at its end.
func Burndown(s *Sprint) []int {
	if s == nil {
		return nil
	}
	out := make([]int, s.days)
	for i := 0; i < s.days; i++ {
		sum := 0
		for _, id := range s.order {
			rec := s.stories[id]
			if statusAt(rec, i) != StatusDone {
				sum += rec.story.Points
			}
		}
		out[i] = sum
	}
	return out
}

// Ideal returns the straight-line target burndown from total points to zero.
func Ideal(s *Sprint) []float64 {
	if s == nil {
		return nil
	}
	out := make([]float64, s.days)
	if s.days == 1 {
		out[0] = 0
		return out
	}
	total := 0
	for _, id := range s.order {
		total += s.stories[id].story.Points
	}
	for i := 0; i < s.days; i++ {
		out[i] = float64(total) * float64(s.days-1-i) / float64(s.days-1)
	}
	return out
}

// Velocity returns the points currently done divided by the number of sprint days.
func Velocity(s *Sprint) float64 {
	if s == nil || s.days < 1 {
		return 0
	}
	done := 0
	for _, id := range s.order {
		rec := s.stories[id]
		if rec.story.Status == StatusDone {
			done += rec.story.Points
		}
	}
	return float64(done) / float64(s.days)
}
