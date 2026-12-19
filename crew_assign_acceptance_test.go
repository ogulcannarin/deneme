package product_test

import (
	"errors"
	"product"
	"testing"
)

func testMin(a, b int) int {
	if a < b {
		return a
	}
	return b
}

func intsEqual(a, b []int) bool {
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

func copyTable(cost [][]int) [][]int {
	out := make([][]int, len(cost))
	for i, row := range cost {
		out[i] = append([]int(nil), row...)
	}
	return out
}

func nextRand(s *uint32) int {
	*s = *s*1664525 + 1013904223
	return int((*s>>8)%23) - 3
}

func makeTable(s *uint32, c, j int) [][]int {
	tab := make([][]int, c)
	for i := range tab {
		tab[i] = make([]int, j)
		for k := range tab[i] {
			tab[i][k] = nextRand(s)
		}
	}
	return tab
}

func oracle(cost [][]int) (int, bool) {
	c, j := len(cost), len(cost[0])
	need := testMin(c, j)
	best, found := 0, false
	used := make([]bool, j)
	var rec func(i, pairs, sum int)
	rec = func(i, pairs, sum int) {
		if i == c {
			if pairs == need && (!found || sum < best) {
				best, found = sum, true
			}
			return
		}
		if pairs+(c-i) < need {
			return
		}
		rec(i+1, pairs, sum)
		for k := 0; k < j; k++ {
			if !used[k] && cost[i][k] >= 0 {
				used[k] = true
				rec(i+1, pairs+1, sum+cost[i][k])
				used[k] = false
			}
		}
	}
	rec(0, 0, 0)
	return best, found
}

func validPlan(cost [][]int, p []int) (int, bool) {
	c, j := len(cost), len(cost[0])
	seen := make([]bool, j)
	pairs, sum := 0, 0
	for i, v := range p {
		if v == -1 {
			continue
		}
		if v < 0 || v >= j || seen[v] || cost[i][v] < 0 {
			return 0, false
		}
		seen[v] = true
		pairs++
		sum += cost[i][v]
	}
	return sum, pairs == testMin(c, j)
}

func forEachPlan(c, j int, fn func([]int)) {
	plan := make([]int, c)
	used := make([]bool, j)
	var rec func(i int)
	rec = func(i int) {
		if i == c {
			fn(plan)
			return
		}
		plan[i] = -1
		rec(i + 1)
		for k := 0; k < j; k++ {
			if !used[k] {
				used[k] = true
				plan[i] = k
				rec(i + 1)
				used[k] = false
			}
		}
		plan[i] = -1
	}
	rec(0)
}

func checkAssignment(t *testing.T, cost [][]int, jobs []int, total int) {
	c, j := len(cost), len(cost[0])
	if len(jobs) != c {
		t.Fatalf(`len(jobs) = %d, want %d`, len(jobs), c)
	}
	seen := make([]bool, j)
	pairs, sum := 0, 0
	for i, v := range jobs {
		if v == -1 {
			continue
		}
		if v < 0 || v >= j {
			t.Fatalf(`crew %d has job %d out of range`, i, v)
		}
		if seen[v] {
			t.Fatalf(`job %d is used by two crews`, v)
		}
		if cost[i][v] < 0 {
			t.Fatalf(`crew %d uses forbidden job %d`, i, v)
		}
		seen[v] = true
		pairs++
		sum += cost[i][v]
	}
	if pairs != testMin(c, j) {
		t.Fatalf(`%d pairs formed, want %d`, pairs, testMin(c, j))
	}
	if sum != total {
		t.Fatalf(`total = %d, but used costs sum to %d`, total, sum)
	}
}

func TestAssign(t *testing.T) {
	t.Run(`the 3x3 example gives total 5 with crew 0 on job 1, crew 1 on job 0 and crew 2 on job 2`, func(t *testing.T) {
		cost := [][]int{{4, 1, 3}, {2, 0, 5}, {3, 2, 2}}
		jobs, total, err := product.Assign(cost)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if total != 5 {
			t.Fatalf(`total = %d, want 5`, total)
		}
		if !intsEqual(jobs, []int{1, 0, 2}) {
			t.Errorf(`jobs = %v, want [1 0 2]`, jobs)
		}
	})

	t.Run(`a 2 crews by 3 jobs table forms 2 pairs with every crew assigned and total 3`, func(t *testing.T) {
		cost := [][]int{{1, 5, 9}, {7, 2, 4}}
		jobs, total, err := product.Assign(cost)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		checkAssignment(t, cost, jobs, total)
		if total != 3 {
			t.Errorf(`total = %d, want 3`, total)
		}
	})

	t.Run(`a 3 crews by 2 jobs table forms 2 pairs, the third crew gets -1 and total is 3`, func(t *testing.T) {
		cost := [][]int{{1, 8}, {6, 2}, {3, 9}}
		jobs, total, err := product.Assign(cost)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		checkAssignment(t, cost, jobs, total)
		if total != 3 {
			t.Errorf(`total = %d, want 3`, total)
		}
		if !intsEqual(jobs, []int{0, 1, -1}) {
			t.Errorf(`jobs = %v, want [0 1 -1]`, jobs)
		}
	})

	t.Run(`an entry of any negative value such as -7 is never used and the total is 5`, func(t *testing.T) {
		cost := [][]int{{-7, 2}, {3, -1}, {4, 5}}
		jobs, total, err := product.Assign(cost)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		checkAssignment(t, cost, jobs, total)
		if total != 5 {
			t.Errorf(`total = %d, want 5`, total)
		}
		if !intsEqual(jobs, []int{1, 0, -1}) {
			t.Errorf(`jobs = %v, want [1 0 -1]`, jobs)
		}
	})

	t.Run(`a zero cost is an allowed pair: the 1 by 1 table with 0 gives jobs [0] and total 0`, func(t *testing.T) {
		jobs, total, err := product.Assign([][]int{{0}})
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if !intsEqual(jobs, []int{0}) || total != 0 {
			t.Errorf(`got jobs %v total %d, want [0] and 0`, jobs, total)
		}
	})

	t.Run(`in a 1 by 2 table with only job 1 allowed the crew gets job 1 and total 0`, func(t *testing.T) {
		jobs, total, err := product.Assign([][]int{{-1, 0}})
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if !intsEqual(jobs, []int{1}) || total != 0 {
			t.Errorf(`got jobs %v total %d, want [1] and 0`, jobs, total)
		}
	})

	t.Run(`a 100 by 100 table with 0 on the diagonal and 1000 elsewhere gives total 0 with crew i on job i`, func(t *testing.T) {
		cost := make([][]int, 100)
		for i := range cost {
			cost[i] = make([]int, 100)
			for k := range cost[i] {
				if i != k {
					cost[i][k] = 1000
				}
			}
		}
		jobs, total, err := product.Assign(cost)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if total != 0 {
			t.Errorf(`total = %d, want 0`, total)
		}
		for i := range jobs {
			if jobs[i] != i {
				t.Fatalf(`jobs[%d] = %d, want %d`, i, jobs[i], i)
			}
		}
	})

	t.Run(`a 100 by 100 pseudo-random table gives a valid full assignment whose total is the sum of its used costs`, func(t *testing.T) {
		seed := uint32(7)
		cost := makeTable(&seed, 100, 100)
		jobs, total, err := product.Assign(cost)
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		checkAssignment(t, cost, jobs, total)
	})

	t.Run(`for 300 small pseudo-random tables the total equals the exhaustive minimum and each job has at most one crew`, func(t *testing.T) {
		seed := uint32(1)
		for iter := 0; iter < 300; iter++ {
			c := 1 + iter%4
			j := 1 + (iter/4)%4
			cost := makeTable(&seed, c, j)
			want, found := oracle(cost)
			jobs, total, err := product.Assign(cost)
			if !found {
				if !errors.Is(err, product.ErrImpossible) {
					t.Fatalf(`error = %v, want ErrImpossible`, err)
				}
				continue
			}
			if err != nil {
				t.Fatalf(`unexpected error %v`, err)
			}
			checkAssignment(t, cost, jobs, total)
			if total != want {
				t.Fatalf(`total = %d, want optimum %d for %v`, total, want, cost)
			}
		}
	})

	t.Run(`two crews whose only allowed job is the same job give ErrImpossible`, func(t *testing.T) {
		_, _, err := product.Assign([][]int{{3, -1}, {4, -1}})
		if !errors.Is(err, product.ErrImpossible) {
			t.Errorf(`error = %v, want ErrImpossible`, err)
		}
	})

	t.Run(`a crew whose entries are all negative makes the 2 by 2 table give ErrImpossible`, func(t *testing.T) {
		_, _, err := product.Assign([][]int{{-1, -1}, {1, 2}})
		if !errors.Is(err, product.ErrImpossible) {
			t.Errorf(`error = %v, want ErrImpossible`, err)
		}
	})

	t.Run(`a 1 by 1 table with entry -1 gives ErrImpossible`, func(t *testing.T) {
		_, _, err := product.Assign([][]int{{-1}})
		if !errors.Is(err, product.ErrImpossible) {
			t.Errorf(`error = %v, want ErrImpossible`, err)
		}
	})

	t.Run(`3 crews of which only one job is reachable, so only 1 pair can be formed, give ErrImpossible`, func(t *testing.T) {
		_, _, err := product.Assign([][]int{{1, -1}, {2, -1}, {3, -1}})
		if !errors.Is(err, product.ErrImpossible) {
			t.Errorf(`error = %v, want ErrImpossible`, err)
		}
	})

	t.Run(`no crews, nil or an empty slice, gives ErrTable`, func(t *testing.T) {
		_, _, err := product.Assign(nil)
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`nil: error = %v, want ErrTable`, err)
		}
		_, _, err = product.Assign([][]int{})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`empty: error = %v, want ErrTable`, err)
		}
	})

	t.Run(`a table with no jobs, rows {} or two empty rows, gives ErrTable`, func(t *testing.T) {
		_, _, err := product.Assign([][]int{{}})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`one empty row: error = %v, want ErrTable`, err)
		}
		_, _, err = product.Assign([][]int{{}, {}})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`two empty rows: error = %v, want ErrTable`, err)
		}
	})

	t.Run(`rows of different lengths, {1,2} with {3} or {1} with {2,3}, give ErrTable`, func(t *testing.T) {
		_, _, err := product.Assign([][]int{{1, 2}, {3}})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`short second row: error = %v, want ErrTable`, err)
		}
		_, _, err = product.Assign([][]int{{1}, {2, 3}})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`long second row: error = %v, want ErrTable`, err)
		}
	})

	t.Run(`Assign does not modify its input table`, func(t *testing.T) {
		cost := [][]int{{4, 1, 3}, {2, 0, 5}, {3, 2, 2}}
		before := copyTable(cost)
		product.Assign(cost)
		for i := range cost {
			if !intsEqual(cost[i], before[i]) {
				t.Errorf(`row %d changed to %v`, i, cost[i])
			}
		}
	})
}

func TestSavings(t *testing.T) {
	example := [][]int{{4, 1, 3}, {2, 0, 5}, {3, 2, 2}}

	t.Run(`the optimal plan 1, 0, 2 for the example has savings 0`, func(t *testing.T) {
		got, err := product.Savings(example, []int{1, 0, 2})
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if got != 0 {
			t.Errorf(`savings = %d, want 0`, got)
		}
	})

	t.Run(`the plan 0, 1, 2 of cost 6 on the example has savings 1`, func(t *testing.T) {
		got, err := product.Savings(example, []int{0, 1, 2})
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if got != 1 {
			t.Errorf(`savings = %d, want 1`, got)
		}
	})

	t.Run(`for small pseudo-random tables every valid plan has savings equal to its cost minus the optimum, the best valid plan has savings 0, and every invalid plan gives ErrTable`, func(t *testing.T) {
		seed := uint32(3)
		for iter := 0; iter < 120; iter++ {
			c := 1 + iter%4
			j := 1 + (iter/4)%4
			cost := makeTable(&seed, c, j)
			want, found := oracle(cost)
			if !found {
				continue
			}
			sawZero := false
			forEachPlan(c, j, func(p []int) {
				sum, ok := validPlan(cost, p)
				got, err := product.Savings(cost, p)
				if ok {
					if err != nil {
						t.Fatalf(`valid plan %v: unexpected error %v`, p, err)
					}
					if got < 0 {
						t.Fatalf(`valid plan %v: savings %d is negative`, p, got)
					}
					if got != sum-want {
						t.Fatalf(`plan %v: savings = %d, want %d`, p, got, sum-want)
					}
					if got == 0 {
						sawZero = true
					}
				} else if !errors.Is(err, product.ErrTable) {
					t.Fatalf(`invalid plan %v: error = %v, want ErrTable`, p, err)
				}
			})
			if !sawZero {
				t.Fatalf(`no valid plan reached the optimum for %v`, cost)
			}
		}
	})

	t.Run(`a plan of the wrong length gives ErrTable`, func(t *testing.T) {
		_, err := product.Savings(example, []int{1, 0})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`short plan: error = %v, want ErrTable`, err)
		}
		_, err = product.Savings(example, []int{1, 0, 2, 0})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`long plan: error = %v, want ErrTable`, err)
		}
	})

	t.Run(`a job index equal to the number of jobs or below -1 gives ErrTable`, func(t *testing.T) {
		_, err := product.Savings(example, []int{1, 0, 3})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`index 3: error = %v, want ErrTable`, err)
		}
		_, err = product.Savings(example, []int{1, -2, 2})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`index -2: error = %v, want ErrTable`, err)
		}
	})

	t.Run(`a job used by two crews gives ErrTable`, func(t *testing.T) {
		_, err := product.Savings(example, []int{0, 0, 2})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`error = %v, want ErrTable`, err)
		}
	})

	t.Run(`a plan using a forbidden entry gives ErrTable`, func(t *testing.T) {
		_, err := product.Savings([][]int{{-1, 2}, {3, 4}}, []int{0, 1})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`error = %v, want ErrTable`, err)
		}
	})

	t.Run(`a plan with one pair for 3 crews and 2 jobs gives ErrTable`, func(t *testing.T) {
		_, err := product.Savings([][]int{{1, 8}, {6, 2}, {3, 9}}, []int{-1, 0, -1})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`error = %v, want ErrTable`, err)
		}
	})

	t.Run(`a plan with no pairs for 2 crews and 3 jobs gives ErrTable`, func(t *testing.T) {
		_, err := product.Savings([][]int{{1, 5, 9}, {7, 2, 4}}, []int{-1, -1})
		if !errors.Is(err, product.ErrTable) {
			t.Errorf(`error = %v, want ErrTable`, err)
		}
	})

	t.Run(`a plan with -1 for the crew without a job is accepted and its savings are 0`, func(t *testing.T) {
		got, err := product.Savings([][]int{{1, 8}, {6, 2}, {3, 9}}, []int{0, 1, -1})
		if err != nil {
			t.Fatalf(`unexpected error %v`, err)
		}
		if got != 0 {
			t.Errorf(`savings = %d, want 0`, got)
		}
	})

	t.Run(`Savings does not modify the cost table or the plan`, func(t *testing.T) {
		cost := copyTable(example)
		plan := []int{0, 1, 2}
		product.Savings(cost, plan)
		for i := range cost {
			if !intsEqual(cost[i], example[i]) {
				t.Errorf(`cost row %d changed to %v`, i, cost[i])
			}
		}
		if !intsEqual(plan, []int{0, 1, 2}) {
			t.Errorf(`plan changed to %v`, plan)
		}
	})
}
