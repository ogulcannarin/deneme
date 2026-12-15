package product

import (
	"errors"
	"slices"
)

// ErrNegativeCost is returned by AddRoad when a road cost is negative.
var ErrNegativeCost = errors.New("negative cost")

// ErrNoRoute is returned by Cheapest when the target is unreachable from the source.
var ErrNoRoute = errors.New("no route")

// ErrUnknownNode is returned by Cheapest when either endpoint is not in the network.
var ErrUnknownNode = errors.New("unknown node")

// Network is a directed weighted graph. Nodes exist only through AddRoad.
type Network struct {
	nodes map[string]bool
	adj   map[string]map[string]int
}

// NewNetwork returns an empty network.
func NewNetwork() *Network {
	return &Network{
		nodes: make(map[string]bool),
		adj:   make(map[string]map[string]int),
	}
}

// AddRoad adds a directed road from a to b with the given cost.
// If the road already exists, the smaller cost is kept.
func (n *Network) AddRoad(a, b string, cost int) error {
	if cost < 0 {
		return ErrNegativeCost
	}
	if n.nodes == nil {
		n.nodes = make(map[string]bool)
	}
	if n.adj == nil {
		n.adj = make(map[string]map[string]int)
	}
	n.nodes[a] = true
	n.nodes[b] = true
	if n.adj[a] == nil {
		n.adj[a] = make(map[string]int)
	}
	if old, ok := n.adj[a][b]; !ok || cost < old {
		n.adj[a][b] = cost
	}
	return nil
}

// label describes a path found so far to a node.
type label struct {
	cost int
	path []string
}

// betterLabel orders labels by total cost, then number of stops (edges),
// then lexicographically by the node-name path.
func betterLabel(x, y label) bool {
	if x.cost != y.cost {
		return x.cost < y.cost
	}
	if len(x.path) != len(y.path) {
		return len(x.path) < len(y.path)
	}
	return slices.Compare(x.path, y.path) < 0
}

// Cheapest returns the minimum total cost from one node to another and the path taken.
// Ties are broken by fewer stops, then by the lexicographically smallest path.
func (n *Network) Cheapest(from, to string) (int, []string, error) {
	if !n.nodes[from] || !n.nodes[to] {
		return 0, nil, ErrUnknownNode
	}
	if from == to {
		return 0, []string{from}, nil
	}

	best := map[string]label{from: {cost: 0, path: []string{from}}}
	settled := make(map[string]bool)

	for {
		cur := ""
		found := false
		for node, lb := range best {
			if settled[node] {
				continue
			}
			if !found || betterLabel(lb, best[cur]) {
				cur = node
				found = true
			}
		}
		if !found {
			break
		}
		if cur == to {
			l := best[cur]
			return l.cost, slices.Clone(l.path), nil
		}
		settled[cur] = true
		curLabel := best[cur]
		for nb, w := range n.adj[cur] {
			if settled[nb] {
				continue
			}
			newPath := make([]string, 0, len(curLabel.path)+1)
			newPath = append(newPath, curLabel.path...)
			newPath = append(newPath, nb)
			cand := label{cost: curLabel.cost + w, path: newPath}
			if old, ok := best[nb]; !ok || betterLabel(cand, old) {
				best[nb] = cand
			}
		}
	}
	return 0, nil, ErrNoRoute
}
