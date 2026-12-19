from flight_legs import Leg


class Board:
    def __init__(self) -> None:
        self._legs: dict[str, Leg] = {}

    def add(self, leg: Leg) -> None:
        if leg.number in self._legs:
            raise ValueError(f'duplicate flight number: {leg.number}')
        self._legs[leg.number] = leg

    def cancel(self, number: str) -> Leg:
        if number not in self._legs:
            raise KeyError(number)
        return self._legs.pop(number)

    def departures(self, airport: str, after: int = 0) -> list[Leg]:
        found = [
            leg
            for leg in self._legs.values()
            if leg.origin == airport and leg.depart >= after
        ]
        found.sort(key=lambda leg: (leg.depart, leg.number))
        return found
