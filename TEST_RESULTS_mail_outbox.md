# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `mail_outbox.test.ts`, the acceptance suite the task owner approved before any code was written (ts0396b2fe2cc2).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL, DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| MailOutbox > a duplicate job for a failed mail is acknowledged without calling send | passed |
| MailOutbox > a duplicate job for a sent mail is acknowledged, send is not called and the mail is unchanged | passed |
| MailOutbox > a failed send below the limit places a new job for the same id behind jobs already waiting | passed |
| MailOutbox > a failing send below the limit keeps status queued and counts attempts | passed |
| MailOutbox > a failure followed by a success leaves the mail sent with attempts 2 | passed |
| MailOutbox > a rejected enqueue stores nothing and sends nothing | passed |
| MailOutbox > a successful send sets status sent and attempts to 1, and send is called once | passed |
| MailOutbox > after a successful job the queue holds no job, and after a failed job it holds exactly one job | passed |
| MailOutbox > close resolves without error | passed |
| MailOutbox > enqueue accepts the shortest matching address x@y.z | passed |
| MailOutbox > enqueue publishes a persistent job whose body is exactly {"id": <id>} | passed |
| MailOutbox > enqueue rejects an address not matching the pattern with RangeError | passed |
| MailOutbox > enqueue resolves with a positive integer id | passed |
| MailOutbox > enqueue stores the mail with status queued and 0 attempts | passed |
| MailOutbox > ids are unique across outboxes sharing one database | passed |
| MailOutbox > ids of consecutive enqueues are distinct and increase | passed |
| MailOutbox > init can be called again on an already initialised database without failing | passed |
| MailOutbox > processNext calls send with the mail as { id, to, subject, body } | passed |
| MailOutbox > processNext does not reject when send fails and resolves with the mail id | passed |
| MailOutbox > processNext resolves null and does not call send when the queue is empty | passed |
| MailOutbox > processNext resolves with the id of the mail of the job it took, in queue order | passed |
| MailOutbox > stats counts a mail still waiting as queued | passed |
| MailOutbox > stats counts queued, sent and failed mails of this outbox only | passed |
| MailOutbox > status returns null for an id that was never stored | passed |
| MailOutbox > the example sequence gives a mail id, then sent with attempts 1, then null | passed |
| MailOutbox > the third failed send sets status failed with attempts 3, and send is called exactly three times | passed |
| MailOutbox > two outboxes on one database with different queue names keep their mails separate | passed |
