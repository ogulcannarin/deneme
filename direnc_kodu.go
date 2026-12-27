package product

import (
	"errors"
	"strconv"
	"strings"
)

// ErrBandCount is returned when the number of color bands is not 4 or 5.
var ErrBandCount = errors.New("wrong number of color bands")

// ErrUnknownColor is returned when a band name is not a valid color for its position.
var ErrUnknownColor = errors.New("unknown color band")

// Resistance is the decoded value of a resistor.
type Resistance struct {
	Ohms             float64
	TolerancePercent float64
	Text             string
}

// digitColors maps Turkish color names to significant digit values.
var digitColors = map[string]int{
	"siyah":     0,
	"kahverengi": 1,
	"kırmızı":   2,
	"turuncu":   3,
	"sarı":      4,
	"yeşil":     5,
	"mavi":      6,
	"mor":       7,
	"gri":       8,
	"beyaz":     9,
}

// multiplierExp maps color names to the power of ten of the multiplier.
var multiplierExp = map[string]int{
	"siyah":     0,
	"kahverengi": 1,
	"kırmızı":   2,
	"turuncu":   3,
	"sarı":      4,
	"yeşil":     5,
	"mavi":      6,
	"mor":       7,
	"gri":       8,
	"beyaz":     9,
	"altın":     -1,
	"gümüş":     -2,
}

// toleranceColors maps color names to tolerance percentages.
var toleranceColors = map[string]float64{
	"kahverengi": 1,
	"kırmızı":   2,
	"yeşil":     0.5,
	"mavi":      0.25,
	"mor":       0.1,
	"gri":       0.05,
	"altın":     5,
	"gümüş":     10,
}

func normalize(s string) string {
	return strings.ToLower(strings.TrimSpace(s))
}

func pow10(n int) float64 {
	v := 1.0
	for i := 0; i < n; i++ {
		v *= 10
	}
	return v
}

func formatNumber(v float64) string {
	return strings.Replace(strconv.FormatFloat(v, 'f', -1, 64), ".", ",", 1)
}

func formatOhms(v float64) string {
	switch {
	case v >= 1e6:
		return formatNumber(v/1e6) + " MΩ"
	case v >= 1e3:
		return formatNumber(v/1e3) + " kΩ"
	default:
		return formatNumber(v) + " Ω"
	}
}

// Decode reads 4 or 5 Turkish color bands and returns the resistance.
func Decode(bands ...string) (Resistance, error) {
	if len(bands) != 4 && len(bands) != 5 {
		return Resistance{}, ErrBandCount
	}
	norm := make([]string, len(bands))
	for i, b := range bands {
		norm[i] = normalize(b)
	}

	digitCount := len(norm) - 2
	n := 0
	for i := 0; i < digitCount; i++ {
		d, ok := digitColors[norm[i]]
		if !ok {
			return Resistance{}, ErrUnknownColor
		}
		n = n*10 + d
	}

	exp, ok := multiplierExp[norm[digitCount]]
	if !ok {
		return Resistance{}, ErrUnknownColor
	}

	tol, ok := toleranceColors[norm[digitCount+1]]
	if !ok {
		return Resistance{}, ErrUnknownColor
	}

	var ohms float64
	if exp >= 0 {
		ohms = float64(n) * pow10(exp)
	} else {
		ohms = float64(n) / pow10(-exp)
	}

	return Resistance{
		Ohms:             ohms,
		TolerancePercent: tol,
		Text:             formatOhms(ohms),
	}, nil
}
