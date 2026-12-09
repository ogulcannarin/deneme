'''Route planner library: undirected weighted roads, shortest routes and reachability queries.'''

import heapq
import itertools
import math
from typing import Dict, List, Optional, Tuple, Union

Number = Union[int, float]


class RoutePlanner:
    '''Stores undirected weighted roads between cities and answers route queries.

    Distances must be finite real numbers greater than 0. Booleans are rejected.
    Cities remain known to the planner even after all of their roads are closed.
    '''

    def __init__(self) -> None:
        '''Create an empty planner with no cities and no roads.'''
        self._adjacency: Dict[str, Dict[str, Number]] = {}

    @staticmethod
    def _validate_city(city: object) -> str:
        '''Ensure a city name is a non-empty string.

        Raises:
            TypeError: if the name is not a string.
            ValueError: if the name is empty.
        '''
        if not isinstance(city, str):
            raise TypeError('city name must be a string')
        if not city:
            raise ValueError('city name must not be empty')
        return city

    @staticmethod
    def _validate_distance(distance: object) -> Number:
        '''Ensure a distance is a finite real number strictly greater than 0.

        Raises:
            ValueError: for non-numeric values, booleans, NaN, infinity, zero or negatives.
        '''
        if isinstance(distance, bool) or not isinstance(distance, (int, float)):
            raise ValueError('distance must be a real number')
        if not math.isfinite(distance):
            raise ValueError('distance must be finite')
        if distance <= 0:
            raise ValueError('distance must be greater than 0')
        return distance

    def add_road(self, city_a: str, city_b: str, distance: Number) -> None:
        '''Add an undirected road between two different cities.

        If a road between the cities already exists, its distance is replaced.

        Raises:
            TypeError: if a city name is not a string.
            ValueError: if a city name is empty, the cities are equal, or the
                distance is not a finite number greater than 0.
        '''
        a = self._validate_city(city_a)
        b = self._validate_city(city_b)
        d = self._validate_distance(distance)
        if a == b:
            raise ValueError('a road must connect two different cities')
        self._adjacency.setdefault(a, {})[b] = d
        self._adjacency.setdefault(b, {})[a] = d

    def close_road(self, city_a: str, city_b: str) -> None:
        '''Close the road between two cities in both directions.

        Later route calculations ignore the closed road. If no such road exists,
        the call does nothing.
        '''
        neighbors_a = self._adjacency.get(city_a)
        if neighbors_a is not None and city_b in neighbors_a:
            del neighbors_a[city_b]
        neighbors_b = self._adjacency.get(city_b)
        if neighbors_b is not None and city_a in neighbors_b:
            del neighbors_b[city_a]

    def _search(self, origin: str) -> Tuple[Dict[str, Number], Dict[str, str]]:
        '''Run Dijkstra's algorithm from origin over open roads.

        Returns:
            A tuple (distances, previous) where distances maps each reachable
            city to its shortest total distance and previous maps each city to
            its predecessor on that shortest path.
        '''
        distances: Dict[str, Number] = {origin: 0}
        previous: Dict[str, str] = {}
        settled = set()
        counter = itertools.count()
        heap: List[Tuple[Number, int, str]] = [(0, next(counter), origin)]
        while heap:
            current_dist, _, city = heapq.heappop(heap)
            if city in settled:
                continue
            settled.add(city)
            for neighbor, weight in self._adjacency.get(city, {}).items():
                candidate = current_dist + weight
                if neighbor not in distances or candidate < distances[neighbor]:
                    distances[neighbor] = candidate
                    previous[neighbor] = city
                    heapq.heappush(heap, (candidate, next(counter), neighbor))
        return distances, previous

    def shortest_route(self, start: str, end: str) -> Optional[Tuple[List[str], Number]]:
        '''Return the shortest route between two cities by total distance.

        Returns:
            (list_of_cities, total_distance), where the list starts with start and
            ends with end, or None if no open route exists.

        Raises:
            KeyError: if start or end is an unknown city.
        '''
        if start not in self._adjacency:
            raise KeyError(start)
        if end not in self._adjacency:
            raise KeyError(end)
        distances, previous = self._search(start)
        if end not in distances:
            return None
        path: List[str] = [end]
        while path[-1] != start:
            path.append(previous[path[-1]])
        path.reverse()
        return path, distances[end]

    def reachable_within(self, city: str, max_distance: Number) -> List[str]:
        '''List cities whose shortest total distance from city is <= max_distance.

        The origin city is excluded. Closed roads are ignored. The comparison is
        inclusive and is done on the exact sums of the stored distances.

        Returns:
            City names sorted alphabetically.

        Raises:
            KeyError: if city is an unknown city.
            ValueError: if max_distance is a boolean, NaN or non-numeric.
        '''
        if city not in self._adjacency:
            raise KeyError(city)
        if isinstance(max_distance, bool) or not isinstance(max_distance, (int, float)):
            raise ValueError('max_distance must be a real number')
        if math.isnan(max_distance):
            raise ValueError('max_distance must not be NaN')
        distances, _ = self._search(city)
        return sorted(
            name
            for name, total in distances.items()
            if name != city and total <= max_distance
        )
