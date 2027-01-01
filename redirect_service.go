package product

import (
	"errors"
	"strconv"
	"strings"
)

// ErrBadLink is returned for an invalid URL, an invalid custom code, or a code already in use.
var ErrBadLink = errors.New("geçersiz bağlantı")

// ErrCodeNotFound is returned when a code does not exist.
var ErrCodeNotFound = errors.New("kod bulunamadı")

type linkEntry struct {
	url  string
	hits int
}

// RedirectService stores short codes, their target URLs and click counts.
type RedirectService struct {
	links map[string]*linkEntry
}

// NewRedirectService returns an empty service.
func NewRedirectService() *RedirectService {
	return &RedirectService{links: map[string]*linkEntry{}}
}

func (s *RedirectService) ensure() {
	if s.links == nil {
		s.links = map[string]*linkEntry{}
	}
}

func validURL(u string) bool {
	return strings.HasPrefix(u, "http://") || strings.HasPrefix(u, "https://")
}

func validCode(c string) bool {
	if len(c) < 3 || len(c) > 12 {
		return false
	}
	for i := 0; i < len(c); i++ {
		ch := c[i]
		if !((ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9')) {
			return false
		}
	}
	return true
}

// Shorten stores url under code. An empty code produces the first unused lnkN.
func (s *RedirectService) Shorten(url, code string) (string, error) {
	s.ensure()
	if !validURL(url) {
		return "", ErrBadLink
	}
	if code == "" {
		for n := 1; ; n++ {
			c := "lnk" + strconv.Itoa(n)
			if _, ok := s.links[c]; !ok {
				code = c
				break
			}
		}
	} else if !validCode(code) {
		return "", ErrBadLink
	}
	if _, ok := s.links[code]; ok {
		return "", ErrBadLink
	}
	s.links[code] = &linkEntry{url: url}
	return code, nil
}

// Resolve returns the URL for code and counts one click.
func (s *RedirectService) Resolve(code string) (string, error) {
	s.ensure()
	e, ok := s.links[code]
	if !ok {
		return "", ErrCodeNotFound
	}
	e.hits++
	return e.url, nil
}

// Hits returns the click count for code without counting a click.
func (s *RedirectService) Hits(code string) (int, error) {
	s.ensure()
	e, ok := s.links[code]
	if !ok {
		return 0, ErrCodeNotFound
	}
	return e.hits, nil
}

// URL returns the URL for code without counting a click.
func (s *RedirectService) URL(code string) (string, error) {
	s.ensure()
	e, ok := s.links[code]
	if !ok {
		return "", ErrCodeNotFound
	}
	return e.url, nil
}

// Remove deletes code.
func (s *RedirectService) Remove(code string) error {
	s.ensure()
	if _, ok := s.links[code]; !ok {
		return ErrCodeNotFound
	}
	delete(s.links, code)
	return nil
}
