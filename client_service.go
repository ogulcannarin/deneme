package product

import (
	"errors"
	"sort"
	"strings"
)

// ErrPhoneTaken is returned when registering a phone already in use.
var ErrPhoneTaken = errors.New("phone taken")

// ClientService provides registration and search on top of a ClientRepo.
type ClientService struct {
	Repo *ClientRepo
}

// NewClientService wraps the given repository.
func NewClientService(r *ClientRepo) *ClientService {
	return &ClientService{Repo: r}
}

func (s *ClientService) repo() *ClientRepo {
	if s.Repo == nil {
		s.Repo = NewClientRepo()
	}
	return s.Repo
}

// Register adds a new client with ID = max ID + 1 (or 1 when empty).
func (s *ClientService) Register(name, phone string) (Client, error) {
	r := s.repo()
	all := r.All()
	nextID := 1
	for _, c := range all {
		if c.ID >= nextID {
			nextID = c.ID + 1
		}
	}
	c, err := NewClient(nextID, name, phone)
	if err != nil {
		return Client{}, ErrBadClient
	}
	for _, other := range all {
		if other.Phone == phone {
			return Client{}, ErrPhoneTaken
		}
	}
	if err := r.Add(c); err != nil {
		return Client{}, err
	}
	return c, nil
}

// Rename changes the name of an existing client.
func (s *ClientService) Rename(id int, name string) (Client, error) {
	r := s.repo()
	c, err := r.Get(id)
	if err != nil {
		return Client{}, ErrClientNotFound
	}
	if !validName(name) {
		return Client{}, ErrBadClient
	}
	c.Name = name
	if err := r.Update(c); err != nil {
		return Client{}, err
	}
	return c, nil
}

// Remove deletes the client with the given ID; a missing ID yields ErrClientNotFound.
func (s *ClientService) Remove(id int) error {
	return s.repo().Remove(id)
}

// Search returns clients whose name starts with prefix (case-insensitive) or whose
// phone starts with prefix, each client once, sorted by name then ID.
func (s *ClientService) Search(prefix string) []Client {
	lp := strings.ToLower(prefix)
	out := make([]Client, 0)
	for _, c := range s.repo().All() {
		if strings.HasPrefix(strings.ToLower(c.Name), lp) || strings.HasPrefix(c.Phone, prefix) {
			out = append(out, c)
		}
	}
	sort.SliceStable(out, func(i, j int) bool {
		li := strings.ToLower(out[i].Name)
		lj := strings.ToLower(out[j].Name)
		if li != lj {
			return li < lj
		}
		return out[i].ID < out[j].ID
	})
	return out
}

// Export returns the repository dump text.
func (s *ClientService) Export() string {
	return s.repo().Dump()
}

// Import replaces the repository contents with the clients in text.
// On invalid text it returns ErrBadDump and leaves the repository unchanged.
func (s *ClientService) Import(text string) error {
	loaded, err := LoadClients(text)
	if err != nil {
		return ErrBadDump
	}
	s.repo().items = loaded.items
	return nil
}
