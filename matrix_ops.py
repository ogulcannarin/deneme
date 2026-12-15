"""Pure-Python matrix operations on list[list[int]] matrices."""


def _check(m: object, name: str) -> None:
    if not isinstance(m, list) or len(m) == 0:
        raise ValueError(name + ' must be a non-empty list of rows')
    width = None
    for row in m:
        if not isinstance(row, list) or len(row) == 0:
            raise ValueError(name + ' rows must be non-empty lists')
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError(name + ' rows must all have the same length')


def transpose(m: list[list[int]]) -> list[list[int]]:
    _check(m, 'm')
    rows = len(m)
    cols = len(m[0])
    return [[m[i][j] for i in range(rows)] for j in range(cols)]


def multiply(a: list[list[int]], b: list[list[int]]) -> list[list[int]]:
    _check(a, 'a')
    _check(b, 'b')
    if len(a[0]) != len(b):
        raise ValueError('column count of a must equal row count of b')
    inner = len(b)
    out_cols = len(b[0])
    out_rows = len(a)
    return [
        [sum(a[i][k] * b[k][j] for k in range(inner)) for j in range(out_cols)]
        for i in range(out_rows)
    ]
