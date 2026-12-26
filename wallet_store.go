package product

import "errors"

// ErrInsufficient is returned when a spend exceeds the balance.
var ErrInsufficient = errors.New("insufficient balance")

// Wallet holds a balance in cents.
type Wallet struct {
	balance Cents
}

// NewWallet returns a new wallet with zero balance.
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
	return nil
}

// Balance returns the current balance.
func (w *Wallet) Balance() Cents {
	return w.balance
}
