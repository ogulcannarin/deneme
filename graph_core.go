package product

import "sort"

// Graph is an undirected graph over string-named nodes.
type Graph struct {
	adj map[string]map[string]bool
}

// NewGraph returns an empty graph.
func NewGraph() *Graph {
	return &Graph{adj: make(map[string]map[string]bool)}
}

// AddEdge adds an undirected edge between a and b, adding missing nodes.
// A self-loop (a == b) is ignored and does not add the node.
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
// It returns an empty slice when n is not in the graph.
func (g *Graph) Neighbors(n string) []string {
	set, ok := g.adj[n]
	if !ok {
		return []string{}
	}
	out := make([]string, 0, len(set))
	for k := range set {
		out = append(out, k)
	}
	sort.Strings(out)
	return out
}
