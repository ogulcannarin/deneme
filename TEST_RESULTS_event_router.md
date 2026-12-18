# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `event_router.test.ts`, the acceptance suite the task owner approved before any code was written (tse231b0580e19).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| EventBus > a message matching two queues is delivered to both, and publish resolves true | passed |
| EventBus > a message published by one EventBus is received by a subscription made through another on the same exchange | passed |
| EventBus > close resolves to undefined after closing the channel and connection | passed |
| EventBus > example: subscribe billing with order.* and refund.#, then publish order.created and user.deleted | passed |
| EventBus > init and subscribe: a message published after init reaches the subscribed queue | passed |
| EventBus > payload is sent as JSON and pulled back equal: nested objects, arrays, strings and numbers | passed |
| EventBus > publish resolves false when no binding matches the routing key | passed |
| EventBus > publish resolves true when the message reached at least one queue | passed |
| EventBus > pull does not return a message already pulled | passed |
| EventBus > pull returns an empty array when the queue has no waiting messages | passed |
| EventBus > pull returns messages in arrival order | passed |
| EventBus > pull takes at most max messages and leaves the rest in the queue | passed |
| EventBus > pull with max equal to the number of waiting messages returns all of them | passed |
| EventBus > subscribe binds each pattern: each pattern routes its own messages to the queue | passed |
| topicMatches > # alone matches any routing key | passed |
| topicMatches > # in the middle matches zero words: a.#.c matches a.c | passed |
| topicMatches > # matches several words: order.# matches order.a.b | passed |
| topicMatches > # matches zero words: order.# matches order | passed |
| topicMatches > * does not match two words: order.* does not match order.created.eu | passed |
| topicMatches > * does not match zero words: order.* does not match order | passed |
| topicMatches > * in the middle matches exactly one word: a.*.c matches a.b.c but not a.c | passed |
| topicMatches > * matches exactly one word: order.* matches order.created | passed |
| topicMatches > a pattern with more words than the routing key does not match: a.b does not match a | passed |
| topicMatches > leading #: #.eu matches a.b.eu and does not match eu.x | passed |
| topicMatches > leading #: #.eu matches eu | passed |
| topicMatches > literal words must match exactly: order.created does not match order.deleted | passed |
| topicMatches > returns a boolean synchronously without any broker connection | passed |
