# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `room_booking.test.ts`, the acceptance suite the task owner approved before any code was written (tsb4d842dafb45).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 48 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| agenda > agenda entries hold id, room, start, end, people and who of the booking | passed |
| agenda > agenda excludes bookings that only touch the period | passed |
| agenda > agenda of an unknown room gives code unknown_room | passed |
| agenda > agenda returns the overlapping bookings of the room ordered by start | passed |
| book > a booking may begin exactly when another ends and end exactly when another begins | passed |
| book > book accepts exactly the seats count of people | passed |
| book > book checks invalid before unknown_room | passed |
| book > book checks too_many_people before overlap | passed |
| book > book gives overlap for the identical period | passed |
| book > book gives overlap when the new period contains an existing booking | passed |
| book > book gives overlap when the new period ends inside an existing booking | passed |
| book > book gives overlap when the new period lies inside an existing booking | passed |
| book > book gives overlap when the new period starts inside an existing booking | passed |
| book > book rejects end before start with code invalid | passed |
| book > book rejects end equal to start with code invalid | passed |
| book > book rejects people 0 with code invalid | passed |
| book > book returns a numeric id, different for each new booking | passed |
| book > book with an unknown room gives code unknown_room | passed |
| book > book with one person more than the seats gives too_many_people | passed |
| book > bookings in different rooms of the same office may use the same period | passed |
| book > invalid is checked before too_many_people | passed |
| book > negative whole-minute times are booked like any others | passed |
| cancel > cancel returns true for an existing booking, false afterwards, and frees its period | passed |
| freeRooms > freeRooms counts a room with exactly enough seats as having enough | passed |
| freeRooms > freeRooms excludes a room whose booking partly overlaps the period | passed |
| freeRooms > freeRooms ignores a booking that ends exactly when the period starts or starts exactly when it ends | passed |
| freeRooms > freeRooms lists only rooms of its own office | passed |
| freeRooms > freeRooms lists rooms with enough seats and no booking, fewest seats first then by name | passed |
| offices and instances > BookingError is an Error carrying the code of the problem | passed |
| offices and instances > BookingProblem covers exactly the four codes the product returns | passed |
| offices and instances > a second instance of the same office sees a booking made through the first | passed |
| offices and instances > close resolves once the instance is closed | passed |
| offices and instances > rooms and bookings of one office are invisible to another office | passed |
| offices and instances > when 8 instances book the same slot at once exactly one succeeds and the others get overlap | passed |
| reschedule > reschedule into another booking gives code overlap and leaves the booking unchanged | passed |
| reschedule > reschedule may move a booking to begin exactly when another ends | passed |
| reschedule > reschedule may overlap the booking own old period | passed |
| reschedule > reschedule moves a booking to the new period | passed |
| reschedule > reschedule of an unknown id returns false | passed |
| reschedule > reschedule with end not after start gives code invalid and leaves the booking unchanged | passed |
| schema and rooms > init creates the tables and can be repeated without losing existing bookings | passed |
| schema and rooms > setRoom accepts exactly 1 seat | passed |
| schema and rooms > setRoom adds a room that can then take a booking | passed |
| schema and rooms > setRoom changes the seats of an existing room | passed |
| schema and rooms > setRoom keeps existing bookings unchanged when the seats change | passed |
| schema and rooms > setRoom rejects -1 seats with code invalid | passed |
| schema and rooms > setRoom rejects 0 seats with code invalid | passed |
| schema and rooms > setRoom rejects 1.5 seats with code invalid | passed |
