# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `usage_quota.test.ts`, the acceptance suite the task owner approved before any code was written (tscf50cd423c76).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 31 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| concurrency > close resolves for an open UsageQuota instance | passed |
| concurrency > concurrent consumes from five UsageQuota instances never exceed the limit | passed |
| concurrency > concurrent consumes of one requestId from ten instances all return the same answer and book it once | passed |
| concurrency > twenty concurrent consumes on one instance never exceed the limit | passed |
| consume > a consume that brings used exactly to the limit is allowed | passed |
| consume > a consume that stays within the limit is booked and returns allowed true with used and remaining after the cal | passed |
| consume > a consume that would exceed the limit returns allowed false, books nothing and reports the unchanged used and  | passed |
| consume > consume rejects amount 0, -1 and 1.5 with RangeError and accepts amount 1 | passed |
| consume > consume rejects months that do not look like YYYY-MM with a month of 01 to 12 with RangeError; 2026-01 and 202 | passed |
| consume > every month starts at 0 used, so the same tenant gets its full limit in a new month | passed |
| exports > UnknownTenant is an Error subclass that can be caught as UnknownTenant | passed |
| exports > UsageQuota exposes init, setPlan, consume, refund, usage, top and close as functions | passed |
| exports > a consume result has exactly the fields allowed, used and remaining | passed |
| idempotency and refund > a refused requestId is not remembered, so the same requestId succeeds later when the limit allo | passed |
| idempotency and refund > a repeated requestId returns the same answer as its first call and books nothing | passed |
| idempotency and refund > a repeated requestId returns the stored answer of its first call, not the current usage | passed |
| idempotency and refund > after a refund the requestId counts as new and is evaluated again | passed |
| idempotency and refund > refund returns true and reduces the month used by the amount; a second refund and an unknown re | passed |
| idempotency and refund > the same requestId used by two different tenants is booked independently for each | passed |
| setPlan > lowering a plan below the used amount keeps remaining at 0 and refuses further consumes | passed |
| setPlan > setPlan changes the monthly limit for later consume calls | passed |
| setPlan > setPlan rejects a negative limit and a non-whole limit with RangeError | passed |
| setPlan > setPlan with limit 0 is accepted and a consume of 1 is refused | passed |
| storage and schema > a plan and usage written through one instance are read by another instance on the same database URL | passed |
| storage and schema > init can be called again on an existing database without error | passed |
| unknown tenant > consume throws UnknownTenant for a tenant without a plan | passed |
| unknown tenant > usage throws UnknownTenant for a tenant without a plan | passed |
| usage and top > top lists only tenants with usage above 0 in the month, highest used first | passed |
| usage and top > top orders tied tenants by plain code-unit order of their names | passed |
| usage and top > top returns at most n entries | passed |
| usage and top > usage returns used and remaining for the given month after a consume | passed |
