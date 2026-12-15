package product_test

import (
	"errors"
	"testing"

	"product"
)

func TestJobValidate(t *testing.T) {
	t.Run("ID boşsa Validate ErrInvalidJob döndürür", func(t *testing.T) {
		err := product.Job{ID: "", Priority: 3}.Validate()
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("boş ID için ErrInvalidJob bekleniyordu, alınan: %v", err)
		}
	})

	t.Run("Priority 0 veya -1 ise Validate ErrInvalidJob döndürür", func(t *testing.T) {
		for _, p := range []int{0, -1} {
			err := product.Job{ID: "a", Priority: p}.Validate()
			if !errors.Is(err, product.ErrInvalidJob) {
				t.Errorf("Priority %d için ErrInvalidJob bekleniyordu, alınan: %v", p, err)
			}
		}
	})

	t.Run("Priority 6 ise Validate ErrInvalidJob döndürür", func(t *testing.T) {
		err := product.Job{ID: "a", Priority: 6}.Validate()
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("Priority 6 için ErrInvalidJob bekleniyordu, alınan: %v", err)
		}
	})

	t.Run("Priority 1 ve 5 sınır değerleri Validate'te kabul edilir (nil döner)", func(t *testing.T) {
		for _, p := range []int{1, 5} {
			err := product.Job{ID: "a", Priority: p}.Validate()
			if err != nil {
				t.Errorf("Priority %d için nil bekleniyordu, alınan: %v", p, err)
			}
		}
	})

	t.Run("boş olmayan ID ve Priority 2, 3, 4 ile Validate nil döndürür", func(t *testing.T) {
		for _, p := range []int{2, 3, 4} {
			err := product.Job{ID: "is-1", Priority: p}.Validate()
			if err != nil {
				t.Errorf("Priority %d için nil bekleniyordu, alınan: %v", p, err)
			}
		}
	})
}

func TestQueuePush(t *testing.T) {
	t.Run("NewQueue yeni boş bir kuyruk döndürür (Len 0)", func(t *testing.T) {
		q := product.NewQueue()
		if q == nil {
			t.Fatal("NewQueue nil döndürdü")
		}
		if q.Len() != 0 {
			t.Errorf("yeni kuyruk için Len 0 bekleniyordu, alınan: %d", q.Len())
		}
	})

	t.Run("geçersiz iş Push ile ErrInvalidJob hatası verir ve kuyruğa eklenmez", func(t *testing.T) {
		q := product.NewQueue()
		err := q.Push(product.Job{ID: "", Priority: 3})
		if !errors.Is(err, product.ErrInvalidJob) {
			t.Errorf("geçersiz iş için ErrInvalidJob bekleniyordu, alınan: %v", err)
		}
		if q.Len() != 0 {
			t.Errorf("geçersiz iş eklendi, Len 0 bekleniyordu, alınan: %d", q.Len())
		}
	})

	t.Run("aynı ID ile ikinci Push ErrDuplicate döndürür ve kuyruk değişmez", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("ilk Push nil bekleniyordu, alınan: %v", err)
		}
		err := q.Push(product.Job{ID: "a", Priority: 5})
		if !errors.Is(err, product.ErrDuplicate) {
			t.Errorf("yinelenen ID için ErrDuplicate bekleniyordu, alınan: %v", err)
		}
		if q.Len() != 1 {
			t.Errorf("yinelenen Push sonrası Len 1 bekleniyordu, alınan: %d", q.Len())
		}
		j, perr := q.Pop()
		if perr != nil {
			t.Fatalf("Pop hata vermemeliydi, alınan: %v", perr)
		}
		if j.Priority != 2 {
			t.Errorf("kuyrukta kalan işin önceliği 2 bekleniyordu, alınan: %d", j.Priority)
		}
	})

	t.Run("geçerli ve yeni ID'li iş Push ile nil döner ve kuyruğa eklenir", func(t *testing.T) {
		q := product.NewQueue()
		err := q.Push(product.Job{ID: "a", Priority: 1})
		if err != nil {
			t.Errorf("geçerli iş için nil bekleniyordu, alınan: %v", err)
		}
		if q.Len() != 1 {
			t.Errorf("Push sonrası Len 1 bekleniyordu, alınan: %d", q.Len())
		}
	})

	t.Run("Pop ile çıkarılan ID tekrar Push edilebilir", func(t *testing.T) {
		q := product.NewQueue()
		if err := q.Push(product.Job{ID: "a", Priority: 2}); err != nil {
			t.Fatalf("ilk Push nil bekleniyordu, alınan: %v", err)
		}
		if _, err := q.Pop(); err != nil {
			t.Fatalf("Pop hata vermemeliydi, alınan: %v", err)
		}
		if err := q.Push(product.Job{ID: "a", Priority: 4}); err != nil {
			t.Errorf("Pop ile çıkarılan ID için Push nil bekleniyordu, alınan: %v", err)
		}
		if q.Len() != 1 {
			t.Errorf("yeniden Push sonrası Len 1 bekleniyordu, alınan: %d", q.Len())
		}
	})
}

func TestQueuePop(t *testing.T) {
	t.Run("Pop en yüksek öncelikli işi önce döndürür", func(t *testing.T) {
		q := product.NewQueue()
		for _, j := range []product.Job{
			{ID: "a", Priority: 2},
			{ID: "b", Priority: 5},
			{ID: "c", Priority: 3},
		} {
			if err := q.Push(j); err != nil {
				t.Fatalf("Push nil bekleniyordu, alınan: %v", err)
			}
		}
		want := []string{"b", "c", "a"}
		for _, id := range want {
			j, err := q.Pop()
			if err != nil {
				t.Fatalf("Pop hata vermemeliydi, alınan: %v", err)
			}
			if j.ID != id {
				t.Errorf("sıradaki iş %q bekleniyordu, alınan: %q", id, j.ID)
			}
		}
	})

	t.Run("eşit öncelikte Pop önce eklenen işi döndürür", func(t *testing.T) {
		q := product.NewQueue()
		for _, id := range []string{"x", "y", "z"} {
			if err := q.Push(product.Job{ID: id, Priority: 1}); err != nil {
				t.Fatalf("Push nil bekleniyordu, alınan: %v", err)
			}
		}
		want := []string{"x", "y", "z"}
		for _, id := range want {
			j, err := q.Pop()
			if err != nil {
				t.Fatalf("Pop hata vermemeliydi, alınan: %v", err)
			}
			if j.ID != id {
				t.Errorf("eşit öncelikte %q bekleniyordu, alınan: %q", id, j.ID)
			}
		}
	})

	t.Run("boş kuyrukta Pop ErrEmpty döndürür", func(t *testing.T) {
		q := product.NewQueue()
		_, err := q.Pop()
		if !errors.Is(err, product.ErrEmpty) {
			t.Errorf("boş kuyrukta ErrEmpty bekleniyordu, alınan: %v", err)
		}
	})

	t.Run("Pop döndürdüğü işi kuyruktan çıkarır", func(t *testing.T) {
		q := product.NewQueue()
		for _, id := range []string{"a", "b"} {
			if err := q.Push(product.Job{ID: id, Priority: 2}); err != nil {
				t.Fatalf("Push nil bekleniyordu, alınan: %v", err)
			}
		}
		if _, err := q.Pop(); err != nil {
			t.Fatalf("Pop hata vermemeliydi, alınan: %v", err)
		}
		if q.Len() != 1 {
			t.Errorf("Pop sonrası Len 1 bekleniyordu, alınan: %d", q.Len())
		}
		j, err := q.Pop()
		if err != nil {
			t.Fatalf("ikinci Pop hata vermemeliydi, alınan: %v", err)
		}
		if j.ID != "b" {
			t.Errorf("ikinci Pop %q döndürmeliydi, alınan: %q", "b", j.ID)
		}
	})
}

func TestQueueLen(t *testing.T) {
	t.Run("Len kuyruktaki iş sayısını Push ve Pop ile doğru günceller", func(t *testing.T) {
		q := product.NewQueue()
		for _, id := range []string{"a", "b", "c"} {
			if err := q.Push(product.Job{ID: id, Priority: 3}); err != nil {
				t.Fatalf("Push nil bekleniyordu, alınan: %v", err)
			}
		}
		if q.Len() != 3 {
			t.Errorf("3 Push sonrası Len 3 bekleniyordu, alınan: %d", q.Len())
		}
		if _, err := q.Pop(); err != nil {
			t.Fatalf("Pop hata vermemeliydi, alınan: %v", err)
		}
		if q.Len() != 2 {
			t.Errorf("1 Pop sonrası Len 2 bekleniyordu, alınan: %d", q.Len())
		}
	})
}
