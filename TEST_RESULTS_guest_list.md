# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `guest_list_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts97b87ac2f7a5).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 50 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestAccessors > Confirmed lists parties in order of confirmation with their sizes | passed |
| TestAccessors > Free is the capacity minus the sizes of confirmed parties | passed |
| TestAccessors > Waiting lists parties in waiting-list order with their sizes | passed |
| TestConstructor > NewGuestList with capacity -3 returns ErrInput | passed |
| TestConstructor > NewGuestList with capacity 0 returns ErrInput | passed |
| TestConstructor > NewGuestList with capacity 1 returns an empty list with Free 1 | passed |
| TestErrorValues > Join with an empty name returns an error that errors.Is ErrInput | passed |
| TestErrorValues > Join with size above total capacity returns an error that errors.Is ErrInput | passed |
| TestErrorValues > Leave of an unknown name returns an error that errors.Is ErrUnknown | passed |
| TestErrorValues > NewGuestList with capacity 0 returns an error that errors.Is ErrInput | passed |
| TestErrorValues > Resize of an unknown name returns an error that errors.Is ErrUnknown | passed |
| TestErrorValues > Resize to size 0 returns an error that errors.Is ErrInput | passed |
| TestErrorValues > Resize with size above capacity returns an error that errors.Is ErrInput | passed |
| TestErrorValues > SetCapacity 0 returns an error that errors.Is ErrInput | passed |
| TestErrorValues > SetCapacity below taken places returns an error that errors.Is ErrNoRoom | passed |
| TestErrorValues > growing a confirmed party beyond the free places returns an error that errors.Is ErrNoRoom and changes | passed |
| TestJoin > Join with a name already confirmed returns ErrInput | passed |
| TestJoin > Join with a name already waiting returns ErrInput | passed |
| TestJoin > Join with an empty name returns ErrInput | passed |
| TestJoin > Join with size -1 returns ErrInput | passed |
| TestJoin > Join with size 0 returns ErrInput | passed |
| TestJoin > Join with size above total capacity returns ErrInput | passed |
| TestJoin > a party of size equal to total capacity is accepted | passed |
| TestJoin > a party that does not fit goes to the end of the waiting list | passed |
| TestJoin > a party that fits is confirmed even when another party is waiting | passed |
| TestJoin > a party that fits the free places is confirmed at once | passed |
| TestLeave > Leave of a confirmed party frees its places | passed |
| TestLeave > Leave of a confirmed party promotes the waiting parties that fit, in waiting order, and returns their names | passed |
| TestLeave > Leave of a waiting party frees no places and returns an empty promoted list | passed |
| TestLeave > Leave of an unknown name returns ErrUnknown | passed |
| TestLeave > Leave promotes only the waiting parties that fit; a larger party keeps its place | passed |
| TestResize > Resize does not change the order of confirmation | passed |
| TestResize > Resize of an unknown name returns ErrUnknown | passed |
| TestResize > Resize to a size above capacity returns ErrInput | passed |
| TestResize > Resize to size 0 returns ErrInput | passed |
| TestResize > growing a confirmed party beyond the free places returns ErrNoRoom and changes nothing | passed |
| TestResize > growing a confirmed party into free places succeeds | passed |
| TestResize > growing a confirmed party to exactly the free places is accepted | passed |
| TestResize > resizing a waiting party that does not fit keeps its position and size and returns an empty promoted list | passed |
| TestResize > resizing a waiting party that fits the free places confirms it and returns its name as promoted | passed |
| TestResize > shrinking a confirmed party frees places | passed |
| TestResize > shrinking a confirmed party promotes waiting parties that now fit and returns their names | passed |
| TestSetCapacity > SetCapacity -1 returns ErrInput | passed |
| TestSetCapacity > SetCapacity 0 returns ErrInput | passed |
| TestSetCapacity > SetCapacity 1 is accepted when at most one place is taken | passed |
| TestSetCapacity > SetCapacity below the taken places returns ErrNoRoom and changes nothing | passed |
| TestSetCapacity > SetCapacity raising capacity confirms the waiting parties that fit, in waiting order, and returns thei | passed |
| TestSetCapacity > SetCapacity raising capacity with nobody waiting returns an empty promoted list | passed |
| TestSetCapacity > SetCapacity to exactly the taken places is accepted | passed |
| TestSetCapacity > a waiting party larger than the new capacity stays waiting after SetCapacity | passed |
