package product

import "errors"

// ErrNoPath is returned when no path connects the two nodes.
var ErrNoPath = errors.New("no path")

// ErrUnknownNode is returned when one of the endpoints is not in the graph.
var ErrUnknownNode = errors.New("unknown node")

// ShortestPath returns a shortest path (by edge count) from..to, endpoints
// included. Among shortest paths it returns the lexicographically smallest,
// choosing at each step the alphabetically smallest eligible neighbor.
func (g *Graph) ShortestPath(from, to string) ([]string, error) {
	if !g.hasNode(from) || !g.hasNode(to) {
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

	d, ok := dist[from]
	if !ok {
		return nil, ErrNoPath
	}

	// Greedy walk: at each step take the smallest neighbor one step closer to `to`.
	path := make([]string, 0, d+1)
	path = append(path, from)
	cur := from
	for cur != to {
		next := ""
		found := false
		for nb := range g.adj[cur] {
			dn, seen := dist[nb]
			if !seen || dn != dist[cur]-1 {
				continue
			}
			if !found || nb < next {
				next = nb
				found = true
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
