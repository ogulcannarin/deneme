package product_test

import (
  "errors"
  "strings"
  "testing"

  "product"
)

var (
  rootEmp = product.Employee{ID: "R", Name: "Root", Title: "CEO", Salary: 100}
  empA    = product.Employee{ID: "A", Name: "Alice", Title: "CTO", Salary: 10}
  empB    = product.Employee{ID: "B", Name: "Bob", Title: "CFO", Salary: 20}
  empC    = product.Employee{ID: "C", Name: "Carol", Title: "Dev", Salary: 3}
  empD    = product.Employee{ID: "D", Name: "Dan", Title: "QA", Salary: 4}
)

func join(s []string) string { return strings.Join(s, ",") }

func levelsStr(ls [][]string) string {
  parts := make([]string, 0, len(ls))
  for _, l := range ls {
    parts = append(parts, join(l))
  }
  return strings.Join(parts, "|")
}

func mustAdd(t *testing.T, o *product.Org, e product.Employee, m string) {
  t.Helper()
  if err := o.Add(e, m); err != nil {
    t.Fatalf("setup Add(%q, %q): %v", e.ID, m, err)
  }
}

// sample: R -> {A, B}; A -> {C, D}
func sample(t *testing.T) *product.Org {
  t.Helper()
  o := product.NewOrg(rootEmp)
  mustAdd(t, o, empA, "R")
  mustAdd(t, o, empB, "R")
  mustAdd(t, o, empC, "A")
  mustAdd(t, o, empD, "A")
  return o
}

func TestTree(t *testing.T) {
  t.Run("NewOrg holds only the root: Get returns it and true, and it has no reports", func(t *testing.T) {
    o := product.NewOrg(rootEmp)
    got, ok := o.Get("R")
    if !ok || got != rootEmp {
      t.Errorf("Get(R) = %+v, %v; want root and true", got, ok)
    }
    if r := o.Reports("R"); len(r) != 0 {
      t.Errorf("Reports(R) = %v; want no reports", r)
    }
  })

  t.Run("Add attaches a new employee under an existing manager: Get finds it and Manager returns the manager", func(t *testing.T) {
    o := sample(t)
    e := product.Employee{ID: "E", Name: "Eve", Title: "Dev", Salary: 5}
    if err := o.Add(e, "B"); err != nil {
      t.Fatalf("Add returned %v; want nil", err)
    }
    if got, ok := o.Get("E"); !ok || got != e {
      t.Errorf("Get(E) = %+v, %v; want added employee and true", got, ok)
    }
    if m, ok := o.Manager("E"); !ok || m != "B" {
      t.Errorf("Manager(E) = %q, %v; want B, true", m, ok)
    }
  })

  t.Run("Org.Add with an ID that already exists returns ErrDuplicate, also for the root's ID", func(t *testing.T) {
    o := sample(t)
    if err := o.Add(product.Employee{ID: "A", Name: "X", Title: "Y"}, "R"); !errors.Is(err, product.ErrDuplicate) {
      t.Errorf("Add of existing A returned %v; want ErrDuplicate", err)
    }
    if err := o.Add(product.Employee{ID: "R", Name: "X", Title: "Y"}, "A"); !errors.Is(err, product.ErrDuplicate) {
      t.Errorf("Add of root ID returned %v; want ErrDuplicate", err)
    }
  })

  t.Run("Add with an existing ID and an unknown manager returns ErrDuplicate: the duplicate check comes first", func(t *testing.T) {
    o := sample(t)
    err := o.Add(product.Employee{ID: "A", Name: "X", Title: "Y"}, "nobody")
    if !errors.Is(err, product.ErrDuplicate) {
      t.Errorf("Add returned %v; want ErrDuplicate", err)
    }
  })

  t.Run("Org.Add with an unknown manager ID returns ErrUnknown", func(t *testing.T) {
    o := sample(t)
    err := o.Add(product.Employee{ID: "E", Name: "Eve", Title: "Dev"}, "nobody")
    if !errors.Is(err, product.ErrUnknown) {
      t.Errorf("Add returned %v; want ErrUnknown", err)
    }
  })

  t.Run("Reports lists direct reports in attachment order", func(t *testing.T) {
    o := product.NewOrg(rootEmp)
    mustAdd(t, o, product.Employee{ID: "X", Name: "x", Title: "x"}, "R")
    mustAdd(t, o, product.Employee{ID: "Y", Name: "y", Title: "y"}, "R")
    mustAdd(t, o, product.Employee{ID: "Z", Name: "z", Title: "z"}, "R")
    if got := join(o.Reports("R")); got != "X,Y,Z" {
      t.Errorf("Reports(R) = %q; want X,Y,Z", got)
    }
  })

  t.Run("Reports of an unknown ID is nil", func(t *testing.T) {
    o := sample(t)
    if got := o.Reports("nobody"); got != nil {
      t.Errorf("Reports(nobody) = %v; want nil", got)
    }
  })

  t.Run("Move changes an employee's manager to another existing employee", func(t *testing.T) {
    o := sample(t)
    if err := o.Move("C", "B"); err != nil {
      t.Fatalf("Move returned %v; want nil", err)
    }
    if m, ok := o.Manager("C"); !ok || m != "B" {
      t.Errorf("Manager(C) = %q, %v; want B, true", m, ok)
    }
    if got := join(o.Reports("B")); got != "C" {
      t.Errorf("Reports(B) = %q; want C", got)
    }
    if got := join(o.Reports("A")); got != "D" {
      t.Errorf("Reports(A) = %q; want D", got)
    }
  })

  t.Run("Move appends the moved employee after the new manager's existing reports", func(t *testing.T) {
    o := sample(t)
    if err := o.Move("C", "B"); err != nil {
      t.Fatalf("Move C returned %v", err)
    }
    if err := o.Move("D", "B"); err != nil {
      t.Fatalf("Move D returned %v", err)
    }
    if got := join(o.Reports("B")); got != "C,D" {
      t.Errorf("Reports(B) = %q; want C,D", got)
    }
  })

  t.Run("Org.Move of an unknown employee returns ErrUnknown", func(t *testing.T) {
    o := sample(t)
    if err := o.Move("nobody", "B"); !errors.Is(err, product.ErrUnknown) {
      t.Errorf("Move returned %v; want ErrUnknown", err)
    }
  })

  t.Run("Org.Move to an unknown new manager returns ErrUnknown", func(t *testing.T) {
    o := sample(t)
    if err := o.Move("C", "nobody"); !errors.Is(err, product.ErrUnknown) {
      t.Errorf("Move returned %v; want ErrUnknown", err)
    }
  })

  t.Run("Org.Move of the root returns ErrRoot", func(t *testing.T) {
    o := sample(t)
    if err := o.Move("R", "A"); !errors.Is(err, product.ErrRoot) {
      t.Errorf("Move(R, A) returned %v; want ErrRoot", err)
    }
  })

  t.Run("Org.Move of an employee under themselves returns ErrCycle", func(t *testing.T) {
    o := sample(t)
    if err := o.Move("A", "A"); !errors.Is(err, product.ErrCycle) {
      t.Errorf("Move(A, A) returned %v; want ErrCycle", err)
    }
  })

  t.Run("Org.Move under a person in the employee's own subtree returns ErrCycle and changes nothing", func(t *testing.T) {
    o := sample(t)
    if err := o.Move("A", "C"); !errors.Is(err, product.ErrCycle) {
      t.Errorf("Move(A, C) returned %v; want ErrCycle", err)
    }
    if err := o.Move("A", "D"); !errors.Is(err, product.ErrCycle) {
      t.Errorf("Move(A, D) returned %v; want ErrCycle", err)
    }
    if m, ok := o.Manager("A"); !ok || m != "R" {
      t.Errorf("Manager(A) = %q, %v; want R, true", m, ok)
    }
    if got := join(o.Reports("A")); got != "C,D" {
      t.Errorf("Reports(A) = %q; want C,D", got)
    }
  })

  t.Run("Org.Remove of an unknown employee returns ErrUnknown", func(t *testing.T) {
    o := sample(t)
    if err := o.Remove("nobody"); !errors.Is(err, product.ErrUnknown) {
      t.Errorf("Remove returned %v; want ErrUnknown", err)
    }
  })

  t.Run("Org.Remove of the root returns ErrRoot", func(t *testing.T) {
    o := sample(t)
    if err := o.Remove("R"); !errors.Is(err, product.ErrRoot) {
      t.Errorf("Remove(R) returned %v; want ErrRoot", err)
    }
  })

  t.Run("Remove moves direct reports, in order, to the manager after its existing reports", func(t *testing.T) {
    o := sample(t)
    if err := o.Remove("A"); err != nil {
      t.Fatalf("Remove(A) returned %v; want nil", err)
    }
    if got := join(o.Reports("R")); got != "B,C,D" {
      t.Errorf("Reports(R) = %q; want B,C,D", got)
    }
    if m, ok := o.Manager("C"); !ok || m != "R" {
      t.Errorf("Manager(C) = %q, %v; want R, true", m, ok)
    }
    if m, ok := o.Manager("D"); !ok || m != "R" {
      t.Errorf("Manager(D) = %q, %v; want R, true", m, ok)
    }
  })

  t.Run("Remove of an employee without reports only detaches them from their manager", func(t *testing.T) {
    o := sample(t)
    if err := o.Remove("C"); err != nil {
      t.Fatalf("Remove(C) returned %v; want nil", err)
    }
    if got := join(o.Reports("A")); got != "D" {
      t.Errorf("Reports(A) = %q; want D", got)
    }
    if got := join(o.Reports("R")); got != "A,B" {
      t.Errorf("Reports(R) = %q; want A,B", got)
    }
  })

  t.Run("After Remove the employee is not found by Get, Manager or Reports", func(t *testing.T) {
    o := sample(t)
    if err := o.Remove("A"); err != nil {
      t.Fatalf("Remove(A) returned %v", err)
    }
    if _, ok := o.Get("A"); ok {
      t.Errorf("Get(A) found the removed employee")
    }
    if _, ok := o.Manager("A"); ok {
      t.Errorf("Manager(A) found the removed employee")
    }
    if r := o.Reports("A"); r != nil {
      t.Errorf("Reports(A) = %v; want nil", r)
    }
  })

  t.Run("Get of an unknown ID returns the zero Employee and false", func(t *testing.T) {
    o := sample(t)
    got, ok := o.Get("nobody")
    if ok || got != (product.Employee{}) {
      t.Errorf("Get(nobody) = %+v, %v; want zero Employee, false", got, ok)
    }
  })

  t.Run("Get of a known ID returns the stored employee with all fields", func(t *testing.T) {
    o := sample(t)
    got, ok := o.Get("B")
    if !ok || got != empB {
      t.Errorf("Get(B) = %+v, %v; want %+v, true", got, ok, empB)
    }
  })

  t.Run("Manager of the root returns the empty string and false", func(t *testing.T) {
    o := sample(t)
    if m, ok := o.Manager("R"); m != "" || ok {
      t.Errorf("Manager(R) = %q, %v; want \"\", false", m, ok)
    }
  })

  t.Run("Manager of an unknown ID returns the empty string and false", func(t *testing.T) {
    o := sample(t)
    if m, ok := o.Manager("nobody"); m != "" || ok {
      t.Errorf("Manager(nobody) = %q, %v; want \"\", false", m, ok)
    }
  })
}

func TestQueries(t *testing.T) {
  t.Run("ChainOfCommand lists the ID first, then each manager up to and including the root", func(t *testing.T) {
    o := sample(t)
    got, err := product.ChainOfCommand(o, "C")
    if err != nil {
      t.Fatalf("ChainOfCommand(C) returned %v", err)
    }
    if join(got) != "C,A,R" {
      t.Errorf("ChainOfCommand(C) = %q; want C,A,R", join(got))
    }
  })

  t.Run("ChainOfCommand of the root is the root alone", func(t *testing.T) {
    o := sample(t)
    got, err := product.ChainOfCommand(o, "R")
    if err != nil {
      t.Fatalf("ChainOfCommand(R) returned %v", err)
    }
    if join(got) != "R" {
      t.Errorf("ChainOfCommand(R) = %q; want R", join(got))
    }
  })

  t.Run("ChainOfCommand of an unknown ID returns ErrUnknown", func(t *testing.T) {
    o := sample(t)
    if _, err := product.ChainOfCommand(o, "nobody"); !errors.Is(err, product.ErrUnknown) {
      t.Errorf("ChainOfCommand(nobody) returned %v; want ErrUnknown", err)
    }
  })

  t.Run("CommonManager of two siblings is their manager", func(t *testing.T) {
    o := sample(t)
    got, err := product.CommonManager(o, "C", "D")
    if err != nil || got != "A" {
      t.Errorf("CommonManager(C, D) = %q, %v; want A, nil", got, err)
    }
  })

  t.Run("CommonManager of employees in different branches is the root", func(t *testing.T) {
    o := sample(t)
    got, err := product.CommonManager(o, "C", "B")
    if err != nil || got != "R" {
      t.Errorf("CommonManager(C, B) = %q, %v; want R, nil", got, err)
    }
  })

  t.Run("CommonManager of an employee and their own manager is the manager; of an employee and themselves is the employee", func(t *testing.T) {
    o := sample(t)
    if got, err := product.CommonManager(o, "A", "C"); err != nil || got != "A" {
      t.Errorf("CommonManager(A, C) = %q, %v; want A, nil", got, err)
    }
    if got, err := product.CommonManager(o, "C", "A"); err != nil || got != "A" {
      t.Errorf("CommonManager(C, A) = %q, %v; want A, nil", got, err)
    }
    if got, err := product.CommonManager(o, "C", "C"); err != nil || got != "C" {
      t.Errorf("CommonManager(C, C) = %q, %v; want C, nil", got, err)
    }
  })

  t.Run("CommonManager with an unknown ID returns ErrUnknown", func(t *testing.T) {
    o := sample(t)
    if _, err := product.CommonManager(o, "nobody", "C"); !errors.Is(err, product.ErrUnknown) {
      t.Errorf("CommonManager(nobody, C) returned %v; want ErrUnknown", err)
    }
    if _, err := product.CommonManager(o, "C", "nobody"); !errors.Is(err, product.ErrUnknown) {
      t.Errorf("CommonManager(C, nobody) returned %v; want ErrUnknown", err)
    }
  })

  t.Run("Headcount counts the subtree including the person", func(t *testing.T) {
    o := sample(t)
    if got, err := product.Headcount(o, "R"); err != nil || got != 5 {
      t.Errorf("Headcount(R) = %d, %v; want 5, nil", got, err)
    }
    if got, err := product.Headcount(o, "A"); err != nil || got != 3 {
      t.Errorf("Headcount(A) = %d, %v; want 3, nil", got, err)
    }
    if got, err := product.Headcount(o, "C"); err != nil || got != 1 {
      t.Errorf("Headcount(C) = %d, %v; want 1, nil", got, err)
    }
  })

  t.Run("Payroll sums Salary over the subtree including the person", func(t *testing.T) {
    o := sample(t)
    if got, err := product.Payroll(o, "R"); err != nil || got != 137 {
      t.Errorf("Payroll(R) = %d, %v; want 137, nil", got, err)
    }
    if got, err := product.Payroll(o, "A"); err != nil || got != 17 {
      t.Errorf("Payroll(A) = %d, %v; want 17, nil", got, err)
    }
    if got, err := product.Payroll(o, "C"); err != nil || got != 3 {
      t.Errorf("Payroll(C) = %d, %v; want 3, nil", got, err)
    }
  })

  t.Run("Headcount and Payroll with an unknown ID return ErrUnknown", func(t *testing.T) {
    o := sample(t)
    if _, err := product.Headcount(o, "nobody"); !errors.Is(err, product.ErrUnknown) {
      t.Errorf("Headcount(nobody) returned %v; want ErrUnknown", err)
    }
    if _, err := product.Payroll(o, "nobody"); !errors.Is(err, product.ErrUnknown) {
      t.Errorf("Payroll(nobody) returned %v; want ErrUnknown", err)
    }
  })

  t.Run("Levels groups IDs by depth in breadth-first order, the root alone at depth 0", func(t *testing.T) {
    o := sample(t)
    if got := levelsStr(product.Levels(o)); got != "R|A,B|C,D" {
      t.Errorf("Levels = %q; want R|A,B|C,D", got)
    }
  })

  t.Run("Levels of a lone root is one level with the root", func(t *testing.T) {
    o := product.NewOrg(rootEmp)
    if got := levelsStr(product.Levels(o)); got != "R" {
      t.Errorf("Levels = %q; want R", got)
    }
  })

  t.Run("Render gives one line per person in depth-first order, two spaces per depth, no trailing newline", func(t *testing.T) {
    o := sample(t)
    want := "Root (CEO)\n  Alice (CTO)\n    Carol (Dev)\n    Dan (QA)\n  Bob (CFO)"
    if got := product.Render(o); got != want {
      t.Errorf("Render = %q; want %q", got, want)
    }
  })

  t.Run("Render of a lone root is its single line", func(t *testing.T) {
    o := product.NewOrg(rootEmp)
    if got := product.Render(o); got != "Root (CEO)" {
      t.Errorf("Render = %q; want \"Root (CEO)\"", got)
    }
  })

  t.Run("Render follows the reports after a Remove", func(t *testing.T) {
    o := sample(t)
    if err := o.Remove("A"); err != nil {
      t.Fatalf("Remove(A) returned %v", err)
    }
    want := "Root (CEO)\n  Bob (CFO)\n  Carol (Dev)\n  Dan (QA)"
    if got := product.Render(o); got != want {
      t.Errorf("Render = %q; want %q", got, want)
    }
  })
}
