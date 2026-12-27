from typing import Dict, Iterable, List, Optional


class Student:
    """A student with an id, preference labels, a smoking flag and a sleep habit."""

    def __init__(self, id: str, preferences: Optional[Iterable[str]], smokes: bool, sleep_habit: str) -> None:
        """Validate and store the student's attributes.

        Raises ValueError for an empty id, a string used as preferences,
        non-string labels, a non-bool smokes flag or an empty sleep habit.
        """
        if not isinstance(id, str) or not id:
            raise ValueError('student id must be a non-empty string')
        if isinstance(preferences, str):
            raise ValueError('preferences must be a collection of labels, not a string')
        label_set = frozenset() if preferences is None else frozenset(preferences)
        if not all(isinstance(label, str) for label in label_set):
            raise ValueError('preference labels must be strings')
        if not isinstance(smokes, bool):
            raise ValueError('smokes must be a bool')
        if not isinstance(sleep_habit, str) or not sleep_habit:
            raise ValueError('sleep_habit must be a non-empty string')
        self.id = id
        self.preferences = label_set
        self.smokes = smokes
        self.sleep_habit = sleep_habit


class _Room:
    """Internal room record holding capacity, preference labels and occupants."""

    def __init__(self, room_id: str, capacity: int, labels: frozenset) -> None:
        """Store the room's id, capacity and labels, starting with no occupants."""
        self.room_id = room_id
        self.capacity = capacity
        self.labels = labels
        self.occupants: Dict[str, Student] = {}


def _is_compatible(room: _Room, student: Student) -> bool:
    """Return True if the student may live in the room.

    An empty room accepts any student. Otherwise every occupant must match
    the student's smoking status and sleep habit exactly.
    """
    # An empty room accepts any student; otherwise every occupant must match
    # the student's smoking status and sleep habit exactly.
    if not room.occupants:
        return True
    return all(
        occupant.smokes == student.smokes and occupant.sleep_habit == student.sleep_habit
        for occupant in room.occupants.values()
    )


class Dormitory:
    """In-memory dormitory placement with hard habit rules and a FIFO waiting list."""

    def __init__(self) -> None:
        """Create an empty dormitory with no rooms, students or waiting students."""
        self._rooms: Dict[str, _Room] = {}
        self._students: Dict[str, Student] = {}
        # student id -> room id, or None while the student is waiting
        self._placement: Dict[str, Optional[str]] = {}
        self._waiting: List[Student] = []

    def add_room(self, room_id: str, capacity: int, labels: Optional[Iterable[str]] = None) -> None:
        """Register a new room with a positive int capacity and optional labels.

        Raises ValueError for an invalid capacity, invalid labels or a duplicate
        room id. Adding a room does not move waiting students: a new room is not
        a freed seat.
        """
        if room_id is None:
            raise ValueError('room id must not be None')
        if type(capacity) is not int or capacity <= 0:
            raise ValueError('capacity must be a positive int')
        if room_id in self._rooms:
            raise ValueError('room already exists: ' + str(room_id))
        if isinstance(labels, str):
            raise ValueError('labels must be a collection of strings, not a string')
        label_set = frozenset() if labels is None else frozenset(labels)
        if not all(isinstance(label, str) for label in label_set):
            raise ValueError('room labels must be strings')
        room = _Room(room_id, capacity, label_set)
        self._rooms[room_id] = room

    def request_placement(self, student: Student) -> Optional[str]:
        """Place a new student in the best compatible room with free space.

        Returns the room id, or None if the student joins the waiting list.
        Raises ValueError for a non-Student argument or a duplicate student id.
        """
        if not isinstance(student, Student):
            raise ValueError('student must be a Student instance')
        if student.id in self._students:
            raise ValueError('student already registered: ' + student.id)
        self._students[student.id] = student
        room = self._best_room(student)
        if room is None:
            self._placement[student.id] = None
            self._waiting.append(student)
            return None
        room.occupants[student.id] = student
        self._placement[student.id] = room.room_id
        return room.room_id

    def room_of(self, student_id: str) -> Optional[str]:
        """Return the student's room id, or None if the student is waiting.

        Raises KeyError for an unknown student.
        """
        if student_id not in self._students:
            raise KeyError('unknown student: ' + str(student_id))
        return self._placement[student_id]

    def remove_student(self, student_id: str) -> Optional[str]:
        """Remove a placed student and fill the freed seat from the waiting list.

        Returns the id of the waiter who entered the room, or None if nobody fits.
        Raises KeyError for an unknown or waiting student.
        """
        if student_id not in self._students:
            raise KeyError('unknown student: ' + str(student_id))
        room_id = self._placement[student_id]
        if room_id is None:
            raise KeyError('student is waiting and not placed in a room: ' + str(student_id))
        room = self._rooms[room_id]
        del room.occupants[student_id]
        del self._placement[student_id]
        del self._students[student_id]
        entrants = self._fill_room(room)
        if entrants:
            return entrants[0]
        return None

    def request_room_change(self, student_id: str, target_room_id: str) -> bool:
        """Grant an immediate room change if the target is compatible and has a free seat.

        Returns True when the change is granted, otherwise False; a refused
        request is not kept pending. Raises KeyError for an unknown student or
        room, and ValueError for a waiting student.
        """
        if student_id not in self._students:
            raise KeyError('unknown student: ' + str(student_id))
        if target_room_id not in self._rooms:
            raise KeyError('unknown room: ' + str(target_room_id))
        current_room_id = self._placement[student_id]
        if current_room_id is None:
            raise ValueError('waiting student cannot change rooms: ' + str(student_id))
        if current_room_id == target_room_id:
            return True
        student = self._students[student_id]
        target = self._rooms[target_room_id]
        # Immediate-only: granted now or refused, never kept pending.
        if len(target.occupants) >= target.capacity or not _is_compatible(target, student):
            return False
        old_room = self._rooms[current_room_id]
        del old_room.occupants[student_id]
        target.occupants[student_id] = student
        self._placement[student_id] = target_room_id
        # The freed seat in the old room goes to the waiting list first.
        self._fill_room(old_room)
        return True

    def _best_room(self, student: Student) -> Optional[_Room]:
        """Return the compatible room with free space and the most shared labels.

        Ties go to the earliest registered room. Returns None if no room fits.
        """
        best: Optional[_Room] = None
        best_score = -1
        for room in self._rooms.values():
            if len(room.occupants) >= room.capacity:
                continue
            if not _is_compatible(room, student):
                continue
            score = len(student.preferences & room.labels)
            # Strictly greater keeps the earliest registered room on ties.
            if score > best_score:
                best = room
                best_score = score
        return best

    def _fill_room(self, room: _Room) -> List[str]:
        """Fill free seats in the room from the waiting list, first come first served.

        Skips incompatible waiters. Returns the ids of the students who entered.
        """
        entrants: List[str] = []
        while len(room.occupants) < room.capacity:
            index = None
            for position, waiter in enumerate(self._waiting):
                if _is_compatible(room, waiter):
                    index = position
                    break
            if index is None:
                break
            waiter = self._waiting.pop(index)
            room.occupants[waiter.id] = waiter
            self._placement[waiter.id] = room.room_id
            entrants.append(waiter.id)
        return entrants
