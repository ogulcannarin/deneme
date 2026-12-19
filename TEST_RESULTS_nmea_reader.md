# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `nmea_reader_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsf1e08ae94d67).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 46 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestChecksum > Checksum is always two upper-case hex digits with zero padding | passed |
| TestChecksum > Checksum of an empty body is 00 | passed |
| TestChecksum > Checksum of the example body GPGGA sentence is 47 | passed |
| TestErrors > ErrFormat, ErrChecksum and ErrNoFix are distinct errors returned by Parse and Position | passed |
| TestParse > A bad address together with a wrong checksum gives ErrFormat, not ErrChecksum | passed |
| TestParse > A body with no comma after the address gives an empty Fields list | passed |
| TestParse > A checksum that is not exactly two hex digits gives ErrFormat | passed |
| TestParse > A line without a leading dollar sign gives ErrFormat | passed |
| TestParse > A line without an asterisk gives ErrFormat | passed |
| TestParse > A trailing CRLF or LF after the line is accepted and gives the same sentence | passed |
| TestParse > A wrong checksum gives ErrChecksum | passed |
| TestParse > An address of five letters or digits is split into a two-character talker and a three-character type | passed |
| TestParse > An address that is not exactly five upper-case letters or digits gives ErrFormat | passed |
| TestParse > Checksum digits in lower case are accepted as well as upper case | passed |
| TestParse > Fields holds the parts after the address, with empty parts included | passed |
| TestParse > The example line gives talker GP, type GGA and 14 fields with empty last two fields | passed |
| TestPosition > A GGA example line gives Seconds 45319, latitude 48.1173 and longitude 11.516667 | passed |
| TestPosition > A GGA sentence in the southern and western hemispheres gives negative latitude and longitude | passed |
| TestPosition > A GGA sentence with fewer than six fields gives ErrFormat | passed |
| TestPosition > A GGA sentence with quality 0 and an unreadable latitude gives ErrNoFix, because quality is checked first | passed |
| TestPosition > A GGA sentence with quality 0 gives ErrNoFix | passed |
| TestPosition > A GGA sentence with quality 1 or 2 gives a fix | passed |
| TestPosition > A hemisphere letter other than N or S or E or W gives ErrFormat | passed |
| TestPosition > A latitude not in ddmm.mmm form gives ErrFormat | passed |
| TestPosition > A longitude not in dddmm.mmm form gives ErrFormat | passed |
| TestPosition > A sentence of another type such as GLL gives ErrFormat | passed |
| TestPosition > A time fraction is ignored and 235959.99 gives Seconds 86399 | passed |
| TestPosition > An RMC example line gives Seconds 45319, latitude 48.1173 and longitude 11.516667 | passed |
| TestPosition > An RMC sentence in the southern and western hemispheres gives negative latitude and longitude | passed |
| TestPosition > An RMC sentence with an unreadable latitude gives ErrFormat | passed |
| TestPosition > An RMC sentence with fewer than six fields gives ErrFormat | passed |
| TestPosition > An RMC sentence with status V gives ErrNoFix | passed |
| TestPosition > An unreadable time in a GGA sentence gives ErrFormat | passed |
| TestPosition > Latitude and longitude decimals of any count are converted to decimal degrees | passed |
| TestReadTrack > A GGA or RMC line whose Position gives ErrFormat is counted in bad | passed |
| TestReadTrack > A fix whose Seconds equals an earlier fix that is not the one before it is kept | passed |
| TestReadTrack > A fix with the same Seconds as the fix before it is left out | passed |
| TestReadTrack > A line that fails Parse is counted in bad | passed |
| TestReadTrack > A line with a wrong checksum is counted in bad | passed |
| TestReadTrack > A non-GGA or RMC line with unreadable fields is not counted in bad | passed |
| TestReadTrack > An empty text gives no fixes and zero bad lines | passed |
| TestReadTrack > Blank and whitespace-only lines are skipped and not counted as bad | passed |
| TestReadTrack > CRLF line endings are accepted | passed |
| TestReadTrack > Fixes are returned in input order | passed |
| TestReadTrack > GGA with quality 0 and RMC with status V are skipped without being counted as bad | passed |
| TestReadTrack > Valid sentences of another type are skipped without being counted as bad | passed |
