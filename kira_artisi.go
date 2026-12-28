package product

import "errors"

// ErrNotEnoughRates is returned when a requested month falls in a contract
// year for which no yearly rate was supplied.
var ErrNotEnoughRates = errors.New("not enough rates for that date")

// monthIndex maps a year and a 1-based month onto a single running month count.
func monthIndex(year, month int) int {
	return year*12 + (month - 1)
}

// RentInMonth returns the rent for the given year and month.
//
// Rates are percentages (25 means 25%). Each yearly increase is compounded on
// the rent of the previous year and takes effect in the contract month of each
// following year. Months before the contract month pay the starting rent.
// If the month lies in a contract year beyond the supplied rates, it returns
// ErrNotEnoughRates.
func RentInMonth(startRent float64, contractYear, contractMonth int, rates []float64, year, month int) (float64, error) {
	m := monthIndex(year, month) - monthIndex(contractYear, contractMonth)
	if m < 0 {
		return startRent, nil
	}
	fullYears := m / 12
	if fullYears > len(rates) {
		return 0, ErrNotEnoughRates
	}
	rent := startRent
	for i := 0; i < fullYears; i++ {
		rent = rent * (1 + rates[i]/100)
	}
	return rent, nil
}

// TotalPaid returns the sum of the monthly rents for every month from
// fromYear/fromMonth to toYear/toMonth, both inclusive. Monthly rents are not
// rounded. If the end month is before the start month, it returns 0.
// If any month in the range lacks enough rates, it returns ErrNotEnoughRates.
func TotalPaid(startRent float64, contractYear, contractMonth int, rates []float64, fromYear, fromMonth, toYear, toMonth int) (float64, error) {
	fi := monthIndex(fromYear, fromMonth)
	ti := monthIndex(toYear, toMonth)
	if ti < fi {
		return 0, nil
	}
	total := 0.0
	for i := fi; i <= ti; i++ {
		y := i / 12
		mo := i%12 + 1
		rent, err := RentInMonth(startRent, contractYear, contractMonth, rates, y, mo)
		if err != nil {
			return 0, err
		}
		total += rent
	}
	return total, nil
}
