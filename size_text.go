package product

import "strconv"

// HumanSize formats a byte count for display: plain bytes below 1024,
// otherwise KB, MB, GB or TB with one decimal digit using a decimal comma.
// The unit is chosen from the exact value; the tenth is rounded half up.
func HumanSize(bytes int64) string {
	neg := bytes < 0
	var n uint64
	if neg {
		n = uint64(-bytes)
	} else {
		n = uint64(bytes)
	}
	sign := ""
	if neg {
		sign = "-"
	}
	if n < 1024 {
		return sign + strconv.FormatUint(n, 10) + " B"
	}

	units := []string{"KB", "MB", "GB", "TB"}
	idx := 0
	d := uint64(1024)
	// Move up while the exact value is at least 1024 of the next unit.
	for idx < len(units)-1 && n/d >= 1024 {
		d *= 1024
		idx++
	}

	q := n / d
	r := n % d
	// Round r/d*10 to the nearest integer, half up, using integer arithmetic.
	t := (20*r + d) / (2 * d)
	total := q*10 + t

	return sign + strconv.FormatUint(total/10, 10) + "," + strconv.FormatUint(total%10, 10) + " " + units[idx]
}
