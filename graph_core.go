package product

import "sort"

// Graph is an undirected graph with string-named nodes.
type Graph struct {
	adj map[string]map[string]bool
}

// NewGraph returns a new empty undirected graph.
func NewGraph() *Graph {
	return &Graph{adj: make(map[string]map[string]bool)}
}

// AddEdge adds an undirected edge between a and b, creating missing nodes.
// A self-loop (a == b) does nothing.
func (g *Graph) AddEdge(a, b string) {
	if a == b {
		return
	}
	if g.adj == nil {
		g.adj = make(map[string]map[string]bool)
	}
	if g.adj[a] == nil {
		g.adj[a] = make(map[string]bool)
	}
	if g.adj[b] == nil {
		g.adj[b] = make(map[string]bool)
	}
	g.adj[a][b] = true
	g.adj[b][a] = true
}

// Neighbors returns the neighbors of n in alphabetical order.
// An unknown node yields an empty slice.
func (g *Graph) Neighbors(n string) []string {
	set, ok := g.adj[n]
	if !ok {
		return []string{}
	}
	res := make([]string, 0, len(set))
	for v := range set {
		res = append(res, v)
	}
	sort.Strings(res)
	return res
}

// hasNode reports whether n is a node of the graph.
func (g *Graph) hasNode(n string) bool {
	_, ok := g.adj[n]
	return ok
}
