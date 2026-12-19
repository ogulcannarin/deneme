# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `byte_ranges_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsb24fd1b562f0).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 56 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCoalesce > a chain of touching spans merges into one: {0,1},{2,3},{4,5} with gap 0 give {0,5} | passed |
| TestCoalesce > a contained span does not shrink the merged span: {0,50} and {10,20} give {0,50} | passed |
| TestCoalesce > a single span is returned unchanged: {3,7} with gap 0 gives {3,7} | passed |
| TestCoalesce > overlapping spans are merged: {0,10} and {5,20} with gap 0 give {0,20} | passed |
| TestCoalesce > spans separated by one byte are not merged with gap 0: {0,9} and {11,19} stay two spans | passed |
| TestCoalesce > spans with exactly gap bytes between them are merged: {0,9} and {12,19} with gap 2 give {0,19} | passed |
| TestCoalesce > spans with more than gap bytes between them are not merged: {0,9} and {13,19} with gap 2 stay two spans | passed |
| TestCoalesce > the input slice is not changed by Coalesce | passed |
| TestCoalesce > touching spans are merged with gap 0: {0,9} and {10,19} give {0,19} | passed |
| TestCoalesce > unsorted input is sorted by start: {20,25} and {0,5} with gap 0 give {0,5},{20,25} | passed |
| TestContentRange > ContentRange of {0,99} on a 1000-byte file gives the text bytes 0-99 followed by the size 1000 | passed |
| TestContentRange > ContentRange of {950,999} on a 1000-byte file gives the text bytes 950-999 followed by the size 1000 | passed |
| TestParseRange > -0 is dropped while other elements stay: bytes=0-5,-0 on 1000 gives {0,5} | passed |
| TestParseRange > -0 is dropped: bytes=-0 on 1000 is ErrUnsatisfiable | passed |
| TestParseRange > -1 gives only the last byte: bytes=-1 on 1000 gives {999,999} | passed |
| TestParseRange > -n equal to the file size gives the whole file: bytes=-1000 on 1000 gives {0,999} | passed |
| TestParseRange > -n gives the last n bytes: bytes=-50 on 1000 gives {950,999} | passed |
| TestParseRange > -n larger than the file gives the whole file: bytes=-5000 on 1000 gives {0,999} | passed |
| TestParseRange > ErrUnsatisfiable when every element starts past the end: bytes=1000-,2000-2001 on 1000 | passed |
| TestParseRange > ParseRange reports ErrSyntax for items=0-1 and that error is not ErrUnsatisfiable | passed |
| TestParseRange > a lone dash is ErrSyntax: bytes=- | passed |
| TestParseRange > a missing equals sign is ErrSyntax: bytes0-1 | passed |
| TestParseRange > a number that does not fit int64 as a start is ErrSyntax: bytes=9223372036854775808- on 1000 | passed |
| TestParseRange > a number that does not fit int64 as an end is ErrSyntax: bytes=0-9223372036854775808 on 1000 | passed |
| TestParseRange > a size of 0 makes every range unsatisfiable: bytes=0- on 0 is ErrUnsatisfiable | passed |
| TestParseRange > a syntax error beats unsatisfiable: bytes=1000-,abc on 1000 is ErrSyntax | passed |
| TestParseRange > a unit other than bytes is ErrSyntax: items=0-1 | passed |
| TestParseRange > a-: bytes=200- on 1000 gives the span {200,999} | passed |
| TestParseRange > a-: bytes=999- on 1000 gives the span {999,999} | passed |
| TestParseRange > a-b ending on the last byte is kept: bytes=999-999 on 1000 gives {999,999} | passed |
| TestParseRange > a-b with b past the end is cut to the last byte: bytes=900-1500 on 1000 gives {900,999} | passed |
| TestParseRange > an a- element starting at the file size is dropped: bytes=1000- on 1000 is ErrUnsatisfiable | passed |
| TestParseRange > an a-b element starting at the file size is dropped: bytes=1000-1005 on 1000 is ErrUnsatisfiable | passed |
| TestParseRange > bytes= with no real list element is ErrSyntax | passed |
| TestParseRange > bytes=,, with no real list element is ErrSyntax | passed |
| TestParseRange > bytes=0-99 on a 1000-byte file gives the span {0,99} | passed |
| TestParseRange > elements starting past the end are dropped and others kept: bytes=2000-3000,0-1 on 1000 gives {0,1} | passed |
| TestParseRange > empty list elements are ignored: bytes=0-1,,5-6 gives {0,1},{5,6} | passed |
| TestParseRange > empty list elements at the start and end are ignored: bytes=,0-1, gives {0,1} | passed |
| TestParseRange > header order is kept and spans are not merged: bytes=10-19,0-9,5-12 on 1000 gives {10,19},{0,9},{5,12} | passed |
| TestParseRange > other characters are ErrSyntax: bytes=0-1x and bytes=a-1 on 1000 | passed |
| TestParseRange > spaces and tabs around each list element are allowed: bytes= 0-1 , TAB 5-6 TAB gives {0,1},{5,6} | passed |
| TestParseRange > spaces and tabs around the whole header value are allowed: space-tab bytes=0-1 tab-space gives {0,1} | passed |
| TestParseRange > spaces inside a list element are ErrSyntax: bytes=1 - 2 and bytes=1 2-3 | passed |
| TestParseRange > start greater than end is ErrSyntax even past the file end: bytes=5000-4000 on 1000 | passed |
| TestParseRange > start greater than end is ErrSyntax: bytes=5-2 on 1000 | passed |
| TestParseRange > the largest int64 end is accepted and cut to the file: bytes=0-9223372036854775807 on 1000 gives {0,999 | passed |
| TestParseRange > the unit is matched in any letter case: BYTES=0-1, Bytes=0-1 and bytes=0-1 each give {0,1} | passed |
| TestSlice > a header with the unit and no real element gives the whole data with status 200: bytes= | passed |
| TestSlice > a satisfiable header gives status 206 and the requested bytes: bytes=2-4 gives 234 | passed |
| TestSlice > a suffix range gives the last bytes: bytes=-3 gives 789 | passed |
| TestSlice > a syntax error header gives the whole data as one part with status 200: bytes=5-2 | passed |
| TestSlice > an empty header gives the whole data as one part with status 200 | passed |
| TestSlice > an unsatisfiable header gives no parts and status 416: bytes=10- on 10 bytes | passed |
| TestSlice > overlapping spans are merged in Slice: bytes=0-4,2-6 gives 0123456 | passed |
| TestSlice > several spans come back in sorted coalesced order: bytes=8-9,0-2,3-5 gives 012345 and 89 | passed |
