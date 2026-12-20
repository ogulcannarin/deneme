package product

import (
	"errors"
	"strings"
)

// ErrUnknownChar is returned by Encode when the text contains a character
// that has no Morse representation.
var ErrUnknownChar = errors.New("unknown character")

// ErrUnknownCode is returned by Decode when the code contains a Morse sequence
// that is not in the table.
var ErrUnknownCode = errors.New("unknown morse code")

const wordSeparator = "/"

var morseTable = map[byte]string{
	'A': ".-", 'B': "-...", 'C': "-.-.", 'D': "-..", 'E': ".",
	'F': "..-.", 'G': "--.", 'H': "....", 'I': "..", 'J': ".---",
	'K': "-.-", 'L': ".-..", 'M': "--", 'N': "-.", 'O': "---",
	'P': ".--.", 'Q': "--.-", 'R': ".-.", 'S': "...", 'T': "-",
	'U': "..-", 'V': "...-", 'W': ".--", 'X': "-..-", 'Y': "-.--",
	'Z': "--..",
	'0': "-----", '1': ".----", '2': "..---", '3': "...--", '4': "....-",
	'5': ".....", '6': "-....", '7': "--...", '8': "---..", '9': "----.",
}

var reverseMorse = func() map[string]byte {
	m := make(map[string]byte, len(morseTable))
	for k, v := range morseTable {
		m[v] = k
	}
	return m
}()

// Encode converts English letters and digits to Morse code. Letters within a
// word are separated by a single space and words by " / ". Input is
// case-insensitive. Any unsupported character yields ErrUnknownChar and an
// empty result.
func Encode(text string) (string, error) {
	words := strings.Fields(text)
	encoded := make([]string, 0, len(words))
	for _, w := range words {
		letters := make([]string, 0, len(w))
		for i := 0; i < len(w); i++ {
			c := w[i]
			if c >= 'a' && c <= 'z' {
				c -= 'a' - 'A'
			}
			code, ok := morseTable[c]
			if !ok || c >= 0x80 {
				return "", ErrUnknownChar
			}
			letters = append(letters, code)
		}
		encoded = append(encoded, strings.Join(letters, " "))
	}
	return strings.Join(encoded, " "+wordSeparator+" "), nil
}

// Decode converts Morse code back to uppercase text. Letters are separated by
// whitespace and words by "/". An unknown Morse sequence yields ErrUnknownCode
// and an empty result.
func Decode(code string) (string, error) {
	tokens := strings.Fields(code)
	var b strings.Builder
	for _, t := range tokens {
		if t == wordSeparator {
			b.WriteByte(' ')
			continue
		}
		c, ok := reverseMorse[t]
		if !ok {
			return "", ErrUnknownCode
		}
		b.WriteByte(c)
	}
	return strings.TrimSpace(b.String()), nil
}
