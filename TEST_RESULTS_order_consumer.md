# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `order_consumer.test.ts`, the acceptance suite the task owner approved before any code was written (tsaf7c552fa264).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 12 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL, DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| order consumer > a message whose handling fails once is not lost: the order still ends with status processed | passed |
| order consumer > an order.created message delivered again after its order was processed does not process the order a sec | passed |
| order consumer > the consumer sets the status of the order referenced by an order.created event to processed | passed |
| order consumer > when handling fails the message is delivered again, and the order ends with status processed after the  | passed |
| order event publishing > an order.created event published before any consumer runs is still received and marks the order | passed |
| order repository > an order saved by one repository instance is found by findById on another instance of the same databa | passed |
| order repository > findById returns undefined for an id that was never saved | passed |
| order repository > markProcessed returns false for an id that was never saved | passed |
| order repository > markProcessed returns true for a saved order and afterwards findById shows status processed | passed |
| order repository > save returns an order with a numeric id, status created and the given customer and items | passed |
| order service > createOrder returns an order with an id and status created, and stores it with status created when no co | passed |
| order service > createOrder saves the order before publishing its event, and publishes the id of the saved order | passed |
