package product

import (
	"errors"
	"fmt"
	"sort"
	"strconv"
	"strings"
)

// ErrClientNotFound is returned when a client ID does not exist.
var ErrClientNotFound = errors.New("client not found")

// ErrDuplicateClient is returned when adding a client whose ID already exists.
var ErrDuplicateClient = errors.New("duplicate client")

// ErrBadDump is returned when dump text cannot be loaded.
var ErrBadDump = errors.New("bad dump")

// ClientRepo is an in-memory client store.
type ClientRepo struct {
	items map[int]Client
}

// NewClientRepo returns an empty repository.
func NewClientRepo() *ClientRepo {
	return &ClientRepo{items: make(map[int]Client)}
}

// Add stores a new client; an existing ID yields ErrDuplicateClient.
func (r *ClientRepo) Add(c Client) error {
	if r.items == nil {
		r.items = make(map[int]Client)
	}
	if _, ok := r.items[c.ID]; ok {
		return ErrDuplicateClient
	}
	r.items[c.ID] = c
	return nil
}

// Get returns the client with the given ID.
func (r *ClientRepo) Get(id int) (Client, error) {
	c, ok := r.items[id]
	if !ok {
		return Client{}, ErrClientNotFound
	}
	return c, nil
}

// Update replaces an existing client with the same ID.
func (r *ClientRepo) Update(c Client) error {
	if _, ok := r.items[c.ID]; !ok {
		return ErrClientNotFound
	}
	r.items[c.ID] = c
	return nil
}

// Remove deletes the client with the given ID.
func (r *ClientRepo) Remove(id int) error {
	if _, ok := r.items[id]; !ok {
		return ErrClientNotFound
	}
	delete(r.items, id)
	return nil
}

// All returns all clients sorted by ID.
func (r *ClientRepo) All() []Client {
	out := make([]Client, 0, len(r.items))
	for _, c := range r.items {
		out = append(out, c)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].ID < out[j].ID })
	return out
}

// Dump serializes the repository as lines id|name|phone sorted by ID, without a trailing newline.
func (r *ClientRepo) Dump() string {
	all := r.All()
	lines := make([]string, 0, len(all))
	for _, c := range all {
		lines = append(lines, fmt.Sprintf("%d|%s|%s", c.ID, c.Name, c.Phone))
	}
	return strings.Join(lines, "\n")
}

// LoadClients reads a repository from Dump-formatted text.
func LoadClients(text string) (*ClientRepo, error) {
	repo := NewClientRepo()
	if text == "" {
		return repo, nil
	}
	text = strings.TrimSuffix(text, "\n")
	for _, line := range strings.Split(text, "\n") {
		parts := strings.Split(line, "|")
		if len(parts) != 3 {
			return nil, ErrBadDump
		}
		id, err := strconv.Atoi(parts[0])
		if err != nil {
			return nil, ErrBadDump
		}
		c, err := NewClient(id, parts[1], parts[2])
		if err != nil {
			return nil, ErrBadDump
		}
		if err := repo.Add(c); err != nil {
			return nil, ErrBadDump
		}
	}
	return repo, nil
}
