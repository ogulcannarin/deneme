package product

// Check reports whether the brackets ()[]{} in s are balanced.
//
// Characters outside brackets and outside double-quoted sections are ignored.
// Inside a double-quoted section, brackets are ignored and \" does not close
// the quote; any other backslash is an ordinary character.
//
// It returns (true, -1) when balanced. Otherwise it returns (false, i), where i is:
//   - the byte index of the first mismatched or unexpected closing bracket, or
//   - if the text ends inside an unclosed quote, the byte index of the opening quote
//     (checked before unclosed brackets), or
//   - if brackets remain open at the end, the byte index of the leftmost unclosed bracket.
func Check(s string) (bool, int) {
	var stack []int
	var stackType []byte
	inQuote := false
	quoteStart := -1

	for i := 0; i < len(s); {
		c := s[i]
		if inQuote {
			if c == '\\' && i+1 < len(s) && s[i+1] == '"' {
				i += 2
				continue
			}
			if c == '"' {
				inQuote = false
			}
			i++
			continue
		}

		switch c {
		case '"':
			inQuote = true
			quoteStart = i
		case '(', '[', '{':
			stack = append(stack, i)
			stackType = append(stackType, c)
		case ')', ']', '}':
			if len(stack) == 0 {
				return false, i
			}
			var want byte
			switch c {
			case ')':
				want = '('
			case ']':
				want = '['
			case '}':
				want = '{'
			}
			if stackType[len(stackType)-1] != want {
				return false, i
			}
			stack = stack[:len(stack)-1]
			stackType = stackType[:len(stackType)-1]
		}
		i++
	}

	if inQuote {
		return false, quoteStart
	}
	if len(stack) > 0 {
		return false, stack[0]
	}
	return true, -1
}
