# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_migrator.test.ts`, the acceptance suite the task owner approved before any code was written (ts3b77810f7b03).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| migrate: applying migrations > a later migration can depend on an earlier one because the order of the array is respecte | passed |
| migrate: applying migrations > applies every statement of a migration whose sql contains several SQL statements | passed |
| migrate: applying migrations > applies the migrations and resolves with their ids in the given order | passed |
| migrate: applying migrations > creates the schema_migrations table when it does not exist | passed |
| migrate: applying migrations > does not apply a migration whose id is already recorded and resolves with only the new id | passed |
| migrate: applying migrations > records the id of each applied migration in the id column of schema_migrations | passed |
| migrate: applying migrations > resolves with an empty array when every migration in the list is already recorded | passed |
| migrate: applying migrations > resolves with an empty array when the list is empty | passed |
| migrate: concurrent calls > applies each migration exactly once when several calls run concurrently on the same database | passed |
| migrate: concurrent calls > none of several concurrent calls rejects because of the concurrency | passed |
| migrate: failing migrations > does not apply the migrations after a failing migration | passed |
| migrate: failing migrations > does not record the id of a failing migration | passed |
| migrate: failing migrations > keeps the migrations applied successfully earlier in the same call | passed |
| migrate: failing migrations > rejects with an Error whose message contains the id of the failing migration | passed |
| migrate: failing migrations > rolls back all effects of a failing migration, including its earlier statements | passed |
