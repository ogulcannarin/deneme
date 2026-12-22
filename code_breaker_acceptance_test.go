package product_test

import (
	"errors"
	"product"
	"testing"
)

func allCodes() []string {
	cs := `RGBYOP`
	var out []string
	for a := 0; a < 6; a++ {
		for b := 0; b < 6; b++ {
			for c := 0; c < 6; c++ {
				for d := 0; d < 6; d++ {
					out = append(out, string([]byte{cs[a], cs[b], cs[c], cs[d]}))
				}
			}
		}
	}
	return out
}

// consistent counts the codes that would give results[i] for every guesses[i].
func consistent(guesses []string, results []product.Result) int {
	n := 0
	for _, c := range allCodes() {
		ok := true
		for i, g := range guesses {
			r, err := product.Score(c, g)
			if err != nil || r != results[i] {
				ok = false
				break
			}
		}
		if ok {
			n++
		}
	}
	return n
}

func mustGame(t *testing.T, secret string, n int) *product.Game {
	t.Helper()
	g, err := product.NewGame(secret, n)
	if err != nil {
		t.Fatalf(`NewGame(%q, %d) error: %v`, secret, n, err)
	}
	return g
}

func guessOK(t *testing.T, g *product.Game, code string) product.Result {
	t.Helper()
	r, err := g.Guess(code)
	if err != nil {
		t.Fatalf(`Guess(%q) error: %v`, code, err)
	}
	return r
}

func TestCodeBreaker(t *testing.T) {
	t.Run(`Score(RRGB, RGRR) Exact 1 ve Misplaced 2 döndürür`, func(t *testing.T) {
		r, err := product.Score(`RRGB`, `RGRR`)
		if err != nil {
			t.Fatalf(`unexpected error: %v`, err)
		}
		if r != (product.Result{Exact: 1, Misplaced: 2}) {
			t.Errorf(`Score(RRGB, RGRR) = %+v, want {1 2}`, r)
		}
	})

	t.Run(`Score aynı iki kod için Exact 4, Misplaced 0 döndürür`, func(t *testing.T) {
		r, err := product.Score(`RGBY`, `RGBY`)
		if err != nil {
			t.Fatalf(`unexpected error: %v`, err)
		}
		if r != (product.Result{Exact: 4, Misplaced: 0}) {
			t.Errorf(`Score(RGBY, RGBY) = %+v, want {4 0}`, r)
		}
	})

	t.Run(`Score hiçbir renk eşleşmediğinde {0, 0} döndürür`, func(t *testing.T) {
		r, err := product.Score(`PPPP`, `RRRR`)
		if err != nil {
			t.Fatalf(`unexpected error: %v`, err)
		}
		if r != (product.Result{Exact: 0, Misplaced: 0}) {
			t.Errorf(`Score(PPPP, RRRR) = %+v, want {0 0}`, r)
		}
	})

	t.Run(`Score yer değiştirmiş renkleri Misplaced olarak sayar: Score(RGBY, YBGR) = {0, 4}`, func(t *testing.T) {
		r, err := product.Score(`RGBY`, `YBGR`)
		if err != nil {
			t.Fatalf(`unexpected error: %v`, err)
		}
		if r != (product.Result{Exact: 0, Misplaced: 4}) {
			t.Errorf(`Score(RGBY, YBGR) = %+v, want {0 4}`, r)
		}
	})

	t.Run(`Score tekrarlı renklerde her renk için küçük adedi alır: Score(RGGB, GRRR) = {0, 2}`, func(t *testing.T) {
		r, err := product.Score(`RGGB`, `GRRR`)
		if err != nil {
			t.Fatalf(`unexpected error: %v`, err)
		}
		if r != (product.Result{Exact: 0, Misplaced: 2}) {
			t.Errorf(`Score(RGGB, GRRR) = %+v, want {0 2}`, r)
		}
	})

	t.Run(`Score geçersiz gizli kodda ya da tahminde ErrCode döndürür`, func(t *testing.T) {
		bad := []string{`RGB`, `RGBYY`, `rgby`, `RGBX`, ``, `RGB0`}
		for _, b := range bad {
			if _, err := product.Score(b, `RGBY`); !errors.Is(err, product.ErrCode) {
				t.Errorf(`Score(%q, RGBY) error = %v, want ErrCode`, b, err)
			}
			if _, err := product.Score(`RGBY`, b); !errors.Is(err, product.ErrCode) {
				t.Errorf(`Score(RGBY, %q) error = %v, want ErrCode`, b, err)
			}
		}
	})

	t.Run(`NewGame geçerli gizli kod ve maxTries 1 ile hatasız oyun oluşturur`, func(t *testing.T) {
		g, err := product.NewGame(`RGBY`, 1)
		if err != nil {
			t.Fatalf(`NewGame(RGBY, 1) error: %v`, err)
		}
		if g == nil {
			t.Fatalf(`NewGame(RGBY, 1) returned nil game`)
		}
	})

	t.Run(`NewGame maxTries 0 için ErrCode döndürür`, func(t *testing.T) {
		if _, err := product.NewGame(`RGBY`, 0); !errors.Is(err, product.ErrCode) {
			t.Errorf(`NewGame(RGBY, 0) error = %v, want ErrCode`, err)
		}
	})

	t.Run(`NewGame maxTries -1 için ErrCode döndürür`, func(t *testing.T) {
		if _, err := product.NewGame(`RGBY`, -1); !errors.Is(err, product.ErrCode) {
			t.Errorf(`NewGame(RGBY, -1) error = %v, want ErrCode`, err)
		}
	})

	t.Run(`NewGame geçersiz gizli kodda ErrCode döndürür`, func(t *testing.T) {
		bad := []string{`RGB`, `RGBYY`, `rgby`, `RGBX`, ``}
		for _, b := range bad {
			if _, err := product.NewGame(b, 5); !errors.Is(err, product.ErrCode) {
				t.Errorf(`NewGame(%q, 5) error = %v, want ErrCode`, b, err)
			}
		}
	})

	t.Run(`geçerli tahmin Result döndürür ve bir hak kullanır`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 3)
		r := guessOK(t, g, `RRRR`)
		if r != (product.Result{Exact: 1, Misplaced: 0}) {
			t.Errorf(`Guess(RRRR) = %+v, want {1 0}`, r)
		}
		if h := g.History(); len(h) != 1 {
			t.Errorf(`History length after one guess = %d, want 1`, len(h))
		}
	})

	t.Run(`geçersiz tahmin ErrCode döndürür ve hak harcamaz`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 1)
		if _, err := g.Guess(`RRR`); !errors.Is(err, product.ErrCode) {
			t.Fatalf(`Guess(RRR) error = %v, want ErrCode`, err)
		}
		if g.Over() {
			t.Errorf(`game over after an invalid guess`)
		}
		if len(g.History()) != 0 {
			t.Errorf(`History after an invalid guess has length %d, want 0`, len(g.History()))
		}
		guessOK(t, g, `RGBY`)
		if !g.Won() {
			t.Errorf(`Won false after the valid winning guess that followed an invalid one`)
		}
	})

	t.Run(`kazanıldıktan sonra Guess ErrOver döndürür`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 5)
		guessOK(t, g, `RGBY`)
		if _, err := g.Guess(`RRRR`); !errors.Is(err, product.ErrOver) {
			t.Errorf(`Guess after win error = %v, want ErrOver`, err)
		}
	})

	t.Run(`haklar bittikten sonra Guess ErrOver döndürür`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 2)
		guessOK(t, g, `RRRR`)
		guessOK(t, g, `PPPP`)
		if _, err := g.Guess(`RRRR`); !errors.Is(err, product.ErrOver) {
			t.Errorf(`Guess after all tries used error = %v, want ErrOver`, err)
		}
	})

	t.Run(`maxTries 2 ile birinci geçerli tahminden sonra oyun sürer, ikincisinden sonra biter`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 2)
		guessOK(t, g, `RRRR`)
		if g.Over() {
			t.Errorf(`Over true after 1 of 2 tries`)
		}
		guessOK(t, g, `PPPP`)
		if !g.Over() {
			t.Errorf(`Over false after 2 of 2 tries`)
		}
	})

	t.Run(`Exact 4 olan tahmin oyunu kazandırır: Won ve Over true olur`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 5)
		guessOK(t, g, `RRRR`)
		guessOK(t, g, `RGBY`)
		if !g.Won() {
			t.Errorf(`Won false after guessing the secret`)
		}
		if !g.Over() {
			t.Errorf(`Over false after winning`)
		}
	})

	t.Run(`kazanılmamış ve hakları bitmemiş oyunda Won false ve Over false döner`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 2)
		guessOK(t, g, `RRRR`)
		if g.Won() {
			t.Errorf(`Won true without an exact 4 guess`)
		}
		if g.Over() {
			t.Errorf(`Over true with a try still left`)
		}
	})

	t.Run(`tek hakla kazanılmayan tahminden sonra Over true ve Won false olur`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 1)
		guessOK(t, g, `RRRR`)
		if !g.Over() {
			t.Errorf(`Over false after the only try was used`)
		}
		if g.Won() {
			t.Errorf(`Won true without an exact 4 guess`)
		}
	})

	t.Run(`History geçerli tahminlerin sonuçlarını sırayla verir`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 5)
		guessOK(t, g, `RRRR`)
		guessOK(t, g, `RGRR`)
		want := []product.Result{{Exact: 1, Misplaced: 0}, {Exact: 2, Misplaced: 0}}
		got := g.History()
		if len(got) != len(want) {
			t.Fatalf(`History length = %d, want %d`, len(got), len(want))
		}
		for i := range want {
			if got[i] != want[i] {
				t.Errorf(`History[%d] = %+v, want %+v`, i, got[i], want[i])
			}
		}
	})

	t.Run(`History dönen dilimi değiştirmek oyunu etkilemez`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 5)
		guessOK(t, g, `RRRR`)
		h := g.History()
		h[0] = product.Result{Exact: 4, Misplaced: 0}
		if again := g.History(); again[0] != (product.Result{Exact: 1, Misplaced: 0}) {
			t.Errorf(`History changed after the returned slice was modified: %+v`, again[0])
		}
		if g.Won() {
			t.Errorf(`Won true after modifying the returned History slice`)
		}
	})

	t.Run(`tahmin yokken History boş döner`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 3)
		if n := len(g.History()); n != 0 {
			t.Errorf(`History length before any guess = %d, want 0`, n)
		}
	})

	t.Run(`tahmin yokken Remaining 1296 döndürür`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 3)
		if n := g.Remaining(); n != 1296 {
			t.Errorf(`Remaining before any guess = %d, want 1296`, n)
		}
	})

	t.Run(`RGBY gizli koddan sonra RRRR tahmini Remaining 500 döndürür`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 5)
		guessOK(t, g, `RRRR`)
		if n := g.Remaining(); n != 500 {
			t.Errorf(`Remaining after RRRR = %d, want 500`, n)
		}
	})

	t.Run(`gizli koda eşit tahminden sonra Remaining 1 döndürür`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 5)
		guessOK(t, g, `RGBY`)
		if n := g.Remaining(); n != 1 {
			t.Errorf(`Remaining after the secret was guessed = %d, want 1`, n)
		}
	})

	t.Run(`Remaining iki geçerli tahmin için tutarlı kodların sayısını verir`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 5)
		guessOK(t, g, `RRRR`)
		guessOK(t, g, `RGRR`)
		want := consistent([]string{`RRRR`, `RGRR`}, []product.Result{{Exact: 1, Misplaced: 0}, {Exact: 2, Misplaced: 0}})
		if n := g.Remaining(); n != want {
			t.Errorf(`Remaining after RRRR and RGRR = %d, want %d`, n, want)
		}
	})

	t.Run(`geçersiz tahmin Remaining değerini değiştirmez`, func(t *testing.T) {
		g := mustGame(t, `RGBY`, 5)
		guessOK(t, g, `RRRR`)
		before := g.Remaining()
		if _, err := g.Guess(`rrrr`); !errors.Is(err, product.ErrCode) {
			t.Fatalf(`Guess(rrrr) error = %v, want ErrCode`, err)
		}
		if after := g.Remaining(); after != before {
			t.Errorf(`Remaining changed from %d to %d after an invalid guess`, before, after)
		}
	})
}
