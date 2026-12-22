import random
from typing import Optional


def split_into_groups(
    names: list[str],
    group_count: int,
    rng: Optional[random.Random] = None,
) -> list[list[str]]:
    """Randomly split names into group_count groups whose sizes differ by at most one."""
    if group_count < 1:
        raise ValueError("group_count must be at least 1")

    generator = rng if rng is not None else random.Random()
    shuffled = list(names)
    generator.shuffle(shuffled)

    groups: list[list[str]] = [[] for _ in range(group_count)]
    for position, name in enumerate(shuffled):
        groups[position % group_count].append(name)
    return groups
