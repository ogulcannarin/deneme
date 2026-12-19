from typing import Iterable

MAX_PIECES = 60

Rect = tuple[int, int, int, int]


def _check_rect(rect: object) -> Rect:
    # Validate one (x1, y1, x2, y2) rectangle and return it as a tuple.
    if not isinstance(rect, (tuple, list)) or len(rect) != 4:
        raise ValueError('rectangle must be a 4-element (x1, y1, x2, y2) sequence')
    for value in rect:
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError('rectangle coordinates must be integers')
    x1, y1, x2, y2 = rect
    if x1 >= x2 or y1 >= y2:
        raise ValueError('rectangle requires x1 < x2 and y1 < y2')
    return (x1, y1, x2, y2)


def _check_pieces(pieces: object) -> list[Rect]:
    # Validate the piece list (count limit and every rectangle).
    try:
        items = list(pieces)  # type: ignore[call-overload]
    except TypeError as exc:
        raise ValueError('pieces must be an iterable of rectangles') from exc
    if len(items) > MAX_PIECES:
        raise ValueError('at most %d pieces are allowed' % MAX_PIECES)
    return [_check_rect(item) for item in items]


def _check_room(room: object) -> Rect:
    return _check_rect(room)


def _build_grid(
    rects: Iterable[Rect],
) -> tuple[list[int], list[int], list[list[int]]]:
    # Return sorted boundaries and per-cell overlap counts of compressed cells.
    rect_list = list(rects)
    if not rect_list:
        return [], [], []
    xs = sorted({r[0] for r in rect_list} | {r[2] for r in rect_list})
    ys = sorted({r[1] for r in rect_list} | {r[3] for r in rect_list})
    xi = {value: idx for idx, value in enumerate(xs)}
    yi = {value: idx for idx, value in enumerate(ys)}
    counts = [[0] * (len(ys) - 1) for _ in range(len(xs) - 1)]
    for x1, y1, x2, y2 in rect_list:
        for i in range(xi[x1], xi[x2]):
            column = counts[i]
            for j in range(yi[y1], yi[y2]):
                column[j] += 1
    return xs, ys, counts


def _covered(rects: list[Rect]) -> int:
    # Area of the union of already validated rectangles.
    xs, ys, counts = _build_grid(rects)
    total = 0
    for i, column in enumerate(counts):
        width = xs[i + 1] - xs[i]
        for j, count in enumerate(column):
            if count > 0:
                total += width * (ys[j + 1] - ys[j])
    return total


def covered_area(pieces: list[Rect]) -> int:
    # Area covered by the union of the pieces; overlaps are counted once.
    return _covered(_check_pieces(pieces))


def bare_area(room: Rect, pieces: list[Rect]) -> int:
    # Area of the room not covered by any piece; pieces are clipped to the room.
    rx1, ry1, rx2, ry2 = _check_room(room)
    rects = _check_pieces(pieces)
    room_area = (rx2 - rx1) * (ry2 - ry1)
    clipped: list[Rect] = []
    for x1, y1, x2, y2 in rects:
        cx1 = max(x1, rx1)
        cy1 = max(y1, ry1)
        cx2 = min(x2, rx2)
        cy2 = min(y2, ry2)
        if cx1 < cx2 and cy1 < cy2:
            clipped.append((cx1, cy1, cx2, cy2))
    return room_area - _covered(clipped)


def outline_length(pieces: list[Rect]) -> int:
    # Total boundary length of the union, including the edges of holes.
    rects = _check_pieces(pieces)
    xs, ys, counts = _build_grid(rects)
    nx = len(counts)
    ny = len(ys) - 1 if nx else 0
    total = 0
    for i in range(nx):
        width = xs[i + 1] - xs[i]
        for j in range(ny):
            if counts[i][j] <= 0:
                continue
            height = ys[j + 1] - ys[j]
            if i == 0 or counts[i - 1][j] <= 0:
                total += height
            if i == nx - 1 or counts[i + 1][j] <= 0:
                total += height
            if j == 0 or counts[i][j - 1] <= 0:
                total += width
            if j == ny - 1 or counts[i][j + 1] <= 0:
                total += width
    return total


def deepest(pieces: list[Rect]) -> tuple[int, int]:
    # Return (k, area) where k is the maximum overlap depth and area is the
    # total area of the places covered by exactly k pieces.
    rects = _check_pieces(pieces)
    if not rects:
        return (0, 0)
    xs, ys, counts = _build_grid(rects)
    best = 0
    for column in counts:
        for count in column:
            if count > best:
                best = count
    area = 0
    for i, column in enumerate(counts):
        width = xs[i + 1] - xs[i]
        for j, count in enumerate(column):
            if count == best:
                area += width * (ys[j + 1] - ys[j])
    return (best, area)
