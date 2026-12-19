# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `doc_versions.test.ts`, the acceptance suite the task owner approved before any code was written (ts8709c243ef17).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 35 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| VersionConflict > a VersionConflict is an Error and carries the public field current | passed |
| close > close resolves without error | passed |
| get > get of an unknown document resolves with null | passed |
| get > get with a version returns that version as {version, content} | passed |
| get > get with a version that does not exist resolves with null | passed |
| get > get without a version returns the latest version as {version, content} | passed |
| history > an emoji counts as one character in history length | passed |
| history > history lists all versions ascending with the content length in characters | passed |
| history > history of an unknown document resolves with an empty array | passed |
| init > a DocStore created after another store init sees versions saved by the first store | passed |
| init > init creates the tables and can be called twice on the same store | passed |
| listDocs > listDocs reports the latest version after further saves | passed |
| listDocs > listDocs returns documents whose id starts with the prefix with their latest version, sorted by id | passed |
| listDocs > listDocs treats % in the prefix literally | passed |
| listDocs > listDocs treats _ in the prefix literally | passed |
| listDocs > listDocs with no matching document resolves with an empty array | passed |
| revert > a nonexistent target version gives RangeError even when expectedVersion is also wrong | passed |
| revert > after a revert the earlier versions are still readable unchanged | passed |
| revert > revert on an unknown document rejects with RangeError | passed |
| revert > revert stores the content of the given version as a new version and resolves with its number | passed |
| revert > revert to a version that does not exist rejects with RangeError and stores nothing | passed |
| revert > revert with a stale expectedVersion rejects with VersionConflict and stores nothing | passed |
| save > a rejected save stores nothing: history and latest version are unchanged | passed |
| save > an expectedVersion above the latest version rejects with VersionConflict whose current is the latest version | passed |
| save > an expectedVersion below the latest version rejects with VersionConflict whose current is the latest version | passed |
| save > concurrent saves from three DocStore instances with the same expectedVersion: exactly one succeeds and the others | passed |
| save > concurrent saves with the same expectedVersion on one store: exactly one succeeds and the others reject with Vers | passed |
| save > empty strings, quotes, backslashes and newlines are stored and returned unchanged | passed |
| save > every saved version is kept: earlier versions stay readable after later saves | passed |
| save > non-ASCII text and emoji are stored and returned unchanged | passed |
| save > saves to different documents are independent: both new documents resolve with version 1 | passed |
| save > saving a new document with expectedVersion 0 resolves with version 1 | passed |
| save > saving a new document with expectedVersion 1 rejects with VersionConflict whose current is 0 and stores nothing | passed |
| save > saving with expectedVersion equal to the latest version resolves with latest plus one | passed |
| save > the README example: two saves succeed and a stale save rejects with VersionConflict whose current is 2 | passed |
