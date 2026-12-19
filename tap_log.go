package product

import "errors"

// ErrOrder is returned when a tap is earlier than the card's previous tap.
var ErrOrder = errors.New("tap out of order")

const maxTripMinutes = 180

// Ride is a boarding and its alighting; To is "" and End is -1 while half-finished.
type Ride struct {
	From, To   string
	Start, End int
}

// Log records taps per card. The zero value is ready to use.
type Log struct {
	cards map[string]*cardLog
}

type cardLog struct {
	rides []Ride
	open  bool
	last  int
	seen  bool
}

// Tap records a tap on a card at a station at the given minute.
func (l *Log) Tap(card, station string, minute int) error {
	if l.cards == nil {
		l.cards = make(map[string]*cardLog)
	}
	c := l.cards[card]
	if c == nil {
		c = &cardLog{}
		l.cards[card] = c
	}
	if c.seen && minute < c.last {
		return ErrOrder
	}
	if c.open {
		cur := &c.rides[len(c.rides)-1]
		if minute-cur.Start <= maxTripMinutes {
			cur.To = station
			cur.End = minute
			c.open = false
			c.last = minute
			c.seen = true
			return nil
		}
		// The open boarding went stale and stays half-finished.
		c.open = false
	}
	c.rides = append(c.rides, Ride{From: station, End: -1, Start: minute})
	c.open = true
	c.last = minute
	c.seen = true
	return nil
}

// Rides returns a copy of the card's rides, including the one in progress.
func (l *Log) Rides(card string) []Ride {
	if l == nil || l.cards == nil {
		return nil
	}
	c := l.cards[card]
	if c == nil {
		return nil
	}
	return append([]Ride(nil), c.rides...)
}
