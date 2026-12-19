package product

import "errors"

// ErrStation is returned for a station that is not in the zone map.
var ErrStation = errors.New("unknown station")

// ErrTariff is returned for an invalid tariff or an empty station map.
var ErrTariff = errors.New("invalid tariff")

// Tariff holds the fare parameters, in kuruş.
type Tariff struct {
	Base, PerZone, DailyCap int
}

// Zones maps stations to zone numbers and computes fares.
type Zones struct {
	zones      map[string]int
	tariff     Tariff
	minZ, maxZ int
}

// NewZones validates the tariff and copies the station map.
func NewZones(stations map[string]int, tariff Tariff) (*Zones, error) {
	if len(stations) == 0 || tariff.Base < 1 || tariff.DailyCap < 1 || tariff.PerZone < 0 {
		return nil, ErrTariff
	}
	z := &Zones{zones: make(map[string]int, len(stations)), tariff: tariff}
	first := true
	for name, zone := range stations {
		z.zones[name] = zone
		if first || zone < z.minZ {
			z.minZ = zone
		}
		if first || zone > z.maxZ {
			z.maxZ = zone
		}
		first = false
	}
	return z, nil
}

// Fare returns Base + PerZone * |zone difference| between two stations.
func (z *Zones) Fare(from, to string) (int, error) {
	fz, ok := z.zones[from]
	if !ok {
		return 0, ErrStation
	}
	tz, ok := z.zones[to]
	if !ok {
		return 0, ErrStation
	}
	d := fz - tz
	if d < 0 {
		d = -d
	}
	return z.tariff.Base + z.tariff.PerZone*d, nil
}

// MaxFare is the highest fare possible between any two stations.
func (z *Zones) MaxFare() int {
	return z.tariff.Base + z.tariff.PerZone*(z.maxZ-z.minZ)
}
