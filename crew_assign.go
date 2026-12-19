package product

import "errors"

// ErrTable reports an invalid cost table or plan.
var ErrTable = errors.New("invalid cost table")

// ErrImpossible reports that no full assignment using only allowed entries exists.
var ErrImpossible = errors.New("no full assignment possible")

// validate checks the table shape and returns (crews, jobs).
func validate(cost [][]int) (int, int, error) {
	if len(cost) == 0 {
		return 0, 0, ErrTable
	}
	cols := len(cost[0])
	if cols == 0 {
		return 0, 0, ErrTable
	}
	for _, row := range cost {
		if len(row) != cols {
			return 0, 0, ErrTable
		}
	}
	return len(cost), cols, nil
}

// hungarian solves the rectangular assignment problem for n rows and m columns
// (n <= m) on a 1-indexed matrix a. It returns p where p[col] is the row assigned
// to column col (0 if none).
func hungarian(a [][]int, n, m int) []int {
	const inf = 1 << 62
	u := make([]int, n+1)
	v := make([]int, m+1)
	p := make([]int, m+1)
	way := make([]int, m+1)
	for i := 1; i <= n; i++ {
		p[0] = i
		j0 := 0
		minv := make([]int, m+1)
		for k := range minv {
			minv[k] = inf
		}
		used := make([]bool, m+1)
		for {
			used[j0] = true
			i0 := p[j0]
			delta := inf
			j1 := 0
			for jj := 1; jj <= m; jj++ {
				if !used[jj] {
					cur := a[i0][jj] - u[i0] - v[jj]
					if cur < minv[jj] {
						minv[jj] = cur
						way[jj] = j0
					}
					if minv[jj] < delta {
						delta = minv[jj]
						j1 = jj
					}
				}
			}
			for jj := 0; jj <= m; jj++ {
				if used[jj] {
					u[p[jj]] += delta
					v[jj] -= delta
				} else {
					minv[jj] -= delta
				}
			}
			j0 = j1
			if p[j0] == 0 {
				break
			}
		}
		for {
			j1 := way[j0]
			p[j0] = p[j1]
			j0 = j1
			if j0 == 0 {
				break
			}
		}
	}
	return p
}

// Assign computes a minimum-cost assignment of crews to jobs using only the
// non-negative entries of cost. jobs[i] is the job of crew i or -1.
func Assign(cost [][]int) ([]int, int, error) {
	c, j, err := validate(cost)
	if err != nil {
		return nil, 0, err
	}
	maxV := 0
	for _, row := range cost {
		for _, x := range row {
			if x > maxV {
				maxV = x
			}
		}
	}
	k := c
	if j < k {
		k = j
	}
	// Any matching using a forbidden entry costs at least big, which exceeds
	// the cost of any matching made only of allowed entries.
	big := k*maxV + 1
	transposed := c > j
	var n, m int
	if !transposed {
		n, m = c, j
	} else {
		n, m = j, c
	}
	a := make([][]int, n+1)
	for r := range a {
		a[r] = make([]int, m+1)
	}
	for r := 1; r <= n; r++ {
		for col := 1; col <= m; col++ {
			var v int
			if !transposed {
				v = cost[r-1][col-1]
			} else {
				v = cost[col-1][r-1]
			}
			if v < 0 {
				v = big
			}
			a[r][col] = v
		}
	}
	p := hungarian(a, n, m)
	jobs := make([]int, c)
	for i := range jobs {
		jobs[i] = -1
	}
	total := 0
	pairs := 0
	for col := 1; col <= m; col++ {
		r := p[col]
		if r == 0 {
			continue
		}
		var crew, job int
		if !transposed {
			crew, job = r-1, col-1
		} else {
			job, crew = r-1, col-1
		}
		orig := cost[crew][job]
		if orig < 0 {
			return nil, 0, ErrImpossible
		}
		jobs[crew] = job
		total += orig
		pairs++
	}
	if pairs != k {
		return nil, 0, ErrImpossible
	}
	return jobs, total, nil
}

// Savings returns the cost of the plan current minus the optimal total cost.
func Savings(cost [][]int, current []int) (int, error) {
	c, j, err := validate(cost)
	if err != nil {
		return 0, err
	}
	if len(current) != c {
		return 0, ErrTable
	}
	_, opt, err := Assign(cost)
	if err != nil {
		return 0, err
	}
	k := c
	if j < k {
		k = j
	}
	used := make([]bool, j)
	pairs := 0
	sum := 0
	for i, jb := range current {
		if jb == -1 {
			continue
		}
		if jb < -1 || jb >= j {
			return 0, ErrTable
		}
		if used[jb] {
			return 0, ErrTable
		}
		v := cost[i][jb]
		if v < 0 {
			return 0, ErrTable
		}
		used[jb] = true
		pairs++
		sum += v
	}
	if pairs != k {
		return 0, ErrTable
	}
	return sum - opt, nil
}
