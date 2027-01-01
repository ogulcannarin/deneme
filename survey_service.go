package product

import (
	"errors"
	"strings"
)

// ErrSurveyNotFound is returned when a survey id does not exist.
var ErrSurveyNotFound = errors.New("survey not found")

// ErrSurveyRule is returned when an operation violates a survey rule.
var ErrSurveyRule = errors.New("survey rule violated")

type survey struct {
	question string
	options  []string
	optSet   map[string]bool
	votes    map[string]int
	voters   map[string]string
	open     bool
}

// SurveyService keeps surveys in memory.
type SurveyService struct {
	surveys map[int]*survey
	next    int
}

// NewSurveyService creates an empty service.
func NewSurveyService() *SurveyService {
	return &SurveyService{surveys: make(map[int]*survey), next: 1}
}

func (s *SurveyService) get(id int) (*survey, error) {
	v, ok := s.surveys[id]
	if !ok {
		return nil, ErrSurveyNotFound
	}
	return v, nil
}

// Create registers a new open survey and returns its id.
func (s *SurveyService) Create(question string, options []string) (int, error) {
	if strings.TrimSpace(question) == "" {
		return 0, ErrSurveyRule
	}
	if len(options) < 2 {
		return 0, ErrSurveyRule
	}
	set := make(map[string]bool, len(options))
	for _, o := range options {
		if strings.TrimSpace(o) == "" {
			return 0, ErrSurveyRule
		}
		if set[o] {
			return 0, ErrSurveyRule
		}
		set[o] = true
	}
	opts := make([]string, len(options))
	copy(opts, options)
	id := s.next
	s.next++
	s.surveys[id] = &survey{
		question: question,
		options:  opts,
		optSet:   set,
		votes:    make(map[string]int),
		voters:   make(map[string]string),
		open:     true,
	}
	return id, nil
}

// Vote records one vote from voter for option. A voter who has already voted
// in an open survey has the earlier vote replaced by the new one.
func (s *SurveyService) Vote(id int, voter, option string) error {
	_, err := s.castVote(id, voter, option)
	return err
}

// castVote validates and records a vote. It reports whether the voter had a
// previous vote that was replaced. A rejected vote changes nothing.
func (s *SurveyService) castVote(id int, voter, option string) (bool, error) {
	v, err := s.get(id)
	if err != nil {
		return false, err
	}
	if !v.optSet[option] {
		return false, ErrSurveyRule
	}
	if strings.TrimSpace(voter) == "" {
		return false, ErrSurveyRule
	}
	if !v.open {
		return false, ErrSurveyRule
	}
	prev, had := v.voters[voter]
	if had {
		v.votes[prev]--
	}
	v.voters[voter] = option
	v.votes[option]++
	return had, nil
}

// Close closes a survey; closing a closed survey is not an error.
func (s *SurveyService) Close(id int) error {
	v, err := s.get(id)
	if err != nil {
		return err
	}
	v.open = false
	return nil
}

// Results returns the vote count of every option.
func (s *SurveyService) Results(id int) (map[string]int, error) {
	v, err := s.get(id)
	if err != nil {
		return nil, err
	}
	res := make(map[string]int, len(v.options))
	for _, o := range v.options {
		res[o] = v.votes[o]
	}
	return res, nil
}

// Winner returns the option with the most votes. It returns "", false when
// there are no votes or when the top count is tied.
func (s *SurveyService) Winner(id int) (string, bool, error) {
	v, err := s.get(id)
	if err != nil {
		return "", false, err
	}
	max := 0
	count := 0
	winner := ""
	for _, o := range v.options {
		c := v.votes[o]
		if c > max {
			max = c
			count = 1
			winner = o
		} else if c == max && c > 0 {
			count++
		}
	}
	if max == 0 || count != 1 {
		return "", false, nil
	}
	return winner, true, nil
}

// IsOpen reports whether the survey still accepts votes.
func (s *SurveyService) IsOpen(id int) (bool, error) {
	v, err := s.get(id)
	if err != nil {
		return false, err
	}
	return v.open, nil
}

// Question returns the survey question text.
func (s *SurveyService) Question(id int) (string, error) {
	v, err := s.get(id)
	if err != nil {
		return "", err
	}
	return v.question, nil
}
