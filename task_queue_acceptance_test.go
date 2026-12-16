package product_test

import (
	"errors"
	"testing"

	"product"
)

func mustPop(t *testing.T, q *product.Queue) product.Job {
	t.Helper()
	j, err := q.Pop()
	if err != nil {
		t.Fatalf("Pop returned error %v, want nil", err)
	}
	return j
}

func TestJobSpec(t *testing.T) {
	t.Run("ID boşken Validate ErrInvalidJob döndürür", func(t *testing.T) {
		err := product.Job{ID: "", Priority: 3}.Validate()
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("Validate() = %v, want ErrInvalidJob", err)
		}
	})

	t.Run("Priority 0 iken Validate ErrInvalidJob döndürür", func(t *testing.T) {
		err := product.Job{ID: "a", Priority: 0}.Validate()
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("Validate() = %v, want ErrInvalidJob", err)
		}
	})

	t.Run("Priority 6 iken Validate ErrInvalidJob döndürür", func(t *testing.T) {
		err := product.Job{ID: "a", Priority: 6}.Validate()
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("Validate() = %v, want ErrInvalidJob", err)
		}
	})

	t.Run("Priority -1 iken Validate ErrInvalidJob döndürür", func(t *testing.T) {
		err := product.Job{ID: "a", Priority: -1}.Validate()
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("Validate() = %v, want ErrInvalidJob", err)
		}
	})

	t.Run("Priority 1 ve 5 sınır değerleri geçerlidir", func(t *testing.T) {
		for _, p := range []int{1, 5} {
			if err := (product.Job{ID: "a", Priority: p}).Validate(); err != nil {
				t.Errorf("Priority %d: Validate() = %v, want nil", p, err)
			}
		}
	})

	t.Run("Priority 2, 3 ve 4 geçerlidir", func(t *testing.T) {
		for _, p := range []int{2, 3, 4} {
			if err := (product.Job{ID: "a", Priority: p}).Validate(); err != nil {
				t.Errorf("Priority %d: Validate() = %v, want nil", p, err)
			}
		}
	})

	t.Run("ID yalnızca boşluk içeriyorsa geçersiz sayılmaz", func(t *testing.T) {
		err := product.Job{ID: " ", Priority: 2}.Validate()
		if err != nil {
			t.Errorf("Validate() = %v, want nil", err)
		}
	})

	t.Run("ID dolu ve Priority 1-5 ise Validate nil döndürür", func(t *testing.T) {
		j := product.Job{ID: "job-7", Priority: 3}
		if j.ID != "job-7" || j.Priority != 3 {
			t.Errorf("fields = (%q, %d), want (\"job-7\", 3)", j.ID, j.Priority)
		}
		if err := j.Validate(); err != nil {
			t.Errorf("Validate() = %v, want nil", err)
		}
	})
}

func TestQueue(t *testing.T) {
	t.Run("NewQueue yeni boş kuyruk döndürür ve Len sıfırdır", func(t *testing.T) {
		q := product.NewQueue()
		if q == nil {
			t.Fatalf("NewQueue() returned nil")
		}
		if n := q.Len(); n != 0 {
			t.Errorf("Len() = %d, want 0", n)
		}
	})

	t.Run("Geçersiz iş Push ile ErrInvalidJob döndürür ve kuyruk değişmez", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "b", Priority: 2}); err != nil {
			t.Fatalf("Push valid job: %v", err)
		}
		err := q.Push(product.Job{ID: "a", Priority: 0})
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("Push invalid job = %v, want ErrInvalidJob", err)
		}
		if n := q.Len(); n != 1 {
			t.Errorf("Len() = %d, want 1", n)
		}
	})

	t.Run("Aynı ID kuyruktayken Push ErrDuplicate döndürür ve kuyruk değişmez", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 1}); err != nil {
			t.Fatalf("Push first: %v", err)
		}
		err := q.Push(product.Job{ID: "a", Priority: 3})
		if !errors.Is(err, product.ErrDuplicate) {
			t.Errorf("Push duplicate = %v, want ErrDuplicate", err)
		}
		if n := q.Len(); n != 1 {
			t.Errorf("Len() = %d, want 1", n)
		}
		j := mustPop(t, q)
		if j.ID != "a" || j.Priority != 1 {
			t.Errorf("Pop() = (%q, %d), want (\"a\", 1)", j.ID, j.Priority)
		}
	})

	t.Run("Geçerli yeni iş Push ile eklenir, Push nil döndürür ve Len bir artar", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 1}); err != nil {
			t.Fatalf("Push first = %v, want nil", err)
		}
		if n := q.Len(); n != 1 {
			t.Errorf("Len() after 1 push = %d, want 1", n)
		}
		if err := q.Push(product.Job{ID: "b", Priority: 1}); err != nil {
			t.Fatalf("Push second = %v, want nil", err)
		}
		if n := q.Len(); n != 2 {
			t.Errorf("Len() after 2 pushes = %d, want 2", n)
		}
	})

	t.Run("Hem geçersiz hem de ID'si kuyrukta olan iş için ErrInvalidJob döndürülür", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("Push first: %v", err)
		}
		err := q.Push(product.Job{ID: "a", Priority: 9})
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("Push invalid duplicate = %v, want ErrInvalidJob", err)
		}
	})

	t.Run("En yüksek öncelikli iş Pop ile ilk döner", func(t *testing.T) {
		q := product.NewQueue()
		for i, p := range []int{2, 5, 1, 4} {
			id := string(rune('a' + i))
			if err := q.Push(product.Job{ID: id, Priority: p}); err != nil {
				t.Fatalf("Push %s: %v", id, err)
			}
		}
		want := []int{5, 4, 2, 1}
		for _, w := range want {
			j := mustPop(t, q)
			if j.Priority != w {
				t.Errorf("Pop() priority = %d, want %d", j.Priority, w)
			}
		}
	})

	t.Run("Eşit öncelikte önce eklenen iş ilk Pop edilir", func(t *testing.T) {
		q := product.NewQueue()
		for _, id := range []string{"x", "y", "z"} {
			if err := q.Push(product.Job{ID: id, Priority: 3}); err != nil {
				t.Fatalf("Push %s: %v", id, err)
			}
		}
		want := []string{"x", "y", "z"}
		for _, w := range want {
			j := mustPop(t, q)
			if j.ID != w {
				t.Errorf("Pop() ID = %q, want %q", j.ID, w)
			}
		}
	})

	t.Run("Pop döndürdüğü işi kuyruktan çıkarır ve Len bir azalır", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 4}); err != nil {
			t.Fatalf("Push: %v", err)
		}
		if err := q.Push(product.Job{ID: "b", Priority: 2}); err != nil {
			t.Fatalf("Push: %v", err)
		}
		j := mustPop(t, q)
		if j.ID != "a" {
			t.Errorf("Pop() ID = %q, want \"a\"", j.ID)
		}
		if n := q.Len(); n != 1 {
			t.Errorf("Len() after Pop = %d, want 1", n)
		}
		j = mustPop(t, q)
		if j.ID != "b" {
			t.Errorf("second Pop() ID = %q, want \"b\"", j.ID)
		}
	})

	t.Run("Boş kuyrukta Pop sıfır değerli Job ve ErrEmpty döndürür", func(t *testing.T) {
		q := product.NewQueue()
		j, err := q.Pop()
		if !errors.Is(err, product.ErrEmpty) {
			t.Errorf("Pop() error = %v, want ErrEmpty", err)
		}
		if j != (product.Job{}) {
			t.Errorf("Pop() job = %+v, want zero Job", j)
		}
	})

	t.Run("Len kuyruktaki iş sayısını verir", func(t *testing.T) {
		q := product.NewQueue()
		for _, id := range []string{"a", "b", "c"} {
			if err := q.Push(product.Job{ID: id, Priority: 1}); err != nil {
				t.Fatalf("Push %s: %v", id, err)
			}
		}
		if n := q.Len(); n != 3 {
			t.Errorf("Len() = %d, want 3", n)
		}
		mustPop(t, q)
		if n := q.Len(); n != 2 {
			t.Errorf("Len() after one Pop = %d, want 2", n)
		}
	})

	t.Run("Priority 1 ve 5 olan işler Push ile kuyruğa kabul edilir", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "low", Priority: 1}); err != nil {
			t.Errorf("Push priority 1 = %v, want nil", err)
		}
		if err := q.Push(product.Job{ID: "high", Priority: 5}); err != nil {
			t.Errorf("Push priority 5 = %v, want nil", err)
		}
		if n := q.Len(); n != 2 {
			t.Errorf("Len() = %d, want 2", n)
		}
	})

	t.Run("Pop sonrası aynı ID tekrar Push edilebilir", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("Push first: %v", err)
		}
		mustPop(t, q)
		if err := q.Push(product.Job{ID: "a", Priority: 4}); err != nil {
			t.Errorf("Push same ID after Pop = %v, want nil", err)
		}
		if n := q.Len(); n != 1 {
			t.Errorf("Len() = %d, want 1", n)
		}
	})
}
