"""Progressive income tax calculation from user-supplied brackets."""

from numbers import Real
from typing import Any, Dict, List, Sequence, Tuple


def _check_real(value: Any, name: str) -> Any:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(name + ' must be a real number')
    return value


def _normalize_brackets(brackets: Any) -> List[Tuple[Any, Any]]:
    if isinstance(brackets, (str, bytes)):
        raise ValueError('brackets must be a sequence of (limit, percent) pairs')
    try:
        items = list(brackets)
    except TypeError as exc:
        raise ValueError('brackets must be a sequence of (limit, percent) pairs') from exc
    if not items:
        raise ValueError('brackets must not be empty')

    normalized: List[Tuple[Any, Any]] = []
    previous_limit: Any = 0
    for index, item in enumerate(items):
        try:
            limit, percent = item
        except (TypeError, ValueError) as exc:
            raise ValueError('bracket ' + str(index) + ' must be a (limit, percent) pair') from exc
        _check_real(limit, 'bracket limit')
        _check_real(percent, 'bracket percent')
        if limit <= 0:
            raise ValueError('bracket limits must be positive')
        if index > 0 and limit <= previous_limit:
            raise ValueError('bracket limits must be strictly increasing')
        if percent < 0:
            raise ValueError('bracket percents must not be negative')
        normalized.append((limit, percent))
        previous_limit = limit
    return normalized


def income_tax(brackets: Sequence[Tuple[Any, Any]], income: Any) -> Dict[str, Any]:
    """Compute progressive tax.

    brackets: sequence of (upper_limit, percent) with strictly increasing limits.
    Income above the last limit is taxed at the last bracket's percent.
    Returns a dict with 'total_tax', 'bracket_taxes' and 'take_home'.
    """
    normalized = _normalize_brackets(brackets)
    _check_real(income, 'income')
    if income < 0:
        raise ValueError('income must not be negative')

    bracket_taxes: List[Any] = []
    previous_limit: Any = 0
    last_index = len(normalized) - 1
    for index, (limit, percent) in enumerate(normalized):
        if index == last_index:
            taxable = max(0, income - previous_limit)
        else:
            taxable = max(0, min(income, limit) - previous_limit)
        bracket_taxes.append(taxable * percent / 100)
        previous_limit = limit

    total_tax = sum(bracket_taxes)
    take_home = income - total_tax
    return {
        'total_tax': total_tax,
        'bracket_taxes': bracket_taxes,
        'take_home': take_home,
    }
