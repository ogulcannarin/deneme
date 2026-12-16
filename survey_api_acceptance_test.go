package product_test

import (
	"errors"
	"fmt"
	"testing"

	"product"
)

func mustCreate(t *testing.T, s *product.SurveyService, q string, opts ...string) int {
	t.Helper()
	id, err := s.Create(q, opts)
	if err != nil {
		t.Fatalf("Create(%q) returned error: %v", q, err)
	}
	return id
}

func mustVote(t *testing.T, s *product.SurveyService, id int, voter, option string) {
	t.Helper()
	if err := s.Vote(id, voter, option); err != nil {
		t.Fatalf("Vote(%d, %q, %q) returned error: %v", id, voter, option, err)
	}
}

func expectRule(t *testing.T, err error) {
	t.Helper()
	if !errors.Is(err, product.ErrSurveyRule) {
		t.Errorf("error = %v, want ErrSurveyRule", err)
	}
}

func expectNotFound(t *testing.T, err error) {
	t.Helper()
	if !errors.Is(err, product.ErrSurveyNotFound) {
		t.Errorf("error = %v, want ErrSurveyNotFound", err)
	}
}

func idOf(t *testing.T, body map[string]any) int {
	t.Helper()
	id, ok := body["id"].(int)
	if !ok {
		t.Fatalf("body id = %v (%T), want int", body["id"], body["id"])
	}
	return id
}

func checkErrBody(t *testing.T, body map[string]any) {
	t.Helper()
	if _, ok := body["error"].(string); !ok {
		t.Errorf("error body = %v, want field error with string text", body)
	}
}

func expectCode(t *testing.T, got, want int) {
	t.Helper()
	if got != want {
		t.Fatalf("status = %d, want %d", got, want)
	}
}

func TestCreate(t *testing.T) {
	t.Run("ilk anket kimliği 1, ikincisi 2 olur ve hata nil döner", func(t *testing.T) {
		s := product.NewSurveyService()
		id1 := mustCreate(t, s, "Renk?", "a", "b")
		id2 := mustCreate(t, s, "Şehir?", "a", "b")
		if id1 != 1 || id2 != 2 {
			t.Errorf("ids = %d, %d; want 1, 2", id1, id2)
		}
	})
	t.Run("soru boşsa Create ErrSurveyRule döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		_, err := s.Create("", []string{"a", "b"})
		expectRule(t, err)
	})
	t.Run("tek seçenekle Create ErrSurveyRule döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		_, err := s.Create("Renk?", []string{"a"})
		expectRule(t, err)
	})
	t.Run("hiç seçenek verilmezse Create ErrSurveyRule döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		_, err := s.Create("Renk?", nil)
		expectRule(t, err)
	})
	t.Run("boş bir seçenek varsa Create ErrSurveyRule döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		_, err := s.Create("Renk?", []string{"a", ""})
		expectRule(t, err)
	})
	t.Run("tekrar eden seçenek varsa Create ErrSurveyRule döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		_, err := s.Create("Renk?", []string{"a", "a"})
		expectRule(t, err)
	})
	t.Run("üç farklı seçenekle Create nil hata ve yeni kimlik döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id, err := s.Create("Renk?", []string{"a", "b", "c"})
		if err != nil {
			t.Fatalf("Create error: %v", err)
		}
		if id != 1 {
			t.Errorf("id = %d, want 1", id)
		}
	})
}

func TestVote(t *testing.T) {
	t.Run("açık ankette geçerli seçenek ve yeni seçmen için bir oy sayılır", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		mustVote(t, s, id, "ali", "a")
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if res["a"] != 1 {
			t.Errorf("votes for a = %d, want 1", res["a"])
		}
	})
	t.Run("anket yoksa Vote ErrSurveyNotFound döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		err := s.Vote(1, "ali", "a")
		expectNotFound(t, err)
	})
	t.Run("anket yoksa ve seçenek geçersizse Vote yine ErrSurveyNotFound döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		err := s.Vote(7, "ali", "zzz")
		expectNotFound(t, err)
	})
	t.Run("seçenek anket içinde yoksa Vote ErrSurveyRule döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		expectRule(t, s.Vote(id, "ali", "z"))
	})
	t.Run("seçmen boşsa Vote ErrSurveyRule döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		expectRule(t, s.Vote(id, "", "a"))
	})
	t.Run("kapalı ankete oy verilirse Vote ErrSurveyRule döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		if err := s.Close(id); err != nil {
			t.Fatalf("Close error: %v", err)
		}
		expectRule(t, s.Vote(id, "ali", "a"))
	})
	t.Run("farklı iki seçmenin aynı seçenek için oyları ayrı ayrı sayılır", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		mustVote(t, s, id, "ali", "a")
		mustVote(t, s, id, "veli", "a")
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if res["a"] != 2 {
			t.Errorf("votes for a = %d, want 2", res["a"])
		}
	})
	t.Run("aynı seçmen farklı bir ankette yeniden oy verebilir", func(t *testing.T) {
		s := product.NewSurveyService()
		id1 := mustCreate(t, s, "Renk?", "a", "b")
		id2 := mustCreate(t, s, "Şehir?", "a", "b")
		mustVote(t, s, id1, "ali", "a")
		if err := s.Vote(id2, "ali", "a"); err != nil {
			t.Errorf("second survey vote error: %v", err)
		}
	})
	t.Run("açık ankette aynı seçmen farklı seçenek için yeniden oy verirse Vote nil döner ve eski oy geri alınır", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		mustVote(t, s, id, "ali", "a")
		if err := s.Vote(id, "ali", "b"); err != nil {
			t.Fatalf("re-vote error: %v, want nil", err)
		}
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if res["a"] != 0 || res["b"] != 1 {
			t.Errorf("results = %v, want a=0 b=1", res)
		}
	})
	t.Run("aynı seçmen aynı seçenek için yeniden oy verirse Vote nil döner ve sonuç değişmez", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		mustVote(t, s, id, "ali", "a")
		if err := s.Vote(id, "ali", "a"); err != nil {
			t.Fatalf("re-vote error: %v, want nil", err)
		}
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if res["a"] != 1 || res["b"] != 0 {
			t.Errorf("results = %v, want a=1 b=0", res)
		}
	})
	t.Run("aynı seçmen üç kez oy verirse yalnızca son seçeneği sayılır", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		mustVote(t, s, id, "ali", "a")
		mustVote(t, s, id, "ali", "b")
		mustVote(t, s, id, "ali", "a")
		mustVote(t, s, id, "veli", "b")
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if res["a"] != 1 || res["b"] != 1 {
			t.Errorf("results = %v, want a=1 b=1", res)
		}
	})
	t.Run("yeniden oy verirken geçersiz seçenek ErrSurveyRule döner ve ilk oy yerinde kalır", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		mustVote(t, s, id, "ali", "a")
		expectRule(t, s.Vote(id, "ali", "z"))
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if res["a"] != 1 || res["b"] != 0 {
			t.Errorf("results = %v, want a=1 b=0", res)
		}
	})
	t.Run("yeniden oy verirken boş seçmen ErrSurveyRule döner ve sonuç değişmez", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		mustVote(t, s, id, "ali", "a")
		expectRule(t, s.Vote(id, "", "b"))
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if res["a"] != 1 || res["b"] != 0 {
			t.Errorf("results = %v, want a=1 b=0", res)
		}
	})
	t.Run("anket kapandıktan sonra oy değiştirilemez ve Vote ErrSurveyRule döner", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		mustVote(t, s, id, "ali", "a")
		if err := s.Close(id); err != nil {
			t.Fatalf("Close error: %v", err)
		}
		expectRule(t, s.Vote(id, "ali", "b"))
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if res["a"] != 1 || res["b"] != 0 {
			t.Errorf("results = %v, want a=1 b=0", res)
		}
	})
}

func TestClose(t *testing.T) {
	t.Run("açık anket Close ile kapanır ve IsOpen false döner", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		if err := s.Close(id); err != nil {
			t.Fatalf("Close error: %v", err)
		}
		open, err := s.IsOpen(id)
		if err != nil {
			t.Fatalf("IsOpen error: %v", err)
		}
		if open {
			t.Errorf("IsOpen = true after Close, want false")
		}
	})
	t.Run("kapalı anketi yeniden kapatmak nil hata döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		if err := s.Close(id); err != nil {
			t.Fatalf("first Close error: %v", err)
		}
		if err := s.Close(id); err != nil {
			t.Errorf("second Close error: %v, want nil", err)
		}
	})
	t.Run("yeni anket IsOpen ile açık görünür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		open, err := s.IsOpen(id)
		if err != nil {
			t.Fatalf("IsOpen error: %v", err)
		}
		if !open {
			t.Errorf("IsOpen = false for new survey, want true")
		}
	})
	t.Run("anket yoksa Close ErrSurveyNotFound döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		expectNotFound(t, s.Close(3))
	})
}

func TestResults(t *testing.T) {
	t.Run("yeni anketin Results her seçeneğini 0 ile eşler", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b", "c")
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if len(res) != 3 {
			t.Errorf("len(results) = %d, want 3", len(res))
		}
		for _, o := range []string{"a", "b", "c"} {
			v, ok := res[o]
			if !ok || v != 0 {
				t.Errorf("results[%q] = %d (present %v), want 0", o, v, ok)
			}
		}
	})
	t.Run("Results her seçeneğin oy sayısını verir", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b", "c")
		mustVote(t, s, id, "ali", "a")
		mustVote(t, s, id, "veli", "a")
		mustVote(t, s, id, "sami", "b")
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if res["a"] != 2 || res["b"] != 1 || res["c"] != 0 {
			t.Errorf("results = %v, want a=2 b=1 c=0", res)
		}
	})
	t.Run("anket yoksa Results ErrSurveyNotFound döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		_, err := s.Results(4)
		expectNotFound(t, err)
	})
}

func TestWinner(t *testing.T) {
	t.Run("en çok oy alan seçenek ve true döner", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		mustVote(t, s, id, "ali", "a")
		mustVote(t, s, id, "veli", "a")
		mustVote(t, s, id, "sami", "b")
		w, ok, err := s.Winner(id)
		if err != nil {
			t.Fatalf("Winner error: %v", err)
		}
		if w != "a" || !ok {
			t.Errorf("Winner = %q, %v; want a, true", w, ok)
		}
	})
	t.Run("hiç oy yoksa Winner boş metin ve false döner", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		w, ok, err := s.Winner(id)
		if err != nil {
			t.Fatalf("Winner error: %v", err)
		}
		if w != "" || ok {
			t.Errorf("Winner = %q, %v; want empty, false", w, ok)
		}
	})
	t.Run("en yüksek sayıda eşitlik varsa Winner boş metin ve false döner", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b", "c")
		mustVote(t, s, id, "ali", "a")
		mustVote(t, s, id, "veli", "b")
		w, ok, err := s.Winner(id)
		if err != nil {
			t.Fatalf("Winner error: %v", err)
		}
		if w != "" || ok {
			t.Errorf("Winner = %q, %v; want empty, false", w, ok)
		}
	})
	t.Run("eşitlik en yüksek sayının altındaysa kazanan yine döner", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b", "c")
		mustVote(t, s, id, "ali", "a")
		mustVote(t, s, id, "veli", "a")
		mustVote(t, s, id, "sami", "b")
		mustVote(t, s, id, "dagi", "c")
		w, ok, err := s.Winner(id)
		if err != nil {
			t.Fatalf("Winner error: %v", err)
		}
		if w != "a" || !ok {
			t.Errorf("Winner = %q, %v; want a, true", w, ok)
		}
	})
	t.Run("anket yoksa Winner ErrSurveyNotFound döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		_, _, err := s.Winner(9)
		expectNotFound(t, err)
	})
}

func TestQuestion(t *testing.T) {
	t.Run("Question Create ile verilen soru metnini döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		q, err := s.Question(id)
		if err != nil {
			t.Fatalf("Question error: %v", err)
		}
		if q != "Renk?" {
			t.Errorf("Question = %q, want Renk?", q)
		}
	})
	t.Run("anket yoksa Question ErrSurveyNotFound döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		_, err := s.Question(2)
		expectNotFound(t, err)
	})
	t.Run("anket yoksa IsOpen ErrSurveyNotFound döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		_, err := s.IsOpen(2)
		expectNotFound(t, err)
	})
}

func TestPostSurveys(t *testing.T) {
	t.Run("POST surveys geçerli veriyle 201 ve int tipinde id döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		code, body := product.HandleSurvey(s, "POST", "/surveys", map[string]string{"question": "Renk?", "options": "a,b"})
		expectCode(t, code, 201)
		if id := idOf(t, body); id != 1 {
			t.Errorf("id = %d, want 1", id)
		}
	})
	t.Run("options metni virgülle bölünür ve boşluklar kırpılır: a, b seçenekleri a ve b olur", func(t *testing.T) {
		s := product.NewSurveyService()
		code, body := product.HandleSurvey(s, "POST", "/surveys", map[string]string{"question": "Renk?", "options": "a, b"})
		expectCode(t, code, 201)
		id := idOf(t, body)
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if len(res) != 2 {
			t.Errorf("options = %v, want exactly a and b", res)
		}
		if _, ok := res["a"]; !ok {
			t.Errorf("option a missing in %v", res)
		}
		if _, ok := res["b"]; !ok {
			t.Errorf("option b missing in %v", res)
		}
	})
	t.Run("POST surveys tek seçenekle 400 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		code, body := product.HandleSurvey(s, "POST", "/surveys", map[string]string{"question": "Renk?", "options": "a"})
		expectCode(t, code, 400)
		checkErrBody(t, body)
	})
	t.Run("POST surveys question alanı eksikse 400 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		code, _ := product.HandleSurvey(s, "POST", "/surveys", map[string]string{"options": "a,b"})
		expectCode(t, code, 400)
	})
	t.Run("POST surveys options alanı eksikse 400 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		code, _ := product.HandleSurvey(s, "POST", "/surveys", map[string]string{"question": "Renk?"})
		expectCode(t, code, 400)
	})
	t.Run("POST surveys boş bir seçenek içeriyorsa 400 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		code, _ := product.HandleSurvey(s, "POST", "/surveys", map[string]string{"question": "Renk?", "options": "a,,b"})
		expectCode(t, code, 400)
	})
	t.Run("POST surveys boş soruyla 400 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		code, _ := product.HandleSurvey(s, "POST", "/surveys", map[string]string{"question": "", "options": "a,b"})
		expectCode(t, code, 400)
	})
}

func TestPostVotes(t *testing.T) {
	t.Run("POST votes geçerli oyla 201 ve int tipinde results döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		code, body := product.HandleSurvey(s, "POST", fmt.Sprintf("/surveys/%d/votes", id), map[string]string{"voter": "ali", "option": "a"})
		expectCode(t, code, 201)
		res, ok := body["results"].(map[string]int)
		if !ok {
			t.Fatalf("results = %v (%T), want map[string]int", body["results"], body["results"])
		}
		if res["a"] != 1 || res["b"] != 0 {
			t.Errorf("results = %v, want a=1 b=0", res)
		}
	})
	t.Run("POST votes anket yoksa 404 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		code, body := product.HandleSurvey(s, "POST", "/surveys/5/votes", map[string]string{"voter": "ali", "option": "a"})
		expectCode(t, code, 404)
		checkErrBody(t, body)
	})
	t.Run("POST votes anket yoksa ve gövde boşsa yine 404 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		code, _ := product.HandleSurvey(s, "POST", "/surveys/5/votes", map[string]string{})
		expectCode(t, code, 404)
	})
	t.Run("POST votes geçersiz seçenekle 409 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		code, body := product.HandleSurvey(s, "POST", fmt.Sprintf("/surveys/%d/votes", id), map[string]string{"voter": "ali", "option": "z"})
		expectCode(t, code, 409)
		checkErrBody(t, body)
	})
	t.Run("POST votes voter alanı eksikse 409 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		code, _ := product.HandleSurvey(s, "POST", fmt.Sprintf("/surveys/%d/votes", id), map[string]string{"option": "a"})
		expectCode(t, code, 409)
	})
	t.Run("POST votes option alanı eksikse 409 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		code, _ := product.HandleSurvey(s, "POST", fmt.Sprintf("/surveys/%d/votes", id), map[string]string{"voter": "ali"})
		expectCode(t, code, 409)
	})
	t.Run("POST votes kapalı ankette 409 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		if err := s.Close(id); err != nil {
			t.Fatalf("Close error: %v", err)
		}
		code, _ := product.HandleSurvey(s, "POST", fmt.Sprintf("/surveys/%d/votes", id), map[string]string{"voter": "ali", "option": "a"})
		expectCode(t, code, 409)
	})
	t.Run("POST votes aynı seçmen farklı seçenekle yeniden oy verirse 200 ve güncel results döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		path := fmt.Sprintf("/surveys/%d/votes", id)
		code1, _ := product.HandleSurvey(s, "POST", path, map[string]string{"voter": "ali", "option": "a"})
		expectCode(t, code1, 201)
		code2, body := product.HandleSurvey(s, "POST", path, map[string]string{"voter": "ali", "option": "b"})
		expectCode(t, code2, 200)
		res, ok := body["results"].(map[string]int)
		if !ok {
			t.Fatalf("results = %v (%T), want map[string]int", body["results"], body["results"])
		}
		if res["a"] != 0 || res["b"] != 1 {
			t.Errorf("results = %v, want a=0 b=1", res)
		}
	})
	t.Run("POST votes aynı seçmen aynı seçenekle yeniden oy verirse 200 ve results değişmez", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		path := fmt.Sprintf("/surveys/%d/votes", id)
		code1, _ := product.HandleSurvey(s, "POST", path, map[string]string{"voter": "ali", "option": "a"})
		expectCode(t, code1, 201)
		code2, body := product.HandleSurvey(s, "POST", path, map[string]string{"voter": "ali", "option": "a"})
		expectCode(t, code2, 200)
		res, ok := body["results"].(map[string]int)
		if !ok {
			t.Fatalf("results = %v (%T), want map[string]int", body["results"], body["results"])
		}
		if res["a"] != 1 || res["b"] != 0 {
			t.Errorf("results = %v, want a=1 b=0", res)
		}
	})
	t.Run("POST votes geçersiz seçenekle yeniden oy verirse 409 döner ve ilk oy sayılmaya devam eder", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		path := fmt.Sprintf("/surveys/%d/votes", id)
		code1, _ := product.HandleSurvey(s, "POST", path, map[string]string{"voter": "ali", "option": "a"})
		expectCode(t, code1, 201)
		code2, _ := product.HandleSurvey(s, "POST", path, map[string]string{"voter": "ali", "option": "z"})
		expectCode(t, code2, 409)
		res, err := s.Results(id)
		if err != nil {
			t.Fatalf("Results error: %v", err)
		}
		if res["a"] != 1 || res["b"] != 0 {
			t.Errorf("results = %v, want a=1 b=0", res)
		}
	})
}

func TestPostClose(t *testing.T) {
	t.Run("POST close açık anketi 200 ve kazananla kapatır", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		mustVote(t, s, id, "ali", "a")
		code, body := product.HandleSurvey(s, "POST", fmt.Sprintf("/surveys/%d/close", id), map[string]string{})
		expectCode(t, code, 200)
		w, ok := body["winner"].(string)
		if !ok || w != "a" {
			t.Errorf("winner = %v, want a", body["winner"])
		}
	})
	t.Run("POST close oy yoksa winner boş metin olur", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		code, body := product.HandleSurvey(s, "POST", fmt.Sprintf("/surveys/%d/close", id), map[string]string{})
		expectCode(t, code, 200)
		w, ok := body["winner"].(string)
		if !ok || w != "" {
			t.Errorf("winner = %v, want empty string", body["winner"])
		}
	})
	t.Run("POST close kapalı anketi yeniden kapatınca 200 döner", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		if err := s.Close(id); err != nil {
			t.Fatalf("Close error: %v", err)
		}
		code, _ := product.HandleSurvey(s, "POST", fmt.Sprintf("/surveys/%d/close", id), map[string]string{})
		expectCode(t, code, 200)
	})
	t.Run("POST close anket yoksa 404 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		code, body := product.HandleSurvey(s, "POST", "/surveys/3/close", map[string]string{})
		expectCode(t, code, 404)
		checkErrBody(t, body)
	})
}

func TestGetSurvey(t *testing.T) {
	t.Run("GET survey 200 ile question open ve results döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		mustVote(t, s, id, "ali", "a")
		code, body := product.HandleSurvey(s, "GET", fmt.Sprintf("/surveys/%d", id), nil)
		expectCode(t, code, 200)
		if q, ok := body["question"].(string); !ok || q != "Renk?" {
			t.Errorf("question = %v, want Renk?", body["question"])
		}
		if open, ok := body["open"].(bool); !ok || !open {
			t.Errorf("open = %v, want true", body["open"])
		}
		res, ok := body["results"].(map[string]int)
		if !ok {
			t.Fatalf("results = %v (%T), want map[string]int", body["results"], body["results"])
		}
		if res["a"] != 1 || res["b"] != 0 {
			t.Errorf("results = %v, want a=1 b=0", res)
		}
	})
	t.Run("GET kapalı anket open false döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		if err := s.Close(id); err != nil {
			t.Fatalf("Close error: %v", err)
		}
		code, body := product.HandleSurvey(s, "GET", fmt.Sprintf("/surveys/%d", id), nil)
		expectCode(t, code, 200)
		if open, ok := body["open"].(bool); !ok || open {
			t.Errorf("open = %v, want false", body["open"])
		}
	})
	t.Run("GET anket yoksa 404 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		code, body := product.HandleSurvey(s, "GET", "/surveys/3", nil)
		expectCode(t, code, 404)
		checkErrBody(t, body)
	})
}

func TestRouting(t *testing.T) {
	t.Run("tanınmayan yöntem 404 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		mustCreate(t, s, "Renk?", "a", "b")
		code, _ := product.HandleSurvey(s, "DELETE", "/surveys/1", nil)
		expectCode(t, code, 404)
		code2, _ := product.HandleSurvey(s, "PUT", "/surveys", map[string]string{})
		expectCode(t, code2, 404)
	})
	t.Run("tanınmayan yol 404 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		code, _ := product.HandleSurvey(s, "GET", "/polls", nil)
		expectCode(t, code, 404)
		code2, _ := product.HandleSurvey(s, "GET", fmt.Sprintf("/surveys/%d/unknown", id), nil)
		expectCode(t, code2, 404)
	})
	t.Run("sayı olmayan id 404 döndürür", func(t *testing.T) {
		s := product.NewSurveyService()
		mustCreate(t, s, "Renk?", "a", "b")
		code, _ := product.HandleSurvey(s, "GET", "/surveys/abc", nil)
		expectCode(t, code, 404)
		code2, _ := product.HandleSurvey(s, "POST", "/surveys/abc/votes", map[string]string{"voter": "ali", "option": "a"})
		expectCode(t, code2, 404)
		code3, _ := product.HandleSurvey(s, "POST", "/surveys/abc/close", map[string]string{})
		expectCode(t, code3, 404)
	})
}

func TestErrorBodies(t *testing.T) {
	t.Run("tüm hata yanıtlarının gövdesi error metin alanı içerir", func(t *testing.T) {
		s := product.NewSurveyService()
		id := mustCreate(t, s, "Renk?", "a", "b")
		cases := []struct {
			method, path string
			body         map[string]string
			code         int
		}{
			{"POST", "/surveys", map[string]string{}, 400},
			{"POST", "/surveys/9/votes", map[string]string{}, 404},
			{"POST", fmt.Sprintf("/surveys/%d/votes", id), map[string]string{"voter": "ali", "option": "zz"}, 409},
			{"POST", "/surveys/9/close", map[string]string{}, 404},
			{"GET", "/surveys/9", nil, 404},
			{"DELETE", "/surveys", nil, 404},
		}
		for _, c := range cases {
			code, body := product.HandleSurvey(s, c.method, c.path, c.body)
			if code != c.code {
				t.Errorf("%s %s status = %d, want %d", c.method, c.path, code, c.code)
			}
			checkErrBody(t, body)
		}
	})
}
