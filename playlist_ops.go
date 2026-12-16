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

// Remove deletes the first song with the given title.
func (p *Playlist) Remove(title string) error {
	for i, e := range p.songs {
		if e.Title == title {
			out := make([]Song, 0, len(p.songs)-1)
			out = append(out, p.songs[:i]...)
			out = append(out, p.songs[i+1:]...)
			p.songs = out
			return nil
		}
	}
	return ErrSongNotFound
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
