package product

import (
	"errors"
	"fmt"
	"strings"
)

// ErrBadSong is returned when a song has an empty title or artist, or fewer than 1 second.
var ErrBadSong = errors.New("bad song")

// Song is a single track in a playlist.
type Song struct {
	Title   string
	Artist  string
	Seconds int
}

// NewSong validates the inputs and returns a Song.
func NewSong(title, artist string, seconds int) (Song, error) {
	if strings.TrimSpace(title) == "" || strings.TrimSpace(artist) == "" || seconds < 1 {
		return Song{}, ErrBadSong
	}
	return Song{Title: title, Artist: artist, Seconds: seconds}, nil
}

// Length returns the duration formatted as m:ss with two-digit seconds.
func (s Song) Length() string {
	return fmt.Sprintf("%d:%02d", s.Seconds/60, s.Seconds%60)
}
