package product

import (
	"errors"
	"fmt"
)

var ErrDuplicateSong = errors.New("duplicate song")
var ErrSongNotFound = errors.New("song not found")
var ErrBadIndex = errors.New("bad index")

// Playlist is an ordered list of songs.
type Playlist struct {
	songs []Song
}

// NewPlaylist returns an empty playlist.
func NewPlaylist() *Playlist {
	return &Playlist{songs: []Song{}}
}

// Add appends a song unless one with the same title and artist already exists.
func (p *Playlist) Add(s Song) error {
	for _, e := range p.songs {
		if e.Title == s.Title && e.Artist == s.Artist {
			return ErrDuplicateSong
		}
	}
	p.songs = append(p.songs, s)
	return nil
}

// Insert places a song at index i (0-based, 0..len). An index equal to the
// length appends. If the index is out of range, ErrBadIndex is returned. If a
// song with the same title and artist already exists, ErrDuplicateSong is
// returned. In both error cases the list is left unchanged.
func (p *Playlist) Insert(i int, s Song) error {
	n := len(p.songs)
	if i < 0 || i > n {
		return ErrBadIndex
	}
	for _, e := range p.songs {
		if e.Title == s.Title && e.Artist == s.Artist {
			return ErrDuplicateSong
		}
	}
	out := make([]Song, 0, n+1)
	out = append(out, p.songs[:i]...)
	out = append(out, s)
	out = append(out, p.songs[i:]...)
	p.songs = out
	return nil
}

// Remove deletes every song with the given title, keeping the order of the
// remaining songs. If no song has that title, ErrSongNotFound is returned and
// the list is left unchanged.
func (p *Playlist) Remove(title string) error {
	out := make([]Song, 0, len(p.songs))
	found := false
	for _, e := range p.songs {
		if e.Title == title {
			found = true
			continue
		}
		out = append(out, e)
	}
	if !found {
		return ErrSongNotFound
	}
	p.songs = out
	return nil
}

// Move takes the song at index from and places it at index to (0-based).
// If either index is out of range, the list is left unchanged and ErrBadIndex is returned.
func (p *Playlist) Move(from, to int) error {
	n := len(p.songs)
	if from < 0 || from >= n || to < 0 || to >= n {
		return ErrBadIndex
	}
	s := p.songs[from]
	rest := make([]Song, 0, n-1)
	rest = append(rest, p.songs[:from]...)
	rest = append(rest, p.songs[from+1:]...)
	out := make([]Song, 0, n)
	out = append(out, rest[:to]...)
	out = append(out, s)
	out = append(out, rest[to:]...)
	p.songs = out
	return nil
}

// Titles returns the song titles in playlist order.
func (p *Playlist) Titles() []string {
	out := make([]string, 0, len(p.songs))
	for _, e := range p.songs {
		out = append(out, e.Title)
	}
	return out
}

// TotalLength returns the total duration as m:ss, or h:mm:ss when it is an hour or more.
func (p *Playlist) TotalLength() string {
	total := 0
	for _, e := range p.songs {
		total += e.Seconds
	}
	if total < 3600 {
		return fmt.Sprintf("%d:%02d", total/60, total%60)
	}
	return fmt.Sprintf("%d:%02d:%02d", total/3600, (total%3600)/60, total%60)
}

// FirstWithin returns a new playlist with the songs from the start of this
// playlist whose cumulative duration fits within the given number of seconds.
// Selection stops at the first song that does not fit. The returned playlist
// has its own slice, so the original list is never changed and changes to the
// result do not affect the original.
func (p *Playlist) FirstWithin(seconds int) *Playlist {
	out := make([]Song, 0, len(p.songs))
	total := 0
	for _, e := range p.songs {
		if total+e.Seconds > seconds {
			break
		}
		total += e.Seconds
		out = append(out, e)
	}
	return &Playlist{songs: out}
}
