import os
import struct
import zlib
from typing import Optional, Sequence, Union

_PNG_SIGNATURE = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))
_CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
_VALID_DEPTHS = {
    0: (1, 2, 4, 8, 16),
    2: (8, 16),
    3: (1, 2, 4, 8),
    4: (8, 16),
    6: (8, 16),
}
_ADAM7_PASSES = (
    (0, 0, 8, 8),
    (4, 0, 8, 8),
    (0, 4, 4, 8),
    (2, 0, 4, 4),
    (0, 2, 2, 4),
    (1, 0, 2, 2),
    (0, 1, 1, 2),
)
_MAX_PIXELS = 4000000
_MAX_CLUSTERS = 50
_VALID_SYMBOL_SIZES = frozenset(range(21, 178, 4))
_PATTERN_RATIO = (1, 1, 3, 1, 1)


def _parse_chunks(data: bytes) -> list[tuple[bytes, bytes]]:
    if len(data) < len(_PNG_SIGNATURE) or data[:8] != _PNG_SIGNATURE:
        raise ValueError('input is not a PNG image')
    chunks: list[tuple[bytes, bytes]] = []
    pos = len(_PNG_SIGNATURE)
    while True:
        if pos + 8 > len(data):
            raise ValueError('truncated PNG chunk header')
        (length,) = struct.unpack('>I', data[pos:pos + 4])
        name = data[pos + 4:pos + 8]
        body_end = pos + 8 + length
        if body_end + 4 > len(data):
            raise ValueError('truncated PNG chunk')
        body = data[pos + 8:body_end]
        (crc,) = struct.unpack('>I', data[body_end:body_end + 4])
        if zlib.crc32(name + body) != crc:
            raise ValueError('PNG chunk CRC mismatch')
        chunks.append((name, body))
        pos = body_end + 4
        if name == b'IEND':
            return chunks


def _inflate_bounded(compressed: bytes, expected: int) -> bytes:
    decoder = zlib.decompressobj()
    out = bytearray()
    pending = compressed
    while True:
        room = expected + 1 - len(out)
        piece = decoder.decompress(pending, room)
        out += piece
        if len(out) > expected:
            raise ValueError('image data larger than expected')
        if decoder.eof:
            break
        pending = decoder.unconsumed_tail
        if not piece and not pending:
            raise ValueError('truncated image data')
    if len(out) != expected:
        raise ValueError('image data size mismatch')
    return bytes(out)


def _unfilter(raw: bytes, start: int, nrows: int, row_bytes: int, bpp: int) -> list[bytearray]:
    rows: list[bytearray] = []
    prev = bytearray(row_bytes)
    pos = start
    for _ in range(nrows):
        ftype = raw[pos]
        if ftype > 4:
            raise ValueError('invalid PNG filter type')
        line = bytearray(raw[pos + 1:pos + 1 + row_bytes])
        pos += 1 + row_bytes
        if ftype == 1:
            for i in range(bpp, row_bytes):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(row_bytes):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(row_bytes):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(row_bytes):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa = abs(p - a)
                pb = abs(p - b)
                pc = abs(p - c)
                if pa <= pb and pa <= pc:
                    predictor = a
                elif pb <= pc:
                    predictor = b
                else:
                    predictor = c
                line[i] = (line[i] + predictor) & 0xFF
        rows.append(line)
        prev = line
    return rows


def _row_samples(row: bytearray, count: int, depth: int) -> list[int]:
    if depth == 8:
        return list(row[:count])
    if depth == 16:
        return [(row[2 * i] << 8) | row[2 * i + 1] for i in range(count)]
    per_byte = 8 // depth
    mask = (1 << depth) - 1
    values: list[int] = []
    for i in range(count):
        shift = 8 - depth * (i % per_byte + 1)
        values.append((row[i // per_byte] >> shift) & mask)
    return values


def _luma_dark(r: int, g: int, b: int, maxv: int) -> int:
    return 1 if 2 * (299 * r + 587 * g + 114 * b) < 1000 * maxv else 0


def _row_dark(
    samples: Sequence[int],
    pw: int,
    ctype: int,
    depth: int,
    palette: list[tuple[int, int, int]],
    alpha: list[int],
    key_gray: Optional[int],
    key_rgb: Optional[tuple[int, int, int]],
) -> list[int]:
    out = [0] * pw
    maxv = (1 << depth) - 1
    if ctype == 0:
        for x in range(pw):
            v = samples[x]
            if key_gray is not None and v == key_gray:
                continue
            out[x] = 1 if 2 * v < maxv else 0
    elif ctype == 2:
        for x in range(pw):
            r = samples[3 * x]
            g = samples[3 * x + 1]
            b = samples[3 * x + 2]
            if key_rgb is not None and (r, g, b) == key_rgb:
                continue
            out[x] = _luma_dark(r, g, b, maxv)
    elif ctype == 3:
        for x in range(pw):
            idx = samples[x]
            if idx >= len(palette):
                raise ValueError('palette index out of range')
            a = alpha[idx] if idx < len(alpha) else 255
            if a == 0:
                continue
            r, g, b = palette[idx]
            out[x] = _luma_dark(r, g, b, 255)
    elif ctype == 4:
        for x in range(pw):
            v = samples[2 * x]
            a = samples[2 * x + 1]
            if a == 0:
                continue
            out[x] = 1 if 2 * v < maxv else 0
    else:
        for x in range(pw):
            r = samples[4 * x]
            g = samples[4 * x + 1]
            b = samples[4 * x + 2]
            a = samples[4 * x + 3]
            if a == 0:
                continue
            out[x] = _luma_dark(r, g, b, maxv)
    return out


def _decode_dark_grid(data: bytes) -> list[list[int]]:
    chunks = _parse_chunks(data)
    if not chunks or chunks[0][0] != b'IHDR' or len(chunks[0][1]) != 13:
        raise ValueError('missing or malformed IHDR chunk')
    width, height, depth, ctype, comp, filt, interlace = struct.unpack('>IIBBBBB', chunks[0][1])
    if width == 0 or height == 0 or width * height > _MAX_PIXELS:
        raise ValueError('image dimensions out of range')
    if ctype not in _CHANNELS or depth not in _VALID_DEPTHS[ctype]:
        raise ValueError('unsupported colour type or bit depth')
    if comp != 0 or filt != 0 or interlace > 1:
        raise ValueError('unsupported PNG compression, filter or interlace method')

    palette: list[tuple[int, int, int]] = []
    trns: Optional[bytes] = None
    idat_parts: list[bytes] = []
    for name, body in chunks[1:]:
        if name == b'PLTE':
            if len(body) == 0 or len(body) % 3 != 0 or len(body) // 3 > 256:
                raise ValueError('malformed PLTE chunk')
            palette = [(body[i], body[i + 1], body[i + 2]) for i in range(0, len(body), 3)]
        elif name == b'tRNS':
            trns = body
        elif name == b'IDAT':
            idat_parts.append(body)
    if ctype == 3 and not palette:
        raise ValueError('palette image without PLTE chunk')
    if not idat_parts:
        raise ValueError('PNG has no image data')

    alpha: list[int] = []
    key_gray: Optional[int] = None
    key_rgb: Optional[tuple[int, int, int]] = None
    if trns is not None:
        if ctype == 3:
            if len(trns) > len(palette):
                raise ValueError('tRNS longer than palette')
            alpha = list(trns)
        elif ctype == 0:
            if len(trns) != 2:
                raise ValueError('malformed tRNS chunk')
            key_gray = int.from_bytes(trns, 'big')
        elif ctype == 2:
            if len(trns) != 6:
                raise ValueError('malformed tRNS chunk')
            key_rgb = (
                int.from_bytes(trns[0:2], 'big'),
                int.from_bytes(trns[2:4], 'big'),
                int.from_bytes(trns[4:6], 'big'),
            )

    channels = _CHANNELS[ctype]
    bits_per_pixel = channels * depth
    bpp = max(1, bits_per_pixel // 8)
    passes = _ADAM7_PASSES if interlace == 1 else ((0, 0, 1, 1),)
    layout: list[tuple[int, int, int, int, int, int, int]] = []
    expected = 0
    for x0, y0, dx, dy in passes:
        pw = (width - x0 + dx - 1) // dx if width > x0 else 0
        ph = (height - y0 + dy - 1) // dy if height > y0 else 0
        if pw == 0 or ph == 0:
            continue
        row_bytes = (pw * bits_per_pixel + 7) // 8
        expected += ph * (1 + row_bytes)
        layout.append((x0, y0, dx, dy, pw, ph, row_bytes))

    raw = _inflate_bounded(b''.join(idat_parts), expected)
    grid = [[0] * width for _ in range(height)]
    pos = 0
    for x0, y0, dx, dy, pw, ph, row_bytes in layout:
        rows = _unfilter(raw, pos, ph, row_bytes, bpp)
        pos += ph * (1 + row_bytes)
        for j, row in enumerate(rows):
            samples = _row_samples(row, pw * channels, depth)
            dark = _row_dark(samples, pw, ctype, depth, palette, alpha, key_gray, key_rgb)
            target = grid[y0 + j * dy]
            for i in range(pw):
                target[x0 + i * dx] = dark[i]
    return grid


def _runs(line: Sequence[int]) -> list[tuple[int, int, int]]:
    runs: list[tuple[int, int, int]] = []
    if not line:
        return runs
    value = line[0]
    start = 0
    for i in range(1, len(line)):
        if line[i] != value:
            runs.append((value, start, i - start))
            value = line[i]
            start = i
    runs.append((value, start, len(line) - start))
    return runs


def _pattern_ok(lengths: Sequence[int]) -> Optional[float]:
    total = sum(lengths)
    if total < 7:
        return None
    module = total / 7.0
    for length, units in zip(lengths, _PATTERN_RATIO):
        if abs(length - units * module) > module / 2.0:
            return None
    return module


def _vertical_check(grid: list[list[int]], x: int, y: int) -> Optional[tuple[float, float]]:
    height = len(grid)
    if grid[y][x] != 1:
        return None
    top = y
    while top > 0 and grid[top - 1][x] == 1:
        top -= 1
    bottom = y + 1
    while bottom < height and grid[bottom][x] == 1:
        bottom += 1
    centre_len = bottom - top

    ups: list[int] = []
    r = top
    for _ in range(2):
        if r == 0:
            return None
        value = grid[r - 1][x]
        s = r - 1
        while s > 0 and grid[s - 1][x] == value:
            s -= 1
        ups.append(r - s)
        r = s

    downs: list[int] = []
    r = bottom
    for _ in range(2):
        if r >= height:
            return None
        value = grid[r][x]
        e = r + 1
        while e < height and grid[e][x] == value:
            e += 1
        downs.append(e - r)
        r = e

    module = _pattern_ok([ups[1], ups[0], centre_len, downs[0], downs[1]])
    if module is None:
        return None
    return top + centre_len / 2.0, module


def _finder_candidates(grid: list[list[int]]) -> list[tuple[float, float, float]]:
    candidates: list[tuple[float, float, float]] = []
    for y, row in enumerate(grid):
        runs = _runs(row)
        for i in range(len(runs) - 4):
            if runs[i][0] != 1:
                continue
            lengths = [runs[i + t][2] for t in range(5)]
            horizontal = _pattern_ok(lengths)
            if horizontal is None:
                continue
            _, start, length = runs[i + 2]
            cx = start + length / 2.0
            vertical = _vertical_check(grid, int(cx), y)
            if vertical is None:
                continue
            cy, vmod = vertical
            candidates.append((cx, cy, (horizontal + vmod) / 2.0))
    return candidates


def _finder_clusters(candidates: list[tuple[float, float, float]]) -> list[tuple[float, float, float, int]]:
    groups: list[list[float]] = []
    for cx, cy, module in candidates:
        for g in groups:
            gmod = g[2] / g[3]
            if abs(g[0] / g[3] - cx) <= 3 * gmod and abs(g[1] / g[3] - cy) <= 3 * gmod:
                g[0] += cx
                g[1] += cy
                g[2] += module
                g[3] += 1
                break
        else:
            groups.append([cx, cy, module, 1.0])
    result = [(g[0] / g[3], g[1] / g[3], g[2] / g[3], int(g[3])) for g in groups]
    result.sort(key=lambda item: item[3], reverse=True)
    return result[:_MAX_CLUSTERS]


def _finders_intact(matrix: list[list[int]]) -> bool:
    n = len(matrix)
    for r0, c0 in ((0, 0), (0, n - 7), (n - 7, 0)):
        for r in range(-1, 8):
            for c in range(-1, 8):
                rr = r0 + r
                cc = c0 + c
                if rr < 0 or cc < 0 or rr >= n or cc >= n:
                    continue
                if r in (-1, 7) or c in (-1, 7):
                    expected = 0
                elif r in (0, 6) or c in (0, 6) or (2 <= r <= 4 and 2 <= c <= 4):
                    expected = 1
                else:
                    expected = 0
                if matrix[rr][cc] != expected:
                    return False
    return True


def _sample_symbol(
    grid: list[list[int]], ox: float, oy: float, module: float, n: int
) -> Optional[list[list[int]]]:
    height = len(grid)
    width = len(grid[0])
    if ox < -1e-6 or oy < -1e-6:
        return None
    if ox + n * module > width + 1e-6 or oy + n * module > height + 1e-6:
        return None
    matrix: list[list[int]] = []
    for r in range(n):
        py = int(oy + (r + 0.5) * module)
        source = grid[py]
        matrix.append([source[int(ox + (c + 0.5) * module)] for c in range(n)])
    if not _finders_intact(matrix):
        return None
    return matrix


def _try_triple(
    grid: list[list[int]],
    a: tuple[float, float, float, int],
    b: tuple[float, float, float, int],
    c: tuple[float, float, float, int],
) -> Optional[list[list[int]]]:
    sizes = (a[2], b[2], c[2])
    module_guess = sum(sizes) / 3.0
    if max(sizes) > 1.3 * min(sizes):
        return None
    tol = max(2.0, 1.5 * module_guess)
    if abs(a[0] - c[0]) > tol:
        return None
    span_h = b[0] - a[0]
    span_v = c[1] - a[1]
    if abs(span_h - span_v) > tol:
        return None
    span = (span_h + span_v) / 2.0
    n_float = span / module_guess + 7
    n = round(n_float)
    if n not in _VALID_SYMBOL_SIZES or abs(n_float - n) > 0.5:
        return None
    module = span / (n - 7)
    ox = a[0] - 3.5 * module
    oy = a[1] - 3.5 * module
    return _sample_symbol(grid, ox, oy, module, n)


def _find_symbol(
    grid: list[list[int]], clusters: list[tuple[float, float, float, int]]
) -> Optional[list[list[int]]]:
    for a in clusters:
        for b in clusters:
            if b is a or b[0] <= a[0]:
                continue
            if abs(a[1] - b[1]) > max(2.0, 1.5 * (a[2] + b[2]) / 2.0):
                continue
            for c in clusters:
                if c is a or c is b or c[1] <= a[1]:
                    continue
                matrix = _try_triple(grid, a, b, c)
                if matrix is not None:
                    return matrix
    return None


def _read_png_file(path_like: Union[str, os.PathLike]) -> bytes:
    try:
        path = os.fspath(path_like)
    except TypeError as exc:
        raise ValueError('input path is not a valid path') from exc
    try:
        with open(path, 'rb') as handle:
            return handle.read()
    except (OSError, TypeError, ValueError) as exc:
        raise ValueError('cannot read PNG file') from exc


def png_to_matrix(data: Union[bytes, bytearray, memoryview, str, os.PathLike]) -> list[list[int]]:
    if isinstance(data, (bytes, bytearray, memoryview)):
        raw = bytes(data)
    elif isinstance(data, (str, os.PathLike)):
        raw = _read_png_file(data)
    else:
        raise ValueError('input must be PNG bytes or a file path')
    try:
        grid = _decode_dark_grid(raw)
    except (struct.error, IndexError, zlib.error) as exc:
        raise ValueError('malformed PNG data') from exc
    clusters = _finder_clusters(_finder_candidates(grid))
    matrix = _find_symbol(grid, clusters)
    if matrix is None:
        raise ValueError('no valid QR symbol found')
    return matrix


def _png_chunk(name: bytes, body: bytes) -> bytes:
    crc = zlib.crc32(name + body) & 0xFFFFFFFF
    return struct.pack('>I', len(body)) + name + body + struct.pack('>I', crc)


def matrix_to_png(matrix: Sequence[Sequence[int]], scale: int = 4, border: int = 4) -> bytes:
    if type(scale) is not int or scale < 1:
        raise ValueError('scale must be an integer >= 1')
    if type(border) is not int or border < 0:
        raise ValueError('border must be an integer >= 0')
    if not isinstance(matrix, (list, tuple)) or len(matrix) == 0:
        raise ValueError('matrix must be a non-empty square list')
    n = len(matrix)
    for row in matrix:
        if not isinstance(row, (list, tuple)) or len(row) != n:
            raise ValueError('matrix must be square')
        for v in row:
            if type(v) is not int or v not in (0, 1):
                raise ValueError('matrix values must be 0 or 1')

    total = n + 2 * border
    size = total * scale
    raw = bytearray()
    for r in range(total):
        modules = bytearray([255]) * total
        if border <= r < border + n:
            source = matrix[r - border]
            for c in range(n):
                if source[c] == 1:
                    modules[border + c] = 0
        line = bytearray(1)
        for v in modules:
            line += bytes([v]) * scale
        raw += line * scale

    ihdr = struct.pack('>IIBBBBB', size, size, 8, 0, 0, 0, 0)
    return (
        _PNG_SIGNATURE
        + _png_chunk(b'IHDR', ihdr)
        + _png_chunk(b'IDAT', zlib.compress(bytes(raw)))
        + _png_chunk(b'IEND', b'')
    )
