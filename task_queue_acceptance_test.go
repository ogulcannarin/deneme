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

	t.Run("Priority 11 iken Validate ErrInvalidJob döndürür", func(t *testing.T) {
		err := product.Job{ID: "a", Priority: 11}.Validate()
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

	t.Run("Priority 6 ila 10 arasındaki değerler geçerlidir", func(t *testing.T) {
		for _, p := range []int{6, 7, 8, 9, 10} {
			if err := (product.Job{ID: "a", Priority: p}).Validate(); err != nil {
				t.Errorf("Priority %d: Validate() = %v, want nil", p, err)
			}
		}
	})

	t.Run("Priority 10 sınır değeri geçerlidir", func(t *testing.T) {
		if err := (product.Job{ID: "a", Priority: 10}).Validate(); err != nil {
			t.Errorf("Validate() = %v, want nil", err)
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

	t.Run("Priority 11 olan iş Push ile ErrInvalidJob döndürür ve kuyruk değişmez", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "b", Priority: 2}); err != nil {
			t.Fatalf("Push valid job: %v", err)
		}
		err := q.Push(product.Job{ID: "a", Priority: 11})
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("Push priority 11 = %v, want ErrInvalidJob", err)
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
		err := q.Push(product.Job{ID: "a", Priority: 11})
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("Push invalid duplicate = %v, want ErrInvalidJob", err)
		}
	})

	t.Run("Priority 6 ila 10 arasındaki işler Push ile kuyruğa kabul edilir", func(t *testing.T) {
		q := product.NewQueue()
		for i, p := range []int{6, 7, 8, 9, 10} {
			id := string(rune('a' + i))
			if err := q.Push(product.Job{ID: id, Priority: p}); err != nil {
				t.Errorf("Push priority %d = %v, want nil", p, err)
			}
		}
		if n := q.Len(); n != 5 {
			t.Errorf("Len() = %d, want 5", n)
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

	t.Run("Peek en yüksek öncelikli işi döndürür ve kuyruğu değiştirmez", func(t *testing.T) {
		q := product.NewQueue()
		for _, j := range []product.Job{{ID: "a", Priority: 2}, {ID: "b", Priority: 5}, {ID: "c", Priority: 4}} {
			if err := q.Push(j); err != nil {
				t.Fatalf("Push %s: %v", j.ID, err)
			}
		}
		j, err := q.Peek()
		if err != nil {
			t.Fatalf("Peek() error = %v, want nil", err)
		}
		if j.ID != "b" || j.Priority != 5 {
			t.Errorf("Peek() = (%q, %d), want (\"b\", 5)", j.ID, j.Priority)
		}
		if n := q.Len(); n != 3 {
			t.Errorf("Len() after Peek = %d, want 3", n)
		}
		p := mustPop(t, q)
		if p.ID != "b" {
			t.Errorf("Pop() after Peek ID = %q, want \"b\"", p.ID)
		}
	})

	t.Run("Peek eşit öncelikte önce eklenen işi döndürür", func(t *testing.T) {
		q := product.NewQueue()
		for _, id := range []string{"x", "y"} {
			if err := q.Push(product.Job{ID: id, Priority: 5}); err != nil {
				t.Fatalf("Push %s: %v", id, err)
			}
		}
		j, err := q.Peek()
		if err != nil {
			t.Fatalf("Peek() error = %v, want nil", err)
		}
		if j.ID != "x" {
			t.Errorf("Peek() ID = %q, want \"x\"", j.ID)
		}
		if n := q.Len(); n != 2 {
			t.Errorf("Len() after Peek = %d, want 2", n)
		}
	})

	t.Run("Boş kuyrukta Peek ErrEmpty döndürür", func(t *testing.T) {
		q := product.NewQueue()
		_, err := q.Peek()
		if !errors.Is(err, product.ErrEmpty) {
			t.Errorf("Peek() error = %v, want ErrEmpty", err)
		}
	})

	t.Run("Remove kuyruktaki işi kaldırır ve nil döndürür", func(t *testing.T) {
		q := product.NewQueue()
		for _, id := range []string{"a", "b"} {
			if err := q.Push(product.Job{ID: id, Priority: 3}); err != nil {
				t.Fatalf("Push %s: %v", id, err)
			}
		}
		if err := q.Remove("a"); err != nil {
			t.Fatalf("Remove(\"a\") = %v, want nil", err)
		}
		if n := q.Len(); n != 1 {
			t.Errorf("Len() after Remove = %d, want 1", n)
		}
		j := mustPop(t, q)
		if j.ID != "b" {
			t.Errorf("Pop() ID = %q, want \"b\"", j.ID)
		}
	})

	t.Run("Remove sonrası kaldırılan ID tekrar Push edilebilir", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("Push: %v", err)
		}
		if err := q.Remove("a"); err != nil {
			t.Fatalf("Remove: %v", err)
		}
		if err := q.Push(product.Job{ID: "a", Priority: 7}); err != nil {
			t.Errorf("Push same ID after Remove = %v, want nil", err)
		}
		if n := q.Len(); n != 1 {
			t.Errorf("Len() = %d, want 1", n)
		}
	})

	t.Run("Kuyrukta olmayan ID için Remove ErrNotQueued döndürür ve kuyruk değişmez", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("Push: %v", err)
		}
		err := q.Remove("zzz")
		if !errors.Is(err, product.ErrNotQueued) {
			t.Errorf("Remove(\"zzz\") = %v, want ErrNotQueued", err)
		}
		if n := q.Len(); n != 1 {
			t.Errorf("Len() = %d, want 1", n)
		}
	})

	t.Run("Pop ile çıkarılmış ID için Remove ErrNotQueued döndürür", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("Push: %v", err)
		}
		mustPop(t, q)
		err := q.Remove("a")
		if !errors.Is(err, product.ErrNotQueued) {
			t.Errorf("Remove(\"a\") after Pop = %v, want ErrNotQueued", err)
		}
	})

	t.Run("Boş kuyrukta Remove ErrNotQueued döndürür", func(t *testing.T) {
		q := product.NewQueue()
		err := q.Remove("a")
		if !errors.Is(err, product.ErrNotQueued) {
			t.Errorf("Remove(\"a\") on empty queue = %v, want ErrNotQueued", err)
		}
	})

	t.Run("Remove sonrası kalan işler öncelik ve ekleme sırasını korur", func(t *testing.T) {
		q := product.NewQueue()
		for _, j := range []product.Job{{ID: "a", Priority: 1}, {ID: "b", Priority: 5}, {ID: "c", Priority: 3}, {ID: "d", Priority: 5}} {
			if err := q.Push(j); err != nil {
				t.Fatalf("Push %s: %v", j.ID, err)
			}
		}
		if err := q.Remove("b"); err != nil {
			t.Fatalf("Remove(\"b\") = %v, want nil", err)
		}
		want := []string{"d", "c", "a"}
		for _, w := range want {
			j := mustPop(t, q)
			if j.ID != w {
				t.Errorf("Pop() ID = %q, want %q", j.ID, w)
			}
		}
	})
}

func TestSetPriority(t *testing.T) {
	t.Run("Bekleyen işin önceliği SetPriority ile değiştirilir ve nil döndürür", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("Push: %v", err)
		}
		if err := q.SetPriority("a", 6); err != nil {
			t.Fatalf(`SetPriority("a", 6) = %v, want nil`, err)
		}
		j := mustPop(t, q)
		if j.ID != "a" || j.Priority != 6 {
			t.Errorf(`Pop() = (%q, %d), want ("a", 6)`, j.ID, j.Priority)
		}
	})

	t.Run("Önceliği artırılan bekleyen iş Pop ile diğer işlerden önce döner", func(t *testing.T) {
		q := product.NewQueue()
		for _, j := range []product.Job{{ID: "a", Priority: 1}, {ID: "b", Priority: 5}, {ID: "c", Priority: 3}} {
			if err := q.Push(j); err != nil {
				t.Fatalf("Push %s: %v", j.ID, err)
			}
		}
		if err := q.SetPriority("a", 9); err != nil {
			t.Fatalf(`SetPriority("a", 9) = %v, want nil`, err)
		}
		if j := mustPop(t, q); j.ID != "a" {
			t.Errorf(`first Pop() ID = %q, want "a"`, j.ID)
		}
		if j := mustPop(t, q); j.ID != "b" {
			t.Errorf(`second Pop() ID = %q, want "b"`, j.ID)
		}
	})

	t.Run("Önceliği düşürülen iş Pop sırasında daha geride kalır", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 5}); err != nil {
			t.Fatalf("Push a: %v", err)
		}
		if err := q.Push(product.Job{ID: "b", Priority: 3}); err != nil {
			t.Fatalf("Push b: %v", err)
		}
		if err := q.SetPriority("a", 2); err != nil {
			t.Fatalf(`SetPriority("a", 2) = %v, want nil`, err)
		}
		if j := mustPop(t, q); j.ID != "b" {
			t.Errorf(`first Pop() ID = %q, want "b"`, j.ID)
		}
		if j := mustPop(t, q); j.ID != "a" {
			t.Errorf(`second Pop() ID = %q, want "a"`, j.ID)
		}
	})

	t.Run("Öncelik değiştirilen iş Peek ile yeni önceliğine göre döner ve kuyruk değişmez", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("Push a: %v", err)
		}
		if err := q.Push(product.Job{ID: "b", Priority: 5}); err != nil {
			t.Fatalf("Push b: %v", err)
		}
		if err := q.SetPriority("a", 7); err != nil {
			t.Fatalf(`SetPriority("a", 7) = %v, want nil`, err)
		}
		j, err := q.Peek()
		if err != nil {
			t.Fatalf("Peek() error = %v, want nil", err)
		}
		if j.ID != "a" || j.Priority != 7 {
			t.Errorf(`Peek() = (%q, %d), want ("a", 7)`, j.ID, j.Priority)
		}
		if n := q.Len(); n != 2 {
			t.Errorf("Len() after Peek = %d, want 2", n)
		}
	})

	t.Run("Öncelik 1 ve 10 sınır değerleri SetPriority ile kabul edilir", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 4}); err != nil {
			t.Fatalf("Push: %v", err)
		}
		if err := q.SetPriority("a", 1); err != nil {
			t.Errorf(`SetPriority("a", 1) = %v, want nil`, err)
		}
		if err := q.SetPriority("a", 10); err != nil {
			t.Errorf(`SetPriority("a", 10) = %v, want nil`, err)
		}
		j := mustPop(t, q)
		if j.Priority != 10 {
			t.Errorf("Pop() priority = %d, want 10", j.Priority)
		}
	})

	t.Run("Öncelik 0 veya 11 ile SetPriority ErrInvalidJob döndürür ve kuyruk değişmez", func(t *testing.T) {
		for _, p := range []int{0, 11} {
			q := product.NewQueue()
			if err := q.Push(product.Job{ID: "a", Priority: 4}); err != nil {
				t.Fatalf("Push: %v", err)
			}
			err := q.SetPriority("a", p)
			if !errors.Is(err, product.ErrInvalidJob) {
				t.Errorf("SetPriority(\"a\", %d) = %v, want ErrInvalidJob", p, err)
			}
			if n := q.Len(); n != 1 {
				t.Errorf("Len() = %d, want 1", n)
			}
			j := mustPop(t, q)
			if j.ID != "a" || j.Priority != 4 {
				t.Errorf(`Pop() = (%q, %d), want ("a", 4)`, j.ID, j.Priority)
			}
		}
	})

	t.Run("Kuyrukta olmayan ID için SetPriority ErrNotQueued döndürür ve kuyruk değişmez", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("Push: %v", err)
		}
		err := q.SetPriority("zzz", 3)
		if !errors.Is(err, product.ErrNotQueued) {
			t.Errorf(`SetPriority("zzz", 3) = %v, want ErrNotQueued`, err)
		}
		if n := q.Len(); n != 1 {
			t.Errorf("Len() = %d, want 1", n)
		}
		j := mustPop(t, q)
		if j.ID != "a" || j.Priority != 2 {
			t.Errorf(`Pop() = (%q, %d), want ("a", 2)`, j.ID, j.Priority)
		}
	})

	t.Run("SetPriority Len değerini değiştirmez ve ID kuyrukta kalır", func(t *testing.T) {
		q := product.NewQueue()
		for _, j := range []product.Job{{ID: "a", Priority: 2}, {ID: "b", Priority: 3}} {
			if err := q.Push(j); err != nil {
				t.Fatalf("Push %s: %v", j.ID, err)
			}
		}
		if err := q.SetPriority("a", 7); err != nil {
			t.Fatalf(`SetPriority("a", 7) = %v, want nil`, err)
		}
		if n := q.Len(); n != 2 {
			t.Errorf("Len() = %d, want 2", n)
		}
		err := q.Push(product.Job{ID: "a", Priority: 1})
		if !errors.Is(err, product.ErrDuplicate) {
			t.Errorf(`Push("a") after SetPriority = %v, want ErrDuplicate`, err)
		}
	})

	t.Run("Yeni öncelik aynı olan işlerde iş ilk eklenme sırasını korur", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "x", Priority: 2}); err != nil {
			t.Fatalf("Push x: %v", err)
		}
		if err := q.Push(product.Job{ID: "y", Priority: 5}); err != nil {
			t.Fatalf("Push y: %v", err)
		}
		if err := q.SetPriority("x", 5); err != nil {
			t.Fatalf(`SetPriority("x", 5) = %v, want nil`, err)
		}
		if j := mustPop(t, q); j.ID != "x" {
			t.Errorf(`first Pop() ID = %q, want "x"`, j.ID)
		}
		if j := mustPop(t, q); j.ID != "y" {
			t.Errorf(`second Pop() ID = %q, want "y"`, j.ID)
		}
	})

	t.Run("Pop ile çıkarılmış ID için SetPriority ErrNotQueued döndürür", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("Push: %v", err)
		}
		mustPop(t, q)
		err := q.SetPriority("a", 4)
		if !errors.Is(err, product.ErrNotQueued) {
			t.Errorf(`SetPriority("a", 4) after Pop = %v, want ErrNotQueued`, err)
		}
	})
}
