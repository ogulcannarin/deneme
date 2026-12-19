package product

import (
	"container/heap"
	"errors"
	"sort"
)

// ErrMap is returned for empty, ragged or otherwise invalid height maps.
var ErrMap = errors.New("terrain: invalid map")

// validateMap checks that h is a non-empty rectangular grid and returns its size.
func validateMap(h [][]int) (int, int, error) {
	if len(h) == 0 {
		return 0, 0, ErrMap
	}
	cols := len(h[0])
	if cols == 0 {
		return 0, 0, ErrMap
	}
	for _, row := range h {
		if len(row) != cols {
			return 0, 0, ErrMap
		}
	}
	return len(h), cols, nil
}

// levelItem is a heap entry for the priority-flood computation.
type levelItem struct {
	lv  int
	idx int
}

type levelHeap []levelItem

func (q levelHeap) Len() int            { return len(q) }
func (q levelHeap) Less(i, j int) bool  { return q[i].lv < q[j].lv }
func (q levelHeap) Swap(i, j int)       { q[i], q[j] = q[j], q[i] }
func (q *levelHeap) Push(x interface{}) { *q = append(*q, x.(levelItem)) }
func (q *levelHeap) Pop() interface{} {
	old := *q
	n := len(old)
	it := old[n-1]
	*q = old[:n-1]
	return it
}

// computeLevels returns the flat water-surface level of every cell.
func computeLevels(h [][]int, rows, cols int) []int {
	n := rows * cols
	lvl := make([]int, n)
	visited := make([]bool, n)
	q := &levelHeap{}
	for r := 0; r < rows; r++ {
		for c := 0; c < cols; c++ {
			if r == 0 || c == 0 || r == rows-1 || c == cols-1 {
				idx := r*cols + c
				visited[idx] = true
				lvl[idx] = h[r][c]
				heap.Push(q, levelItem{lv: h[r][c], idx: idx})
			}
		}
	}
	dr := []int{-1, 0, 0, 1}
	dc := []int{0, -1, 1, 0}
	for q.Len() > 0 {
		cur := heap.Pop(q).(levelItem)
		cr := cur.idx / cols
		cc := cur.idx % cols
		for k := 0; k < 4; k++ {
			nr := cr + dr[k]
			nc := cc + dc[k]
			if nr < 0 || nc < 0 || nr >= rows || nc >= cols {
				continue
			}
			ni := nr*cols + nc
			if visited[ni] {
				continue
			}
			visited[ni] = true
			l := h[nr][nc]
			if cur.lv > l {
				l = cur.lv
			}
			lvl[ni] = l
			heap.Push(q, levelItem{lv: l, idx: ni})
		}
	}
	return lvl
}

// WaterLevels returns, for every cell, the height of its water surface after
// rain when water spills out over the map edges.
func WaterLevels(h [][]int) ([][]int, error) {
	rows, cols, err := validateMap(h)
	if err != nil {
		return nil, err
	}
	lvl := computeLevels(h, rows, cols)
	out := make([][]int, rows)
	for r := 0; r < rows; r++ {
		out[r] = make([]int, cols)
		copy(out[r], lvl[r*cols:(r+1)*cols])
	}
	return out, nil
}

// TrappedWater returns the total volume of water held by the map.
func TrappedWater(h [][]int) (int, error) {
	rows, cols, err := validateMap(h)
	if err != nil {
		return 0, err
	}
	lvl := computeLevels(h, rows, cols)
	total := 0
	for r := 0; r < rows; r++ {
		for c := 0; c < cols; c++ {
			total += lvl[r*cols+c] - h[r][c]
		}
	}
	return total, nil
}

// Basins returns the sizes of the dry-land drainage basins, largest first.
func Basins(h [][]int) ([]int, error) {
	rows, cols, err := validateMap(h)
	if err != nil {
		return nil, err
	}
	n := rows * cols
	next := make([]int, n)
	// Neighbour priority: up, left, right, down.
	dr := []int{-1, 0, 0, 1}
	dc := []int{0, -1, 1, 0}
	for r := 0; r < rows; r++ {
		for c := 0; c < cols; c++ {
			idx := r*cols + c
			next[idx] = -1
			best := h[r][c]
			for k := 0; k < 4; k++ {
				nr := r + dr[k]
				nc := c + dc[k]
				if nr < 0 || nc < 0 || nr >= rows || nc >= cols {
					continue
				}
				if h[nr][nc] < best {
					best = h[nr][nc]
					next[idx] = nr*cols + nc
				}
			}
		}
	}
	sinkOf := make([]int, n)
	for i := range sinkOf {
		sinkOf[i] = -1
	}
	var path []int
	for i := 0; i < n; i++ {
		if sinkOf[i] != -1 {
			continue
		}
		path = path[:0]
		j := i
		for sinkOf[j] == -1 && next[j] != -1 {
			path = append(path, j)
			j = next[j]
		}
		var root int
		if sinkOf[j] != -1 {
			root = sinkOf[j]
		} else {
			sinkOf[j] = j
			root = j
		}
		for _, p := range path {
			sinkOf[p] = root
		}
	}
	count := make([]int, n)
	for i := 0; i < n; i++ {
		count[sinkOf[i]]++
	}
	sizes := make([]int, 0)
	for _, c := range count {
		if c > 0 {
			sizes = append(sizes, c)
		}
	}
	sort.Sort(sort.Reverse(sort.IntSlice(sizes)))
	return sizes, nil
}
