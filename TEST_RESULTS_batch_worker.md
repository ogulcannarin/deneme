# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `batch_worker.test.ts`, the acceptance suite the task owner approved before any code was written (ts1d016b9e84ee).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 26 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| constructor > a batchSize that is not a whole number, such as 1.5, is rejected with RangeError | passed |
| constructor > batchSize 0 is rejected with RangeError | passed |
| constructor > batchSize 1 and batchSize 500 are both accepted and hand over a single added record | passed |
| constructor > batchSize 501 is rejected with RangeError | passed |
| drain > drain counts the refused records of each batch as bad | passed |
| drain > drain hands over every record and reports the handler calls, the records handed over and the bad records | passed |
| drain > drain on an empty queue reports 0 batches, 0 handled and 0 bad | passed |
| drain > drain rejects with RangeError when the handler returns an index not in the batch | passed |
| drain > drain rejects with the handler own error when the handler rejects, and the batch stays in queue | passed |
| init and add > a text message another program put into queue is handed to the handler as a record | passed |
| init and add > add puts the record text into queue | passed |
| init and add > init creates the queues queue and queue plus .bad, both empty | passed |
| next > a handler returning an empty array finishes every record of the batch | passed |
| next > a handler returning nothing finishes every record of the batch | passed |
| next > a negative index makes next reject with RangeError and requeues the whole batch | passed |
| next > an index equal to the batch length makes next reject with RangeError and requeues the whole batch in original ord | passed |
| next > every index the handler returns is moved to queue plus .bad in batch order and the other records are finished | passed |
| next > indices returned by the handler are counted from 0, so index 0 moves the first record to queue plus .bad | passed |
| next > next hands over at most batchSize records, the oldest first, and leaves the rest queued | passed |
| next > next hands over fewer records than batchSize when fewer are waiting, without waiting for more | passed |
| next > next on an empty queue returns 0 and does not call the handler | passed |
| next > next returns the number of records it handed over | passed |
| next > records of a batch whose handler is still running when close is called become available again | passed |
| next > when the handler rejects, next rejects with the same error and the whole batch is requeued in original order ahea | passed |
| takeBad > takeBad on an empty bad queue returns an empty array | passed |
| takeBad > takeBad returns the texts of queue plus .bad oldest first and removes them | passed |
