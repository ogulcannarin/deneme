from typing import Optional

UP = 'up'
DOWN = 'down'
_DIRECTIONS = (UP, DOWN)


def _check_int(value: object, name: str) -> int:
    """Return value if it is a non-bool integer, otherwise raise ValueError."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + ' must be an integer')
    return value


def _check_bool(value: object, name: str) -> bool:
    """Return value if it is a bool, otherwise raise ValueError."""
    if not isinstance(value, bool):
        raise ValueError(name + ' must be a bool')
    return value


class _Elevator:
    """State record for a single elevator car."""

    def __init__(self, elevator_id: int, capacity: int) -> None:
        """Create an empty, in-service car at floor 0 with the given id and capacity."""
        self.id: int = elevator_id
        self.capacity: int = capacity
        self.floor: int = 0
        self.occupancy: int = 0
        self.in_service: bool = True
        self.hall_calls: list[tuple[int, str]] = []
        self.cabin_calls: list[int] = []

    def has_room(self) -> bool:
        """Return True when the cabin has spare capacity for one more person."""
        return self.occupancy < self.capacity


class ElevatorGroup:
    '''Dispatches hall calls to a group of elevators in memory.'''

    def __init__(self, floors: int, capacities: list[int]) -> None:
        """Create a group of floors (0..floors-1) with one elevator per capacity entry.

        Raises ValueError when floors < 1, capacities is empty or not a list,
        or any capacity is not an integer >= 1.
        """
        self._floors: int = _check_int(floors, 'floors')
        if self._floors < 1:
            raise ValueError('floors must be at least 1')
        if not isinstance(capacities, (list, tuple)) or len(capacities) == 0:
            raise ValueError('capacities must be a non-empty list')
        self._elevators: list[_Elevator] = []
        for index, capacity in enumerate(capacities):
            cap = _check_int(capacity, 'capacity')
            if cap < 1:
                raise ValueError('capacity must be at least 1')
            self._elevators.append(_Elevator(index, cap))
        self._unassigned: list[tuple[int, str]] = []

    @property
    def floors(self) -> int:
        """Number of floors in the building (valid floors are 0..floors-1)."""
        return self._floors

    def _elevator(self, elevator_id: object) -> _Elevator:
        """Return the elevator with the given id, or raise ValueError if unknown."""
        eid = _check_int(elevator_id, 'elevator_id')
        if eid < 0 or eid >= len(self._elevators):
            raise ValueError('unknown elevator id: ' + str(eid))
        return self._elevators[eid]

    def _check_floor(self, floor: object) -> int:
        """Return the floor as int if it lies in 0..floors-1, otherwise raise ValueError."""
        value = _check_int(floor, 'floor')
        if value < 0 or value >= self._floors:
            raise ValueError('floor out of range: ' + str(value))
        return value

    @staticmethod
    def _check_direction(direction: object) -> str:
        """Return direction if it is 'up' or 'down', otherwise raise ValueError."""
        if not isinstance(direction, str) or direction not in _DIRECTIONS:
            raise ValueError('direction must be up or down')
        return direction

    def _nearest_available(self, floor: int) -> Optional[_Elevator]:
        """Return the in-service elevator with room that is nearest to floor.

        Distance is the absolute floor difference; ties go to the lower id.
        Returns None when no elevator is eligible.
        """
        best: Optional[_Elevator] = None
        best_distance = 0
        for car in self._elevators:
            if not car.in_service or not car.has_room():
                continue
            distance = abs(car.floor - floor)
            if best is None or distance < best_distance:
                best = car
                best_distance = distance
        return best

    def _assign_unassigned(self) -> list[tuple[int, str, int]]:
        """Assign queued pending hall calls in arrival order where possible.

        Returns the (floor, direction, elevator_id) tuples that were assigned.
        """
        assigned: list[tuple[int, str, int]] = []
        remaining: list[tuple[int, str]] = []
        for floor, direction in self._unassigned:
            car = self._nearest_available(floor)
            if car is None:
                remaining.append((floor, direction))
            else:
                car.hall_calls.append((floor, direction))
                assigned.append((floor, direction, car.id))
        self._unassigned = remaining
        return assigned

    def call_hall(self, floor: int, direction: str) -> Optional[int]:
        """Register a hall call and return the id of the elevator that took it.

        Returns None (and keeps the call pending) when no elevator is eligible.
        """
        checked_floor = self._check_floor(floor)
        checked_direction = self._check_direction(direction)
        car = self._nearest_available(checked_floor)
        if car is None:
            self._unassigned.append((checked_floor, checked_direction))
            return None
        car.hall_calls.append((checked_floor, checked_direction))
        return car.id

    def press_cabin(self, elevator_id: int, floor: int) -> None:
        """Record a cabin call (a floor pressed inside the given elevator)."""
        car = self._elevator(elevator_id)
        checked_floor = self._check_floor(floor)
        car.cabin_calls.append(checked_floor)

    def board(self, elevator_id: int, count: int) -> None:
        """Add count people to the cabin.

        Raises ValueError (leaving occupancy unchanged) if capacity would be exceeded.
        """
        car = self._elevator(elevator_id)
        amount = _check_int(count, 'count')
        if amount < 0:
            raise ValueError('count must not be negative')
        if car.occupancy + amount > car.capacity:
            raise ValueError('boarding would exceed capacity of elevator ' + str(car.id))
        car.occupancy += amount

    def alight(self, elevator_id: int, count: int) -> None:
        """Remove count people from the cabin and assign any waiting hall calls.

        Raises ValueError (leaving occupancy unchanged) if count exceeds occupancy.
        """
        car = self._elevator(elevator_id)
        amount = _check_int(count, 'count')
        if amount < 0:
            raise ValueError('count must not be negative')
        if amount > car.occupancy:
            raise ValueError('cannot alight more people than are inside')
        car.occupancy -= amount
        self._assign_unassigned()

    def arrive(self, elevator_id: int, floor: int) -> None:
        """Move the elevator to floor, clearing its cabin and hall calls at that floor."""
        car = self._elevator(elevator_id)
        checked_floor = self._check_floor(floor)
        car.floor = checked_floor
        car.hall_calls = [call for call in car.hall_calls if call[0] != checked_floor]
        car.cabin_calls = [stop for stop in car.cabin_calls if stop != checked_floor]
        self._assign_unassigned()

    def occupancy(self, elevator_id: int) -> int:
        """Return the number of people currently inside the elevator."""
        return self._elevator(elevator_id).occupancy

    def current_floor(self, elevator_id: int) -> int:
        """Return the floor the elevator is currently at."""
        return self._elevator(elevator_id).floor

    def is_in_service(self, elevator_id: int) -> bool:
        """Return True when the elevator is in service."""
        return self._elevator(elevator_id).in_service

    def pending_hall_calls(self, elevator_id: int) -> list[tuple[int, str]]:
        """Return the (floor, direction) hall calls assigned to the elevator, in assignment order."""
        return list(self._elevator(elevator_id).hall_calls)

    def pending_cabin_calls(self, elevator_id: int) -> list[int]:
        """Return the cabin calls pressed inside the elevator, in press order."""
        return list(self._elevator(elevator_id).cabin_calls)

    def unassigned_hall_calls(self) -> list[tuple[int, str]]:
        """Return hall calls that currently have no elevator, in arrival order."""
        return list(self._unassigned)

    def set_out_of_service(self, elevator_id: int, out: bool) -> list[tuple[int, str, int]]:
        """Take an elevator out of service (out=True) or return it (out=False).

        When taking out of service, its hall calls move to other in-service elevators
        and are returned as (floor, direction, new_id). Calls that cannot be placed
        go to the shared pending queue. Cabin calls stay with the car.
        When returning to service, pending calls are re-assigned and returned.
        """
        car = self._elevator(elevator_id)
        flag = _check_bool(out, 'out')
        if not flag:
            if car.in_service:
                return []
            car.in_service = True
            return self._assign_unassigned()
        if not car.in_service:
            return []
        car.in_service = False
        moved: list[tuple[int, str, int]] = []
        for floor, direction in car.hall_calls:
            target = self._nearest_available(floor)
            if target is None:
                self._unassigned.append((floor, direction))
            else:
                target.hall_calls.append((floor, direction))
                moved.append((floor, direction, target.id))
        car.hall_calls = []
        return moved

    def return_to_service(self, elevator_id: int) -> list[tuple[int, str, int]]:
        """Return the elevator to service and assign pending hall calls."""
        return self.set_out_of_service(elevator_id, False)
