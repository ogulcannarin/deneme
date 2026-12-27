package product_test

import (
	"errors"
	"testing"

	"product"
)

func winPoint(t *testing.T, m *product.Match, p int) {
	t.Helper()
	if err := m.WinPoint(p); err != nil {
		t.Fatalf("WinPoint(%d) hata döndürdü: %v", p, err)
	}
}

func winPoints(t *testing.T, m *product.Match, p, n int) {
	t.Helper()
	for i := 0; i < n; i++ {
		winPoint(t, m, p)
	}
}

func playGames(t *testing.T, m *product.Match, winners ...int) {
	t.Helper()
	for _, w := range winners {
		winPoints(t, m, w, 4)
	}
}

func alternate(t *testing.T, m *product.Match, n int) {
	t.Helper()
	for i := 0; i < n; i++ {
		winPoint(t, m, 1+i%2)
	}
}

// toBreak plays 12 alternating games, giving 6-6 with no set won.
func toBreak(t *testing.T, m *product.Match) {
	t.Helper()
	for i := 0; i < 12; i++ {
		winPoints(t, m, 1+i%2, 4)
	}
}

func checkScore(t *testing.T, m *product.Match, sets, games [2]int, points [2]string) {
	t.Helper()
	s := m.Score()
	if s.Sets != sets {
		t.Errorf("set sayısı %v bekleniyordu, %v geldi", sets, s.Sets)
	}
	if s.Games != games {
		t.Errorf("oyun sayısı %v bekleniyordu, %v geldi", games, s.Games)
	}
	if s.Points != points {
		t.Errorf("puan %v bekleniyordu, %v geldi", points, s.Points)
	}
}

func TestTenisSkoru(t *testing.T) {
	t.Run("Yeni maçta iki oyuncunun da seti 0, oyunu 0, puanı 0 ve maç bitmemiş olur", func(t *testing.T) {
		m := product.NewMatch()
		checkScore(t, m, [2]int{0, 0}, [2]int{0, 0}, [2]string{"0", "0"})
		s := m.Score()
		if s.Winner != 0 || s.Finished {
			t.Errorf("maç bitmemiş olmalı, Winner=%d Finished=%v", s.Winner, s.Finished)
		}
	})

	t.Run("İki puan kazanan oyuncunun puanı 30, rakibinin puanı 0 olur", func(t *testing.T) {
		m := product.NewMatch()
		winPoints(t, m, 1, 2)
		checkScore(t, m, [2]int{0, 0}, [2]int{0, 0}, [2]string{"30", "0"})
	})

	t.Run("Dört puan kazanan oyuncu oyunu kazanır, oyun sayısı 1 olur ve puanlar 0 a döner", func(t *testing.T) {
		m := product.NewMatch()
		winPoints(t, m, 1, 4)
		checkScore(t, m, [2]int{0, 0}, [2]int{1, 0}, [2]string{"0", "0"})
	})

	t.Run("40-40 olunca her iki oyuncunun puanı Beraberlik olur", func(t *testing.T) {
		m := product.NewMatch()
		alternate(t, m, 6)
		checkScore(t, m, [2]int{0, 0}, [2]int{0, 0}, [2]string{"Beraberlik", "Beraberlik"})
	})

	t.Run("Beraberlikten sonra puan kazanan oyuncunun puanı Avantaj, rakibinin puanı 40 olur", func(t *testing.T) {
		m := product.NewMatch()
		alternate(t, m, 6)
		winPoint(t, m, 1)
		checkScore(t, m, [2]int{0, 0}, [2]int{0, 0}, [2]string{"Avantaj", "40"})
	})

	t.Run("Avantajlı oyuncu rakibin puanını alırsa skor yeniden Beraberlik olur ve oyun bitmez", func(t *testing.T) {
		m := product.NewMatch()
		alternate(t, m, 6)
		winPoint(t, m, 1)
		winPoint(t, m, 2)
		checkScore(t, m, [2]int{0, 0}, [2]int{0, 0}, [2]string{"Beraberlik", "Beraberlik"})
	})

	t.Run("Avantajlı oyuncu bir puan daha kazanırsa oyunu kazanır", func(t *testing.T) {
		m := product.NewMatch()
		alternate(t, m, 6)
		winPoints(t, m, 1, 2)
		checkScore(t, m, [2]int{0, 0}, [2]int{1, 0}, [2]string{"0", "0"})
	})

	t.Run("Beraberlikten iki puan üst üste kazanan 2 numaralı oyuncu oyunu kazanır", func(t *testing.T) {
		m := product.NewMatch()
		alternate(t, m, 6)
		winPoints(t, m, 2, 2)
		checkScore(t, m, [2]int{0, 0}, [2]int{0, 1}, [2]string{"0", "0"})
	})

	t.Run("40 puanındaki oyuncu rakibi 30 iken bir puan alırsa oyunu kazanır", func(t *testing.T) {
		m := product.NewMatch()
		winPoints(t, m, 1, 3)
		winPoints(t, m, 2, 2)
		checkScore(t, m, [2]int{0, 0}, [2]int{0, 0}, [2]string{"40", "30"})
		winPoint(t, m, 1)
		checkScore(t, m, [2]int{0, 0}, [2]int{1, 0}, [2]string{"0", "0"})
	})

	t.Run("Bir oyuncu 6 oyunu 0 kazanınca seti kazanır ve set sayısı 1 olur", func(t *testing.T) {
		m := product.NewMatch()
		playGames(t, m, 1, 1, 1, 1, 1, 1)
		if s := m.Score(); s.Sets != [2]int{1, 0} {
			t.Errorf("set sayısı [1 0] bekleniyordu, %v geldi", s.Sets)
		}
	})

	t.Run("Oyun sayıları 6-5 iken set bitmez", func(t *testing.T) {
		m := product.NewMatch()
		playGames(t, m, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1)
		checkScore(t, m, [2]int{0, 0}, [2]int{6, 5}, [2]string{"0", "0"})
	})

	t.Run("Oyun sayıları 6-5 den sonra öndeki oyuncu bir oyun daha kazanırsa seti kazanır", func(t *testing.T) {
		m := product.NewMatch()
		playGames(t, m, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1)
		if s := m.Score(); s.Sets != [2]int{1, 0} {
			t.Errorf("set sayısı [1 0] bekleniyordu, %v geldi", s.Sets)
		}
	})

	t.Run("Oyun sayıları 6-4 olunca öndeki oyuncu seti kazanır", func(t *testing.T) {
		m := product.NewMatch()
		playGames(t, m, 1, 1, 1, 1, 2, 2, 2, 2, 1, 1)
		if s := m.Score(); s.Sets != [2]int{1, 0} {
			t.Errorf("set sayısı [1 0] bekleniyordu, %v geldi", s.Sets)
		}
	})

	t.Run("Oyun sayıları 6-6 olunca set bitmez ve uzatma oyunu başlar", func(t *testing.T) {
		m := product.NewMatch()
		toBreak(t, m)
		checkScore(t, m, [2]int{0, 0}, [2]int{6, 6}, [2]string{"0", "0"})
	})

	t.Run("Uzatma oyununda 7 puanı önce alan oyuncu seti kazanır", func(t *testing.T) {
		m := product.NewMatch()
		toBreak(t, m)
		winPoints(t, m, 1, 7)
		if s := m.Score(); s.Sets != [2]int{1, 0} {
			t.Errorf("set sayısı [1 0] bekleniyordu, %v geldi", s.Sets)
		}
	})

	t.Run("Uzatma oyununda 6 puanla set bitmez, 7. puanla kazanılır", func(t *testing.T) {
		m := product.NewMatch()
		toBreak(t, m)
		winPoints(t, m, 1, 6)
		if s := m.Score(); s.Sets != [2]int{0, 0} {
			t.Errorf("6 puanla set bitmemeli, Sets=%v", s.Sets)
		}
		winPoint(t, m, 1)
		if s := m.Score(); s.Sets != [2]int{1, 0} {
			t.Errorf("7. puanla set kazanılmalı, Sets=%v", s.Sets)
		}
	})

	t.Run("Uzatma oyununda 7-6 iken set bitmez, 2 puan farkla kazanılana kadar devam eder", func(t *testing.T) {
		m := product.NewMatch()
		toBreak(t, m)
		alternate(t, m, 12)
		winPoint(t, m, 1)
		if s := m.Score(); s.Sets != [2]int{0, 0} {
			t.Errorf("7-6 iken set bitmemeli, Sets=%v", s.Sets)
		}
		winPoint(t, m, 1)
		if s := m.Score(); s.Sets != [2]int{1, 0} {
			t.Errorf("2 puan farkla set kazanılmalı, Sets=%v", s.Sets)
		}
	})

	t.Run("Uzatma oyununu 2 numaralı oyuncu kazanınca set sayısı 0,1 olur", func(t *testing.T) {
		m := product.NewMatch()
		toBreak(t, m)
		winPoints(t, m, 2, 7)
		if s := m.Score(); s.Sets != [2]int{0, 1} {
			t.Errorf("set sayısı [0 1] bekleniyordu, %v geldi", s.Sets)
		}
	})

	t.Run("Son sette de 6-6 olunca uzatma oyunu seti belirler", func(t *testing.T) {
		m := product.NewMatch()
		playGames(t, m, 1, 1, 1, 1, 1, 1)
		playGames(t, m, 2, 2, 2, 2, 2, 2)
		toBreak(t, m)
		winPoints(t, m, 2, 7)
		s := m.Score()
		if s.Sets != [2]int{1, 2} || s.Winner != 2 || !s.Finished {
			t.Errorf("son set uzatma ile 2 numaralı oyuncuya gitmeli, Sets=%v Winner=%d Finished=%v", s.Sets, s.Winner, s.Finished)
		}
	})

	t.Run("İlk iki seti kazanan oyuncu maçı kazanır; Winner 1 ve Finished true olur", func(t *testing.T) {
		m := product.NewMatch()
		playGames(t, m, 1, 1, 1, 1, 1, 1)
		playGames(t, m, 1, 1, 1, 1, 1, 1)
		s := m.Score()
		if s.Sets != [2]int{2, 0} || s.Winner != 1 || !s.Finished {
			t.Errorf("maç 1 numaralı oyuncuya bitmeli, Sets=%v Winner=%d Finished=%v", s.Sets, s.Winner, s.Finished)
		}
	})

	t.Run("Bir set kazanılmış ama maç bitmemişken Winner 0 ve Finished false olur", func(t *testing.T) {
		m := product.NewMatch()
		playGames(t, m, 1, 1, 1, 1, 1, 1)
		s := m.Score()
		if s.Sets != [2]int{1, 0} || s.Winner != 0 || s.Finished {
			t.Errorf("maç bitmemeli, Sets=%v Winner=%d Finished=%v", s.Sets, s.Winner, s.Finished)
		}
	})

	t.Run("Geçersiz oyuncu 0 ile WinPoint ErrInvalidPlayer hatası döndürür", func(t *testing.T) {
		m := product.NewMatch()
		err := m.WinPoint(0)
		if !errors.Is(err, product.ErrInvalidPlayer) {
			t.Errorf("ErrInvalidPlayer bekleniyordu, %v geldi", err)
		}
	})

	t.Run("Geçersiz oyuncu 3 ile WinPoint ErrInvalidPlayer hatası döndürür", func(t *testing.T) {
		m := product.NewMatch()
		err := m.WinPoint(3)
		if !errors.Is(err, product.ErrInvalidPlayer) {
			t.Errorf("ErrInvalidPlayer bekleniyordu, %v geldi", err)
		}
	})

	t.Run("Oyuncu 1 veya 2 ile WinPoint hata döndürmez", func(t *testing.T) {
		m := product.NewMatch()
		if err := m.WinPoint(1); err != nil {
			t.Errorf("oyuncu 1 için hata beklenmiyordu: %v", err)
		}
		if err := m.WinPoint(2); err != nil {
			t.Errorf("oyuncu 2 için hata beklenmiyordu: %v", err)
		}
	})

	t.Run("Score her çağrıda o ana kadarki set, oyun ve puan durumunu verir", func(t *testing.T) {
		m := product.NewMatch()
		winPoint(t, m, 1)
		checkScore(t, m, [2]int{0, 0}, [2]int{0, 0}, [2]string{"15", "0"})
		winPoint(t, m, 2)
		winPoint(t, m, 1)
		checkScore(t, m, [2]int{0, 0}, [2]int{0, 0}, [2]string{"30", "15"})
	})
}
