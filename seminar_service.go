package product

import (
	"errors"
	"strings"
)

// ErrSeminarRule is returned when an enrollment, drop or transfer breaks a business rule.
var ErrSeminarRule = errors.New("seminar rule violated")

const maxSeminarsPerStudent = 3

// SeminarService applies enrollment rules on top of a SeminarRepo.
type SeminarService struct {
	Repo *SeminarRepo
}

// NewSeminarService wraps the repository.
func NewSeminarService(r *SeminarRepo) *SeminarService {
	if r == nil {
		r = NewSeminarRepo()
	}
	return &SeminarService{Repo: r}
}

// Open creates a seminar and stores it.
func (s *SeminarService) Open(code, title string, seats int) (Seminar, error) {
	sem, err := NewSeminar(code, title, seats)
	if err != nil {
		return Seminar{}, err
	}
	if err := s.Repo.Add(sem); err != nil {
		return Seminar{}, err
	}
	return sem, nil
}

// validStudent reports whether a student name can be stored and snapshotted.
func validStudent(student string) bool {
	return student != "" && !strings.ContainsAny(student, ",|\n\r")
}

func hasStudent(list []string, student string) bool {
	for _, x := range list {
		if x == student {
			return true
		}
	}
	return false
}

func (s *SeminarService) enrolledCount(student string) int {
	n := 0
	for _, c := range s.Repo.Codes() {
		sts, err := s.Repo.Students(c)
		if err == nil && hasStudent(sts, student) {
			n++
		}
	}
	return n
}

// Enroll registers a student in a seminar.
func (s *SeminarService) Enroll(code, student string) error {
	sem, err := s.Repo.Get(code)
	if err != nil {
		return ErrSeminarNotFound
	}
	if !validStudent(student) {
		return ErrSeminarRule
	}
	sts, err := s.Repo.Students(code)
	if err != nil {
		return ErrSeminarNotFound
	}
	if hasStudent(sts, student) {
		return ErrSeminarRule
	}
	if len(sts) >= sem.Seats {
		return ErrSeminarRule
	}
	if s.enrolledCount(student) >= maxSeminarsPerStudent {
		return ErrSeminarRule
	}
	return s.Repo.SetStudents(code, append(sts, student))
}

// Drop removes a student from a seminar.
func (s *SeminarService) Drop(code, student string) error {
	if _, err := s.Repo.Get(code); err != nil {
		return ErrSeminarNotFound
	}
	sts, err := s.Repo.Students(code)
	if err != nil {
		return ErrSeminarNotFound
	}
	if !hasStudent(sts, student) {
		return ErrSeminarRule
	}
	remaining := make([]string, 0, len(sts))
	removed := false
	for _, x := range sts {
		if !removed && x == student {
			removed = true
			continue
		}
		remaining = append(remaining, x)
	}
	return s.Repo.SetStudents(code, remaining)
}

// Transfer moves a student from one seminar to another. It either succeeds
// completely or leaves both seminars unchanged.
func (s *SeminarService) Transfer(student, from, to string) error {
	if _, err := s.Repo.Get(from); err != nil {
		return ErrSeminarNotFound
	}
	toSem, err := s.Repo.Get(to)
	if err != nil {
		return ErrSeminarNotFound
	}
	fromSts, err := s.Repo.Students(from)
	if err != nil {
		return ErrSeminarNotFound
	}
	toSts, err := s.Repo.Students(to)
	if err != nil {
		return ErrSeminarNotFound
	}
	if !hasStudent(fromSts, student) {
		return ErrSeminarRule
	}
	if hasStudent(toSts, student) {
		return ErrSeminarRule
	}
	if len(toSts) >= toSem.Seats {
		return ErrSeminarRule
	}
	remaining := make([]string, 0, len(fromSts))
	removed := false
	for _, x := range fromSts {
		if !removed && x == student {
			removed = true
			continue
		}
		remaining = append(remaining, x)
	}
	newTo := make([]string, 0, len(toSts)+1)
	newTo = append(newTo, toSts...)
	newTo = append(newTo, student)
	if err := s.Repo.SetStudents(from, remaining); err != nil {
		return err
	}
	return s.Repo.SetStudents(to, newTo)
}

// Cancel removes the seminar code and moves its students to target, in ascending
// name order, as far as target has free seats. Students already enrolled in target
// count as placed. It returns the students that could not be placed, in ascending
// order. Checks run before any change, so a refused cancel leaves everything intact.
func (s *SeminarService) Cancel(code, target string) ([]string, error) {
	if _, err := s.Repo.Get(code); err != nil {
		return nil, ErrSeminarNotFound
	}
	if target == code {
		return nil, ErrSeminarRule
	}
	tgt, err := s.Repo.Get(target)
	if err != nil {
		return nil, ErrSeminarNotFound
	}
	students, err := s.Repo.Students(code)
	if err != nil {
		return nil, ErrSeminarNotFound
	}
	toSts, err := s.Repo.Students(target)
	if err != nil {
		return nil, ErrSeminarNotFound
	}
	free := tgt.Seats - len(toSts)
	unplaced := make([]string, 0)
	added := make([]string, 0)
	for _, st := range students {
		if hasStudent(toSts, st) {
			continue
		}
		if free > 0 {
			added = append(added, st)
			free--
		} else {
			unplaced = append(unplaced, st)
		}
	}
	if len(added) > 0 {
		newTo := make([]string, 0, len(toSts)+len(added))
		newTo = append(newTo, toSts...)
		newTo = append(newTo, added...)
		if err := s.Repo.SetStudents(target, newTo); err != nil {
			return nil, err
		}
	}
	s.Repo.removeSeminar(code)
	return unplaced, nil
}

// Schedule returns the sorted codes of seminars the student is enrolled in.
func (s *SeminarService) Schedule(student string) []string {
	out := make([]string, 0)
	for _, c := range s.Repo.Codes() {
		sts, err := s.Repo.Students(c)
		if err == nil && hasStudent(sts, student) {
			out = append(out, c)
		}
	}
	return out
}

// FreeSeats returns the number of unoccupied seats of a seminar.
func (s *SeminarService) FreeSeats(code string) (int, error) {
	sem, err := s.Repo.Get(code)
	if err != nil {
		return 0, ErrSeminarNotFound
	}
	sts, err := s.Repo.Students(code)
	if err != nil {
		return 0, ErrSeminarNotFound
	}
	return sem.Seats - len(sts), nil
}
