package product_test

import (
	"errors"
	"testing"

	"product"
)

func popID(t *testing.T, q *product.Queue) string {
	t.Helper()
	j, err := q.Pop()
	if err != nil {
		t.Fatalf("Pop returned error %v, want job", err)
	}
	return j.ID
}

func TestJobValidate(t *testing.T) {
	t.Run("ID boşsa Validate ErrInvalidJob döndürür", func(t *testing.T) {
		err := product.Job{ID: "", Priority: 3}.Validate()
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("got %v, want ErrInvalidJob", err)
		}
	})
	t.Run("Priority 0 ise Validate ErrInvalidJob döndürür", func(t *testing.T) {
		err := product.Job{ID: "a", Priority: 0}.Validate()
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("got %v, want ErrInvalidJob", err)
		}
	})
	t.Run("Priority 6 ise Validate ErrInvalidJob döndürür", func(t *testing.T) {
		err := product.Job{ID: "a", Priority: 6}.Validate()
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("got %v, want ErrInvalidJob", err)
		}
	})
	t.Run("Priority 1, 3 ve 5 ile dolu ID geçerlidir ve Validate nil döndürür", func(t *testing.T) {
		for _, p := range []int{1, 3, 5} {
			if err := (product.Job{ID: "a", Priority: p}).Validate(); err != nil {
				t.Errorf("priority %d: got %v, want nil", p, err)
			}
		}
	})
}

func TestQueuePush(t *testing.T) {
	t.Run("geçersiz iş Push ile ErrInvalidJob döner ve kuyruğa eklenmez", func(t *testing.T) {
		q := product.NewQueue()
		err := q.Push(product.Job{ID: "a", Priority: 9})
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Fatalf("got %v, want ErrInvalidJob", err)
		}
		if q.Len() != 0 {
			t.Errorf("Len = %d, want 0", q.Len())
		}
	})
	t.Run("kuyrukta olan bir ID ile Push ErrDuplicate döner ve iş eklenmez", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 1}); err != nil {
			t.Fatalf("first Push: got %v, want nil", err)
		}
		err := q.Push(product.Job{ID: "a", Priority: 2})
		if !errors.Is(err, product.ErrDuplicate) {
			t.Fatalf("second Push: got %v, want ErrDuplicate", err)
		}
		if q.Len() != 1 {
			t.Errorf("Len = %d, want 1", q.Len())
		}
	})
	t.Run("yeni ID ile geçerli iş Push nil döndürür ve Len artar", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 1}); err != nil {
			t.Fatalf("push a: got %v, want nil", err)
		}
		if err := q.Push(product.Job{ID: "b", Priority: 2}); err != nil {
			t.Fatalf("push b: got %v, want nil", err)
		}
		if q.Len() != 2 {
			t.Errorf("Len = %d, want 2", q.Len())
		}
	})
}

func TestQueuePop(t *testing.T) {
	t.Run("Pop en yüksek öncelikli işi önce çıkarır", func(t *testing.T) {
		q := product.NewQueue()
		for _, j := range []product.Job{{ID: "a", Priority: 2}, {ID: "b", Priority: 5}, {ID: "c", Priority: 3}} {
			if err := q.Push(j); err != nil {
				t.Fatalf("push %s: got %v", j.ID, err)
			}
		}
		got := []string{popID(t, q), popID(t, q), popID(t, q)}
		want := []string{"b", "c", "a"}
		for i := range want {
			if got[i] != want[i] {
				t.Fatalf("pop order = %v, want %v", got, want)
			}
		}
	})
	t.Run("eşit önceliklerde Pop önce eklenen işi döndürür", func(t *testing.T) {
		q := product.NewQueue()
		for _, id := range []string{"a", "b", "c"} {
			if err := q.Push(product.Job{ID: id, Priority: 3}); err != nil {
				t.Fatalf("push %s: got %v", id, err)
			}
		}
		got := []string{popID(t, q), popID(t, q), popID(t, q)}
		want := []string{"a", "b", "c"}
		for i := range want {
			if got[i] != want[i] {
				t.Fatalf("pop order = %v, want %v", got, want)
			}
		}
	})
	t.Run("boş kuyrukta Pop ErrEmpty döndürür", func(t *testing.T) {
		_, err := product.NewQueue().Pop()
		if !errors.Is(err, product.ErrEmpty) {
			t.Errorf("got %v, want ErrEmpty", err)
		}
	})
	t.Run("Pop ile çıkarılan işin ID si tekrar Push edilebilir", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "x", Priority: 4}); err != nil {
			t.Fatalf("first push: got %v", err)
		}
		if id := popID(t, q); id != "x" {
			t.Fatalf("popped %q, want x", id)
		}
		if err := q.Push(product.Job{ID: "x", Priority: 1}); err != nil {
			t.Errorf("push after pop: got %v, want nil", err)
		}
	})
}

func TestQueueLen(t *testing.T) {
	t.Run("yeni kuyruğun Len değeri 0 dır", func(t *testing.T) {
		if n := product.NewQueue().Len(); n != 0 {
			t.Errorf("Len = %d, want 0", n)
		}
	})
	t.Run("Len kuyruktaki iş sayısını verir ve Pop sonrası azalır", func(t *testing.T) {
		q := product.NewQueue()
		for _, id := range []string{"a", "b"} {
			if err := q.Push(product.Job{ID: id, Priority: 2}); err != nil {
				t.Fatalf("push %s: got %v", id, err)
			}
		}
		if n := q.Len(); n != 2 {
			t.Fatalf("Len after 2 pushes = %d, want 2", n)
		}
		popID(t, q)
		if n := q.Len(); n != 1 {
			t.Errorf("Len after pop = %d, want 1", n)
		}
	})
}
