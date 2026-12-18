# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `cidr_tools_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tse1da896da5b8).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 52 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestAggregate > Aggregate drops a prefix contained in a larger prefix | passed |
| TestAggregate > Aggregate keeps adjacent addresses 10.0.0.1 and 10.0.0.2 separate because they share no parent prefix | passed |
| TestAggregate > Aggregate keeps two prefixes separated by a gap as two results | passed |
| TestAggregate > Aggregate merges two touching 32 bit addresses 10.0.0.0 and 10.0.0.1 into 10.0.0.0 with 31 bits | passed |
| TestAggregate > Aggregate of 0.0.0.0 with 0 bits and 10.0.0.0 with 8 bits returns 0.0.0.0 with 0 bits | passed |
| TestAggregate > Aggregate of 0.0.0.0 with 1 bit and 128.0.0.0 with 1 bit returns 0.0.0.0 with 0 bits | passed |
| TestAggregate > Aggregate of 10.0.0.0 with 25 bits, 10.0.0.128 with 25 bits and 10.0.1.0 with 24 bits returns 10.0.0.0 w | passed |
| TestAggregate > Aggregate of 10.0.0.0 with 25 bits, 10.0.0.128 with 26 bits and 10.0.0.192 with 26 bits returns 10.0.0.0 | passed |
| TestAggregate > Aggregate of 255.255.255.255 with 32 bits returns that address with 32 bits | passed |
| TestAggregate > Aggregate of a single valid prefix returns that prefix unchanged | passed |
| TestAggregate > Aggregate of an empty list returns an empty result of length 0 and no error | passed |
| TestAggregate > Aggregate of four 32 bit addresses 10.0.0.0 to 10.0.0.3 returns 10.0.0.0 with 30 bits | passed |
| TestAggregate > Aggregate of the same prefix twice returns that prefix once | passed |
| TestAggregate > Aggregate returns ErrBadAddress for a malformed address such as 300.1.1.1 with 8 bits | passed |
| TestAggregate > Aggregate returns ErrBadPrefix for bits 33 or for a missing bits part | passed |
| TestAggregate > Aggregate returns ErrHostBits for a prefix with host bits set such as 10.0.0.1 with 24 bits | passed |
| TestAggregate > Aggregate returns the error of the first invalid entry in list order when several entries are invalid | passed |
| TestAggregate > Aggregate sorts unsorted input and returns ascending results | passed |
| TestParseAndFormatIPv4 > FormatIPv4 renders 0 as 0.0.0.0 and 0x00010203 as 0.1.2.3 | passed |
| TestParseAndFormatIPv4 > FormatIPv4 renders 0x0A000005 as 10.0.0.5 and 0xFFFFFFFF as 255.255.255.255 | passed |
| TestParseAndFormatIPv4 > ParseIPv4 accepts 0.0.0.0 as 0 and 255.255.255.255 as 4294967295 | passed |
| TestParseAndFormatIPv4 > ParseIPv4 accepts the single digit octet 0 as in 0.10.0.0 | passed |
| TestParseAndFormatIPv4 > ParseIPv4 maps 10.0.0.5 to the big-endian integer 0x0A000005 | passed |
| TestParseAndFormatIPv4 > ParseIPv4 places octet 255 in each of the four byte positions | passed |
| TestParseAndFormatIPv4 > ParseIPv4 reads back the text that FormatIPv4 produced for 192.168.1.254 | passed |
| TestParseAndFormatIPv4 > ParseIPv4 rejects an octet of 256 or more with ErrBadAddress | passed |
| TestParseAndFormatIPv4 > ParseIPv4 rejects octets with leading zeros such as 01.2.3.4 and 10.0.00.1 with ErrBadAddress | passed |
| TestParseAndFormatIPv4 > ParseIPv4 rejects spaces, signs, letters and empty octets with ErrBadAddress | passed |
| TestParseAndFormatIPv4 > ParseIPv4 rejects text with fewer or more than four octets, and the empty string, with ErrBadAd | passed |
| TestPrefix > ParsePrefix accepts 0 bits with address 0.0.0.0 and 32 bits with address 10.0.0.5 | passed |
| TestPrefix > ParsePrefix of 10.0.0.0 with 24 bits gives Addr 0x0A000000 and Bits 24 | passed |
| TestPrefix > ParsePrefix returns ErrBadAddress for a malformed address with a bits part, e.g. 300.0.0.0 with 8 bits | passed |
| TestPrefix > ParsePrefix returns ErrBadPrefix for bits above 32, such as 33 and 40 | passed |
| TestPrefix > ParsePrefix returns ErrBadPrefix for bits with leading zeros, signs, letters, spaces or a second slash | passed |
| TestPrefix > ParsePrefix returns ErrBadPrefix when the bits part is missing or empty | passed |
| TestPrefix > ParsePrefix returns ErrHostBits when any host bit is set, e.g. 10.0.0.1 with 24 bits or 1.2.3.4 with 0 bits | passed |
| TestPrefix > Prefix Contains is false for the addresses just below and just above 10.0.0.0 with 24 bits | passed |
| TestPrefix > Prefix Contains is true for every address when the prefix has 0 bits | passed |
| TestPrefix > Prefix Contains is true for the first and last address of 10.0.0.0 with 24 bits | passed |
| TestPrefix > Prefix Contains is true only for the address itself when the prefix has 32 bits | passed |
| TestPrefix > Prefix Size is 4294967296 for 0 bits, 256 for 24 bits, 2 for 31 bits and 1 for 32 bits | passed |
| TestPrefix > Prefix String of 0.0.0.0 with 0 bits returns the canonical text with bits 0 | passed |
| TestPrefix > Prefix String returns the canonical text that ParsePrefix accepted, such as 10.0.0.0 with 24 bits | passed |
| TestSummarize > Summarize of 0.0.0.0 to 0.0.0.1 returns 0.0.0.0 with 31 bits | passed |
| TestSummarize > Summarize of 0.0.0.0 to 255.255.255.255 returns the single prefix 0.0.0.0 with 0 bits | passed |
| TestSummarize > Summarize of 10.0.0.0 to 10.0.0.255 returns the single prefix 10.0.0.0 with 24 bits | passed |
| TestSummarize > Summarize of 10.0.0.1 to 10.0.0.6 returns 10.0.0.1 with 32 bits, 10.0.0.2 with 31 bits, 10.0.0.4 with 31 | passed |
| TestSummarize > Summarize of 10.0.0.5 to 10.0.0.10 returns 10.0.0.5 with 32 bits, 10.0.0.6 with 31 bits, 10.0.0.8 with 3 | passed |
| TestSummarize > Summarize of 255.255.255.255 to itself returns 255.255.255.255 with 32 bits | passed |
| TestSummarize > Summarize of one address returns that address with 32 bits | passed |
| TestSummarize > Summarize returns ErrBadAddress when first or last is not a valid IPv4 address | passed |
| TestSummarize > Summarize returns ErrRange when first is greater than last | passed |
