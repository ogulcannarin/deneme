package product

import (
	"errors"
	"sort"
)

// ErrNoPath is returned when no path connects the two nodes.
var ErrNoPath = errors.New("no path")

// ErrUnknownNode is returned when a requested node does not exist.
var ErrUnknownNode = errors.New("unknown node")

// ShortestPath returns a path with the fewest edges from `from` to `to`,
// endpoints included. Among equally short paths, the lexicographically
// smallest one is returned: at each step the smallest neighbour that lies on
// a shortest path is chosen.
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

	// BFS distances from the target.
	dist := map[string]int{to: 0}
	queue := []string{to}
	for len(queue) > 0 {
		cur := queue[0]
		queue = queue[1:]
		for n := range g.adj[cur] {
			if _, seen := dist[n]; !seen {
				dist[n] = dist[cur] + 1
				queue = append(queue, n)
			}
		}
	}
	if _, ok := dist[from]; !ok {
		return nil, ErrNoPath
	}

	// Greedy walk: always take the smallest neighbour one step closer to `to`.
	path := []string{from}
	cur := from
	for cur != to {
		next := ""
		found := false
		for _, n := range g.Neighbors(cur) {
			if dn, ok := dist[n]; ok && dn == dist[cur]-1 {
				next = n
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

// Reachable returns every node reachable from `from` (excluding `from`itself),
// in alphabetical order. It returns ErrUnknownNode if `from` is not in the graph.
// If nothing is reachable, an empty slice and a nil error are returned.
func (g *Graph) Reachable(from string) ([]string, error) {
	if _, ok := g.adj[from]; !ok {
		return nil, ErrUnknownNode
	}

	visited := map[string]struct{}{from: {}}
	stack := []string{from}
	for len(stack) > 0 {
		cur := stack[len(stack)-1]
		stack = stack[:len(stack)-1]
		for n := range g.adj[cur] {
			if _, seen := visited[n]; !seen {
				visited[n] = struct{}{}
				stack = append(stack, n)
			}
		}
	}

	out := make([]string, 0, len(visited)-1)
	for n := range visited {
		if n != from {
			out = append(out, n)
		}
	}
	sort.Strings(out)
	return out, nil
}

// Components returns the connected pieces of the graph, ignoring edge
// direction. Each piece lists its node names in alphabetical order, and the
// pieces are ordered by their smallest node name. A node without edges forms
// its own single-name piece. The number of pieces is len of the result.
func (g *Graph) Components() [][]string {
	out := [][]string{}
	if g == nil || g.adj == nil {
		return out
	}

	names := make([]string, 0, len(g.adj))
	for n := range g.adj {
		names = append(names, n)
	}
	sort.Strings(names)

	visited := make(map[string]struct{}, len(names))
	for _, start := range names {
		if _, ok := visited[start]; ok {
			continue
		}
		visited[start] = struct{}{}
		comp := []string{start}
		stack := []string{start}
		for len(stack) > 0 {
			cur := stack[len(stack)-1]
			stack = stack[:len(stack)-1]
			for n := range g.adj[cur] {
				if _, seen := visited[n]; !seen {
					visited[n] = struct{}{}
					comp = append(comp, n)
					stack = append(stack, n)
				}
			}
		}
		sort.Strings(comp)
		out = append(out, comp)
	}
	return out
}
