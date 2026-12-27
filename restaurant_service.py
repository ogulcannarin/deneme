from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Iterable, Mapping, Union


@dataclass
class Dish:
    name: str
    prep_minutes: int
    ingredients: dict[str, int]


def _normalise_ingredients(ingredients: Union[Mapping[str, int], Iterable[str]]) -> dict[str, int]:
    if isinstance(ingredients, str):
        raise ValueError('ingredients must be a mapping or a list of names')
    result: dict[str, int] = {}
    if isinstance(ingredients, Mapping):
        for ing, amount in ingredients.items():
            if not isinstance(ing, str) or not ing:
                raise ValueError('ingredient name must be a non-empty string')
            if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
                raise ValueError('ingredient amount must be a non-negative int')
            result[ing] = amount
        return result
    for ing in ingredients:
        if not isinstance(ing, str) or not ing:
            raise ValueError('ingredient name must be a non-empty string')
        result[ing] = 0
    return result


class Menu:
    def __init__(self) -> None:
        self._dishes: dict[str, Dish] = {}

    def add_dish(
        self,
        name: str,
        prep_minutes: int,
        ingredients: Union[Mapping[str, int], Iterable[str]],
    ) -> None:
        if not isinstance(name, str) or not name:
            raise ValueError('dish name must be a non-empty string')
        if name in self._dishes:
            raise ValueError(f'dish {name!r} is already on the menu')
        if isinstance(prep_minutes, bool) or not isinstance(prep_minutes, int) or prep_minutes < 0:
            raise ValueError('prep_minutes must be a non-negative int')
        self._dishes[name] = Dish(name, prep_minutes, _normalise_ingredients(ingredients))

    def names(self) -> list[str]:
        return list(self._dishes)

    def has_dish(self, name: str) -> bool:
        return name in self._dishes

    def get(self, name: str) -> Dish:
        try:
            return self._dishes[name]
        except KeyError:
            raise KeyError(f'unknown dish {name!r}') from None

    def remove_out_of_stock(self, stock: Mapping[str, int]) -> list[str]:
        removed: list[str] = []
        kept: dict[str, Dish] = {}
        for name, dish in self._dishes.items():
            if any(stock.get(ing, 0) <= 0 for ing in dish.ingredients):
                removed.append(name)
            else:
                kept[name] = dish
        self._dishes = kept
        return removed


class Kitchen:
    def __init__(self, menu: Menu, stock: dict[str, int]) -> None:
        self.menu = menu
        self.stock = stock
        self._queue: list[tuple[str, str, int]] = []

    def submit(self, table: str, dish: str) -> None:
        item = self.menu.get(dish)
        for ing, amount in item.ingredients.items():
            self.stock[ing] = max(0, self.stock.get(ing, 0) - amount)
        self._queue.append((table, dish, item.prep_minutes))

    def forward_queue(self) -> list[tuple[str, str, int]]:
        return sorted(self._queue, key=lambda entry: entry[2])


def _cents_to_decimal(cents: int) -> Decimal:
    return Decimal(cents).scaleb(-2).quantize(Decimal('0.01'))


def split_bill(total: Union[Decimal, float, int, str], people: int) -> list[Decimal]:
    if isinstance(people, bool) or not isinstance(people, int) or people < 1:
        raise ValueError('people must be a positive int')
    try:
        amount = Decimal(str(total))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError('total must be a number') from exc
    if not amount.is_finite() or amount < 0:
        raise ValueError('total must be a finite non-negative amount')
    cents = int((amount * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    base, remainder = divmod(cents, people)
    return [_cents_to_decimal(base + 1 if i < remainder else base) for i in range(people)]
