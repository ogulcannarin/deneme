package product

// demandCap bounds every quantity the planner computes. Any demand at or above
// this value is treated as effectively unbounded, so intermediate products can
// never overflow int and wrap around to a small or zero value.
const demandCap = 1 << 60

// satMul multiplies two non-negative quantities, saturating at demandCap.
func satMul(a, b int) int {
	if a <= 0 || b <= 0 {
		return 0
	}
	if a > demandCap/b {
		return demandCap
	}
	p := a * b
	if p > demandCap {
		return demandCap
	}
	return p
}

// satAdd adds two non-negative quantities, saturating at demandCap.
func satAdd(a, b int) int {
	s := a + b
	if s > demandCap || s < 0 {
		return demandCap
	}
	return s
}

// topoAssemblies returns the assemblies reachable from root (root included if it
// is an assembly), ordered so that every assembly comes before its sub-assemblies.
func (c *Catalog) topoAssemblies(root string) ([]string, error) {
	if _, ok := c.asm[root]; !ok {
		if _, isRaw := c.raw[root]; isRaw {
			return nil, nil
		}
		return nil, ErrUnknownPart
	}
	visited := map[string]bool{}
	var post []string
	var visit func(x string) error
	visit = func(x string) error {
		if visited[x] {
			return nil
		}
		visited[x] = true
		for comp := range c.asm[x] {
			if _, ok := c.asm[comp]; ok {
				if err := visit(comp); err != nil {
					return err
				}
			} else if _, ok := c.raw[comp]; !ok {
				return ErrUnknownPart
			}
		}
		post = append(post, x)
		return nil
	}
	if err := visit(root); err != nil {
		return nil, err
	}
	for i, j := 0, len(post)-1; i < j; i, j = i+1, j-1 {
		post[i], post[j] = post[j], post[i]
	}
	return post, nil
}

// expand computes the total demand for every raw part needed to make qty units
// of name, after using ready sub-assemblies from stock (the root's own stock is
// ignored). stock may be nil. Arithmetic saturates at demandCap.
func expand(c *Catalog, name string, qty int, stock map[string]int) (map[string]int, error) {
	if _, ok := c.raw[name]; ok {
		return map[string]int{name: qty}, nil
	}
	order, err := c.topoAssemblies(name)
	if err != nil {
		return nil, err
	}
	start := qty
	if start > demandCap {
		start = demandCap
	}
	demand := map[string]int{name: start}
	for _, a := range order {
		d := demand[a]
		if d == 0 {
			continue
		}
		produced := d
		if a != name {
			s := stock[a]
			if s > 0 {
				if s > d {
					s = d
				}
				produced = d - s
			}
		}
		if produced == 0 {
			continue
		}
		for comp, n := range c.asm[a] {
			demand[comp] = satAdd(demand[comp], satMul(produced, n))
		}
	}
	result := map[string]int{}
	for k, v := range demand {
		if _, ok := c.raw[k]; ok && v > 0 {
			result[k] = v
		}
	}
	return result, nil
}

// RawNeeds returns the total raw parts needed for qty units of name.
func RawNeeds(c *Catalog, name string, qty int) (map[string]int, error) {
	if qty < 1 {
		return nil, ErrInvalid
	}
	if !c.defined(name) {
		return nil, ErrUnknownPart
	}
	return expand(c, name, qty, nil)
}

// TotalCost returns the cost of the raw parts needed for qty units of name.
func TotalCost(c *Catalog, name string, qty int) (int, error) {
	needs, err := RawNeeds(c, name, qty)
	if err != nil {
		return 0, err
	}
	total := 0
	for part, n := range needs {
		total += n * c.raw[part]
	}
	return total, nil
}

// Shortage returns the raw parts missing to make qty units of name from stock.
func Shortage(c *Catalog, name string, qty int, stock map[string]int) (map[string]int, error) {
	if qty < 1 {
		return nil, ErrInvalid
	}
	if _, ok := c.raw[name]; ok {
		return nil, ErrInvalid
	}
	if !c.defined(name) {
		return nil, ErrUnknownPart
	}
	demand, err := expand(c, name, qty, stock)
	if err != nil {
		return nil, err
	}
	short := map[string]int{}
	for part, need := range demand {
		have := stock[part]
		if have < 0 {
			have = 0
		}
		if need > have {
			short[part] = need - have
		}
	}
	return short, nil
}

// MaxBuildable returns the largest number of units of name buildable from stock.
func MaxBuildable(c *Catalog, name string, stock map[string]int) (int, error) {
	if _, ok := c.raw[name]; ok {
		return 0, ErrInvalid
	}
	if !c.defined(name) {
		return 0, ErrUnknownPart
	}
	// Every unit of name consumes at least one unit of stock somewhere, so the
	// answer never exceeds the total positive stock (saturated at demandCap).
	upper := 0
	for _, v := range stock {
		if v > 0 {
			upper = satAdd(upper, v)
		}
	}
	feasible := func(k int) bool {
		sh, err := Shortage(c, name, k, stock)
		return err == nil && len(sh) == 0
	}
	lo, hi := 0, upper
	for lo < hi {
		mid := lo + (hi-lo+1)/2
		if feasible(mid) {
			lo = mid
		} else {
			hi = mid - 1
		}
	}
	return lo, nil
}
