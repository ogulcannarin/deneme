from typing import List, Union


def split_bill(total: Union[int, float], people: int) -> List[Union[int, float]]:
    if isinstance(people, bool) or not isinstance(people, int):
        raise ValueError("people must be an integer")
    if people <= 0:
        raise ValueError("people must be positive")
    if isinstance(total, bool) or not isinstance(total, (int, float)):
        raise ValueError("total must be a number")
    if total < 0:
        raise ValueError("total must not be negative")
    share = total / people
    return [share for _ in range(people)]
