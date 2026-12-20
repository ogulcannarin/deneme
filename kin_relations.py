from collections import deque


class KinError(ValueError):
    '''Raised for every invalid operation on a KinTree.'''


class KinTree:
    '''Family tree where each person has at most two parents.'''

    def __init__(self) -> None:
        self._parents: dict[str, list[str]] = {}

    @staticmethod
    def _check_name_format(name: object) -> str:
        if not isinstance(name, str) or name == '':
            raise KinError('name must be a non-empty string')
        return name

    def _check_known(self, name: object) -> str:
        valid = self._check_name_format(name)
        if valid not in self._parents:
            raise KinError(f'unknown person: {valid}')
        return valid

    def _reach(self, name: str) -> dict[str, int]:
        '''Shortest generation distance from name to itself and every ancestor.'''
        dist: dict[str, int] = {name: 0}
        queue: deque[str] = deque([name])
        while queue:
            current = queue.popleft()
            next_dist = dist[current] + 1
            for parent in self._parents[current]:
                if parent not in dist:
                    dist[parent] = next_dist
                    queue.append(parent)
        return dist

    def add(self, name: str) -> None:
        valid = self._check_name_format(name)
        if valid in self._parents:
            raise KinError(f'person already exists: {valid}')
        self._parents[valid] = []

    def link(self, child: str, parent: str) -> None:
        child_name = self._check_known(child)
        parent_name = self._check_known(parent)
        parents = self._parents[child_name]
        if parent_name in parents:
            raise KinError('duplicate parent-child link')
        if len(parents) >= 2:
            raise KinError('child already has two parents')
        if child_name in self._reach(parent_name):
            raise KinError('link would make a person their own ancestor')
        parents.append(parent_name)

    def ancestors(self, name: str) -> dict[str, int]:
        person = self._check_known(name)
        reach = self._reach(person)
        return {key: value for key, value in reach.items() if key != person}

    def siblings(self, name: str) -> list[str]:
        person = self._check_known(name)
        mine = set(self._parents[person])
        if not mine:
            return []
        result = [
            other
            for other, other_parents in self._parents.items()
            if other != person and mine.intersection(other_parents)
        ]
        return sorted(result)

    def degree(self, a: str, b: str) -> tuple[int, int] | None:
        name_a = self._check_known(a)
        name_b = self._check_known(b)
        dist_a = self._reach(name_a)
        dist_b = self._reach(name_b)
        best: tuple[int, int] | None = None
        best_key: tuple[int, int] | None = None
        for common, steps_a in dist_a.items():
            steps_b = dist_b.get(common)
            if steps_b is None:
                continue
            key = (steps_a + steps_b, steps_a)
            if best_key is None or key < best_key:
                best_key = key
                best = (steps_a, steps_b)
        return best

    def relation(self, a: str, b: str) -> str:
        result = self.degree(a, b)
        if result is None:
            return 'unrelated'
        x, y = result
        if x == 0 and y == 0:
            return 'same'
        if x == 0:
            return 'ancestor'
        if y == 0:
            return 'descendant'
        if x == 1 and y == 1:
            return 'sibling'
        if x == 1:
            return 'aunt_uncle'
        if y == 1:
            return 'niece_nephew'
        return 'cousin'
