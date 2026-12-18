# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `seat_map_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tse0f8ad94030b).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 55 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestBestAvailable > An expired hold does not block BestAvailable | passed |
| TestBestAvailable > BestAvailable breaks block ties toward the smaller start | passed |
| TestBestAvailable > BestAvailable breaks row ties toward the front row | passed |
| TestBestAvailable > BestAvailable does not hold the seats it suggests | passed |
| TestBestAvailable > BestAvailable follows row order when the middle row is full | passed |
| TestBestAvailable > BestAvailable gives ErrUnavailable when no row has enough adjacent free seats | passed |
| TestBestAvailable > BestAvailable on a 5x10 theater with n=2 gives C5 and C6 as in the example | passed |
| TestBestAvailable > BestAvailable picks the block centred in the row | passed |
| TestBestAvailable > BestAvailable skips a held seat when choosing adjacent seats | passed |
| TestBestAvailable > BestAvailable tries the middle row first | passed |
| TestBestAvailable > BestAvailable with n above the seats per row gives ErrUnavailable | passed |
| TestBestAvailable > BestAvailable with n below 1 gives ErrInvalidSeat | passed |
| TestBestAvailable > BestAvailable with n equal to the seats per row fits a free row | passed |
| TestBestAvailable > BestAvailable with n=1 returns a single seat, the block nearest the centre of the middle row | passed |
| TestConfig > NewTheater accepts 1 row with 1 seat, the smallest allowed theater | passed |
| TestConfig > NewTheater accepts 26 rows with 99 seats per row, the largest allowed theater | passed |
| TestConfig > NewTheater rejects 0 rows with ErrConfig | passed |
| TestConfig > NewTheater rejects 0 seats per row with ErrConfig | passed |
| TestConfig > NewTheater rejects 100 seats per row with ErrConfig | passed |
| TestConfig > NewTheater rejects 27 rows with ErrConfig | passed |
| TestConfirmAndRelease > Confirm of a released hold gives ErrUnknownHold | passed |
| TestConfirmAndRelease > Confirm of an active hold makes all its seats sold | passed |
| TestConfirmAndRelease > Confirm of an already confirmed hold gives ErrUnknownHold | passed |
| TestConfirmAndRelease > Confirm of an unknown hold id gives ErrUnknownHold | passed |
| TestConfirmAndRelease > Release frees the seats of an active hold | passed |
| TestConfirmAndRelease > Release of a confirmed hold gives ErrUnknownHold | passed |
| TestConfirmAndRelease > Release of an already released hold gives ErrUnknownHold | passed |
| TestConfirmAndRelease > Release of an unknown hold id gives ErrUnknownHold | passed |
| TestExpiry > An expired hold blocks no seats so the same seats can be held again | passed |
| TestExpiry > Confirm at exactly the hold end time gives ErrExpired | passed |
| TestExpiry > Confirm just before the hold end time sells the seats | passed |
| TestExpiry > Confirm of an expired hold removes it so a second Confirm gives ErrUnknownHold | passed |
| TestExpiry > Confirmed seats stay sold after the former hold end time has passed | passed |
| TestExpiry > Status reports seats of an expired hold as free | passed |
| TestHoldAllOrNothing > Hold is refused with ErrUnavailable when any seat is sold and holds none of the others | passed |
| TestHoldAllOrNothing > Hold is refused with ErrUnavailable when any seat is under an unexpired hold and holds none of th | passed |
| TestHoldAllOrNothing > Holding a seat already under an active hold gives ErrUnavailable | passed |
| TestHoldBasics > A Hold rejected for a malformed seat does not consume a hold number | passed |
| TestHoldBasics > A failed Hold does not consume a hold number | passed |
| TestHoldBasics > A hold is active while now is below now plus ttl and inactive at exactly now plus ttl | passed |
| TestHoldBasics > Hold returns H1 then H2 for successive successful holds | passed |
| TestHoldInvalidRequests > Hold with a malformed seat name gives ErrInvalidSeat | passed |
| TestHoldInvalidRequests > Hold with a negative ttl gives ErrInvalidSeat | passed |
| TestHoldInvalidRequests > Hold with a seat outside the theater gives ErrInvalidSeat | passed |
| TestHoldInvalidRequests > Hold with an empty seat list gives ErrInvalidSeat | passed |
| TestHoldInvalidRequests > Hold with duplicate seats gives ErrInvalidSeat | passed |
| TestHoldInvalidRequests > Hold with ttl 0 gives ErrInvalidSeat | passed |
| TestHoldInvalidRequests > Hold with ttl 1 is accepted and the seat is held at the start time | passed |
| TestSeatNames > Status accepts the last seat of a row and rejects the seat after it with ErrInvalidSeat | passed |
| TestSeatNames > Status rejects a row letter beyond the last row with ErrInvalidSeat | passed |
| TestSeatNames > Status rejects a seat name without a number and the empty name with ErrInvalidSeat | passed |
| TestSeatNames > Status rejects lower-case row letters with ErrInvalidSeat | passed |
| TestSeatNames > Status rejects seat number 0 with ErrInvalidSeat | passed |
| TestSeatNames > Status rejects seat numbers with a leading zero with ErrInvalidSeat | passed |
| TestStatus > Status reports free, held and sold for seats in those three states | passed |
