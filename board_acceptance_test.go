package product_test

import (
	"errors"
	"testing"

	"product"
)

type seqRand struct {
	vals []int
	i    int
}

func (s *seqRand) Intn(n int) int {
	v := s.vals[s.i]
	s.i++
	return v
}

func oneRow(a, b, c, d int) [4][4]int {
	return [4][4]int{{a, b, c, d}}
}

func expectMove(t *testing.T, b product.Board, dir product.Direction, want [4][4]int, wantMoved bool, wantGain int) {
	t.Helper()
	moved, gained, err := b.Move(dir)
	if err != nil {
		t.Fatalf("Move: beklenmeyen hata: %v", err)
	}
	if moved != wantMoved {
		t.Errorf("moved = %v, beklenen %v", moved, wantMoved)
	}
	if gained != wantGain {
		t.Errorf("gained = %d, beklenen %d", gained, wantGain)
	}
	if b.Cells != want {
		t.Errorf("tahta = %v, beklenen %v", b.Cells, want)
	}
}

func TestMove(t *testing.T) {
	t.Run("Sola kaydırma: sayılar sola kayar, boşluklar kapanır ve sıra korunur", func(t *testing.T) {
		expectMove(t, product.Board{Cells: oneRow(0, 2, 0, 4)}, product.Left, oneRow(2, 4, 0, 0), true, 0)
	})
	t.Run("Sola kaydırma: eşit iki karo birleşir, değer iki katına çıkar; [2,2,2,2] → [4,4,0,0]", func(t *testing.T) {
		expectMove(t, product.Board{Cells: oneRow(2, 2, 2, 2)}, product.Left, oneRow(4, 4, 0, 0), true, 8)
	})
	t.Run("Bir hamlede birleşen karo aynı hamlede yeniden birleşmez: [2,2,4,0] sola → [4,4,0,0], kazanç 4", func(t *testing.T) {
		expectMove(t, product.Board{Cells: oneRow(2, 2, 4, 0)}, product.Left, oneRow(4, 4, 0, 0), true, 4)
	})
	t.Run("[4,4,8,8] sola → [8,16,0,0], kazanç 24", func(t *testing.T) {
		expectMove(t, product.Board{Cells: oneRow(4, 4, 8, 8)}, product.Left, oneRow(8, 16, 0, 0), true, 24)
	})
	t.Run("[2,0,2,0] sola → [4,0,0,0], kazanç 4", func(t *testing.T) {
		expectMove(t, product.Board{Cells: oneRow(2, 0, 2, 0)}, product.Left, oneRow(4, 0, 0, 0), true, 4)
	})
	t.Run("Değişiklik yapmayan hamle moved=false, kazanç 0 ve tahtayı aynı bırakır", func(t *testing.T) {
		expectMove(t, product.Board{Cells: oneRow(2, 4, 8, 16)}, product.Left, oneRow(2, 4, 8, 16), false, 0)
	})
	t.Run("Sağa kaydırma: [2,2,2,2] → [0,0,4,4], kazanç 8", func(t *testing.T) {
		expectMove(t, product.Board{Cells: oneRow(2, 2, 2, 2)}, product.Right, oneRow(0, 0, 4, 4), true, 8)
	})
	t.Run("Sağa kaydırma: [0,2,0,4] → [0,0,2,4]", func(t *testing.T) {
		expectMove(t, product.Board{Cells: oneRow(0, 2, 0, 4)}, product.Right, oneRow(0, 0, 2, 4), true, 0)
	})
	t.Run("Yukarı kaydırma: sütun [2,0,2,0] → [4,0,0,0]", func(t *testing.T) {
		b := [4][4]int{{2, 0, 0, 0}, {0, 0, 0, 0}, {2, 0, 0, 0}, {0, 0, 0, 0}}
		expectMove(t, product.Board{Cells: b}, product.Up, [4][4]int{{4, 0, 0, 0}, {0, 0, 0, 0}, {0, 0, 0, 0}, {0, 0, 0, 0}}, true, 4)
	})
	t.Run("Aşağı kaydırma: sütun [2,2,0,0] → alt hücrede 4, diğerleri 0", func(t *testing.T) {
		b := [4][4]int{{2, 0, 0, 0}, {2, 0, 0, 0}, {0, 0, 0, 0}, {0, 0, 0, 0}}
		expectMove(t, product.Board{Cells: b}, product.Down, [4][4]int{{0, 0, 0, 0}, {0, 0, 0, 0}, {0, 0, 0, 0}, {4, 0, 0, 0}}, true, 4)
	})
	t.Run("Birden çok satırda kazanç, satırlardaki birleşmelerin değerlerinin toplamıdır: 4 + 8 = 12", func(t *testing.T) {
		b := [4][4]int{{2, 2, 0, 0}, {4, 4, 0, 0}, {0, 0, 0, 0}, {0, 0, 0, 0}}
		expectMove(t, product.Board{Cells: b}, product.Left, [4][4]int{{4, 0, 0, 0}, {8, 0, 0, 0}, {0, 0, 0, 0}, {0, 0, 0, 0}}, true, 12)
	})
	t.Run("Geçersiz yön Direction(9) ErrInvalidDirection hatası verir, tahta değişmez", func(t *testing.T) {
		b := product.Board{Cells: oneRow(2, 2, 0, 0)}
		moved, gained, err := b.Move(product.Direction(9))
		if !errors.Is(err, product.ErrInvalidDirection) {
			t.Errorf("hata = %v, beklenen ErrInvalidDirection", err)
		}
		if moved || gained != 0 {
			t.Errorf("moved = %v, gained = %d; beklenen false, 0", moved, gained)
		}
		if b.Cells != oneRow(2, 2, 0, 0) {
			t.Errorf("tahta değişti: %v", b.Cells)
		}
	})
}

func TestSpawn(t *testing.T) {
	t.Run("Spawn boş hücreye 2 yerleştirir ve true döndürür (Intn(10) sonucu 1-9 ise değer 2)", func(t *testing.T) {
		b := product.Board{}
		r := &seqRand{vals: []int{0, 1}}
		if !b.Spawn(r) {
			t.Fatalf("Spawn false döndürdü, beklenen true")
		}
		if b.Cells != oneRow(2, 0, 0, 0) {
			t.Errorf("tahta = %v, beklenen ilk hücrede 2", b.Cells)
		}
	})
	t.Run("Spawn değer 4 yerleştirir, Intn(10) sonucu 0 ise", func(t *testing.T) {
		b := product.Board{}
		r := &seqRand{vals: []int{0, 0}}
		b.Spawn(r)
		if b.Cells != oneRow(4, 0, 0, 0) {
			t.Errorf("tahta = %v, beklenen ilk hücrede 4", b.Cells)
		}
	})
	t.Run("Boş hücre seçimi: Intn(boş hücre sayısı) değeri satır sırasıyla boş hücreler listesinin indeksidir", func(t *testing.T) {
		b := product.Board{Cells: [4][4]int{{2, 4, 2, 4}, {4, 2, 0, 2}, {2, 4, 2, 4}, {0, 2, 4, 2}}}
		r := &seqRand{vals: []int{1, 5}}
		if !b.Spawn(r) {
			t.Fatalf("Spawn false döndürdü, beklenen true")
		}
		want := [4][4]int{{2, 4, 2, 4}, {4, 2, 0, 2}, {2, 4, 2, 4}, {2, 2, 4, 2}}
		if b.Cells != want {
			t.Errorf("tahta = %v, beklenen %v", b.Cells, want)
		}
	})
	t.Run("Tahtada tek boş hücre varsa Spawn onu doldurur", func(t *testing.T) {
		b := product.Board{Cells: [4][4]int{{2, 4, 2, 4}, {4, 2, 4, 2}, {2, 0, 2, 4}, {4, 2, 4, 2}}}
		r := &seqRand{vals: []int{0, 1}}
		if !b.Spawn(r) {
			t.Fatalf("Spawn false döndürdü, beklenen true")
		}
		if b.Cells[2][1] != 2 {
			t.Errorf("hücre (2,1) = %d, beklenen 2", b.Cells[2][1])
		}
	})
	t.Run("Dolu tahtada Spawn false döndürür, tahtayı değiştirmez ve rastgele kaynağı kullanmaz", func(t *testing.T) {
		full := [4][4]int{{2, 4, 2, 4}, {4, 2, 4, 2}, {2, 4, 2, 4}, {4, 2, 4, 2}}
		b := product.Board{Cells: full}
		r := &seqRand{}
		if b.Spawn(r) {
			t.Errorf("Spawn true döndürdü, beklenen false")
		}
		if b.Cells != full {
			t.Errorf("tahta değişti: %v", b.Cells)
		}
	})
}

func TestGameOver(t *testing.T) {
	t.Run("Dama tahtası (2 ve 4 satranç deseni) dolu ve birleşme yoksa Over true", func(t *testing.T) {
		b := product.Board{Cells: [4][4]int{{2, 4, 2, 4}, {4, 2, 4, 2}, {2, 4, 2, 4}, {4, 2, 4, 2}}}
		if !b.Over() {
			t.Errorf("Over = false, beklenen true")
		}
	})
	t.Run("Dolu tahtada yatay eşit komşu varsa Over false", func(t *testing.T) {
		b := product.Board{Cells: [4][4]int{{2, 2, 2, 4}, {4, 2, 4, 2}, {2, 4, 2, 4}, {4, 2, 4, 2}}}
		if b.Over() {
			t.Errorf("Over = true, beklenen false")
		}
	})
	t.Run("Dolu tahtada yalnızca dikey eşit komşu varsa Over false", func(t *testing.T) {
		b := product.Board{Cells: [4][4]int{{2, 4, 8, 16}, {2, 8, 16, 4}, {4, 16, 4, 8}, {8, 4, 2, 16}}}
		if b.Over() {
			t.Errorf("Over = true, beklenen false")
		}
	})
	t.Run("Boş hücresi olan tahtada Over false", func(t *testing.T) {
		b := product.Board{Cells: [4][4]int{{0, 4, 2, 4}, {4, 2, 4, 2}, {2, 4, 2, 4}, {4, 2, 4, 2}}}
		if b.Over() {
			t.Errorf("Over = true, beklenen false")
		}
	})
}

func TestBoardZeroValue(t *testing.T) {
	t.Run("Sıfır değerli Board boş 4x4 tahtadır: hiçbir hamle onu değiştirmez ve Spawn ilk hücreye bir karo ekler", func(t *testing.T) {
		var b product.Board
		moved, gained, err := b.Move(product.Left)
		if err != nil || moved || gained != 0 {
			t.Errorf("Move = (%v, %d, %v); beklenen (false, 0, nil)", moved, gained, err)
		}
		r := &seqRand{vals: []int{0, 1}}
		if !b.Spawn(r) {
			t.Fatalf("Spawn false döndürdü, beklenen true")
		}
		if b.Cells != oneRow(2, 0, 0, 0) {
			t.Errorf("tahta = %v, beklenen ilk hücrede 2", b.Cells)
		}
	})
}
