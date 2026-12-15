package product

import "errors"

// ErrNoPath is returned when no path connects the two nodes.
var ErrNoPath = errors.New("no path")

// ErrUnknownNode is returned when a requested endpoint is not in the graph.
var ErrUnknownNode = errors.New("unknown node")

// ShortestPath returns a path with the fewest edges from `from` to `to`,
// inclusive of both ends. Among equal-length paths it returns the
// lexicographically smallest one, choosing the smallest neighbor at each step.
func (g *Graph) ShortestPath(from, to string) ([]string, error) {
	if _, ok := g.adj[from]; !ok {
		return nil, ErrUnknownNode
	}
	if _, ok := g.adj[to]; !ok {
		return nil, ErrUnknownNode
	}
	if from == to {
		return []string{from}, nil
	}

	// BFS from the target to get distances to `to`.
	dist := map[string]int{to: 0}
	queue := []string{to}
	for len(queue) > 0 {
		cur := queue[0]
		queue = queue[1:]
		for nb := range g.adj[cur] {
			if _, seen := dist[nb]; !seen {
				dist[nb] = dist[cur] + 1
				queue = append(queue, nb)
			}
		}
	}
	if _, ok := dist[from]; !ok {
		return nil, ErrNoPath
	}

	// Greedy walk: at each step take the smallest neighbor one hop closer to `to`.
	path := []string{from}
	cur := from
	for cur != to {
		next := ""
		found := false
		for _, nb := range g.Neighbors(cur) {
			if d, ok := dist[nb]; ok && d == dist[cur]-1 {
				next = nb
				found = true
				break
			}
		}
		if !found {
			return nil, ErrNoPath
		}
		path = append(path, next)
		cur = next
	}
	return path, nil
}
