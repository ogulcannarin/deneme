package product

// Line is one ride with the amount charged for it after discounts and cap.
type Line struct {
	Ride    Ride
	Charged int
}

// Report computes the charged lines and daily total for a card.
func Report(z *Zones, l *Log, card string) (lines []Line, total int, err error) {
	if z == nil {
		return nil, 0, ErrTariff
	}
	rides := l.Rides(card)
	var prev *Ride
	prevDiscount := false
	running := 0
	for i := range rides {
		r := rides[i]
		var fare int
		if r.End < 0 {
			if _, ok := z.zones[r.From]; !ok {
				return nil, 0, ErrStation
			}
			fare = z.MaxFare()
		} else {
			f, ferr := z.Fare(r.From, r.To)
			if ferr != nil {
				return nil, 0, ferr
			}
			fare = f
		}
		discount := false
		if !prevDiscount && prev != nil && prev.End >= 0 && r.Start-prev.End <= 30 {
			discount = true
			fare -= z.tariff.Base
		}
		prevDiscount = discount
		remaining := z.tariff.DailyCap - running
		if remaining < 0 {
			remaining = 0
		}
		charge := fare
		if charge > remaining {
			charge = remaining
		}
		running += charge
		lines = append(lines, Line{Ride: r, Charged: charge})
		prev = &rides[i]
	}
	return lines, running, nil
}
