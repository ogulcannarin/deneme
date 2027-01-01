package product

import (
	"errors"
	"sort"
	"strconv"
	"strings"
)

var (
	// ErrSeminarNotFound is returned when a seminar code is unknown.
	ErrSeminarNotFound = errors.New("seminar not found")
	// ErrDuplicateSeminar is returned when a seminar code is already stored.
	ErrDuplicateSeminar = errors.New("duplicate seminar")
	// ErrBadSnapshot is returned when snapshot text cannot be restored.
	ErrBadSnapshot = errors.New("bad snapshot")
)

// SeminarRepo is an in-memory store of seminars and their students.
type SeminarRepo struct {
	seminars map[string]Seminar
	students map[string][]string
}

// NewSeminarRepo returns an empty repository.
func NewSeminarRepo() *SeminarRepo {
	return &SeminarRepo{
		seminars: make(map[string]Seminar),
		students: make(map[string][]string),
	}
}

// Add stores a seminar without validating its rules.
func (r *SeminarRepo) Add(s Seminar) error {
	if _, ok := r.seminars[s.Code]; ok {
		return ErrDuplicateSeminar
	}
	r.seminars[s.Code] = s
	return nil
}

// Get returns the seminar with the given code.
func (r *SeminarRepo) Get(code string) (Seminar, error) {
	s, ok := r.seminars[code]
	if !ok {
		return Seminar{}, ErrSeminarNotFound
	}
	return s, nil
}

// Codes returns all seminar codes in ascending order.
func (r *SeminarRepo) Codes() []string {
	out := make([]string, 0, len(r.seminars))
	for c := range r.seminars {
		out = append(out, c)
	}
	sort.Strings(out)
	return out
}

// Students returns the students of a seminar in ascending order.
func (r *SeminarRepo) Students(code string) ([]string, error) {
	if _, ok := r.seminars[code]; !ok {
		return nil, ErrSeminarNotFound
	}
	out := make([]string, len(r.students[code]))
	copy(out, r.students[code])
	sort.Strings(out)
	return out, nil
}

// SetStudents replaces the student list of a seminar.
func (r *SeminarRepo) SetStudents(code string, students []string) error {
	if _, ok := r.seminars[code]; !ok {
		return ErrSeminarNotFound
	}
	cp := make([]string, len(students))
	copy(cp, students)
	r.students[code] = cp
	return nil
}

// removeSeminar deletes a seminar and its student list from the repository.
func (r *SeminarRepo) removeSeminar(code string) {
	delete(r.seminars, code)
	delete(r.students, code)
}

// Snapshot serializes the repository, one CODE|seats|title|students line per seminar.
func (r *SeminarRepo) Snapshot() string {
	codes := r.Codes()
	lines := make([]string, 0, len(codes))
	for _, c := range codes {
		s := r.seminars[c]
		sts := make([]string, len(r.students[c]))
		copy(sts, r.students[c])
		sort.Strings(sts)
		line := strings.Join([]string{c, strconv.Itoa(s.Seats), s.Title, strings.Join(sts, ",")}, "|")
		lines = append(lines, line)
	}
	return strings.Join(lines, "\n")
}

// RestoreSeminars rebuilds a repository from Snapshot output.
func RestoreSeminars(text string) (*SeminarRepo, error) {
	r := NewSeminarRepo()
	if text == "" {
		return r, nil
	}
	for _, line := range strings.Split(text, "\n") {
		parts := strings.Split(line, "|")
		if len(parts) != 4 {
			return nil, ErrBadSnapshot
		}
		seats, err := strconv.Atoi(parts[1])
		if err != nil {
			return nil, ErrBadSnapshot
		}
		s, err := NewSeminar(parts[0], parts[2], seats)
		if err != nil {
			return nil, ErrBadSnapshot
		}
		if err := r.Add(s); err != nil {
			return nil, ErrBadSnapshot
		}
		if parts[3] != "" {
			r.students[s.Code] = strings.Split(parts[3], ",")
		}
	}
	return r, nil
}
