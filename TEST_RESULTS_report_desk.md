# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `report_desk.test.ts`, the acceptance suite the task owner approved before any code was written (ts75637e68e25c).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 29 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL, DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| desk lifecycle and types > Params is a string-to-string record accepted by request and passed to build | passed |
| desk lifecycle and types > close resolves without error | passed |
| forget > after forget the report state is null | passed |
| forget > after forget the same request starts fresh with fresh true | passed |
| forget > forget returns true for an existing report and false when called again | passed |
| init > desks with different queue names do not share reports, dedupe or jobs | passed |
| init > init can be repeated on one desk and by another desk on the same queue | passed |
| request > a different kind with the same params creates a separate report with fresh true | passed |
| request > a failed report does not count: the same request then creates a new report with fresh true | passed |
| request > a new request creates a queued report and returns fresh true | passed |
| request > a new request publishes one job whose body is JSON with the report id | passed |
| request > an identical request while the report is done returns its id with fresh false | passed |
| request > an identical request while the report is queued returns its id with fresh false and publishes no job | passed |
| request > five identical requests at the same moment from five desks create one report and one job | passed |
| request > five identical requests at the same moment on one desk create one report and one job | passed |
| request > params given in another key order count as identical | passed |
| request > params with a different value create a separate report with fresh true | passed |
| state > state of a queued report has status queued and result and error null | passed |
| state > state of an unknown id is null | passed |
| work > work discards the job of a forgotten report without calling build | passed |
| work > work on a desk does not take jobs published for a desk with another queue name | passed |
| work > work returns null after all waiting jobs have been processed | passed |
| work > work returns null at once when no job is waiting | passed |
| work > work skips a job whose body is not JSON and processes the next job | passed |
| work > work skips a job whose report id does not exist and processes the next job | passed |
| work > work skips a job whose report is no longer queued without calling build for it | passed |
| work > work stores the build result: state is done with that result and error null | passed |
| work > work stores the message of an error thrown by build: state is failed with that error and result null | passed |
| work > work takes the oldest job first and passes its kind and params to build | passed |
