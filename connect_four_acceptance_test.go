package product_test

import (
	"errors"
	"strings"
	"testing"

	"product"
)

func newG(t *testing.T, r, c, k int) *product.Game {
	t.Helper()
	g, err := product.NewGame(r, c, k)
	if err != nil {
		t.Fatalf("NewGame(%d,%d,%d): %v", r, c, k, err)
	}
	return g
}

func play(t *testing.T, g *product.Game, cols ...int) {
	t.Helper()
	for _, c := range cols {
		if _, err := g.Drop(c); err != nil {
			t.Fatalf("Drop(%d): %v", c, err)
		}
	}
}

func bs(b []string) string { return strings.Join(b, "|") }

func TestNewGame(t *testing.T) {
	t.Run("connect 2 ile 2x2 kabul edilir", func(t *testing.T) {
		g, err := product.NewGame(2, 2, 2)
		if err != nil || g == nil {
			t.Fatalf("NewGame(2,2,2) err=%v g=%v", err, g)
		}
	})
	t.Run("connect = max(rows, cols) sinir degeri kabul edilir", func(t *testing.T) {
		if _, err := product.NewGame(1, 3, 3); err != nil {
			t.Errorf("NewGame(1,3,3) err=%v", err)
		}
		if _, err := product.NewGame(3, 1, 3); err != nil {
			t.Errorf("NewGame(3,1,3) err=%v", err)
		}
	})
	t.Run("connect < 2 ise ErrConfig ve nil oyun", func(t *testing.T) {
		g, err := product.NewGame(3, 3, 1)
		if !errors.Is(err, product.ErrConfig) {
			t.Fatalf("err=%v, want ErrConfig", err)
		}
		if g != nil {
			t.Errorf("game should be nil on config error")
		}
	})
	t.Run("rows < 1 ise ErrConfig", func(t *testing.T) {
		if _, err := product.NewGame(0, 3, 2); !errors.Is(err, product.ErrConfig) {
			t.Errorf("err=%v, want ErrConfig", err)
		}
	})
	t.Run("cols < 1 ise ErrConfig", func(t *testing.T) {
		if _, err := product.NewGame(3, 0, 2); !errors.Is(err, product.ErrConfig) {
			t.Errorf("err=%v, want ErrConfig", err)
		}
	})
	t.Run("connect > max(rows, cols) ise ErrConfig", func(t *testing.T) {
		if _, err := product.NewGame(3, 3, 4); !errors.Is(err, product.ErrConfig) {
			t.Errorf("err=%v, want ErrConfig", err)
		}
	})
	t.Run("ilk sira oyuncu 1 ve tahta bos", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		if g.Turn() != 1 {
			t.Errorf("Turn=%d, want 1", g.Turn())
		}
		if got := bs(g.Board()); got != "...|...|..." {
			t.Errorf("Board=%q", got)
		}
	})
}

func TestDrop(t *testing.T) {
	t.Run("tas sutunun en alttaki bos hucresine duser ve satiri doner", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		for _, want := range []int{2, 1, 0} {
			r, err := g.Drop(0)
			if err != nil || r != want {
				t.Errorf("Drop(0) row=%d err=%v, want row %d", r, err, want)
			}
		}
	})
	t.Run("sira her gecerli hamlede degisir", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0)
		if g.Turn() != 2 {
			t.Errorf("Turn after 1 drop=%d, want 2", g.Turn())
		}
		play(t, g, 1)
		if g.Turn() != 1 {
			t.Errorf("Turn after 2 drops=%d, want 1", g.Turn())
		}
	})
	t.Run("sutun aralik disiysa ErrBadColumn", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		for _, c := range []int{-1, 3} {
			if _, err := g.Drop(c); !errors.Is(err, product.ErrBadColumn) {
				t.Errorf("Drop(%d) err=%v, want ErrBadColumn", c, err)
			}
		}
	})
	t.Run("dolu sutuna ErrColumnFull", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 0, 0)
		if _, err := g.Drop(0); !errors.Is(err, product.ErrColumnFull) {
			t.Errorf("err=%v, want ErrColumnFull", err)
		}
	})
	t.Run("oyun bitmisse sutun gecersiz olsa bile ErrGameOver", func(t *testing.T) {
		g := newG(t, 1, 3, 3)
		play(t, g, 0, 1, 2)
		if _, err := g.Drop(7); !errors.Is(err, product.ErrGameOver) {
			t.Errorf("Drop(7) err=%v, want ErrGameOver", err)
		}
		if _, err := g.Drop(0); !errors.Is(err, product.ErrGameOver) {
			t.Errorf("Drop(0) err=%v, want ErrGameOver", err)
		}
	})
	t.Run("hatali hamle tahtayi, sirayi ve gecmisi degistirmez", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 0, 0)
		if _, err := g.Drop(0); !errors.Is(err, product.ErrColumnFull) {
			t.Fatalf("err=%v, want ErrColumnFull", err)
		}
		if g.Turn() != 2 {
			t.Errorf("Turn=%d, want 2", g.Turn())
		}
		if got := bs(g.Board()); got != "...|O..|X.." && got != "...|...|X.." {
			if got != "X..|O..|X.." {
				t.Errorf("Board=%q changed by rejected drop", got)
			}
		}
		if err := g.Undo(); err != nil {
			t.Fatalf("Undo: %v", err)
		}
		if got := bs(g.Board()); got != "...|O..|X.." {
			t.Errorf("after Undo Board=%q, want ...|O..|X..", got)
		}
	})
}

func TestWinner(t *testing.T) {
	t.Run("yatay connect tas kazanir", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 0, 1, 1, 2)
		if g.Winner() != 1 {
			t.Errorf("Winner=%d, want 1", g.Winner())
		}
	})
	t.Run("dikey connect tas kazanir", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 1, 0, 1, 0)
		if g.Winner() != 1 {
			t.Errorf("Winner=%d, want 1", g.Winner())
		}
	})
	t.Run("asagidan yukariya capraz kazanir", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 1, 1, 2, 2, 0, 2)
		if g.Winner() != 1 {
			t.Errorf("Winner=%d, want 1", g.Winner())
		}
	})
	t.Run("yukaridan asagiya capraz kazanir", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 2, 0, 1, 0, 1, 1, 0)
		if g.Winner() != 1 {
			t.Errorf("Winner=%d, want 1", g.Winner())
		}
	})
	t.Run("ikinci oyuncu kazaninca 2 doner", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 1, 0, 1, 2, 1)
		if g.Winner() != 2 {
			t.Errorf("Winner=%d, want 2", g.Winner())
		}
	})
	t.Run("kazanan yokken 0 doner", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 1)
		if g.Winner() != 0 {
			t.Errorf("Winner=%d, want 0", g.Winner())
		}
	})
	t.Run("oyun bittikten sonra Drop ErrGameOver", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 0, 1, 1, 2)
		if _, err := g.Drop(2); !errors.Is(err, product.ErrGameOver) {
			t.Errorf("err=%v, want ErrGameOver", err)
		}
	})
}

func TestIsDraw(t *testing.T) {
	t.Run("tahta dolup kazanan yoksa true", func(t *testing.T) {
		g := newG(t, 1, 3, 3)
		play(t, g, 0, 1, 2)
		if !g.IsDraw() || g.Winner() != 0 {
			t.Errorf("IsDraw=%v Winner=%d, want true and 0", g.IsDraw(), g.Winner())
		}
	})
	t.Run("tahta dolmadan false", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0)
		if g.IsDraw() {
			t.Errorf("IsDraw=true on unfinished board")
		}
	})
}

func TestUndo(t *testing.T) {
	t.Run("son hamleyi geri alir, tahta ve sira eski haline doner", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 1)
		if err := g.Undo(); err != nil {
			t.Fatalf("Undo: %v", err)
		}
		if got := bs(g.Board()); got != "...|...|X.." {
			t.Errorf("Board=%q", got)
		}
		if g.Turn() != 2 {
			t.Errorf("Turn=%d, want 2", g.Turn())
		}
	})
	t.Run("kazanan hamleyi geri alinca oyun yeniden acilir", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 0, 1, 1, 2)
		if g.Winner() != 1 {
			t.Fatalf("Winner=%d, want 1 before undo", g.Winner())
		}
		if err := g.Undo(); err != nil {
			t.Fatalf("Undo: %v", err)
		}
		if g.Winner() != 0 || g.Turn() != 1 {
			t.Errorf("Winner=%d Turn=%d, want 0 and 1", g.Winner(), g.Turn())
		}
		if r, err := g.Drop(2); err != nil || r != 2 {
			t.Errorf("Drop(2) after undo row=%d err=%v, want 2", r, err)
		}
	})
	t.Run("beraberlik hamlesini geri almak IsDraw i false yapar", func(t *testing.T) {
		g := newG(t, 1, 3, 3)
		play(t, g, 0, 1, 2)
		if err := g.Undo(); err != nil {
			t.Fatalf("Undo: %v", err)
		}
		if g.IsDraw() {
			t.Errorf("IsDraw still true after undo")
		}
		if r, err := g.Drop(2); err != nil || r != 0 {
			t.Errorf("Drop(2) row=%d err=%v, want 0 and nil", r, err)
		}
	})
	t.Run("hamle yoksa ErrNothingToUndo", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		if err := g.Undo(); !errors.Is(err, product.ErrNothingToUndo) {
			t.Errorf("err=%v, want ErrNothingToUndo", err)
		}
	})
	t.Run("art arda Undo her seferinde bir onceki hamleyi geri alir", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 1, 2)
		for i := 0; i < 3; i++ {
			if err := g.Undo(); err != nil {
				t.Fatalf("Undo %d: %v", i, err)
			}
		}
		if got := bs(g.Board()); got != "...|...|..." {
			t.Errorf("Board=%q, want empty", got)
		}
		if err := g.Undo(); !errors.Is(err, product.ErrNothingToUndo) {
			t.Errorf("4th Undo err=%v, want ErrNothingToUndo", err)
		}
	})
	t.Run("reddedilen hamle geri alma gecmisine girmez", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0)
		if _, err := g.Drop(9); !errors.Is(err, product.ErrBadColumn) {
			t.Fatalf("err=%v, want ErrBadColumn", err)
		}
		if err := g.Undo(); err != nil {
			t.Fatalf("Undo: %v", err)
		}
		if got := bs(g.Board()); got != "...|...|..." {
			t.Errorf("Board=%q, want empty", got)
		}
		if err := g.Undo(); !errors.Is(err, product.ErrNothingToUndo) {
			t.Errorf("err=%v, want ErrNothingToUndo", err)
		}
	})
}

func eqInts(a, b []int) bool {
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

func TestValidMoves(t *testing.T) {
	t.Run("bos tahtada tum sutunlar artan sirada", func(t *testing.T) {
		g := newG(t, 3, 4, 3)
		if got := g.ValidMoves(); !eqInts(got, []int{0, 1, 2, 3}) {
			t.Errorf("ValidMoves=%v", got)
		}
	})
	t.Run("dolu sutun listede yok", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 0, 0)
		if got := g.ValidMoves(); !eqInts(got, []int{1, 2}) {
			t.Errorf("ValidMoves=%v, want [1 2]", got)
		}
	})
	t.Run("oyun bitince bos", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 0, 1, 1, 2)
		if got := g.ValidMoves(); len(got) != 0 {
			t.Errorf("ValidMoves=%v, want empty", got)
		}
	})
}

func TestBoard(t *testing.T) {
	t.Run("satirlar ustten alta, bos nokta, X ve O", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 1, 0)
		if got := bs(g.Board()); got != "...|X..|XO." {
			t.Errorf("Board=%q, want ...|X..|XO.", got)
		}
	})
}

func TestBestMove(t *testing.T) {
	t.Run("oyun bittiginde -1", func(t *testing.T) {
		g := newG(t, 1, 3, 3)
		play(t, g, 0, 1, 2)
		if got := g.BestMove(); got != -1 {
			t.Errorf("BestMove=%d, want -1", got)
		}
	})
	t.Run("tahtayi degistirmez", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		play(t, g, 0, 1)
		before := bs(g.Board())
		_ = g.BestMove()
		if after := bs(g.Board()); after != before {
			t.Errorf("Board changed: %q -> %q", before, after)
		}
	})
	t.Run("kural 1 hemen kazandiran en kucuk sutunu secer", func(t *testing.T) {
		g := newG(t, 3, 4, 3)
		play(t, g, 0, 3, 1, 3)
		if got := g.BestMove(); got != 2 {
			t.Errorf("BestMove=%d, want 2", got)
		}
	})
	t.Run("kural 2 rakibin kazanma sutununu kapatir", func(t *testing.T) {
		g := newG(t, 3, 4, 3)
		play(t, g, 0, 3, 1, 3, 3)
		if got := g.BestMove(); got != 2 {
			t.Errorf("BestMove=%d, want 2", got)
		}
	})
	t.Run("kural 3 merkeze en yakin sutunu secer", func(t *testing.T) {
		g := newG(t, 3, 3, 3)
		if got := g.BestMove(); got != 1 {
			t.Errorf("BestMove=%d, want 1", got)
		}
	})
	t.Run("kural 3 esitlikte kucuk indeksi secer", func(t *testing.T) {
		g := newG(t, 3, 4, 3)
		if got := g.BestMove(); got != 1 {
			t.Errorf("BestMove=%d, want 1", got)
		}
		g2 := newG(t, 3, 3, 3)
		play(t, g2, 1, 1, 1)
		if got := g2.BestMove(); got != 0 {
			t.Errorf("BestMove with full center=%d, want 0", got)
		}
	})
}
