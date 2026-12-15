package product_test

import (
	"errors"
	"testing"

	"product"
)

func TestJobSpec(t *testing.T) {
	t.Run("Job alanları ID ve Priority ile okunabilir ve geçerli bir iş Validate'ten nil döner", func(t *testing.T) {
		j := product.Job{ID: "x", Priority: 2}
		if j.ID != "x" || j.Priority != 2 {
			t.Fatalf("alanlar yanlış: ID=%q Priority=%d", j.ID, j.Priority)
		}
		if err := j.Validate(); err != nil {
			t.Fatalf("geçerli iş için Validate nil dönmeli, dönen: %v", err)
		}
	})

	t.Run("ID boş olan iş Validate ile ErrInvalidJob verir", func(t *testing.T) {
		j := product.Job{ID: "", Priority: 3}
		if err := j.Validate(); !errors.Is(err, product.ErrInvalidJob) {
			t.Fatalf("ErrInvalidJob bekleniyordu, dönen: %v", err)
		}
	})

	t.Run("Priority 0, 6 ve -1 olan işler Validate ile ErrInvalidJob verir", func(t *testing.T) {
		for _, p := range []int{0, 6, -1} {
			j := product.Job{ID: "a", Priority: p}
			if err := j.Validate(); !errors.Is(err, product.ErrInvalidJob) {
				t.Errorf("Priority %d için ErrInvalidJob bekleniyordu, dönen: %v", p, err)
			}
		}
	})

	t.Run("Priority 1 ve 5 sınır değerleri ile boş olmayan ID geçerlidir", func(t *testing.T) {
		for _, p := range []int{1, 5} {
			j := product.Job{ID: "a", Priority: p}
			if err := j.Validate(); err != nil {
				t.Errorf("Priority %d için Validate nil dönmeli, dönen: %v", p, err)
			}
		}
	})

	t.Run("Priority 2, 3 ve 4 olan işler Validate ile nil döner", func(t *testing.T) {
		for _, p := range []int{2, 3, 4} {
			j := product.Job{ID: "b", Priority: p}
			if err := j.Validate(); err != nil {
				t.Errorf("Priority %d için Validate nil dönmeli, dönen: %v", p, err)
			}
		}
	})
}

func TestQueue(t *testing.T) {
	t.Run("NewQueue boş bir kuyruk döndürür ve Len 0'dır", func(t *testing.T) {
		q := product.NewQueue()
		if q == nil {
			t.Fatalf("NewQueue nil döndü")
		}
		if n := q.Len(); n != 0 {
			t.Errorf("Len 0 bekleniyordu, dönen: %d", n)
		}
	})

	t.Run("Geçerli ve yinelenmeyen iş Push ile eklenir, nil döner ve Len artar", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 3}); err != nil {
			t.Fatalf("geçerli iş için Push nil dönmeli, dönen: %v", err)
		}
		if n := q.Len(); n != 1 {
			t.Errorf("Push sonrası Len 1 bekleniyordu, dönen: %d", n)
		}
	})

	t.Run("Geçersiz iş Push ile ErrInvalidJob verir ve kuyruğa eklenmez", func(t *testing.T) {
		q := product.NewQueue()
		err := q.Push(product.Job{ID: "", Priority: 3})
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Fatalf("ErrInvalidJob bekleniyordu, dönen: %v", err)
		}
		if n := q.Len(); n != 0 {
			t.Errorf("geçersiz iş eklenmemeli, Len 0 bekleniyordu, dönen: %d", n)
		}
	})

	t.Run("Aynı ID'li iş zaten kuyruktaysa Push ErrDuplicate verir ve yenisi eklenmez", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("ilk Push nil dönmeli, dönen: %v", err)
		}
		err := q.Push(product.Job{ID: "a", Priority: 5})
		if !errors.Is(err, product.ErrDuplicate) {
			t.Fatalf("ErrDuplicate bekleniyordu, dönen: %v", err)
		}
		if n := q.Len(); n != 1 {
			t.Fatalf("Len 1 bekleniyordu, dönen: %d", n)
		}
		j, err := q.Pop()
		if err != nil {
			t.Fatalf("Pop hata vermemeli, dönen: %v", err)
		}
		if j.Priority != 2 {
			t.Errorf("kuyrukta kalan ilk iş önceliği 2 olmalı, dönen: %d", j.Priority)
		}
	})

	t.Run("Pop en yüksek öncelikli işi önce döndürür; 5, 1'den önce gelir", func(t *testing.T) {
		q := product.NewQueue()
		for _, j := range []product.Job{{ID: "p2", Priority: 2}, {ID: "p5", Priority: 5}, {ID: "p1", Priority: 1}} {
			if err := q.Push(j); err != nil {
				t.Fatalf("Push hata vermemeli, dönen: %v", err)
			}
		}
		want := []string{"p5", "p2", "p1"}
		for _, w := range want {
			j, err := q.Pop()
			if err != nil {
				t.Fatalf("Pop hata vermemeli, dönen: %v", err)
			}
			if j.ID != w {
				t.Errorf("sıradaki iş %q bekleniyordu, dönen: %q", w, j.ID)
			}
		}
	})

	t.Run("Eşit öncelikli işlerde Pop önce eklenen işi döndürür (FIFO)", func(t *testing.T) {
		q := product.NewQueue()
		for _, id := range []string{"a", "b", "c"} {
			if err := q.Push(product.Job{ID: id, Priority: 3}); err != nil {
				t.Fatalf("Push hata vermemeli, dönen: %v", err)
			}
		}
		for _, w := range []string{"a", "b", "c"} {
			j, err := q.Pop()
			if err != nil {
				t.Fatalf("Pop hata vermemeli, dönen: %v", err)
			}
			if j.ID != w {
				t.Errorf("sıradaki iş %q bekleniyordu, dönen: %q", w, j.ID)
			}
		}
	})

	t.Run("Pop döndürdüğü işi kuyruktan çıkarır ve Len azalır", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 4}); err != nil {
			t.Fatalf("Push hata vermemeli, dönen: %v", err)
		}
		if _, err := q.Pop(); err != nil {
			t.Fatalf("Pop hata vermemeli, dönen: %v", err)
		}
		if n := q.Len(); n != 0 {
			t.Errorf("Pop sonrası Len 0 bekleniyordu, dönen: %d", n)
		}
		if _, err := q.Pop(); !errors.Is(err, product.ErrEmpty) {
			t.Errorf("iş çıkarıldıktan sonra ErrEmpty bekleniyordu, dönen: %v", err)
		}
	})

	t.Run("Boş kuyrukta Pop ErrEmpty verir ve sıfır değerli Job döner", func(t *testing.T) {
		q := product.NewQueue()
		j, err := q.Pop()
		if !errors.Is(err, product.ErrEmpty) {
			t.Fatalf("ErrEmpty bekleniyordu, dönen: %v", err)
		}
		if j != (product.Job{}) {
			t.Errorf("hata durumunda sıfır Job bekleniyordu, dönen: %+v", j)
		}
	})

	t.Run("Len kuyruktaki iş sayısını Push ve Pop ile doğru izler", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 1}); err != nil {
			t.Fatalf("Push hata vermemeli, dönen: %v", err)
		}
		if err := q.Push(product.Job{ID: "b", Priority: 2}); err != nil {
			t.Fatalf("Push hata vermemeli, dönen: %v", err)
		}
		if n := q.Len(); n != 2 {
			t.Errorf("Len 2 bekleniyordu, dönen: %d", n)
		}
		if _, err := q.Pop(); err != nil {
			t.Fatalf("Pop hata vermemeli, dönen: %v", err)
		}
		if n := q.Len(); n != 1 {
			t.Errorf("Pop sonrası Len 1 bekleniyordu, dönen: %d", n)
		}
		if err := q.Push(product.Job{ID: "c", Priority: 3}); err != nil {
			t.Fatalf("Push hata vermemeli, dönen: %v", err)
		}
		if n := q.Len(); n != 2 {
			t.Errorf("Push sonrası Len 2 bekleniyordu, dönen: %d", n)
		}
	})
}
