from typing import Any, Dict, List, Mapping, Tuple


def _check_number(label: str, value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(label + " must be a number")
    if value < 0:
        raise ValueError(label + " must not be negative")
    return value


def _check_ingredients(ingredients: Any) -> Dict[str, float]:
    if isinstance(ingredients, Mapping):
        items = list(ingredients.items())
    else:
        try:
            items = list(dict(ingredients).items())
        except (TypeError, ValueError) as exc:
            raise ValueError("ingredients must be a mapping of name to amount") from exc
    result: Dict[str, float] = {}
    for ing_name, amount in items:
        if not isinstance(ing_name, str) or not ing_name.strip():
            raise ValueError("ingredient name must be a non-empty string")
        result[ing_name] = _check_number("ingredient " + ing_name, amount)
    return result


class Dish:
    def __init__(self, name: str, prep_minutes: float, ingredients: Mapping[str, float]) -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("dish name must be a non-empty string")
        self.name: str = name
        self.prep_minutes: float = _check_number("prep_minutes", prep_minutes)
        self.ingredients: Dict[str, float] = _check_ingredients(ingredients)


class Kitchen:
    def __init__(self, dishes: Any, stock: Mapping[str, float]) -> None:
        if isinstance(dishes, Mapping):
            candidates = list(dishes.values())
        else:
            candidates = list(dishes)
        self._dishes: Dict[str, Dish] = {}
        for dish in candidates:
            if not isinstance(dish, Dish):
                raise ValueError("dishes must contain Dish objects")
            if dish.name in self._dishes:
                raise ValueError("duplicate dish name: " + dish.name)
            self._dishes[dish.name] = Dish(dish.name, dish.prep_minutes, dish.ingredients)
        if not isinstance(stock, Mapping):
            raise ValueError("stock must be a mapping of ingredient to amount")
        self._stock: Dict[str, float] = {}
        for ing_name, amount in stock.items():
            if not isinstance(ing_name, str) or not ing_name.strip():
                raise ValueError("ingredient name must be a non-empty string")
            self._stock[ing_name] = _check_number("stock " + ing_name, amount)
        self._orders: List[Tuple[str, str, float]] = []

    @property
    def stock(self) -> Dict[str, float]:
        return dict(self._stock)

    def stock_level(self, ingredient: str) -> float:
        return self._stock.get(ingredient, 0)

    def place_order(self, table: Any, dish_name: str, quantity: int) -> None:
        dish = self._dishes.get(dish_name)
        if dish is None:
            raise ValueError("unknown dish: " + str(dish_name))
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("quantity must be a positive integer")
        needed: Dict[str, float] = {}
        for ing_name, amount in dish.ingredients.items():
            needed[ing_name] = amount * quantity
        for ing_name, need in needed.items():
            available = self._stock.get(ing_name, 0)
            if need > available:
                raise ValueError("not enough " + ing_name + " in stock")
        for ing_name, need in needed.items():
            self._stock[ing_name] = self._stock.get(ing_name, 0) - need
        for _ in range(quantity):
            self._orders.append((table, dish.name, dish.prep_minutes))

    def queue(self) -> List[Tuple[Any, str, float]]:
        return sorted(self._orders, key=lambda order: order[2])

    def menu(self) -> List[str]:
        result: List[str] = []
        for dish_name, dish in self._dishes.items():
            if all(self._stock.get(ing_name, 0) > 0 for ing_name in dish.ingredients):
                result.append(dish_name)
        return result
