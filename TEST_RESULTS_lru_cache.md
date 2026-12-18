# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `lru_cache_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsc3455dedcd9a).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 33 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestDelete > Delete on a live key returns true, removes it and does not call the callback | passed |
| TestDelete > Delete on a missing key returns false | passed |
| TestDelete > Delete on an expired key returns false | passed |
| TestGet > Get on a live key returns its value and true | passed |
| TestGet > Get on a missing key returns the zero value and false | passed |
| TestGet > Get on an expired key at its exact expiry time returns false, removes it with reason expired and counts a miss | passed |
| TestLenAndKeys > Keys lists live keys most recent first | passed |
| TestLenAndKeys > Keys omits expired entries | passed |
| TestLenAndKeys > Keys on an empty cache has length zero | passed |
| TestLenAndKeys > Len counts only live entries at the given time | passed |
| TestNew > New with capacity -1 returns ErrCapacity | passed |
| TestNew > New with capacity 0 returns ErrCapacity and a nil cache | passed |
| TestNew > New with capacity 1 returns a usable empty cache | passed |
| TestPeek > Peek does not change hits and misses | passed |
| TestPeek > Peek does not change recency | passed |
| TestPeek > Peek returns the value of a live key and zero false for a missing key | passed |
| TestPut > A new key in a cache that is not full evicts nothing | passed |
| TestPut > A new key in a full cache evicts the least recent entry with reason capacity; Get recency and Keys order follo | passed |
| TestPut > A new key in a full cache removes expired entries first with reason expired and evicts no live entry | passed |
| TestPut > An entry put at time 10 with ttl 3 is live at time 12 and expired at time 13 | passed |
| TestPut > Put with ttl -1 returns ErrTTL and leaves existing and new entries unchanged | passed |
| TestPut > Put with ttl 0 stores an entry that never expires | passed |
| TestPut > Re-putting a live key makes it most recent and evicts nothing | passed |
| TestPut > Re-putting a live key replaces its expiry time | passed |
| TestPut > Re-putting a live key replaces its value | passed |
| TestPut > Re-putting a live key with ttl 0 makes it never expire | passed |
| TestPut > Re-putting an expired key into a full cache removes expired entries as a new key and stores the new value | passed |
| TestPut > Several expired entries removed by one Put are reported least recent first | passed |
| TestSentinelErrors > New with capacity 0 returns the exported sentinel ErrCapacity | passed |
| TestSentinelErrors > Put with ttl -1 returns the exported sentinel ErrTTL | passed |
| TestStatsAndCallback > A cache with no callback set still evicts on capacity | passed |
| TestStatsAndCallback > Capacity 1 keeps only the most recent entry and reports the previous one with reason capacity | passed |
| TestStatsAndCallback > Stats counts Get hits and misses | passed |
