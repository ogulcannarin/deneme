package product

import (
	"errors"
	"sort"
)

// ErrNegativeCost is returned by AddRoad when a road cost is negative.
var ErrNegativeCost = errors.New("negative cost")

// ErrNoRoute is returned by Cheapest when the destination is unreachable.
var ErrNoRoute = errors.New("no route")

// ErrUnknownNode is returned by Cheapest when from or to is not a known node.
var ErrUnknownNode = errors.New("unknown node")

// Network is a directed weighted graph of named nodes.
// Nodes exist only once a road touches them (via AddRoad).
type Network struct {
	nodes map[string]struct{}
	adj   map[string]map[string]int // adj[a][b] = minimal cost of a->b
	rev   map[string]map[string]int // rev[b][a] = minimal cost of a->b
}

// NewNetwork returns an empty network with no nodes.
func NewNetwork() *Network {
	return &Network{
		nodes: make(map[string]struct{}),
		adj:   make(map[string]map[string]int),
		rev:   make(map[string]map[string]int),
	}
}

// AddRoad adds a directed road a->b with the given cost. If the road already
// exists, the smaller cost is kept.
func (n *Network) AddRoad(a, b string, cost int) error {
	if cost < 0 {
		return ErrNegativeCost
	}
	n.nodes[a] = struct{}{}
	n.nodes[b] = struct{}{}
	if n.adj[a] == nil {
		n.adj[a] = make(map[string]int)
	}
	if old, ok := n.adj[a][b]; !ok || cost < old {
		n.adj[a][b] = cost
	}
	if n.rev[b] == nil {
		n.rev[b] = make(map[string]int)
	}
	if old, ok := n.rev[b][a]; !ok || cost < old {
		n.rev[b][a] = cost
	}
	return nil
}

// routeKey orders routes by total cost, then by number of edges (stops).
type routeKey struct {
	cost int
	hops int
}

func (k routeKey) less(o routeKey) bool {
	if k.cost != o.cost {
		return k.cost < o.cost
	}
	return k.hops < o.hops
}

// Cheapest returns the minimal total cost from..to and the node sequence.
// Ties are broken by fewer intermediate stops, then by the smallest
// lexicographic node slice.
func (n *Network) Cheapest(from, to string) (int, []string, error) {
	if _, ok := n.nodes[from]; !ok {
		return 0, nil, ErrUnknownNode
	}
	if _, ok := n.nodes[to]; !ok {
		return 0, nil, ErrUnknownNode
	}
	if from == to {
		return 0, []string{from}, nil
	}

	// rem[u] = best key from u to `to`, computed by Dijkstra on reversed edges.
	rem := map[string]routeKey{to: {0, 0}}
	done := make(map[string]bool)
	for {
		cur := ""
		found := false
		var best routeKey
		for v, k := range rem {
			if done[v] {
				continue
			}
			if !found || k.less(best) || (k == best && v < cur) {
				cur, best, found = v, k, true
			}
		}
		if !found {
			break
		}
		done[cur] = true
		for u, w := range n.rev[cur] {
			nk := routeKey{best.cost + w, best.hops + 1}
			if old, ok := rem[u]; !ok || nk.less(old) {
				rem[u] = nk
			}
		}
	}

	start, ok := rem[from]
	if !ok {
		return 0, nil, ErrNoRoute
	}

	// Greedy forward walk: at each step pick the smallest neighbour that lies
	// on an optimal continuation. All optimal paths have equal length, so this
	// yields the lexicographically smallest optimal path.
	path := []string{from}
	cur := from
	for cur != to {
		curKey := rem[cur]
		nbrs := make([]string, 0, len(n.adj[cur]))
		for v := range n.adj[cur] {
			nbrs = append(nbrs, v)
		}
		sort.Strings(nbrs)
		next := ""
		moved := false
		for _, v := range nbrs {
			rk, ok := rem[v]
			if !ok {
				continue
			}
			if (routeKey{n.adj[cur][v] + rk.cost, rk.hops + 1}) == curKey {
				next = v
				moved = true
				break
			}
		}
		if !moved {
			return 0, nil, ErrNoRoute
		}
		path = append(path, next)
		cur = next
	}

	return start.cost, path, nil
}
