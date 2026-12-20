# Lift control

A standard-library Python controller for a lift model.

## Usage

from lift_control import Lift

lift = Lift(5)
lift.call(2, 'down')
lift.press(5)
lift.run()

The run() call returns the floors at which the door opened, in order. For the example above it returns [5, 2].

## API

- Lift(floors, start=0): floors must be at least 2 and start must lie within 0..floors-1.
- press(floor): registers a cabin request.
- call(floor, direction): registers a hall call with direction 'up' or 'down'.
- pending(): sorted, duplicate-free list of floors with any request; it does not change state.
- step(): performs one action and returns 'open', 'up', 'down' or 'idle'.
- run(): repeats step() until 'idle' and returns the list of floors where the door opened.
- Attributes floor and direction describe the current floor and travel direction (None when stopped).
