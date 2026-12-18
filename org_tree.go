package product

import "errors"

// Sentinel errors returned by the organisation tree and queries.
var (
	ErrDuplicate = errors.New("duplicate employee")
	ErrUnknown   = errors.New("unknown employee")
	ErrCycle     = errors.New("cycle")
	ErrRoot      = errors.New("root employee")
)

// Employee is a person in the organisation.
type Employee struct {
	ID, Name, Title string
	Salary          int
}

// node is the internal per-employee record.
type node struct {
	emp      Employee
	parent   string   // manager ID; empty for the root
	children []string // direct reports in attachment order
}

// Org is an organisation tree rooted at a single employee.
type Org struct {
	rootID string
	nodes  map[string]*node
}

// NewOrg creates an organisation holding only the root employee.
func NewOrg(root Employee) *Org {
	o := &Org{rootID: root.ID, nodes: map[string]*node{}}
	o.nodes[root.ID] = &node{emp: root}
	return o
}

// removeFromList returns a new slice without the given ID.
func removeFromList(list []string, id string) []string {
	var out []string
	for _, x := range list {
		if x != id {
			out = append(out, x)
		}
	}
	return out
}

// Add attaches a new employee under an existing manager.
// The duplicate check comes first, then the manager check.
func (o *Org) Add(e Employee, managerID string) error {
	if _, ok := o.nodes[e.ID]; ok {
		return ErrDuplicate
	}
	mgr, ok := o.nodes[managerID]
	if !ok {
		return ErrUnknown
	}
	o.nodes[e.ID] = &node{emp: e, parent: managerID}
	mgr.children = append(mgr.children, e.ID)
	return nil
}

// Move changes the manager of an employee.
func (o *Org) Move(id, newManagerID string) error {
	n, ok := o.nodes[id]
	if !ok {
		return ErrUnknown
	}
	newMgr, ok := o.nodes[newManagerID]
	if !ok {
		return ErrUnknown
	}
	if id == o.rootID {
		return ErrRoot
	}
	// Cycle check: walk up from the new manager; if we meet id, it is in the
	// employee's own subtree (or the employee itself).
	for x := newManagerID; x != ""; {
		if x == id {
			return ErrCycle
		}
		cur, ok := o.nodes[x]
		if !ok {
			break
		}
		x = cur.parent
	}
	// Detach from the old manager.
	if old, ok := o.nodes[n.parent]; ok {
		old.children = removeFromList(old.children, id)
	}
	// Attach under the new manager, appended after existing reports.
	n.parent = newManagerID
	newMgr.children = append(newMgr.children, id)
	return nil
}

// Remove deletes an employee; direct reports move, in order, to their manager.
func (o *Org) Remove(id string) error {
	n, ok := o.nodes[id]
	if !ok {
		return ErrUnknown
	}
	if id == o.rootID {
		return ErrRoot
	}
	mgr := o.nodes[n.parent]
	mgr.children = removeFromList(mgr.children, id)
	for _, kid := range n.children {
		if k, ok := o.nodes[kid]; ok {
			k.parent = mgr.emp.ID
		}
		mgr.children = append(mgr.children, kid)
	}
	delete(o.nodes, id)
	return nil
}

// Get returns the stored employee, or the zero Employee and false.
func (o *Org) Get(id string) (Employee, bool) {
	n, ok := o.nodes[id]
	if !ok {
		return Employee{}, false
	}
	return n.emp, true
}

// Manager returns the manager's ID; false for the root or an unknown ID.
func (o *Org) Manager(id string) (string, bool) {
	n, ok := o.nodes[id]
	if !ok || id == o.rootID {
		return "", false
	}
	return n.parent, true
}

// Reports returns a copy of the direct reports in attachment order; nil if unknown.
func (o *Org) Reports(id string) []string {
	n, ok := o.nodes[id]
	if !ok {
		return nil
	}
	return append([]string(nil), n.children...)
}
