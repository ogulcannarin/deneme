package product

import "errors"

// ErrInvalidCoin is returned when a coin that the piggy bank does not accept is added.
var ErrInvalidCoin = errors.New("invalid coin")

// accepted coin denominations in kuruş, in slot order.
var coinValues = [6]int{1, 5, 10, 25, 50, 100}

// PiggyBank holds counts of accepted coins. The zero value is ready to use.
type PiggyBank struct {
	counts [6]int
}

// coinSlot maps an accepted coin value to its slot index.
func coinSlot(coin int) (int, bool) {
	for i, v := range coinValues {
		if v == coin {
			return i, true
		}
	}
	return -1, false
}

// Add puts one coin into the bank. Unaccepted values return ErrInvalidCoin and change nothing.
func (p *PiggyBank) Add(coin int) error {
	idx, ok := coinSlot(coin)
	if !ok {
		return ErrInvalidCoin
	}
	p.counts[idx]++
	return nil
}

// Total returns the sum of all coins in the bank, in kuruş.
func (p *PiggyBank) Total() int {
	sum := 0
	for i, v := range coinValues {
		sum += v * p.counts[i]
	}
	return sum
}

// Count returns how many coins of the given denomination are in the bank.
// Unaccepted values return 0.
func (p *PiggyBank) Count(coin int) int {
	idx, ok := coinSlot(coin)
	if !ok {
		return 0
	}
	return p.counts[idx]
}

// Empty returns the total in kuruş and resets the bank to empty.
func (p *PiggyBank) Empty() int {
	total := p.Total()
	p.counts = [6]int{}
	return total
}
