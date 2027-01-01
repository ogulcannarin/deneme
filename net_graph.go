package product

import "sort"

// Graph is an undirected graph of string-named nodes.
type Graph struct {
	adj map[string]map[string]struct{}
}

// NewGraph returns an empty graph.
func NewGraph() *Graph {
	return &Graph{adj: make(map[string]map[string]struct{})}
}

func (g *Graph) ensureNode(n string) {
	if g.adj == nil {
		g.adj = make(map[string]map[string]struct{})
	}
	if _, ok := g.adj[n]; !ok {
		g.adj[n] = make(map[string]struct{})
	}
}

// AddEdge adds an undirected edge between a and b, creating missing nodes.
// A self-loop (a == b) is ignored entirely.
func (g *Graph) AddEdge(a, b string) {
	if a == b {
		return
	}
	g.ensureNode(a)
	g.ensureNode(b)
	g.adj[a][b] = struct{}{}
	g.adj[b][a] = struct{}{}
}

// RemoveEdge removes the undirected edge between a and b in both directions.
// Nodes are never removed. If the edge or either node does not exist, nothing
// happens and no node is created.
func (g *Graph) RemoveEdge(a, b string) {
	if g == nil || g.adj == nil {
		return
	}
	if m, ok := g.adj[a]; ok {
		delete(m, b)
	}
	if m, ok := g.adj[b]; ok {
		delete(m, a)
	}
}

// Neighbors returns the neighbours of n in alphabetical order.
// An unknown node yields an empty slice.
func (g *Graph) Neighbors(n string) []string {
	m, ok := g.adj[n]
	if !ok {
		return []string{}
	}
	out := make([]string, 0, len(m))
	for k := range m {
		out = append(out, k)
	}
	sort.Strings(out)
	return out
}
