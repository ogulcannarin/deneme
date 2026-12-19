# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `chat_rooms.test.ts`, the acceptance suite the task owner approved before any code was written (ts36f57010d505).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 23 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| inbox > inbox returns an empty array when nothing waits | passed |
| inbox > inbox returns waiting messages oldest first and removes them | passed |
| membership > a member exists after connect, so a whisper to its name is accepted | passed |
| membership > a member still exists after disconnect, so a whisper to its name is accepted | passed |
| membership > joined rooms stay joined across disconnect and a later connect of the same object | passed |
| membership > joined rooms stay joined when the member reconnects from a new ChatMember object with the same name | passed |
| membership > whisper to a name that never connected rejects with UnknownMember | passed |
| names and texts > member names with dots match only themselves, and a 60-character name works as a whisper target | passed |
| names and texts > message text with any Unicode characters is delivered unchanged | passed |
| names and texts > room names team.*, #general and a.b match only themselves | passed |
| say > a member who joins after a say does not receive that say | passed |
| say > a member who left before a say does not receive it | passed |
| say > a sender who is in the room never gets its own room message back | passed |
| say > join twice is the same as join once: one copy per say | passed |
| say > leave for a room the member is not in does nothing and does not throw | passed |
| say > messages received before leaving a room stay in the inbox | passed |
| say > say delivers the text once to each member joined at sending, with room and from set | passed |
| say > say reaches a joined member who is disconnected, and the message waits in its inbox | passed |
| say > say resolves only after broker confirmation, so a new ChatMember object with the same name sees the message at onc | passed |
| say > say to a room nobody joined resolves without error and delivers nothing | passed |
| say > the sender of a say does not need to be in the room | passed |
| whisper > a member can whisper to itself and receive the whisper | passed |
| whisper > a whisper reaches only the named member, with room null and from set | passed |
