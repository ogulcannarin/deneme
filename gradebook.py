"""Grading rules and a gradebook for classroom score tracking."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Category:
    name: str
    weight: int
    drop_lowest: int = 0

    def __post_init__(self) -> None:
        if self.weight < 1:
            raise ValueError('weight must be at least 1')
        if self.drop_lowest < 0:
            raise ValueError('drop_lowest must not be negative')


def category_percent(scores: list[tuple[float, float]], drop_lowest: int) -> float | None:
    """Return the percentage of the kept scores, or None when there are no scores.

    Each score is a (points, out_of) pair. Up to drop_lowest of the lowest
    percentages are dropped, ties dropping the earlier score first, but at
    least one score is always kept.
    """
    if drop_lowest < 0:
        raise ValueError('drop_lowest must not be negative')
    if not scores:
        return None
    for points, out_of in scores:
        if out_of <= 0:
            raise ValueError('out_of must be positive')
        if points < 0:
            raise ValueError('points must not be negative')
    order = sorted(
        range(len(scores)),
        key=lambda index: (scores[index][0] / scores[index][1], index),
    )
    drop_count = min(drop_lowest, len(scores) - 1)
    dropped = set(order[:drop_count])
    kept = [scores[index] for index in range(len(scores)) if index not in dropped]
    total_points = sum(points for points, _ in kept)
    total_out_of = sum(out_of for _, out_of in kept)
    return total_points * 100 / total_out_of


def letter(percent: float) -> str:
    """Map a percentage to a letter grade with inclusive lower bounds."""
    if percent >= 90:
        return 'A'
    if percent >= 80:
        return 'B'
    if percent >= 70:
        return 'C'
    if percent >= 60:
        return 'D'
    return 'F'


class Gradebook:
    """Track scores per student across weighted categories."""

    def __init__(self, categories: list[Category]) -> None:
        if not categories:
            raise ValueError('at least one category is required')
        self._categories: dict[str, Category] = {}
        for category in categories:
            if category.name in self._categories:
                raise ValueError('duplicate category name: ' + category.name)
            self._categories[category.name] = category
        self._scores: dict[tuple[str, str], dict[str, tuple[float, float]]] = {}

    def record(
        self,
        student: str,
        category: str,
        title: str,
        points: float,
        out_of: float,
    ) -> None:
        if category not in self._categories:
            raise KeyError(category)
        if out_of <= 0:
            raise ValueError('out_of must be positive')
        if points < 0:
            raise ValueError('points must not be negative')
        bucket = self._scores.setdefault((student, category), {})
        bucket[title] = (points, out_of)

    def excuse(self, student: str, category: str, title: str) -> None:
        if category not in self._categories:
            raise KeyError(category)
        key = (student, category)
        bucket = self._scores.get(key)
        if bucket is None or title not in bucket:
            raise KeyError(title)
        del bucket[title]
        if not bucket:
            del self._scores[key]

    def final(self, student: str) -> float | None:
        weighted_total = 0.0
        total_weight = 0
        for name, category in self._categories.items():
            bucket = self._scores.get((student, name))
            if not bucket:
                continue
            percent = category_percent(list(bucket.values()), category.drop_lowest)
            if percent is None:
                continue
            weighted_total += percent * category.weight
            total_weight += category.weight
        if total_weight == 0:
            return None
        return round(weighted_total / total_weight, 2)

    def report(self) -> list[tuple[str, float, str]]:
        students = sorted({student for student, _ in self._scores})
        rows: list[tuple[str, float, str]] = []
        for student in students:
            value = self.final(student)
            if value is None:
                continue
            rows.append((student, value, letter(value)))
        rows.sort(key=lambda row: (-row[1], row[0]))
        return rows
