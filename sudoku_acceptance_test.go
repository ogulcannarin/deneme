package product_test

import (
    "errors"
    "strings"
    "testing"

    "product"
)

const ex = "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"

const hard = "8..........36......7..9.2...5...7.......457.....1...3...1....68..85...1..9....4.."

func mustParse(t *testing.T, s string) product.Grid {
    t.Helper()
    g, err := product.Parse(s)
    if err != nil {
        t.Fatalf("Parse(%q) returned error %v", s, err)
    }
    return g
}

func rowsOf(s string) []string {
    var out []string
    for i := 0; i < 9; i++ {
        out = append(out, s[i*9:(i+1)*9])
    }
    return out
}

func expectFormat(t *testing.T, s string) {
    t.Helper()
    _, err := product.Parse(s)
    if !errors.Is(err, product.ErrFormat) {
        t.Fatalf("Parse(%q) error = %v, want ErrFormat", s, err)
    }
}

func expectErr(t *testing.T, err, want error) {
    t.Helper()
    if !errors.Is(err, want) {
        t.Fatalf("error = %v, want %v", err, want)
    }
}

func checkSolved(t *testing.T, sol, givens product.Grid) {
    t.Helper()
    for r := 0; r < 9; r++ {
        for c := 0; c < 9; c++ {
            if sol[r][c] < 1 || sol[r][c] > 9 {
                t.Fatalf("cell (%d,%d) = %d, want a digit 1-9", r, c, sol[r][c])
            }
            if givens[r][c] != 0 && givens[r][c] != sol[r][c] {
                t.Fatalf("given at (%d,%d) = %d changed to %d", r, c, givens[r][c], sol[r][c])
            }
        }
    }
    if !sol.Valid() {
        t.Fatalf("solution is not valid")
    }
}

func equalInts(a, b []int) bool {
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

func TestParse(t *testing.T) {
    t.Run("Parse ignores spaces tabs and newlines between the 81 characters", func(t *testing.T) {
        rows := rowsOf(ex)
        spaced := strings.Join(rows, " \t\n ")
        if mustParse(t, spaced) != mustParse(t, ex) {
            t.Errorf("whitespace changed the parsed grid")
        }
    })
    t.Run("Parse reads 81 characters row by row from left to right into the grid", func(t *testing.T) {
        g := mustParse(t, ex)
        if g[0][0] != 5 || g[0][1] != 3 || g[0][4] != 7 || g[1][0] != 6 || g[8][8] != 9 {
            t.Errorf("cells read wrong: %v", g)
        }
    })
    t.Run("Parse accepts both dot and zero as an empty cell with value 0", func(t *testing.T) {
        g := mustParse(t, strings.Repeat(".", 40)+"0"+strings.Repeat("0.", 20))
        if g != (product.Grid{}) {
            t.Errorf("dots and zeros did not give an empty grid")
        }
    })
    t.Run("Parse accepts digits 1 and 9 as cell values 1 and 9", func(t *testing.T) {
        g := mustParse(t, strings.Repeat("1", 40)+"9"+strings.Repeat("9", 40))
        if g[0][0] != 1 || g[4][4] != 9 || g[8][8] != 9 {
            t.Errorf("digits 1 and 9 not stored: %v", g)
        }
    })
    t.Run("Parse returns ErrFormat for 80 characters", func(t *testing.T) {
        expectFormat(t, strings.Repeat(".", 80))
    })
    t.Run("Parse returns ErrFormat for 82 characters", func(t *testing.T) {
        expectFormat(t, strings.Repeat(".", 82))
    })
    t.Run("Parse returns ErrFormat for an empty input", func(t *testing.T) {
        expectFormat(t, "")
    })
    t.Run("Parse returns ErrFormat for a letter in the puzzle text", func(t *testing.T) {
        expectFormat(t, strings.Repeat(".", 40)+"x"+strings.Repeat(".", 40))
    })
}

func TestString(t *testing.T) {
    t.Run("String shows 9 rows of 9 characters with dots for empty cells and no trailing newline", func(t *testing.T) {
        var empty product.Grid
        want := strings.Repeat(strings.Repeat(".", 9)+"\n", 8) + strings.Repeat(".", 9)
        if got := empty.String(); got != want {
            t.Errorf("String() = %q, want %q", got, want)
        }
    })
    t.Run("String of a parsed puzzle reproduces the puzzle text", func(t *testing.T) {
        g := mustParse(t, ex)
        if got := g.String(); got != strings.Join(rowsOf(ex), "\n") {
            t.Errorf("String() = %q", got)
        }
    })
}

func TestValid(t *testing.T) {
    t.Run("Valid is true for the empty grid", func(t *testing.T) {
        var empty product.Grid
        if !empty.Valid() {
            t.Errorf("empty grid reported invalid")
        }
    })
    t.Run("Valid is true for the example puzzle", func(t *testing.T) {
        if !mustParse(t, ex).Valid() {
            t.Errorf("example puzzle reported invalid")
        }
    })
    t.Run("Valid is false when a row repeats a digit", func(t *testing.T) {
        var g product.Grid
        g[0][0] = 5
        g[0][8] = 5
        if g.Valid() {
            t.Errorf("row repeat reported valid")
        }
    })
    t.Run("Valid is false when a column repeats a digit", func(t *testing.T) {
        var g product.Grid
        g[0][0] = 5
        g[8][0] = 5
        if g.Valid() {
            t.Errorf("column repeat reported valid")
        }
    })
    t.Run("Valid is false when a 3x3 box repeats a digit", func(t *testing.T) {
        var g product.Grid
        g[0][0] = 1
        g[2][2] = 1
        if g.Valid() {
            t.Errorf("box repeat reported valid")
        }
    })
    t.Run("Valid is false when a cell holds the value 10 or -1", func(t *testing.T) {
        var g product.Grid
        g[4][4] = 10
        if g.Valid() {
            t.Errorf("value 10 reported valid")
        }
        g[4][4] = -1
        if g.Valid() {
            t.Errorf("value -1 reported valid")
        }
    })
    t.Run("Valid accepts the digit 9 and the empty value 0 in a cell", func(t *testing.T) {
        var g product.Grid
        g[0][0] = 9
        g[0][1] = 0
        if !g.Valid() {
            t.Errorf("digit 9 and empty cell reported invalid")
        }
    })
}

func TestSolve(t *testing.T) {
    t.Run("Solve returns the example solution whose first row is 534678912", func(t *testing.T) {
        sol, err := product.Solve(mustParse(t, ex))
        if err != nil {
            t.Fatalf("Solve error = %v", err)
        }
        first := strings.Split(sol.String(), "\n")[0]
        if first != "534678912" {
            t.Errorf("first row = %s, want 534678912", first)
        }
    })
    t.Run("Solve returns the complete grid that keeps every given digit of the example", func(t *testing.T) {
        sol, err := product.Solve(mustParse(t, ex))
        if err != nil {
            t.Fatalf("Solve error = %v", err)
        }
        checkSolved(t, sol, mustParse(t, ex))
    })
    t.Run("Solve does not change the grid it is given", func(t *testing.T) {
        g := mustParse(t, ex)
        orig := g
        sol, err := product.Solve(g)
        if err != nil {
            t.Fatalf("Solve error = %v", err)
        }
        if g != orig {
            t.Errorf("input grid was changed")
        }
        if sol[0][2] != 4 {
            t.Errorf("cell (0,2) = %d, want 4", sol[0][2])
        }
    })
    t.Run("Solve solves a hard puzzle whose first row is 812753649", func(t *testing.T) {
        givens := mustParse(t, hard)
        sol, err := product.Solve(givens)
        if err != nil {
            t.Fatalf("Solve error = %v", err)
        }
        checkSolved(t, sol, givens)
        if first := strings.Split(sol.String(), "\n")[0]; first != "812753649" {
            t.Errorf("first row = %s, want 812753649", first)
        }
    })
    t.Run("Solve returns ErrMultiple for the empty grid", func(t *testing.T) {
        var empty product.Grid
        _, err := product.Solve(empty)
        expectErr(t, err, product.ErrMultiple)
    })
    t.Run("Solve returns ErrUnsolvable for a grid with a repeated digit in a row", func(t *testing.T) {
        var g product.Grid
        g[0][0] = 5
        g[0][8] = 5
        _, err := product.Solve(g)
        expectErr(t, err, product.ErrUnsolvable)
    })
    t.Run("Solve returns ErrUnsolvable for a valid grid where an empty cell has no candidate", func(t *testing.T) {
        var g product.Grid
        for c := 0; c < 8; c++ {
            g[0][c] = c + 1
        }
        g[1][8] = 9
        _, err := product.Solve(g)
        expectErr(t, err, product.ErrUnsolvable)
    })
}

func TestCandidates(t *testing.T) {
    t.Run("Candidates of an empty cell in an empty grid are 1 to 9 in ascending order", func(t *testing.T) {
        var empty product.Grid
        got := product.Candidates(empty, 0, 0)
        if !equalInts(got, []int{1, 2, 3, 4, 5, 6, 7, 8, 9}) {
            t.Errorf("Candidates = %v", got)
        }
    })
    t.Run("Candidates excludes digits already in the row, column or box of the cell", func(t *testing.T) {
        var g product.Grid
        g[1][1] = 5
        g[4][0] = 7
        g[0][4] = 2
        got := product.Candidates(g, 0, 0)
        if !equalInts(got, []int{1, 3, 4, 6, 8, 9}) {
            t.Errorf("Candidates = %v, want [1 3 4 6 8 9]", got)
        }
    })
    t.Run("Candidates of the example cell at row 0 and column 2 are 1 2 and 4", func(t *testing.T) {
        got := product.Candidates(mustParse(t, ex), 0, 2)
        if !equalInts(got, []int{1, 2, 4}) {
            t.Errorf("Candidates = %v, want [1 2 4]", got)
        }
    })
    t.Run("Candidates returns an empty slice for a filled cell", func(t *testing.T) {
        got := product.Candidates(mustParse(t, ex), 0, 0)
        if len(got) != 0 {
            t.Errorf("Candidates of filled cell = %v, want empty", got)
        }
    })
}
