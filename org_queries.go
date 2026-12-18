package product

import "strings"

// ChainOfCommand lists id first, then each manager up to and including the root.
func ChainOfCommand(o *Org, id string) ([]string, error) {
	if _, ok := o.nodes[id]; !ok {
		return nil, ErrUnknown
	}
	var chain []string
	for x := id; ; {
		chain = append(chain, x)
		if x == o.rootID {
			break
		}
		n, ok := o.nodes[x]
		if !ok || n.parent == "" {
			break
		}
		x = n.parent
	}
	return chain, nil
}

// CommonManager returns the lowest person whose subtree contains both a and b.
func CommonManager(o *Org, a, b string) (string, error) {
	if _, ok := o.nodes[a]; !ok {
		return "", ErrUnknown
	}
	if _, ok := o.nodes[b]; !ok {
		return "", ErrUnknown
	}
	anc := map[string]bool{}
	for _, x := range mustChain(o, a) {
		anc[x] = true
	}
	for _, x := range mustChain(o, b) {
		if anc[x] {
			return x, nil
		}
	}
	return o.rootID, nil
}

// mustChain is ChainOfCommand for IDs already known to exist.
func mustChain(o *Org, id string) []string {
	chain, _ := ChainOfCommand(o, id)
	return chain
}

// subtreeWalk visits every ID in the subtree rooted at id (pre-order).
func subtreeWalk(o *Org, id string, visit func(n *node)) {
	n, ok := o.nodes[id]
	if !ok {
		return
	}
	visit(n)
	for _, kid := range n.children {
		subtreeWalk(o, kid, visit)
	}
}

// Headcount counts the people in the subtree, the person included.
func Headcount(o *Org, id string) (int, error) {
	if _, ok := o.nodes[id]; !ok {
		return 0, ErrUnknown
	}
	count := 0
	subtreeWalk(o, id, func(*node) { count++ })
	return count, nil
}

// Payroll sums Salary over the subtree, the person included.
func Payroll(o *Org, id string) (int, error) {
	if _, ok := o.nodes[id]; !ok {
		return 0, ErrUnknown
	}
	sum := 0
	subtreeWalk(o, id, func(n *node) { sum += n.emp.Salary })
	return sum, nil
}

// Levels groups IDs by depth, each level in breadth-first order.
func Levels(o *Org) [][]string {
	var levels [][]string
	current := []string{o.rootID}
	for len(current) > 0 {
		levels = append(levels, current)
		var next []string
		for _, id := range current {
			if n, ok := o.nodes[id]; ok {
				next = append(next, n.children...)
			}
		}
		current = next
	}
	return levels
}

// Render gives one line per person in depth-first pre-order, two spaces per depth.
func Render(o *Org) string {
	var lines []string
	var walk func(id string, depth int)
	walk = func(id string, depth int) {
		n, ok := o.nodes[id]
		if !ok {
			return
		}
		lines = append(lines, strings.Repeat("  ", depth)+n.emp.Name+" ("+n.emp.Title+")")
		for _, kid := range n.children {
			walk(kid, depth+1)
		}
	}
	walk(o.rootID, 0)
	return strings.Join(lines, "\n")
}
