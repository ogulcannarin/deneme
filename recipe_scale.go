package product

import (
	"errors"
	"math"
	"sort"
	"strconv"
	"strings"
)

// ErrServings is returned for a non-positive serving count.
var ErrServings = errors.New("invalid servings")

// Scale returns a copy of r scaled to the given number of servings.
// The input recipe and its Items are not modified.
func Scale(r Recipe, servings int) (Recipe, error) {
	if servings <= 0 || r.Servings <= 0 {
		return Recipe{}, ErrServings
	}
	f := float64(servings) / float64(r.Servings)
	var items []Ingredient
	if r.Items != nil {
		items = make([]Ingredient, len(r.Items))
		for i, it := range r.Items {
			it.Qty = it.Qty * f
			items[i] = it
		}
	}
	return Recipe{Name: r.Name, Servings: servings, Items: items}, nil
}

// ToBase converts an ingredient to its base unit and returns the value and
// dimension: "mass" (g), "volume" (ml) or "count".
func ToBase(ing Ingredient) (float64, string) {
	switch strings.ToLower(ing.Unit) {
	case "g":
		return ing.Qty, "mass"
	case "kg":
		return ing.Qty * 1000, "mass"
	case "ml":
		return ing.Qty, "volume"
	case "l":
		return ing.Qty * 1000, "volume"
	case "tsp":
		return ing.Qty * 5, "volume"
	case "tbsp":
		return ing.Qty * 15, "volume"
	case "cup":
		return ing.Qty * 240, "volume"
	}
	return ing.Qty, "count"
}

type shopKey struct {
	name string
	dim  string
}

func dimRank(d string) int {
	switch d {
	case "mass":
		return 0
	case "volume":
		return 1
	}
	return 2
}

// fmtNum rounds to two decimals and writes without trailing zeros.
func fmtNum(x float64) string {
	r := math.Round(x*100) / 100
	return strconv.FormatFloat(r, 'f', -1, 64)
}

// ShoppingList sums the ingredients of all recipes in base units and returns
// one line per (name, dimension), ordered by name and then mass, volume, count.
func ShoppingList(recipes []Recipe) []string {
	totals := map[shopKey]float64{}
	for _, r := range recipes {
		for _, it := range r.Items {
			v, d := ToBase(it)
			totals[shopKey{name: it.Name, dim: d}] += v
		}
	}
	keys := make([]shopKey, 0, len(totals))
	for k := range totals {
		keys = append(keys, k)
	}
	sort.Slice(keys, func(i, j int) bool {
		if keys[i].name != keys[j].name {
			return keys[i].name < keys[j].name
		}
		return dimRank(keys[i].dim) < dimRank(keys[j].dim)
	})
	out := make([]string, 0, len(keys))
	for _, k := range keys {
		v := totals[k]
		var line string
		switch k.dim {
		case "mass":
			if v >= 1000 {
				line = fmtNum(v/1000) + " kg " + k.name
			} else {
				line = fmtNum(v) + " g " + k.name
			}
		case "volume":
			if v >= 1000 {
				line = fmtNum(v/1000) + " l " + k.name
			} else {
				line = fmtNum(v) + " ml " + k.name
			}
		default:
			line = fmtNum(v) + " " + k.name
		}
		out = append(out, line)
	}
	return out
}
