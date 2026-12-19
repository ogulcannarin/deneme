package product_test

import (
	"errors"
	"strings"
	"testing"

	"product"
)

func placeOK(t *testing.T, b *product.Board, name, at string, size int, vertical bool) {
	t.Helper()
	if err := b.Place(name, at, size, vertical); err != nil {
		t.Fatalf("Place(%q, %q, %d, %v) = %v, want nil", name, at, size, vertical, err)
	}
}

func startOK(t *testing.T, b *product.Board) {
	t.Helper()
	if err := b.Start(); err != nil {
		t.Fatalf("Start() = %v, want nil", err)
	}
}

func fireOK(t *testing.T, b *product.Board, at string) product.Shot {
	t.Helper()
	s, err := b.Fire(at)
	if err != nil {
		t.Fatalf("Fire(%q) = %v, want nil", at, err)
	}
	return s
}

func sameStrings(a, b []string) bool {
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		if a[i] != b[i] {
			return false
		}
	}
	return true
}

func emptyRender() string {
	rows := make([]string, 10)
	for i := range rows {
		rows[i] = ".........."
	}
	return strings.Join(rows, "\n")
}

func TestCells(t *testing.T) {
	t.Run("cell names A1 and J10 are valid corner cells", func(t *testing.T) {
		b := product.NewBoard()
		if err := b.Place("a", "A1", 1, false); err != nil {
			t.Errorf("Place at A1 = %v, want nil", err)
		}
		if err := b.Place("b", "J10", 1, false); err != nil {
			t.Errorf("Place at J10 = %v, want nil", err)
		}
		startOK(t, b)
		if got := b.Afloat(); !sameStrings(got, []string{"a", "b"}) {
			t.Errorf("Afloat() = %v, want [a b]", got)
		}
	})

	t.Run("lower-case, leading-zero, out-of-range and empty cell names are ErrCell", func(t *testing.T) {
		for _, at := range []string{"a1", "A01", "K1", "A0", "A11", "J0", "", "B"} {
			b := product.NewBoard()
			err := b.Place("x", at, 1, false)
			if !errors.Is(err, product.ErrCell) {
				t.Errorf("Place at %q = %v, want ErrCell", at, err)
			}
		}
	})

	t.Run("Fire with an invalid cell name after Start is ErrCell", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		startOK(t, b)
		for _, at := range []string{"j1", "K1"} {
			_, err := b.Fire(at)
			if !errors.Is(err, product.ErrCell) {
				t.Errorf("Fire(%q) = %v, want ErrCell", at, err)
			}
		}
	})
}

func TestPlace(t *testing.T) {
	t.Run("a ship placed horizontally runs to the right from its top-left cell", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 3, false)
		startOK(t, b)
		if s := fireOK(t, b, "C1"); !s.Hit {
			t.Errorf("Fire(C1) Hit = false, want true")
		}
		if s := fireOK(t, b, "A2"); s.Hit {
			t.Errorf("Fire(A2) Hit = true, want false")
		}
		if s := fireOK(t, b, "D1"); s.Hit {
			t.Errorf("Fire(D1) Hit = true, want false")
		}
	})

	t.Run("a ship placed vertically runs downwards from its top-left cell", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 3, true)
		startOK(t, b)
		if s := fireOK(t, b, "A3"); !s.Hit {
			t.Errorf("Fire(A3) Hit = false, want true")
		}
		if s := fireOK(t, b, "B1"); s.Hit {
			t.Errorf("Fire(B1) Hit = true, want false")
		}
	})

	t.Run("a ship that would leave the board is ErrPlacement and nothing is placed", func(t *testing.T) {
		b := product.NewBoard()
		cases := []struct {
			at       string
			size     int
			vertical bool
		}{{"I1", 3, false}, {"A9", 3, true}, {"J10", 2, false}, {"J10", 2, true}}
		for _, c := range cases {
			err := b.Place("x", c.at, c.size, c.vertical)
			if !errors.Is(err, product.ErrPlacement) {
				t.Errorf("Place(%q, %d, %v) = %v, want ErrPlacement", c.at, c.size, c.vertical, err)
			}
		}
		if err := b.Start(); !errors.Is(err, product.ErrPhase) {
			t.Errorf("Start() after only failed placements = %v, want ErrPhase", err)
		}
	})

	t.Run("a ship ending exactly on the last row or column is accepted", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "F10", 5, false)
		placeOK(t, b, "b", "A6", 5, true)
		startOK(t, b)
		if s := fireOK(t, b, "J10"); !s.Hit {
			t.Errorf("Fire(J10) Hit = false, want true")
		}
		if s := fireOK(t, b, "A10"); !s.Hit {
			t.Errorf("Fire(A10) Hit = false, want true")
		}
	})

	t.Run("size 0, 6 and -1 are ErrPlacement, size 1 and 5 are accepted", func(t *testing.T) {
		for _, size := range []int{0, 6, -1} {
			b := product.NewBoard()
			err := b.Place("x", "A1", size, false)
			if !errors.Is(err, product.ErrPlacement) {
				t.Errorf("Place with size %d = %v, want ErrPlacement", size, err)
			}
		}
		for _, size := range []int{1, 5} {
			b := product.NewBoard()
			if err := b.Place("x", "A1", size, false); err != nil {
				t.Errorf("Place with size %d = %v, want nil", size, err)
				continue
			}
			startOK(t, b)
			if got := b.Afloat(); !sameStrings(got, []string{"x"}) {
				t.Errorf("Afloat() with size %d = %v, want [x]", size, got)
			}
		}
	})

	t.Run("an empty ship name is ErrPlacement", func(t *testing.T) {
		b := product.NewBoard()
		if err := b.Place("", "A1", 1, false); !errors.Is(err, product.ErrPlacement) {
			t.Errorf("Place with empty name = %v, want ErrPlacement", err)
		}
	})

	t.Run("a ship name already used is ErrPlacement", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		if err := b.Place("a", "J10", 1, false); !errors.Is(err, product.ErrPlacement) {
			t.Errorf("Place with used name = %v, want ErrPlacement", err)
		}
	})

	t.Run("a ship overlapping another ship is ErrPlacement", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 3, false)
		if err := b.Place("b", "B1", 1, true); !errors.Is(err, product.ErrPlacement) {
			t.Errorf("Place overlapping = %v, want ErrPlacement", err)
		}
	})

	t.Run("a ship touching another ship side by side is ErrPlacement", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		if err := b.Place("b", "B1", 1, false); !errors.Is(err, product.ErrPlacement) {
			t.Errorf("Place at B1 next to A1 = %v, want ErrPlacement", err)
		}
		if err := b.Place("c", "A2", 1, false); !errors.Is(err, product.ErrPlacement) {
			t.Errorf("Place at A2 below A1 = %v, want ErrPlacement", err)
		}
	})

	t.Run("a ship touching another ship diagonally is ErrPlacement", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		if err := b.Place("b", "B2", 1, false); !errors.Is(err, product.ErrPlacement) {
			t.Errorf("Place at B2 diagonal to A1 = %v, want ErrPlacement", err)
		}
	})

	t.Run("ships one empty cell apart are accepted", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		placeOK(t, b, "b", "C1", 1, false)
		placeOK(t, b, "c", "A3", 1, false)
		placeOK(t, b, "d", "C3", 1, false)
		startOK(t, b)
		if got := b.Afloat(); !sameStrings(got, []string{"a", "b", "c", "d"}) {
			t.Errorf("Afloat() = %v, want [a b c d]", got)
		}
	})

	t.Run("a failed placement leaves nothing placed and its name stays free", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		if err := b.Place("b", "B2", 1, false); !errors.Is(err, product.ErrPlacement) {
			t.Fatalf("Place at B2 = %v, want ErrPlacement", err)
		}
		placeOK(t, b, "b", "C3", 1, false)
		if got := b.Afloat(); !sameStrings(got, []string{"a", "b"}) {
			t.Errorf("Afloat() = %v, want [a b]", got)
		}
	})

	t.Run("an invalid top-left cell with an invalid size is ErrCell, not ErrPlacement", func(t *testing.T) {
		b := product.NewBoard()
		if err := b.Place("a", "Z1", 0, false); !errors.Is(err, product.ErrCell) {
			t.Errorf("Place(Z1, size 0) = %v, want ErrCell", err)
		}
	})
}

func TestAfloat(t *testing.T) {
	t.Run("Afloat lists unsunk ships in placing order", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "c", "A1", 1, false)
		placeOK(t, b, "d", "C1", 1, false)
		placeOK(t, b, "e", "E1", 1, false)
		placeOK(t, b, "f", "G1", 1, false)
		startOK(t, b)
		if s := fireOK(t, b, "C1"); s.Sunk != "d" {
			t.Fatalf("Fire(C1) Sunk = %q, want d", s.Sunk)
		}
		if got := b.Afloat(); !sameStrings(got, []string{"c", "e", "f"}) {
			t.Errorf("Afloat() = %v, want [c e f]", got)
		}
	})

	t.Run("Afloat is empty when every ship is sunk", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "s", "A1", 1, false)
		startOK(t, b)
		if got := b.Afloat(); !sameStrings(got, []string{"s"}) {
			t.Fatalf("Afloat() before any shot = %v, want [s]", got)
		}
		fireOK(t, b, "A1")
		if got := b.Afloat(); len(got) != 0 {
			t.Errorf("Afloat() = %v, want empty", got)
		}
	})
}

func TestPhase(t *testing.T) {
	t.Run("Start without any ship is ErrPhase and placing stays open", func(t *testing.T) {
		b := product.NewBoard()
		if err := b.Start(); !errors.Is(err, product.ErrPhase) {
			t.Fatalf("Start() with no ships = %v, want ErrPhase", err)
		}
		placeOK(t, b, "a", "A1", 1, false)
		startOK(t, b)
	})

	t.Run("Place after Start is ErrPhase", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		startOK(t, b)
		if err := b.Place("b", "J10", 1, false); !errors.Is(err, product.ErrPhase) {
			t.Errorf("Place after Start = %v, want ErrPhase", err)
		}
	})

	t.Run("Place after Start with invalid arguments is still ErrPhase", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		startOK(t, b)
		if err := b.Place("", "Z9", 0, false); !errors.Is(err, product.ErrPhase) {
			t.Errorf("Place with invalid arguments after Start = %v, want ErrPhase", err)
		}
	})

	t.Run("a second Start is ErrPhase", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		startOK(t, b)
		if err := b.Start(); !errors.Is(err, product.ErrPhase) {
			t.Errorf("second Start() = %v, want ErrPhase", err)
		}
	})

	t.Run("Fire before Start is ErrPhase and changes nothing", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		if _, err := b.Fire("A1"); !errors.Is(err, product.ErrPhase) {
			t.Fatalf("Fire before Start = %v, want ErrPhase", err)
		}
		startOK(t, b)
		if s := fireOK(t, b, "A1"); !s.Hit {
			t.Errorf("Fire(A1) after Start Hit = false, want true")
		}
	})

	t.Run("Fire with an invalid cell name before Start is ErrPhase", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		if _, err := b.Fire("Z9"); !errors.Is(err, product.ErrPhase) {
			t.Errorf("Fire(Z9) before Start = %v, want ErrPhase", err)
		}
	})

	t.Run("Fire after the game is won is ErrPhase, even with an invalid cell name", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		startOK(t, b)
		if s := fireOK(t, b, "A1"); !s.Won {
			t.Fatalf("Fire(A1) Won = false, want true")
		}
		for _, at := range []string{"J10", "A1", "Z9"} {
			if _, err := b.Fire(at); !errors.Is(err, product.ErrPhase) {
				t.Errorf("Fire(%q) after win = %v, want ErrPhase", at, err)
			}
		}
	})
}

func TestFire(t *testing.T) {
	t.Run("a miss reports Hit false, no sunk ship and not won", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		placeOK(t, b, "b", "J10", 1, false)
		startOK(t, b)
		if s := fireOK(t, b, "E5"); s != (product.Shot{}) {
			t.Errorf("Fire(E5) = %+v, want all zero", s)
		}
		if s := fireOK(t, b, "A1"); !s.Hit {
			t.Errorf("Fire(A1) after a miss Hit = false, want true")
		}
	})

	t.Run("a hit that does not sink the ship reports Hit true and no sunk name", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 2, false)
		placeOK(t, b, "b", "J10", 1, false)
		startOK(t, b)
		s := fireOK(t, b, "A1")
		if !s.Hit || s.Sunk != "" || s.Won {
			t.Errorf("Fire(A1) = %+v, want Hit true, Sunk empty, Won false", s)
		}
	})

	t.Run("the shot that sinks a ship reports its name as Sunk", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 2, false)
		placeOK(t, b, "b", "J10", 1, false)
		startOK(t, b)
		fireOK(t, b, "A1")
		s := fireOK(t, b, "B1")
		if !s.Hit || s.Sunk != "a" || s.Won {
			t.Errorf("Fire(B1) = %+v, want Hit true, Sunk a, Won false", s)
		}
	})

	t.Run("the shot that sinks the last ship also reports Won", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 1, false)
		startOK(t, b)
		s := fireOK(t, b, "A1")
		if !s.Hit || s.Sunk != "a" || !s.Won {
			t.Errorf("Fire(A1) = %+v, want Hit true, Sunk a, Won true", s)
		}
	})

	t.Run("shooting again at a missed or hit cell is ErrRepeat", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 2, false)
		placeOK(t, b, "b", "J10", 1, false)
		startOK(t, b)
		fireOK(t, b, "E5")
		if _, err := b.Fire("E5"); !errors.Is(err, product.ErrRepeat) {
			t.Errorf("second Fire(E5) = %v, want ErrRepeat", err)
		}
		fireOK(t, b, "A1")
		if _, err := b.Fire("A1"); !errors.Is(err, product.ErrRepeat) {
			t.Errorf("second Fire(A1) = %v, want ErrRepeat", err)
		}
	})
}

func TestRender(t *testing.T) {
	t.Run("Render before any shot shows every cell as a dot", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 2, false)
		startOK(t, b)
		if got := b.Render(); got != emptyRender() {
			t.Errorf("Render() = %q, want %q", got, emptyRender())
		}
	})

	t.Run("Render has 10 lines of 10 characters, row 1 first, joined by newlines", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "J1", 1, false)
		placeOK(t, b, "b", "E5", 1, false)
		startOK(t, b)
		fireOK(t, b, "J1")
		fireOK(t, b, "A10")
		lines := strings.Split(b.Render(), "\n")
		if len(lines) != 10 {
			t.Fatalf("Render has %d lines, want 10", len(lines))
		}
		for i, l := range lines {
			if len(l) != 10 {
				t.Errorf("line %d has length %d, want 10", i+1, len(l))
			}
		}
		if lines[0][9] != '#' {
			t.Errorf("row 1 column J = %q, want '#'", lines[0][9])
		}
		if lines[9][0] != 'o' {
			t.Errorf("row 10 column A = %q, want 'o'", lines[9][0])
		}
	})

	t.Run("Render shows x for a hit, o for a miss and # on every cell of a sunk ship", func(t *testing.T) {
		b := product.NewBoard()
		placeOK(t, b, "a", "A1", 2, false)
		placeOK(t, b, "b", "J10", 1, false)
		startOK(t, b)
		fireOK(t, b, "A1")
		if got := strings.Split(b.Render(), "\n")[0]; got != "x........." {
			t.Errorf("row 1 after hit = %q, want %q", got, "x.........")
		}
		fireOK(t, b, "C3")
		if got := strings.Split(b.Render(), "\n")[2]; got != "..o......." {
			t.Errorf("row 3 after miss = %q, want %q", got, "..o.......")
		}
		fireOK(t, b, "B1")
		lines := strings.Split(b.Render(), "\n")
		if lines[0] != "##........" {
			t.Errorf("row 1 after sinking = %q, want %q", lines[0], "##........")
		}
		if lines[9] != ".........." {
			t.Errorf("row 10 = %q, want all dots (ship b not hit)", lines[9])
		}
	})
}

func TestErrors(t *testing.T) {
	t.Run("the four error values are distinct, match themselves with errors.Is, and Start without a ship is ErrPhase", func(t *testing.T) {
		if err := product.NewBoard().Start(); !errors.Is(err, product.ErrPhase) {
			t.Errorf("Start() without ships = %v, want ErrPhase", err)
		}
		all := []error{product.ErrCell, product.ErrPlacement, product.ErrPhase, product.ErrRepeat}
		for i := range all {
			if !errors.Is(all[i], all[i]) {
				t.Errorf("errors.Is(error %d, itself) = false, want true", i)
			}
			for j := range all {
				if i != j && errors.Is(all[i], all[j]) {
					t.Errorf("error %d matches error %d, want distinct", i, j)
				}
			}
		}
	})
}
