# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `report_desk.test.ts`, the acceptance suite the task owner approved before any code was written (tsba8bb066a7b6).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 33 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL, DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| close > close resolves once the desk has released its connections | passed |
| forget > forget returns false for an unknown id | passed |
| forget > forget returns false when the report was already forgotten | passed |
| forget > forget returns true for an existing report and the report is then unknown | passed |
| init > init can be repeated on the same desk and by another desk on the same queue | passed |
| init > init creates the desk queue as a durable queue | passed |
| request > a failed report does not count: asking again creates a new report and job | passed |
| request > a new report publishes exactly one job whose body is JSON with its id | passed |
| request > a report created by one desk is readable through another desk on the same queue | passed |
| request > a request after forget starts a fresh report | passed |
| request > an identical repeated request publishes no second job | passed |
| request > an identical request after the report is done returns the same id with fresh false | passed |
| request > an identical request while the report is queued returns the same id with fresh false | passed |
| request > desks with different queue names are independent for requests and work | passed |
| request > five identical requests from five desk instances create one report and one job | passed |
| request > requests with different kinds create separate reports | passed |
| request > requests with different params create separate reports | passed |
| request > the first request creates a queued report and returns fresh true with a numeric id | passed |
| request > the order of the keys in params does not change whether two requests are identical | passed |
| state > state of a failed report has status failed and the error message and no result | passed |
| state > state of a queued report has status queued and no result or error | passed |
| state > state returns null for an unknown id | passed |
| work > a successful build stores its result as done | passed |
| work > a value thrown by build that is not an Error is stored as String(value) | passed |
| work > an error thrown by build stores its message as failed | passed |
| work > work on a queue with no waiting job returns null at once | passed |
| work > work passes the kind and params of the report to build | passed |
| work > work returns null once every job has been processed | passed |
| work > work skips a job for a report that is no longer queued | passed |
| work > work skips a job for a report that was forgotten and processes the next job | passed |
| work > work skips a job for an unknown report id and processes the next job | passed |
| work > work skips a job whose body is not readable and processes the next job | passed |
| work > work takes the oldest job first | passed |
