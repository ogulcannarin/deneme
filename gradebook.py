class Gradebook:
    def __init__(self) -> None:
        self._scores: dict[str, list[int]] = {}

    def add_grade(self, student: str, score: int) -> None:
        if not isinstance(student, str) or student == '':
            raise ValueError('student must be a non-empty string')
        if isinstance(score, bool) or not isinstance(score, int):
            raise ValueError('score must be an integer')
        if not 0 <= score <= 100:
            raise ValueError('score must be between 0 and 100 inclusive')
        self._scores.setdefault(student, []).append(score)

    def average(self, student: str) -> float:
        scores = self._scores.get(student)
        if not scores:
            raise KeyError(student)
        return round(sum(scores) / len(scores), 2)

    def letter_grade(self, student: str) -> str:
        value = self.average(student)
        if value >= 90:
            return 'A'
        if value >= 80:
            return 'B'
        if value >= 70:
            return 'C'
        if value >= 60:
            return 'D'
        return 'F'

    def top(self, n: int) -> list[tuple[str, float]]:
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            raise ValueError('n must be an integer >= 1')
        ranked = [(name, self.average(name)) for name in self._scores]
        ranked.sort(key=lambda item: (-item[1], item[0]))
        return ranked[:n]
