package product

import "errors"

// ErrInsufficient is returned when a spend exceeds the balance.
var ErrInsufficient = errors.New("insufficient balance")

// Wallet holds a balance in cents and a history of successful operations.
type Wallet struct {
	balance Cents
	history []string
}

// NewWallet returns a new wallet with zero balance and empty history.
func NewWallet() *Wallet {
	return &Wallet{}
}

// Add increases the balance by the parsed amount, which must be positive.
func (w *Wallet) Add(s string) error {
	amt, err := ParseAmount(s)
	if err != nil {
		return err
	}
	if amt == 0 {
		return ErrBadAmount
	}
	if w.balance > Cents(^uint64(0)>>1)-amt {
		return ErrBadAmount
	}
	w.balance += amt
	w.history = append(w.history, "+"+amt.String())
	return nil
}

// Spend decreases the balance by the parsed amount. The balance is unchanged on error.
func (w *Wallet) Spend(s string) error {
	amt, err := ParseAmount(s)
	if err != nil {
		return err
	}
	if amt == 0 {
		return ErrBadAmount
	}
	if amt > w.balance {
		return ErrInsufficient
	}
	w.balance -= amt
	w.history = append(w.history, "-"+amt.String())
	return nil
}

// Balance returns the current balance.
func (w *Wallet) Balance() Cents {
	return w.balance
}

// History returns a copy of the successful operations, in order, as signed amounts.
func (w *Wallet) History() []string {
	out := make([]string, len(w.history))
	copy(out, w.history)
	return out
}
