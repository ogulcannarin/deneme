package product_test

import (
  "errors"
  "fmt"
  "strings"
  "testing"

  "product"
)

func newList(t *testing.T, c int) *product.GuestList {
  t.Helper()
  g, err := product.NewGuestList(c)
  if err != nil {
    t.Fatalf(`NewGuestList(%d): unexpected error %v`, c, err)
  }
  return g
}

func wantErr(t *testing.T, err, target error) {
  t.Helper()
  if !errors.Is(err, target) {
    t.Fatalf(`error = %v, want %v`, err, target)
  }
}

func desc(ps []product.Party) string {
  out := []string{}
  for _, p := range ps {
    out = append(out, fmt.Sprintf(`%s:%d`, p.Name, p.Size))
  }
  return strings.Join(out, `,`)
}

func names(xs []string) string { return strings.Join(xs, `,`) }

func TestConstructor(t *testing.T) {
  t.Run("NewGuestList with capacity 1 returns an empty list with Free 1", func(t *testing.T) {
    g := newList(t, 1)
    if g.Free() != 1 || len(g.Confirmed()) != 0 || len(g.Waiting()) != 0 {
      t.Errorf(`Free=%d confirmed=%d waiting=%d`, g.Free(), len(g.Confirmed()), len(g.Waiting()))
    }
  })
  t.Run("NewGuestList with capacity 0 returns ErrInput", func(t *testing.T) {
    _, err := product.NewGuestList(0)
    wantErr(t, err, product.ErrInput)
  })
  t.Run("NewGuestList with capacity -3 returns ErrInput", func(t *testing.T) {
    _, err := product.NewGuestList(-3)
    wantErr(t, err, product.ErrInput)
  })
}

func TestJoin(t *testing.T) {
  t.Run("a party that fits the free places is confirmed at once", func(t *testing.T) {
    g := newList(t, 4)
    ok, err := g.Join(`ann`, 2)
    if err != nil || !ok {
      t.Fatalf(`Join = %v, %v; want true, nil`, ok, err)
    }
    if desc(g.Confirmed()) != `ann:2` || g.Free() != 2 {
      t.Errorf(`confirmed=%q free=%d`, desc(g.Confirmed()), g.Free())
    }
  })
  t.Run("a party that does not fit goes to the end of the waiting list", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 3)
    ok, err := g.Join(`bob`, 2)
    if err != nil || ok {
      t.Fatalf(`Join = %v, %v; want false, nil`, ok, err)
    }
    if desc(g.Waiting()) != `bob:2` || g.Free() != 1 {
      t.Errorf(`waiting=%q free=%d`, desc(g.Waiting()), g.Free())
    }
  })
  t.Run("a party that fits is confirmed even when another party is waiting", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 3)
    g.Join(`bob`, 2)
    ok, err := g.Join(`cy`, 1)
    if err != nil || !ok {
      t.Fatalf(`Join = %v, %v; want true, nil`, ok, err)
    }
    if desc(g.Confirmed()) != `ann:3,cy:1` || desc(g.Waiting()) != `bob:2` {
      t.Errorf(`confirmed=%q waiting=%q`, desc(g.Confirmed()), desc(g.Waiting()))
    }
  })
  t.Run("a party of size equal to total capacity is accepted", func(t *testing.T) {
    g := newList(t, 3)
    ok, err := g.Join(`ann`, 3)
    if err != nil || !ok || g.Free() != 0 {
      t.Fatalf(`Join = %v, %v; free=%d`, ok, err, g.Free())
    }
  })
  t.Run("Join with an empty name returns ErrInput", func(t *testing.T) {
    g := newList(t, 4)
    _, err := g.Join(``, 1)
    wantErr(t, err, product.ErrInput)
  })
  t.Run("Join with a name already confirmed returns ErrInput", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 1)
    _, err := g.Join(`ann`, 1)
    wantErr(t, err, product.ErrInput)
  })
  t.Run("Join with a name already waiting returns ErrInput", func(t *testing.T) {
    g := newList(t, 2)
    g.Join(`ann`, 2)
    g.Join(`bob`, 2)
    _, err := g.Join(`bob`, 1)
    wantErr(t, err, product.ErrInput)
  })
  t.Run("Join with size 0 returns ErrInput", func(t *testing.T) {
    g := newList(t, 3)
    _, err := g.Join(`ann`, 0)
    wantErr(t, err, product.ErrInput)
  })
  t.Run("Join with size -1 returns ErrInput", func(t *testing.T) {
    g := newList(t, 3)
    _, err := g.Join(`ann`, -1)
    wantErr(t, err, product.ErrInput)
  })
  t.Run("Join with size above total capacity returns ErrInput", func(t *testing.T) {
    g := newList(t, 3)
    _, err := g.Join(`ann`, 4)
    wantErr(t, err, product.ErrInput)
  })
}

func TestLeave(t *testing.T) {
  t.Run("Leave of a confirmed party frees its places", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 2)
    _, err := g.Leave(`ann`)
    if err != nil || g.Free() != 4 || len(g.Confirmed()) != 0 {
      t.Errorf(`err=%v free=%d`, err, g.Free())
    }
  })
  t.Run("Leave of a confirmed party promotes the waiting parties that fit, in waiting order, and returns their names", func(t *testing.T) {
    g := newList(t, 6)
    g.Join(`ann`, 5)
    g.Join(`bob`, 3)
    g.Join(`cy`, 2)
    promoted, err := g.Leave(`ann`)
    if err != nil {
      t.Fatalf(`Leave: %v`, err)
    }
    if names(promoted) != `bob,cy` {
      t.Errorf(`promoted=%q, want bob,cy`, names(promoted))
    }
    if desc(g.Confirmed()) != `bob:3,cy:2` || len(g.Waiting()) != 0 || g.Free() != 1 {
      t.Errorf(`confirmed=%q waiting=%q free=%d`, desc(g.Confirmed()), desc(g.Waiting()), g.Free())
    }
  })
  t.Run("Leave promotes only the waiting parties that fit; a larger party keeps its place", func(t *testing.T) {
    g := newList(t, 6)
    g.Join(`ann`, 4)
    g.Join(`bob`, 5)
    g.Join(`cy`, 3)
    promoted, err := g.Leave(`ann`)
    if err != nil {
      t.Fatalf(`Leave: %v`, err)
    }
    if names(promoted) != `bob` || desc(g.Waiting()) != `cy:3` || g.Free() != 1 {
      t.Errorf(`promoted=%q waiting=%q free=%d`, names(promoted), desc(g.Waiting()), g.Free())
    }
  })
  t.Run("Leave of a waiting party frees no places and returns an empty promoted list", func(t *testing.T) {
    g := newList(t, 2)
    g.Join(`ann`, 2)
    g.Join(`bob`, 2)
    promoted, err := g.Leave(`bob`)
    if err != nil || len(promoted) != 0 {
      t.Errorf(`err=%v promoted=%q`, err, names(promoted))
    }
    if len(g.Waiting()) != 0 || g.Free() != 0 {
      t.Errorf(`waiting=%q free=%d`, desc(g.Waiting()), g.Free())
    }
  })
  t.Run("Leave of an unknown name returns ErrUnknown", func(t *testing.T) {
    g := newList(t, 2)
    g.Join(`ann`, 1)
    _, err := g.Leave(`zed`)
    wantErr(t, err, product.ErrUnknown)
  })
}

func TestResize(t *testing.T) {
  t.Run("shrinking a confirmed party frees places", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 3)
    _, err := g.Resize(`ann`, 1)
    if err != nil || g.Free() != 3 || desc(g.Confirmed()) != `ann:1` {
      t.Errorf(`err=%v free=%d confirmed=%q`, err, g.Free(), desc(g.Confirmed()))
    }
  })
  t.Run("shrinking a confirmed party promotes waiting parties that now fit and returns their names", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 3)
    g.Join(`bob`, 2)
    promoted, err := g.Resize(`ann`, 1)
    if err != nil {
      t.Fatalf(`Resize: %v`, err)
    }
    if names(promoted) != `bob` || desc(g.Confirmed()) != `ann:1,bob:2` || g.Free() != 1 {
      t.Errorf(`promoted=%q confirmed=%q free=%d`, names(promoted), desc(g.Confirmed()), g.Free())
    }
  })
  t.Run("growing a confirmed party into free places succeeds", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 1)
    _, err := g.Resize(`ann`, 3)
    if err != nil || g.Free() != 1 || desc(g.Confirmed()) != `ann:3` {
      t.Errorf(`err=%v free=%d confirmed=%q`, err, g.Free(), desc(g.Confirmed()))
    }
  })
  t.Run("growing a confirmed party to exactly the free places is accepted", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 2)
    _, err := g.Resize(`ann`, 4)
    if err != nil || g.Free() != 0 {
      t.Errorf(`err=%v free=%d`, err, g.Free())
    }
  })
  t.Run("growing a confirmed party beyond the free places returns ErrNoRoom and changes nothing", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 2)
    g.Join(`bob`, 2)
    _, err := g.Resize(`ann`, 3)
    wantErr(t, err, product.ErrNoRoom)
    if desc(g.Confirmed()) != `ann:2,bob:2` || g.Free() != 0 {
      t.Errorf(`confirmed=%q free=%d`, desc(g.Confirmed()), g.Free())
    }
  })
  t.Run("resizing a waiting party that does not fit keeps its position and size and returns an empty promoted list", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 3)
    g.Join(`bob`, 3)
    g.Join(`cy`, 3)
    promoted, err := g.Resize(`bob`, 4)
    if err != nil || len(promoted) != 0 {
      t.Errorf(`err=%v promoted=%q`, err, names(promoted))
    }
    if desc(g.Waiting()) != `bob:4,cy:3` || desc(g.Confirmed()) != `ann:3` {
      t.Errorf(`waiting=%q confirmed=%q`, desc(g.Waiting()), desc(g.Confirmed()))
    }
  })
  t.Run("resizing a waiting party that fits the free places confirms it and returns its name as promoted", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 3)
    g.Join(`bob`, 2)
    promoted, err := g.Resize(`bob`, 1)
    if err != nil {
      t.Fatalf(`Resize: %v`, err)
    }
    if names(promoted) != `bob` || desc(g.Confirmed()) != `ann:3,bob:1` || len(g.Waiting()) != 0 || g.Free() != 0 {
      t.Errorf(`promoted=%q confirmed=%q waiting=%q free=%d`, names(promoted), desc(g.Confirmed()), desc(g.Waiting()), g.Free())
    }
  })
  t.Run("Resize to size 0 returns ErrInput", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 1)
    _, err := g.Resize(`ann`, 0)
    wantErr(t, err, product.ErrInput)
  })
  t.Run("Resize to a size above capacity returns ErrInput", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 1)
    _, err := g.Resize(`ann`, 5)
    wantErr(t, err, product.ErrInput)
  })
  t.Run("Resize of an unknown name returns ErrUnknown", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 1)
    _, err := g.Resize(`zed`, 1)
    wantErr(t, err, product.ErrUnknown)
  })
  t.Run("Resize does not change the order of confirmation", func(t *testing.T) {
    g := newList(t, 6)
    g.Join(`ann`, 1)
    g.Join(`bob`, 1)
    g.Join(`cy`, 1)
    _, err := g.Resize(`ann`, 2)
    if err != nil || desc(g.Confirmed()) != `ann:2,bob:1,cy:1` {
      t.Errorf(`err=%v confirmed=%q`, err, desc(g.Confirmed()))
    }
  })
}

func TestSetCapacity(t *testing.T) {
  t.Run("SetCapacity raising capacity confirms the waiting parties that fit, in waiting order, and returns their names", func(t *testing.T) {
    g := newList(t, 2)
    g.Join(`ann`, 2)
    g.Join(`bob`, 2)
    g.Join(`cy`, 1)
    promoted, err := g.SetCapacity(5)
    if err != nil {
      t.Fatalf(`SetCapacity: %v`, err)
    }
    if names(promoted) != `bob,cy` || g.Free() != 0 || len(g.Waiting()) != 0 {
      t.Errorf(`promoted=%q free=%d waiting=%q`, names(promoted), g.Free(), desc(g.Waiting()))
    }
  })
  t.Run("a waiting party larger than the new capacity stays waiting after SetCapacity", func(t *testing.T) {
    g := newList(t, 5)
    g.Join(`ann`, 2)
    g.Join(`bob`, 4)
    promoted, err := g.SetCapacity(3)
    if err != nil || len(promoted) != 0 {
      t.Errorf(`err=%v promoted=%q`, err, names(promoted))
    }
    if desc(g.Waiting()) != `bob:4` || g.Free() != 1 {
      t.Errorf(`waiting=%q free=%d`, desc(g.Waiting()), g.Free())
    }
  })
  t.Run("SetCapacity to exactly the taken places is accepted", func(t *testing.T) {
    g := newList(t, 5)
    g.Join(`ann`, 2)
    _, err := g.SetCapacity(2)
    if err != nil || g.Free() != 0 {
      t.Errorf(`err=%v free=%d`, err, g.Free())
    }
  })
  t.Run("SetCapacity below the taken places returns ErrNoRoom and changes nothing", func(t *testing.T) {
    g := newList(t, 5)
    g.Join(`ann`, 3)
    _, err := g.SetCapacity(2)
    wantErr(t, err, product.ErrNoRoom)
    if g.Free() != 2 {
      t.Errorf(`free=%d, want 2`, g.Free())
    }
  })
  t.Run("SetCapacity 0 returns ErrInput", func(t *testing.T) {
    g := newList(t, 3)
    _, err := g.SetCapacity(0)
    wantErr(t, err, product.ErrInput)
    if g.Free() != 3 {
      t.Errorf(`free=%d, want 3`, g.Free())
    }
  })
  t.Run("SetCapacity -1 returns ErrInput", func(t *testing.T) {
    g := newList(t, 3)
    _, err := g.SetCapacity(-1)
    wantErr(t, err, product.ErrInput)
  })
  t.Run("SetCapacity 1 is accepted when at most one place is taken", func(t *testing.T) {
    g := newList(t, 3)
    _, err := g.SetCapacity(1)
    if err != nil || g.Free() != 1 {
      t.Errorf(`err=%v free=%d`, err, g.Free())
    }
  })
  t.Run("SetCapacity raising capacity with nobody waiting returns an empty promoted list", func(t *testing.T) {
    g := newList(t, 2)
    g.Join(`ann`, 2)
    promoted, err := g.SetCapacity(3)
    if err != nil || len(promoted) != 0 || g.Free() != 1 {
      t.Errorf(`err=%v promoted=%q free=%d`, err, names(promoted), g.Free())
    }
  })
}

func TestErrorValues(t *testing.T) {
  t.Run("NewGuestList with capacity 0 returns an error that errors.Is ErrInput", func(t *testing.T) {
    _, err := product.NewGuestList(0)
    if !errors.Is(err, product.ErrInput) {
      t.Errorf(`NewGuestList(0) error = %v, want ErrInput`, err)
    }
  })
  t.Run("Join with an empty name returns an error that errors.Is ErrInput", func(t *testing.T) {
    g := newList(t, 4)
    _, err := g.Join(``, 1)
    if !errors.Is(err, product.ErrInput) {
      t.Errorf(`Join error = %v, want ErrInput`, err)
    }
  })
  t.Run("Join with size above total capacity returns an error that errors.Is ErrInput", func(t *testing.T) {
    g := newList(t, 3)
    _, err := g.Join(`ann`, 4)
    if !errors.Is(err, product.ErrInput) {
      t.Errorf(`Join error = %v, want ErrInput`, err)
    }
  })
  t.Run("Leave of an unknown name returns an error that errors.Is ErrUnknown", func(t *testing.T) {
    g := newList(t, 2)
    g.Join(`ann`, 1)
    _, err := g.Leave(`zed`)
    if !errors.Is(err, product.ErrUnknown) {
      t.Errorf(`Leave error = %v, want ErrUnknown`, err)
    }
  })
  t.Run("Resize of an unknown name returns an error that errors.Is ErrUnknown", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 1)
    _, err := g.Resize(`zed`, 1)
    if !errors.Is(err, product.ErrUnknown) {
      t.Errorf(`Resize error = %v, want ErrUnknown`, err)
    }
  })
  t.Run("Resize to size 0 returns an error that errors.Is ErrInput", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 1)
    _, err := g.Resize(`ann`, 0)
    if !errors.Is(err, product.ErrInput) {
      t.Errorf(`Resize error = %v, want ErrInput`, err)
    }
  })
  t.Run("Resize with size above capacity returns an error that errors.Is ErrInput", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 1)
    _, err := g.Resize(`ann`, 5)
    if !errors.Is(err, product.ErrInput) {
      t.Errorf(`Resize error = %v, want ErrInput`, err)
    }
  })
  t.Run("growing a confirmed party beyond the free places returns an error that errors.Is ErrNoRoom and changes nothing", func(t *testing.T) {
    g := newList(t, 4)
    g.Join(`ann`, 2)
    g.Join(`bob`, 2)
    _, err := g.Resize(`ann`, 3)
    if !errors.Is(err, product.ErrNoRoom) {
      t.Errorf(`Resize error = %v, want ErrNoRoom`, err)
    }
    if desc(g.Confirmed()) != `ann:2,bob:2` || g.Free() != 0 {
      t.Errorf(`confirmed=%q free=%d`, desc(g.Confirmed()), g.Free())
    }
  })
  t.Run("SetCapacity below taken places returns an error that errors.Is ErrNoRoom", func(t *testing.T) {
    g := newList(t, 5)
    g.Join(`ann`, 3)
    _, err := g.SetCapacity(2)
    if !errors.Is(err, product.ErrNoRoom) {
      t.Errorf(`SetCapacity error = %v, want ErrNoRoom`, err)
    }
  })
  t.Run("SetCapacity 0 returns an error that errors.Is ErrInput", func(t *testing.T) {
    g := newList(t, 3)
    _, err := g.SetCapacity(0)
    if !errors.Is(err, product.ErrInput) {
      t.Errorf(`SetCapacity error = %v, want ErrInput`, err)
    }
  })
}

func TestAccessors(t *testing.T) {
  t.Run("Confirmed lists parties in order of confirmation with their sizes", func(t *testing.T) {
    g := newList(t, 5)
    g.Join(`ann`, 1)
    g.Join(`bob`, 2)
    g.Join(`cy`, 1)
    if desc(g.Confirmed()) != `ann:1,bob:2,cy:1` {
      t.Errorf(`confirmed=%q`, desc(g.Confirmed()))
    }
  })
  t.Run("Waiting lists parties in waiting-list order with their sizes", func(t *testing.T) {
    g := newList(t, 2)
    g.Join(`ann`, 2)
    g.Join(`bob`, 2)
    g.Join(`cy`, 1)
    if desc(g.Waiting()) != `bob:2,cy:1` {
      t.Errorf(`waiting=%q`, desc(g.Waiting()))
    }
  })
  t.Run("Free is the capacity minus the sizes of confirmed parties", func(t *testing.T) {
    g := newList(t, 10)
    g.Join(`ann`, 3)
    g.Join(`bob`, 4)
    if g.Free() != 3 {
      t.Errorf(`free=%d, want 3`, g.Free())
    }
  })
}
