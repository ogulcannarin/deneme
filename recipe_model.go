package product

import (
	"errors"
	"strconv"
	"strings"
)

// ErrParse is returned for any malformed ingredient line or recipe text.
var ErrParse = errors.New("parse error")

// Ingredient is one quantity of a named item with an optional unit.
type Ingredient struct {
	Qty  float64
	Unit string
	Name string
}

// Recipe is a named dish with its serving count and ingredients.
type Recipe struct {
	Name     string
	Servings int
	Items    []Ingredient
}

var knownUnits = map[string]bool{
	"g": true, "kg": true, "ml": true, "l": true,
	"tsp": true, "tbsp": true, "cup": true,
}

// isNumeric reports whether a token starts like a number.
func isNumeric(tok string) bool {
	if tok == "" {
		return false
	}
	c := tok[0]
	return (c >= '0' && c <= '9') || c == '.'
}

func isFraction(tok string) bool {
	return strings.Contains(tok, "/")
}

func parsePlain(tok string) (float64, error) {
	if !isNumeric(tok) {
		return 0, ErrParse
	}
	v, err := strconv.ParseFloat(tok, 64)
	if err != nil {
		return 0, ErrParse
	}
	return v, nil
}

func parseFraction(tok string) (float64, error) {
	parts := strings.Split(tok, "/")
	if len(parts) != 2 {
		return 0, ErrParse
	}
	num, err1 := parsePlain(parts[0])
	den, err2 := parsePlain(parts[1])
	if err1 != nil || err2 != nil || den == 0 {
		return 0, ErrParse
	}
	return num / den, nil
}

// ParseIngredient parses a line such as "1 1/2 cup whole milk".
func ParseIngredient(line string) (Ingredient, error) {
	fields := strings.Fields(line)
	if len(fields) == 0 {
		return Ingredient{}, ErrParse
	}
	if !isNumeric(fields[0]) {
		return Ingredient{}, ErrParse
	}
	var qty float64
	var err error
	if isFraction(fields[0]) {
		qty, err = parseFraction(fields[0])
	} else {
		qty, err = parsePlain(fields[0])
	}
	if err != nil {
		return Ingredient{}, ErrParse
	}
	i := 1
	if i < len(fields) && isNumeric(fields[i]) {
		// Only a whole number followed by a fraction forms a mixed number.
		if isFraction(fields[i]) && !strings.ContainsAny(fields[0], "./") {
			frac, ferr := parseFraction(fields[i])
			if ferr != nil {
				return Ingredient{}, ErrParse
			}
			qty += frac
			i++
		} else {
			return Ingredient{}, ErrParse
		}
	}
	if !(qty > 0) {
		return Ingredient{}, ErrParse
	}
	rest := fields[i:]
	if len(rest) == 0 {
		return Ingredient{}, ErrParse
	}
	unit := ""
	if u := strings.ToLower(rest[0]); knownUnits[u] {
		unit = u
		rest = rest[1:]
	}
	if len(rest) == 0 {
		return Ingredient{}, ErrParse
	}
	name := strings.ToLower(strings.Join(rest, " "))
	return Ingredient{Qty: qty, Unit: unit, Name: name}, nil
}

func isDigits(s string) bool {
	if s == "" {
		return false
	}
	for _, c := range s {
		if c < '0' || c > '9' {
			return false
		}
	}
	return true
}

// ParseRecipe parses a recipe text: a "# Name" line, a "serves N" line,
// then one ingredient per line. Empty lines are ignored.
func ParseRecipe(text string) (Recipe, error) {
	var lines []string
	for _, l := range strings.Split(text, "\n") {
		if t := strings.TrimSpace(l); t != "" {
			lines = append(lines, t)
		}
	}
	if len(lines) < 2 {
		return Recipe{}, ErrParse
	}
	if !strings.HasPrefix(lines[0], "#") {
		return Recipe{}, ErrParse
	}
	name := strings.TrimSpace(lines[0][1:])
	if name == "" {
		return Recipe{}, ErrParse
	}
	f := strings.Fields(lines[1])
	if len(f) != 2 || strings.ToLower(f[0]) != "serves" || !isDigits(f[1]) {
		return Recipe{}, ErrParse
	}
	n, err := strconv.Atoi(f[1])
	if err != nil || n <= 0 {
		return Recipe{}, ErrParse
	}
	var items []Ingredient
	for _, l := range lines[2:] {
		it, perr := ParseIngredient(l)
		if perr != nil {
			return Recipe{}, ErrParse
		}
		items = append(items, it)
	}
	return Recipe{Name: name, Servings: n, Items: items}, nil
}
