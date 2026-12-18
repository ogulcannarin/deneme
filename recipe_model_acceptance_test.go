package product_test

import (
	"errors"
	"math"
	"strings"
	"testing"

	"product"
)

func near(a, b float64) bool { return math.Abs(a-b) < 1e-9 }

func mustParse(t *testing.T, line string) product.Ingredient {
	t.Helper()
	ing, err := product.ParseIngredient(line)
	if err != nil {
		t.Fatalf("ParseIngredient(%q) unexpected error: %v", line, err)
	}
	return ing
}

func wantParseErr(t *testing.T, line string) {
	t.Helper()
	if _, err := product.ParseIngredient(line); !errors.Is(err, product.ErrParse) {
		t.Errorf("ParseIngredient(%q) error = %v, want ErrParse", line, err)
	}
}

func mustRecipe(t *testing.T, text string) product.Recipe {
	t.Helper()
	r, err := product.ParseRecipe(text)
	if err != nil {
		t.Fatalf("ParseRecipe unexpected error: %v", err)
	}
	return r
}

func checkIng(t *testing.T, got product.Ingredient, qty float64, unit, name string) {
	t.Helper()
	if !near(got.Qty, qty) || got.Unit != unit || got.Name != name {
		t.Errorf("got Qty=%v Unit=%q Name=%q, want Qty=%v Unit=%q Name=%q", got.Qty, got.Unit, got.Name, qty, unit, name)
	}
}

func ing(q float64, unit, name string) product.Ingredient {
	return product.Ingredient{Qty: q, Unit: unit, Name: name}
}

func rec(items ...product.Ingredient) product.Recipe {
	return product.Recipe{Name: "r", Servings: 1, Items: items}
}

func checkList(t *testing.T, got []string, want ...string) {
	t.Helper()
	if strings.Join(got, "|") != strings.Join(want, "|") {
		t.Errorf("got %q, want %q", got, want)
	}
}

func checkBase(t *testing.T, i product.Ingredient, q float64, dim string) {
	t.Helper()
	gq, gd := product.ToBase(i)
	if !near(gq, q) || gd != dim {
		t.Errorf("ToBase(%+v) = %v, %q; want %v, %q", i, gq, gd, q, dim)
	}
}

func TestParseIngredient(t *testing.T) {
	t.Run("an integer quantity gives Qty and the rest of the line is the name", func(t *testing.T) {
		checkIng(t, mustParse(t, "2 Eggs"), 2, "", "eggs")
	})
	t.Run("a decimal quantity such as 1.5 gives Qty 1.5", func(t *testing.T) {
		checkIng(t, mustParse(t, "1.5 kg Flour"), 1.5, "kg", "flour")
	})
	t.Run("a fraction quantity written with a slash gives its value", func(t *testing.T) {
		checkIng(t, mustParse(t, "1/2 cup Sugar"), 0.5, "cup", "sugar")
	})
	t.Run("a mixed number of a whole number and a fraction gives their sum", func(t *testing.T) {
		checkIng(t, mustParse(t, "1 1/2 Cup Whole Milk"), 1.5, "cup", "whole milk")
	})
	t.Run("the unit is matched case-insensitively and stored in lowercase", func(t *testing.T) {
		checkIng(t, mustParse(t, "3 TBSP Oil"), 3, "tbsp", "oil")
	})
	t.Run("each known unit g kg ml l tsp tbsp cup is recognised as unit", func(t *testing.T) {
		for _, u := range []string{"g", "kg", "ml", "l", "tsp", "tbsp", "cup"} {
			checkIng(t, mustParse(t, "2 "+u+" x"), 2, u, "x")
		}
	})
	t.Run("a word after the quantity that is not a known unit is part of the name and Unit is empty", func(t *testing.T) {
		checkIng(t, mustParse(t, "2 large eggs"), 2, "", "large eggs")
	})
	t.Run("the name words are joined with one space and stored in lowercase", func(t *testing.T) {
		checkIng(t, mustParse(t, "1 cup   Brown  SUGAR"), 1, "cup", "brown sugar")
	})
	t.Run("a quantity of 0.01 is accepted as greater than 0", func(t *testing.T) {
		checkIng(t, mustParse(t, "0.01 g Salt"), 0.01, "g", "salt")
	})
	t.Run("a quantity of 0 gives ErrParse", func(t *testing.T) {
		wantParseErr(t, "0 g salt")
	})
	t.Run("a negative quantity gives ErrParse", func(t *testing.T) {
		wantParseErr(t, "-1 cup milk")
	})
	t.Run("a fraction with zero denominator gives ErrParse", func(t *testing.T) {
		wantParseErr(t, "1/0 cup milk")
	})
	t.Run("a line with a unit but no name gives ErrParse", func(t *testing.T) {
		wantParseErr(t, "2 g")
	})
	t.Run("a line with a quantity and no name gives ErrParse", func(t *testing.T) {
		wantParseErr(t, "1 1/2")
	})
	t.Run("a first word that is not a number, such as few, gives ErrParse", func(t *testing.T) {
		wantParseErr(t, "few cups flour")
	})
	t.Run("a second number that is not a fraction gives ErrParse", func(t *testing.T) {
		wantParseErr(t, "1 2 cup flour")
	})
	t.Run("an empty line gives ErrParse", func(t *testing.T) {
		wantParseErr(t, "")
	})
}

func TestParseRecipe(t *testing.T) {
	t.Run("a title line and a serves line give Name and Servings and the other lines are ingredients", func(t *testing.T) {
		r := mustRecipe(t, "# Pancakes\nserves 4\n2 Eggs\n1 1/2 cup Milk\n")
		if r.Name != "Pancakes" || r.Servings != 4 || len(r.Items) != 2 {
			t.Fatalf("got %+v", r)
		}
		checkIng(t, r.Items[0], 2, "", "eggs")
		checkIng(t, r.Items[1], 1.5, "cup", "milk")
	})
	t.Run("empty lines are ignored", func(t *testing.T) {
		r := mustRecipe(t, "\n\n# Tea\n\nserves 2\n\n1 tsp Honey\n\n")
		if r.Name != "Tea" || r.Servings != 2 || len(r.Items) != 1 {
			t.Fatalf("got %+v", r)
		}
		checkIng(t, r.Items[0], 1, "tsp", "honey")
	})
	t.Run("serves 1 is accepted as a positive integer", func(t *testing.T) {
		r := mustRecipe(t, "# Soup\nserves 1\n1 l Water")
		if r.Servings != 1 {
			t.Errorf("Servings = %d, want 1", r.Servings)
		}
	})
	t.Run("a serves value that is not a positive integer gives ErrParse", func(t *testing.T) {
		for _, l := range []string{"serves 0", "serves -2", "serves 2.5", "serves many"} {
			_, err := product.ParseRecipe("# A\n" + l + "\n2 eggs")
			if !errors.Is(err, product.ErrParse) {
				t.Errorf("%q: error = %v, want ErrParse", l, err)
			}
		}
	})
	t.Run("a first line without # gives ErrParse", func(t *testing.T) {
		_, err := product.ParseRecipe("Pancakes\nserves 4\n2 eggs")
		if !errors.Is(err, product.ErrParse) {
			t.Errorf("error = %v, want ErrParse", err)
		}
	})
	t.Run("a missing serves line gives ErrParse", func(t *testing.T) {
		_, err := product.ParseRecipe("# Pancakes\n2 eggs\n1 cup milk")
		if !errors.Is(err, product.ErrParse) {
			t.Errorf("error = %v, want ErrParse", err)
		}
	})
	t.Run("an ingredient line that ParseIngredient rejects gives ErrParse", func(t *testing.T) {
		_, err := product.ParseRecipe("# A\nserves 2\nxyz")
		if !errors.Is(err, product.ErrParse) {
			t.Errorf("error = %v, want ErrParse", err)
		}
	})
	t.Run("empty text gives ErrParse", func(t *testing.T) {
		_, err := product.ParseRecipe("")
		if !errors.Is(err, product.ErrParse) {
			t.Errorf("error = %v, want ErrParse", err)
		}
	})
}

func TestScale(t *testing.T) {
	base := product.Recipe{Name: "Pancakes", Servings: 2, Items: []product.Ingredient{ing(1.5, "cup", "milk"), ing(2, "", "egg")}}
	t.Run("scaling to more servings multiplies quantities by servings over Servings and sets Servings", func(t *testing.T) {
		r, err := product.Scale(base, 4)
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if r.Servings != 4 || r.Name != "Pancakes" || len(r.Items) != 2 {
			t.Fatalf("got %+v", r)
		}
		checkIng(t, r.Items[0], 3, "cup", "milk")
		checkIng(t, r.Items[1], 4, "", "egg")
	})
	t.Run("scaling to fewer servings halves the quantities", func(t *testing.T) {
		r, err := product.Scale(product.Recipe{Name: "Rice", Servings: 4, Items: []product.Ingredient{ing(1, "cup", "rice")}}, 2)
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		checkIng(t, r.Items[0], 0.5, "cup", "rice")
	})
	t.Run("servings 1 is accepted", func(t *testing.T) {
		r, err := product.Scale(base, 1)
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if r.Servings != 1 {
			t.Errorf("Servings = %d, want 1", r.Servings)
		}
		checkIng(t, r.Items[0], 0.75, "cup", "milk")
	})
	t.Run("servings 0 gives ErrServings", func(t *testing.T) {
		_, err := product.Scale(base, 0)
		if !errors.Is(err, product.ErrServings) {
			t.Errorf("error = %v, want ErrServings", err)
		}
	})
	t.Run("negative servings give ErrServings", func(t *testing.T) {
		_, err := product.Scale(base, -1)
		if !errors.Is(err, product.ErrServings) {
			t.Errorf("error = %v, want ErrServings", err)
		}
	})
	t.Run("the input recipe and its Items are not modified", func(t *testing.T) {
		if _, err := product.Scale(base, 6); err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if base.Servings != 2 || base.Items[0].Qty != 1.5 || base.Items[1].Qty != 2 {
			t.Errorf("input changed: %+v", base)
		}
	})
}

func TestToBase(t *testing.T) {
	t.Run("kg is converted to grams with dimension mass", func(t *testing.T) {
		checkBase(t, ing(2, "kg", "flour"), 2000, "mass")
	})
	t.Run("g is kept as grams with dimension mass", func(t *testing.T) {
		checkBase(t, ing(250, "g", "flour"), 250, "mass")
	})
	t.Run("l is converted to millilitres with dimension volume", func(t *testing.T) {
		checkBase(t, ing(1.5, "l", "water"), 1500, "volume")
	})
	t.Run("ml is kept as millilitres with dimension volume", func(t *testing.T) {
		checkBase(t, ing(30, "ml", "water"), 30, "volume")
	})
	t.Run("tsp is converted with 5 millilitres per unit", func(t *testing.T) {
		checkBase(t, ing(2, "tsp", "honey"), 10, "volume")
	})
	t.Run("tbsp is converted with 15 millilitres per unit", func(t *testing.T) {
		checkBase(t, ing(1, "tbsp", "oil"), 15, "volume")
	})
	t.Run("cup is converted with 240 millilitres per unit", func(t *testing.T) {
		checkBase(t, ing(0.5, "cup", "milk"), 120, "volume")
	})
	t.Run("an item without unit keeps its quantity with dimension count", func(t *testing.T) {
		checkBase(t, ing(3, "", "egg"), 3, "count")
	})
}

func TestShoppingList(t *testing.T) {
	t.Run("mass from several recipes is summed and kg written with two decimals", func(t *testing.T) {
		got := product.ShoppingList([]product.Recipe{rec(ing(600, "g", "flour")), rec(ing(0.5, "kg", "flour"))})
		checkList(t, got, "1.1 kg flour")
	})
	t.Run("the same ingredient in two recipes is summed", func(t *testing.T) {
		got := product.ShoppingList([]product.Recipe{rec(ing(2, "", "egg")), rec(ing(1, "", "egg"))})
		checkList(t, got, "3 egg")
	})
	t.Run("volumes given in different units are converted to millilitres before summing", func(t *testing.T) {
		got := product.ShoppingList([]product.Recipe{rec(ing(1, "cup", "milk")), rec(ing(100, "ml", "milk"))})
		checkList(t, got, "340 ml milk")
	})
	t.Run("lines are ordered alphabetically by name", func(t *testing.T) {
		got := product.ShoppingList([]product.Recipe{rec(ing(1, "", "milk"), ing(1, "", "apple"), ing(1, "", "butter"))})
		checkList(t, got, "1 apple", "1 butter", "1 milk")
	})
	t.Run("for one name mass comes before volume before count", func(t *testing.T) {
		got := product.ShoppingList([]product.Recipe{rec(ing(2, "", "milk"), ing(1, "cup", "milk"), ing(100, "g", "milk"))})
		checkList(t, got, "100 g milk", "240 ml milk", "2 milk")
	})
	t.Run("a mass total of 999 g is written in grams", func(t *testing.T) {
		checkList(t, product.ShoppingList([]product.Recipe{rec(ing(999, "g", "sugar"))}), "999 g sugar")
	})
	t.Run("a mass total of exactly 1000 g is written as 1 kg", func(t *testing.T) {
		checkList(t, product.ShoppingList([]product.Recipe{rec(ing(1000, "g", "sugar"))}), "1 kg sugar")
	})
	t.Run("a volume total of 999 ml is written in millilitres", func(t *testing.T) {
		checkList(t, product.ShoppingList([]product.Recipe{rec(ing(999, "ml", "water"))}), "999 ml water")
	})
	t.Run("a volume total of exactly 1000 ml is written as 1 l", func(t *testing.T) {
		got := product.ShoppingList([]product.Recipe{rec(ing(500, "ml", "water")), rec(ing(500, "ml", "water"))})
		checkList(t, got, "1 l water")
	})
	t.Run("the threshold compares the raw total so 999.996 g gives 1000 g", func(t *testing.T) {
		checkList(t, product.ShoppingList([]product.Recipe{rec(ing(999.996, "g", "sugar"))}), "1000 g sugar")
	})
	t.Run("a total is rounded to two decimals and trailing zeros are not written", func(t *testing.T) {
		checkList(t, product.ShoppingList([]product.Recipe{rec(ing(1234, "g", "flour"))}), "1.23 kg flour")
	})
	t.Run("a count total of 1.5 is written as 1.5 without trailing zeros", func(t *testing.T) {
		got := product.ShoppingList([]product.Recipe{rec(ing(1, "", "egg")), rec(ing(0.5, "", "egg"))})
		checkList(t, got, "1.5 egg")
	})
}
