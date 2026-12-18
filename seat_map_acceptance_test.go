package product_test

import (
    "errors"
    "testing"

    "product"
)

func newTheater(t *testing.T, rows, seatsPerRow int) *product.Theater {
    t.Helper()
    th, err := product.NewTheater(rows, seatsPerRow)
    if err != nil {
        t.Fatalf("NewTheater(%d, %d) returned error %v", rows, seatsPerRow, err)
    }
    return th
}

func mustHold(t *testing.T, th *product.Theater, seats []string, now, ttl int64) string {
    t.Helper()
    id, err := th.Hold(seats, now, ttl)
    if err != nil {
        t.Fatalf("Hold(%v, %d, %d) returned error %v", seats, now, ttl, err)
    }
    return id
}

func mustConfirm(t *testing.T, th *product.Theater, id string, now int64) {
    t.Helper()
    if err := th.Confirm(id, now); err != nil {
        t.Fatalf("Confirm(%q, %d) returned error %v", id, now, err)
    }
}

func wantErrIs(t *testing.T, err, want error) {
    t.Helper()
    if !errors.Is(err, want) {
        t.Fatalf("error = %v, want %v", err, want)
    }
}

func wantStatus(t *testing.T, th *product.Theater, seat string, now int64, want string) {
    t.Helper()
    got, err := th.Status(seat, now)
    if err != nil {
        t.Fatalf("Status(%q, %d) returned error %v", seat, now, err)
    }
    if got != want {
        t.Errorf("Status(%q, %d) = %q, want %q", seat, now, got, want)
    }
}

func wantSeats(t *testing.T, got []string, want ...string) {
    t.Helper()
    if len(got) != len(want) {
        t.Fatalf("seats = %v, want %v", got, want)
    }
    for i := range want {
        if got[i] != want[i] {
            t.Fatalf("seats = %v, want %v", got, want)
        }
    }
}

func TestConfig(t *testing.T) {
    t.Run("NewTheater accepts 1 row with 1 seat, the smallest allowed theater", func(t *testing.T) {
        th, err := product.NewTheater(1, 1)
        if err != nil {
            t.Fatalf("NewTheater(1, 1) returned error %v", err)
        }
        wantStatus(t, th, "A1", 0, "free")
    })
    t.Run("NewTheater accepts 26 rows with 99 seats per row, the largest allowed theater", func(t *testing.T) {
        th, err := product.NewTheater(26, 99)
        if err != nil {
            t.Fatalf("NewTheater(26, 99) returned error %v", err)
        }
        wantStatus(t, th, "Z99", 0, "free")
    })
    t.Run("NewTheater rejects 0 rows with ErrConfig", func(t *testing.T) {
        _, err := product.NewTheater(0, 10)
        wantErrIs(t, err, product.ErrConfig)
    })
    t.Run("NewTheater rejects 27 rows with ErrConfig", func(t *testing.T) {
        _, err := product.NewTheater(27, 10)
        wantErrIs(t, err, product.ErrConfig)
    })
    t.Run("NewTheater rejects 0 seats per row with ErrConfig", func(t *testing.T) {
        _, err := product.NewTheater(3, 0)
        wantErrIs(t, err, product.ErrConfig)
    })
    t.Run("NewTheater rejects 100 seats per row with ErrConfig", func(t *testing.T) {
        _, err := product.NewTheater(3, 100)
        wantErrIs(t, err, product.ErrConfig)
    })
}

func TestSeatNames(t *testing.T) {
    t.Run("Status rejects a row letter beyond the last row with ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        wantStatus(t, th, "B1", 0, "free")
        _, err := th.Status("C1", 0)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
    t.Run("Status accepts the last seat of a row and rejects the seat after it with ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        wantStatus(t, th, "A3", 0, "free")
        _, err := th.Status("A4", 0)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
    t.Run("Status rejects lower-case row letters with ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        _, err := th.Status("a1", 0)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
    t.Run("Status rejects seat numbers with a leading zero with ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        _, err := th.Status("A01", 0)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
    t.Run("Status rejects seat number 0 with ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        _, err := th.Status("A0", 0)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
    t.Run("Status rejects a seat name without a number and the empty name with ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        _, err := th.Status("A", 0)
        wantErrIs(t, err, product.ErrInvalidSeat)
        _, err = th.Status("", 0)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
}

func TestHoldBasics(t *testing.T) {
    t.Run("Hold returns H1 then H2 for successive successful holds", func(t *testing.T) {
        th := newTheater(t, 3, 3)
        if id := mustHold(t, th, []string{"A1"}, 0, 10); id != "H1" {
            t.Errorf("first hold id = %q, want H1", id)
        }
        if id := mustHold(t, th, []string{"A2"}, 0, 10); id != "H2" {
            t.Errorf("second hold id = %q, want H2", id)
        }
    })
    t.Run("A failed Hold does not consume a hold number", func(t *testing.T) {
        th := newTheater(t, 3, 3)
        mustHold(t, th, []string{"A1"}, 0, 10)
        _, err := th.Hold([]string{"A1"}, 0, 10)
        wantErrIs(t, err, product.ErrUnavailable)
        if id := mustHold(t, th, []string{"A2"}, 0, 10); id != "H2" {
            t.Errorf("hold id after a failed hold = %q, want H2", id)
        }
    })
    t.Run("A Hold rejected for a malformed seat does not consume a hold number", func(t *testing.T) {
        th := newTheater(t, 3, 3)
        _, err := th.Hold([]string{"ZZ"}, 0, 10)
        wantErrIs(t, err, product.ErrInvalidSeat)
        if id := mustHold(t, th, []string{"A1"}, 0, 10); id != "H1" {
            t.Errorf("hold id after a rejected hold = %q, want H1", id)
        }
    })
    t.Run("A hold is active while now is below now plus ttl and inactive at exactly now plus ttl", func(t *testing.T) {
        th := newTheater(t, 3, 3)
        mustHold(t, th, []string{"B2"}, 100, 50)
        wantStatus(t, th, "B2", 149, "held")
        wantStatus(t, th, "B2", 150, "free")
    })
}

func TestHoldAllOrNothing(t *testing.T) {
    t.Run("Hold is refused with ErrUnavailable when any seat is sold and holds none of the others", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        id := mustHold(t, th, []string{"A1"}, 0, 10)
        mustConfirm(t, th, id, 5)
        _, err := th.Hold([]string{"A2", "A1"}, 0, 10)
        wantErrIs(t, err, product.ErrUnavailable)
        wantStatus(t, th, "A2", 0, "free")
    })
    t.Run("Hold is refused with ErrUnavailable when any seat is under an unexpired hold and holds none of the others", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        mustHold(t, th, []string{"B1"}, 0, 10)
        _, err := th.Hold([]string{"B2", "B1"}, 0, 10)
        wantErrIs(t, err, product.ErrUnavailable)
        wantStatus(t, th, "B2", 0, "free")
    })
    t.Run("Holding a seat already under an active hold gives ErrUnavailable", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        mustHold(t, th, []string{"A1"}, 0, 10)
        _, err := th.Hold([]string{"A1"}, 5, 10)
        wantErrIs(t, err, product.ErrUnavailable)
    })
}

func TestHoldInvalidRequests(t *testing.T) {
    t.Run("Hold with an empty seat list gives ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        _, err := th.Hold([]string{}, 0, 10)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
    t.Run("Hold with duplicate seats gives ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        _, err := th.Hold([]string{"A1", "A1"}, 0, 10)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
    t.Run("Hold with ttl 0 gives ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        _, err := th.Hold([]string{"A1"}, 0, 0)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
    t.Run("Hold with a negative ttl gives ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        _, err := th.Hold([]string{"A1"}, 0, -1)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
    t.Run("Hold with ttl 1 is accepted and the seat is held at the start time", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        mustHold(t, th, []string{"A1"}, 0, 1)
        wantStatus(t, th, "A1", 0, "held")
    })
    t.Run("Hold with a malformed seat name gives ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        _, err := th.Hold([]string{"c1"}, 0, 10)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
    t.Run("Hold with a seat outside the theater gives ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        _, err := th.Hold([]string{"A4"}, 0, 10)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
}

func TestExpiry(t *testing.T) {
    t.Run("An expired hold blocks no seats so the same seats can be held again", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        mustHold(t, th, []string{"A1"}, 0, 10)
        if _, err := th.Hold([]string{"A1"}, 10, 10); err != nil {
            t.Fatalf("Hold after expiry returned error %v", err)
        }
    })
    t.Run("Status reports seats of an expired hold as free", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        mustHold(t, th, []string{"A1"}, 0, 10)
        wantStatus(t, th, "A1", 10, "free")
    })
    t.Run("Confirm at exactly the hold end time gives ErrExpired", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        id := mustHold(t, th, []string{"A1"}, 0, 10)
        wantErrIs(t, th.Confirm(id, 10), product.ErrExpired)
    })
    t.Run("Confirm just before the hold end time sells the seats", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        id := mustHold(t, th, []string{"A1"}, 0, 10)
        mustConfirm(t, th, id, 9)
        wantStatus(t, th, "A1", 9, "sold")
    })
    t.Run("Confirm of an expired hold removes it so a second Confirm gives ErrUnknownHold", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        id := mustHold(t, th, []string{"A1"}, 0, 10)
        wantErrIs(t, th.Confirm(id, 10), product.ErrExpired)
        wantErrIs(t, th.Confirm(id, 10), product.ErrUnknownHold)
    })
    t.Run("Confirmed seats stay sold after the former hold end time has passed", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        id := mustHold(t, th, []string{"A1"}, 0, 10)
        mustConfirm(t, th, id, 5)
        wantStatus(t, th, "A1", 1000, "sold")
    })
}

func TestConfirmAndRelease(t *testing.T) {
    t.Run("Confirm of an unknown hold id gives ErrUnknownHold", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        wantErrIs(t, th.Confirm("H9", 0), product.ErrUnknownHold)
    })
    t.Run("Confirm of an already confirmed hold gives ErrUnknownHold", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        id := mustHold(t, th, []string{"A1"}, 0, 10)
        mustConfirm(t, th, id, 5)
        wantErrIs(t, th.Confirm(id, 5), product.ErrUnknownHold)
    })
    t.Run("Confirm of a released hold gives ErrUnknownHold", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        id := mustHold(t, th, []string{"A1"}, 0, 10)
        if err := th.Release(id); err != nil {
            t.Fatalf("Release returned error %v", err)
        }
        wantErrIs(t, th.Confirm(id, 5), product.ErrUnknownHold)
    })
    t.Run("Confirm of an active hold makes all its seats sold", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        id := mustHold(t, th, []string{"A1", "A2"}, 0, 10)
        mustConfirm(t, th, id, 5)
        wantStatus(t, th, "A1", 5, "sold")
        wantStatus(t, th, "A2", 5, "sold")
    })
    t.Run("Release frees the seats of an active hold", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        id := mustHold(t, th, []string{"A1", "A2"}, 0, 10)
        if err := th.Release(id); err != nil {
            t.Fatalf("Release returned error %v", err)
        }
        wantStatus(t, th, "A1", 0, "free")
        wantStatus(t, th, "A2", 0, "free")
    })
    t.Run("Release of an unknown hold id gives ErrUnknownHold", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        wantErrIs(t, th.Release("H9"), product.ErrUnknownHold)
    })
    t.Run("Release of an already released hold gives ErrUnknownHold", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        id := mustHold(t, th, []string{"A1"}, 0, 10)
        if err := th.Release(id); err != nil {
            t.Fatalf("first Release returned error %v", err)
        }
        wantErrIs(t, th.Release(id), product.ErrUnknownHold)
    })
    t.Run("Release of a confirmed hold gives ErrUnknownHold", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        id := mustHold(t, th, []string{"A1"}, 0, 10)
        mustConfirm(t, th, id, 5)
        wantErrIs(t, th.Release(id), product.ErrUnknownHold)
    })
}

func TestStatus(t *testing.T) {
    t.Run("Status reports free, held and sold for seats in those three states", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        mustHold(t, th, []string{"A1"}, 0, 10)
        id2 := mustHold(t, th, []string{"A2"}, 0, 10)
        mustConfirm(t, th, id2, 5)
        wantStatus(t, th, "A1", 5, "held")
        wantStatus(t, th, "A2", 5, "sold")
        wantStatus(t, th, "A3", 5, "free")
    })
}

func TestBestAvailable(t *testing.T) {
    t.Run("BestAvailable on a 5x10 theater with n=2 gives C5 and C6 as in the example", func(t *testing.T) {
        th := newTheater(t, 5, 10)
        got, err := th.BestAvailable(2, 0)
        if err != nil {
            t.Fatalf("BestAvailable(2, 0) returned error %v", err)
        }
        wantSeats(t, got, "C5", "C6")
    })
    t.Run("BestAvailable does not hold the seats it suggests", func(t *testing.T) {
        th := newTheater(t, 5, 10)
        if _, err := th.BestAvailable(2, 0); err != nil {
            t.Fatalf("BestAvailable returned error %v", err)
        }
        wantStatus(t, th, "C5", 0, "free")
        wantStatus(t, th, "C6", 0, "free")
    })
    t.Run("BestAvailable with n below 1 gives ErrInvalidSeat", func(t *testing.T) {
        th := newTheater(t, 5, 10)
        _, err := th.BestAvailable(0, 0)
        wantErrIs(t, err, product.ErrInvalidSeat)
        _, err = th.BestAvailable(-1, 0)
        wantErrIs(t, err, product.ErrInvalidSeat)
    })
    t.Run("BestAvailable with n=1 returns a single seat, the block nearest the centre of the middle row", func(t *testing.T) {
        th := newTheater(t, 5, 10)
        got, err := th.BestAvailable(1, 0)
        if err != nil {
            t.Fatalf("BestAvailable(1, 0) returned error %v", err)
        }
        wantSeats(t, got, "C5")
    })
    t.Run("BestAvailable with n equal to the seats per row fits a free row", func(t *testing.T) {
        th := newTheater(t, 1, 3)
        got, err := th.BestAvailable(3, 0)
        if err != nil {
            t.Fatalf("BestAvailable(3, 0) returned error %v", err)
        }
        wantSeats(t, got, "A1", "A2", "A3")
    })
    t.Run("BestAvailable with n above the seats per row gives ErrUnavailable", func(t *testing.T) {
        th := newTheater(t, 1, 3)
        _, err := th.BestAvailable(4, 0)
        wantErrIs(t, err, product.ErrUnavailable)
    })
    t.Run("BestAvailable gives ErrUnavailable when no row has enough adjacent free seats", func(t *testing.T) {
        th := newTheater(t, 1, 5)
        mustHold(t, th, []string{"A3"}, 0, 10)
        _, err := th.BestAvailable(3, 0)
        wantErrIs(t, err, product.ErrUnavailable)
    })
    t.Run("BestAvailable skips a held seat when choosing adjacent seats", func(t *testing.T) {
        th := newTheater(t, 1, 5)
        mustHold(t, th, []string{"A3"}, 0, 10)
        got, err := th.BestAvailable(2, 0)
        if err != nil {
            t.Fatalf("BestAvailable(2, 0) returned error %v", err)
        }
        wantSeats(t, got, "A1", "A2")
    })
    t.Run("An expired hold does not block BestAvailable", func(t *testing.T) {
        th := newTheater(t, 1, 5)
        mustHold(t, th, []string{"A3"}, 0, 5)
        got, err := th.BestAvailable(3, 5)
        if err != nil {
            t.Fatalf("BestAvailable(3, 5) returned error %v", err)
        }
        wantSeats(t, got, "A2", "A3", "A4")
    })
    t.Run("BestAvailable picks the block centred in the row", func(t *testing.T) {
        th := newTheater(t, 1, 7)
        got, err := th.BestAvailable(3, 0)
        if err != nil {
            t.Fatalf("BestAvailable(3, 0) returned error %v", err)
        }
        wantSeats(t, got, "A3", "A4", "A5")
    })
    t.Run("BestAvailable breaks block ties toward the smaller start", func(t *testing.T) {
        th := newTheater(t, 1, 5)
        got, err := th.BestAvailable(2, 0)
        if err != nil {
            t.Fatalf("BestAvailable(2, 0) returned error %v", err)
        }
        wantSeats(t, got, "A2", "A3")
    })
    t.Run("BestAvailable tries the middle row first", func(t *testing.T) {
        th := newTheater(t, 3, 3)
        got, err := th.BestAvailable(1, 0)
        if err != nil {
            t.Fatalf("BestAvailable(1, 0) returned error %v", err)
        }
        wantSeats(t, got, "B2")
    })
    t.Run("BestAvailable breaks row ties toward the front row", func(t *testing.T) {
        th := newTheater(t, 2, 3)
        got, err := th.BestAvailable(1, 0)
        if err != nil {
            t.Fatalf("BestAvailable(1, 0) returned error %v", err)
        }
        wantSeats(t, got, "A2")
        mustHold(t, th, []string{"A2"}, 0, 10)
        got, err = th.BestAvailable(1, 0)
        if err != nil {
            t.Fatalf("BestAvailable(1, 0) after hold returned error %v", err)
        }
        wantSeats(t, got, "A1")
    })
    t.Run("BestAvailable follows row order when the middle row is full", func(t *testing.T) {
        th := newTheater(t, 3, 3)
        mustHold(t, th, []string{"B1", "B2", "B3"}, 0, 10)
        got, err := th.BestAvailable(1, 0)
        if err != nil {
            t.Fatalf("BestAvailable(1, 0) returned error %v", err)
        }
        wantSeats(t, got, "A2")
    })
}
