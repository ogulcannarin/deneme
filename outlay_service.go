package product

import (
	"errors"
	"sort"
)

var (
	// ErrBadMonth is returned for a month that is not YYYY-AA with AA 01-12.
	ErrBadMonth = errors.New("bad month")
	// ErrBadCount is returned for a negative count.
	ErrBadCount = errors.New("bad count")
)

// OutlayService provides recording and reporting over an OutlayRepo.
type OutlayService struct {
	Repo *OutlayRepo
}

// NewOutlayService wraps the given repository.
func NewOutlayService(r *OutlayRepo) *OutlayService {
	return &OutlayService{Repo: r}
}

func (s *OutlayService) repo() *OutlayRepo {
	if s.Repo == nil {
		s.Repo = NewOutlayRepo()
	}
	if s.Repo.items == nil {
		s.Repo.items = make(map[int]Outlay)
	}
	return s.Repo
}

// Record adds a new outlay with the next ID.
func (s *OutlayService) Record(day, category string, cents int, note string) (Outlay, error) {
	r := s.repo()
	o, err := NewOutlay(r.maxID()+1, day, category, cents, note)
	if err != nil {
		return Outlay{}, ErrBadOutlay
	}
	if err := r.Add(o); err != nil {
		return Outlay{}, err
	}
	return o, nil
}

// MonthTotal returns the sum of cents for the YYYY-AA month.
func (s *OutlayService) MonthTotal(month string) (int, error) {
	if !validMonth(month) {
		return 0, ErrBadMonth
	}
	total := 0
	for _, o := range s.repo().items {
		if o.Day[:7] == month {
			total += o.Cents
		}
	}
	return total, nil
}

// ByCategory returns per-category cent totals for the YYYY-AA month.
func (s *OutlayService) ByCategory(month string) (map[string]int, error) {
	if !validMonth(month) {
		return nil, ErrBadMonth
	}
	res := make(map[string]int)
	for _, o := range s.repo().items {
		if o.Day[:7] == month {
			res[o.Category] += o.Cents
		}
	}
	return res, nil
}

// Largest returns the n largest outlays by Cents descending, then ID ascending.
func (s *OutlayService) Largest(n int) ([]Outlay, error) {
	if n < 0 {
		return nil, ErrBadCount
	}
	all := s.repo().byID()
	sort.SliceStable(all, func(i, j int) bool {
		if all[i].Cents != all[j].Cents {
			return all[i].Cents > all[j].Cents
		}
		return all[i].ID < all[j].ID
	})
	if n > len(all) {
		n = len(all)
	}
	return all[:n], nil
}
