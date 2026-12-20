# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `chat_rooms.test.ts`, the acceptance suite the task owner approved before any code was written (ts2832814369d3).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| inbox > Unicode text is delivered unchanged | passed |
| inbox > inbox returns [] at once when nothing waits | passed |
| inbox > inbox returns messages oldest first and empties the inbox | passed |
| inbox > messages from several senders come in the order the broker confirmed them | passed |
| membership > a member name of exactly 60 characters connects and receives a whisper | passed |
| membership > a member that connected stays a member after disconnect: whisper to it still resolves and the message waits | passed |
| membership > connect creates the member, so another member can whisper to it and it reads the message | passed |
| membership > whisper to a name that has never connected rejects with UnknownMember | passed |
| membership > whisper to yourself arrives in your own inbox with room null | passed |
| rooms > a joined member receives a message said in the room, with room, from and text | passed |
| rooms > a joined member who is disconnected gets the message in its inbox after reconnecting | passed |
| rooms > a member who has not joined the room does not receive its messages | passed |
| rooms > a member who joins after a say does not receive that message | passed |
| rooms > a member who leaves the room receives no later messages of it | passed |
| rooms > a room name of exactly 60 characters delivers messages | passed |
| rooms > a sender who is joined never receives their own room message back | passed |
| rooms > each joined member receives the text exactly once | passed |
| rooms > join twice gives one copy of each later message | passed |
| rooms > joined rooms stay joined across disconnect and a later connect from a different object with the same name | passed |
| rooms > leave for a room not joined does nothing and does not fail | passed |
| rooms > messages received before leave stay in the inbox | passed |
| rooms > room name team.* receives only messages said to team.* and not to team.x | passed |
| rooms > room names #general and a.b match only themselves | passed |
| rooms > say to a room nobody joined completes without error and the message is not kept for a later joiner | passed |
| rooms > the sender does not need to be in the room; joined members still receive it | passed |
| whisper > whisper reaches only the named member with room null; others and the sender get nothing | passed |
| whisper > whisper resolves only after the broker has the message: a new reader connected right after sees it | passed |
