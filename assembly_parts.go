package product

import (
	"errors"
	"sort"
)

// ErrInvalid reports an invalid argument or definition.
var ErrInvalid = errors.New("invalid")

// ErrUnknownPart reports a part name that is not defined in the catalog.
var ErrUnknownPart = errors.New("unknown part")

// ErrCycle reports an assembly definition that would contain itself.
var ErrCycle = errors.New("cycle")

// Catalog holds raw parts (with unit cost) and assemblies (with component counts).
type Catalog struct {
	raw map[string]int
	asm map[string]map[string]int
}

// NewCatalog returns an empty catalog.
func NewCatalog() *Catalog {
	return &Catalog{
		raw: map[string]int{},
		asm: map[string]map[string]int{},
	}
}

func (c *Catalog) defined(name string) bool {
	if _, ok := c.raw[name]; ok {
		return true
	}
	_, ok := c.asm[name]
	return ok
}

// AddRaw defines a raw part with a unit cost.
func (c *Catalog) AddRaw(name string, unitCost int) error {
	if name == "" || unitCost < 0 || c.defined(name) {
		return ErrInvalid
	}
	c.raw[name] = unitCost
	return nil
}

// AddAssembly defines an assembly from components (name -> count per unit).
func (c *Catalog) AddAssembly(name string, components map[string]int) error {
	if name == "" || len(components) == 0 || c.defined(name) {
		return ErrInvalid
	}
	for comp, n := range components {
		if comp == "" || n < 1 {
			return ErrInvalid
		}
	}
	if c.reaches(name, components) {
		return ErrCycle
	}
	copied := make(map[string]int, len(components))
	for comp, n := range components {
		copied[comp] = n
	}
	c.asm[name] = copied
	return nil
}

// reaches reports whether target is reachable from the given components
// through existing assembly definitions.
func (c *Catalog) reaches(target string, components map[string]int) bool {
	stack := make([]string, 0, len(components))
	for comp := range components {
		stack = append(stack, comp)
	}
	visited := map[string]bool{}
	for len(stack) > 0 {
		x := stack[len(stack)-1]
		stack = stack[:len(stack)-1]
		if x == target {
			return true
		}
		if visited[x] {
			continue
		}
		visited[x] = true
		if sub, ok := c.asm[x]; ok {
			for comp := range sub {
				stack = append(stack, comp)
			}
		}
	}
	return false
}

// Names returns all defined part and assembly names, sorted.
func (c *Catalog) Names() []string {
	names := make([]string, 0, len(c.raw)+len(c.asm))
	for n := range c.raw {
		names = append(names, n)
	}
	for n := range c.asm {
		names = append(names, n)
	}
	sort.Strings(names)
	return names
}
