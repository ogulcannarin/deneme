# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `huffman_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsc29dcf5da7f1).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 26 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestBuildCodes > A text with only one distinct rune such as aaaa gets the code "0" for that rune | passed |
| TestBuildCodes > BuildCodes counts runes not bytes so the text "aé" gets codes for both 'a' and 'é' | passed |
| TestBuildCodes > BuildCodes on empty text returns ErrEmpty | passed |
| TestBuildCodes > BuildCodes returns a code whose encoded length for each sample text is the minimal Huffman length | passed |
| TestBuildCodes > BuildCodes returns a prefix-free code where no code is a prefix of another | passed |
| TestBuildCodes > BuildCodes returns codes made only of '0' and '1' characters | passed |
| TestBuildCodes > BuildCodes returns exactly one code per distinct rune of the text abracadabra | passed |
| TestBuildCodes > For the text abracadabra the encoded length is 23 bits | passed |
| TestCodeLength > CodeLength equals the number of characters Encode produces for the same text and table | passed |
| TestCodeLength > CodeLength of the empty text is 0 with no error | passed |
| TestCodeLength > CodeLength returns ErrUnknownSymbol with length 0 when a rune has no code | passed |
| TestDecode > Decode checks the table before the bits so a shared code with invalid bits 2 gives ErrNotPrefixFree | passed |
| TestDecode > Decode of the empty bit string returns the empty text with no error | passed |
| TestDecode > Decode returns ErrInvalidBits for a character other than 0 or 1 | passed |
| TestDecode > Decode returns ErrInvalidBits when a bit sequence matches no code | passed |
| TestDecode > Decode returns ErrInvalidBits when the bits end inside a code | passed |
| TestDecode > Decode returns ErrNotPrefixFree when a code is empty | passed |
| TestDecode > Decode returns ErrNotPrefixFree when one code is a prefix of another | passed |
| TestDecode > Decode returns ErrNotPrefixFree when two runes share the same code | passed |
| TestDecode > Decode turns the output of Encode back into the original text | passed |
| TestDecode > Decode with the single-rune table x->0 turns 000 into xxx | passed |
| TestDecode > Decode with the table a->00 b->01 c->10 turns 0010 into ac | passed |
| TestEncode > Encode concatenates the code of each rune of the text in order | passed |
| TestEncode > Encode counts a multi-byte rune as one symbol so Encode of éa with é->0 and a->1 is 01 | passed |
| TestEncode > Encode of empty text returns the empty string with no error | passed |
| TestEncode > Encode returns ErrUnknownSymbol when the text contains a rune without a code | passed |
