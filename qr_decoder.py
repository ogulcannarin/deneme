# Pure standard-library QR code decoder working on a module matrix.
# Rows are listed top to bottom, columns left to right, 1 = dark, 0 = light.
# The matrix may contain the symbol alone or the symbol surrounded by an
# equal-width all-zero quiet zone on all four sides; the quiet zone is stripped.
from typing import Any, Sequence

_GF_EXP: list[int] = [0] * 512
_GF_LOG: list[int] = [0] * 256


def _init_gf() -> None:
    value = 1
    for power in range(255):
        _GF_EXP[power] = value
        _GF_LOG[value] = power
        value <<= 1
        if value & 0x100:
            value ^= 0x11D
    for power in range(255, 512):
        _GF_EXP[power] = _GF_EXP[power - 255]


_init_gf()


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _gf_div(a: int, b: int) -> int:
    if b == 0:
        raise ValueError('division by zero in GF(256)')
    if a == 0:
        return 0
    return _GF_EXP[(_GF_LOG[a] - _GF_LOG[b]) % 255]


_FORMAT_GENERATOR = 0x537
_FORMAT_XOR_MASK = 0x5412
_EC_LEVEL_BY_BITS = {1: 'L', 0: 'M', 3: 'Q', 2: 'H'}

_EC_CODEWORDS = {
    'L': [7, 10, 15, 20, 26, 18, 20, 24, 30, 18,
          20, 24, 26, 30, 22, 24, 28, 30, 28, 28,
          28, 28, 30, 30, 26, 28, 30, 30, 30, 30,
          30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
    'M': [10, 16, 26, 18, 24, 16, 18, 22, 22, 26,
          30, 22, 22, 24, 24, 28, 28, 26, 26, 26,
          26, 28, 28, 28, 28, 28, 28, 28, 28, 28,
          28, 28, 28, 28, 28, 28, 28, 28, 28, 28],
    'Q': [13, 22, 18, 26, 18, 24, 18, 22, 20, 24,
          28, 26, 24, 20, 30, 24, 28, 28, 26, 30,
          28, 30, 30, 30, 30, 28, 30, 30, 30, 30,
          30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
    'H': [17, 28, 22, 16, 22, 28, 26, 26, 24, 28,
          24, 28, 22, 24, 24, 30, 28, 28, 26, 28,
          30, 24, 30, 30, 30, 30, 30, 30, 30, 30,
          30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
}

_BLOCK_COUNTS = {
    'L': [1, 1, 1, 1, 1, 2, 2, 2, 2, 4,
          4, 4, 4, 4, 6, 6, 6, 6, 7, 8,
          8, 9, 9, 10, 12, 12, 12, 13, 14, 15,
          16, 17, 18, 19, 19, 20, 21, 22, 24, 25],
    'M': [1, 1, 1, 2, 2, 4, 4, 4, 5, 5,
          5, 8, 9, 9, 10, 10, 11, 13, 14, 16,
          17, 17, 18, 20, 21, 23, 25, 26, 28, 29,
          31, 33, 35, 37, 38, 40, 43, 45, 47, 49],
    'Q': [1, 1, 2, 2, 4, 4, 6, 6, 8, 8,
          8, 10, 12, 16, 12, 17, 16, 18, 21, 20,
          23, 23, 25, 27, 29, 34, 34, 35, 38, 40,
          43, 45, 48, 51, 53, 56, 59, 62, 65, 68],
    'H': [1, 1, 2, 4, 4, 4, 5, 6, 8, 8,
          11, 11, 16, 16, 18, 16, 19, 21, 25, 25,
          25, 34, 30, 32, 35, 37, 40, 42, 45, 48,
          51, 54, 57, 60, 63, 66, 70, 74, 77, 81],
}

_ALIGNMENT_CENTERS: list[list[int]] = [
    [], [6, 18], [6, 22], [6, 26], [6, 30], [6, 34],
    [6, 22, 38], [6, 24, 42], [6, 26, 46], [6, 28, 50], [6, 30, 54], [6, 32, 58], [6, 34, 62],
    [6, 26, 46, 66], [6, 26, 48, 70], [6, 26, 50, 74], [6, 30, 54, 78], [6, 30, 56, 82], [6, 30, 58, 86], [6, 34, 62, 90],
    [6, 28, 50, 72, 94], [6, 26, 50, 74, 98], [6, 30, 54, 78, 102], [6, 28, 54, 80, 106],
    [6, 32, 58, 84, 110], [6, 30, 58, 86, 114], [6, 34, 62, 90, 118],
    [6, 26, 50, 74, 98, 122], [6, 30, 54, 78, 102, 126], [6, 26, 52, 78, 104, 130],
    [6, 30, 56, 82, 108, 134], [6, 34, 60, 86, 112, 138], [6, 30, 58, 86, 114, 142],
    [6, 34, 62, 90, 118, 146],
    [6, 30, 54, 78, 102, 126, 150], [6, 24, 50, 76, 102, 128, 154],
    [6, 28, 54, 80, 106, 132, 158], [6, 32, 58, 84, 110, 136, 162],
    [6, 26, 54, 82, 110, 138, 166], [6, 30, 58, 86, 114, 142, 170],
]

_ALNUM_CHARS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'


def _format_codeword(data5: int) -> int:
    remainder = data5 << 10
    for bit in range(14, 9, -1):
        if (remainder >> bit) & 1:
            remainder ^= _FORMAT_GENERATOR << (bit - 10)
    return ((data5 << 10) | remainder) ^ _FORMAT_XOR_MASK


_FORMAT_CODES: list[int] = [_format_codeword(d) for d in range(32)]


def _check_square(matrix: Sequence[Sequence[int]]) -> int:
    if not isinstance(matrix, (list, tuple)) or len(matrix) == 0:
        raise ValueError('matrix must be a non-empty list of rows')
    size = len(matrix)
    for row in matrix:
        if not isinstance(row, (list, tuple)) or len(row) != size:
            raise ValueError('matrix must be square')
        for value in row:
            if not isinstance(value, int) or value not in (0, 1):
                raise ValueError('module values must be 0 or 1')
    return size


def _quiet_zone_width(matrix: Sequence[Sequence[int]], n: int) -> int:
    width = 0
    for k in range(1, (n - 1) // 2 + 1):
        top_bottom_clear = not any(matrix[k - 1]) and not any(matrix[n - k])
        left_right_clear = (
            not any(matrix[r][k - 1] for r in range(n))
            and not any(matrix[r][n - k] for r in range(n))
        )
        if not (top_bottom_clear and left_right_clear):
            break
        width = k
    return width


def _validate_matrix(matrix: Sequence[Sequence[int]]) -> int:
    if not isinstance(matrix, (list, tuple)) or len(matrix) == 0:
        raise ValueError('matrix must be a non-empty list of rows')
    size = len(matrix)
    if size < 21 or size > 177 or (size - 21) % 4 != 0:
        raise ValueError('unsupported symbol size')
    for row in matrix:
        if not isinstance(row, (list, tuple)) or len(row) != size:
            raise ValueError('matrix must be square')
        for value in row:
            if not isinstance(value, int) or value not in (0, 1):
                raise ValueError('module values must be 0 or 1')
    return size


def _check_finder_patterns(grid: list[list[int]], n: int) -> None:
    for top, left in ((0, 0), (0, n - 7), (n - 7, 0)):
        for r in range(7):
            for c in range(7):
                ring = r in (0, 6) or c in (0, 6)
                center = 2 <= r <= 4 and 2 <= c <= 4
                expected = 1 if (ring or center) else 0
                if grid[top + r][left + c] != expected:
                    raise ValueError('finder pattern mismatch')


def _format_coords(n: int) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    copy1 = [(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
             (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)]
    copy2 = [(n - 1, 8), (n - 2, 8), (n - 3, 8), (n - 4, 8), (n - 5, 8), (n - 6, 8), (n - 7, 8),
             (8, n - 8), (8, n - 7), (8, n - 6), (8, n - 5), (8, n - 4), (8, n - 3), (8, n - 2), (8, n - 1)]
    return copy1, copy2


def _read_bits(grid: list[list[int]], coords: list[tuple[int, int]]) -> int:
    value = 0
    for r, c in coords:
        value = (value << 1) | grid[r][c]
    return value


def _read_format(grid: list[list[int]], n: int) -> tuple[str, int]:
    best_dist = 99
    best_data = -1
    for coords in _format_coords(n):
        value = _read_bits(grid, coords)
        for data in range(32):
            dist = bin(value ^ _FORMAT_CODES[data]).count('1')
            if dist <= 3 and dist < best_dist:
                best_dist = dist
                best_data = data
    if best_data < 0:
        raise ValueError('invalid format information')
    return _EC_LEVEL_BY_BITS[best_data >> 3], best_data & 7


def _mask_condition(mask: int, i: int, j: int) -> bool:
    if mask == 0:
        return (i + j) % 2 == 0
    if mask == 1:
        return i % 2 == 0
    if mask == 2:
        return j % 3 == 0
    if mask == 3:
        return (i + j) % 3 == 0
    if mask == 4:
        return (i // 2 + j // 3) % 2 == 0
    product = i * j
    if mask == 5:
        return product % 2 + product % 3 == 0
    if mask == 6:
        return (product % 2 + product % 3) % 2 == 0
    return ((i + j) % 2 + product % 3) % 2 == 0


def _function_mask(n: int, version: int) -> list[list[bool]]:
    func = [[False] * n for _ in range(n)]
    for r in range(9):
        for c in range(9):
            func[r][c] = True
        for c in range(n - 8, n):
            func[r][c] = True
    for r in range(n - 8, n):
        for c in range(9):
            func[r][c] = True
    for i in range(n):
        func[6][i] = True
        func[i][6] = True
    centers = _ALIGNMENT_CENTERS[version - 1]
    last = centers[-1] if centers else -1
    for r in centers:
        for c in centers:
            if (r == 6 and c == 6) or (r == 6 and c == last) or (r == last and c == 6):
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    func[r + dr][c + dc] = True
    if version >= 7:
        for i in range(6):
            for j in range(3):
                func[i][n - 11 + j] = True
                func[n - 11 + j][i] = True
    return func


def _read_codeword_bits(grid: list[list[int]], n: int, func: list[list[bool]], mask: int) -> list[int]:
    bits: list[int] = []
    col = n - 1
    upward = True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(n - 1, -1, -1) if upward else range(n)
        for r in rows:
            for c in (col, col - 1):
                if not func[r][c]:
                    bit = grid[r][c]
                    if _mask_condition(mask, r, c):
                        bit ^= 1
                    bits.append(bit)
        upward = not upward
        col -= 2
    return bits


def _bits_to_codewords(bits: list[int]) -> list[int]:
    codewords: list[int] = []
    for start in range(0, len(bits) - len(bits) % 8, 8):
        value = 0
        for bit in bits[start:start + 8]:
            value = (value << 1) | bit
        codewords.append(value)
    return codewords


def _syndromes(block: list[int], ec: int) -> list[int]:
    result: list[int] = []
    for j in range(ec):
        x = _GF_EXP[j]
        acc = 0
        for value in block:
            acc = _gf_mul(acc, x) ^ value
        result.append(acc)
    return result


def _poly_eval_low(coeffs: list[int], z: int) -> int:
    acc = 0
    for coef in reversed(coeffs):
        acc = _gf_mul(acc, z) ^ coef
    return acc


def _poly_deriv_eval(sigma: list[int], z: int) -> int:
    acc = 0
    power = 1
    for i in range(1, len(sigma)):
        if i & 1:
            acc ^= _gf_mul(sigma[i], power)
        power = _gf_mul(power, z)
    return acc


def _berlekamp_massey(synd: list[int]) -> tuple[list[int], int]:
    c: list[int] = [1]
    b: list[int] = [1]
    length = 0
    shift = 1
    last_disc = 1
    for n in range(len(synd)):
        disc = synd[n]
        for i in range(1, length + 1):
            if i < len(c):
                disc ^= _gf_mul(c[i], synd[n - i])
        if disc == 0:
            shift += 1
            continue
        previous = c[:]
        coef = _gf_div(disc, last_disc)
        needed = len(b) + shift
        if len(c) < needed:
            c.extend([0] * (needed - len(c)))
        for i, bv in enumerate(b):
            c[i + shift] ^= _gf_mul(coef, bv)
        if 2 * length <= n:
            length = n + 1 - length
            b = previous
            last_disc = disc
            shift = 1
        else:
            shift += 1
    return c, length


def _rs_correct(block: list[int], ec: int) -> list[int]:
    corrected = list(block)
    synd = _syndromes(corrected, ec)
    if not any(synd):
        return corrected
    sigma, nerr = _berlekamp_massey(synd)
    if nerr == 0 or 2 * nerr > ec:
        raise ValueError('uncorrectable block')
    n = len(corrected)
    positions: list[int] = []
    for k in range(n):
        z = _GF_EXP[(255 - k) % 255]
        if _poly_eval_low(sigma, z) == 0:
            positions.append(k)
    if len(positions) != nerr:
        raise ValueError('uncorrectable block')
    omega: list[int] = []
    for j in range(ec):
        acc = 0
        for i in range(min(j, len(sigma) - 1) + 1):
            acc ^= _gf_mul(sigma[i], synd[j - i])
        omega.append(acc)
    for k in positions:
        x = _GF_EXP[k]
        z = _GF_EXP[(255 - k) % 255]
        numerator = _poly_eval_low(omega, z)
        denominator = _poly_deriv_eval(sigma, z)
        if denominator == 0:
            raise ValueError('uncorrectable block')
        corrected[n - 1 - k] ^= _gf_mul(x, _gf_div(numerator, denominator))
    if any(_syndromes(corrected, ec)):
        raise ValueError('uncorrectable block')
    return corrected


def _correct_stream(codewords: list[int], version: int, level: str) -> list[int]:
    ec = _EC_CODEWORDS[level][version - 1]
    block_count = _BLOCK_COUNTS[level][version - 1]
    total = len(codewords)
    short_len = total // block_count
    long_count = total % block_count
    lengths = [short_len] * (block_count - long_count) + [short_len + 1] * long_count
    if short_len <= ec:
        raise ValueError('invalid block layout')
    max_data = max(lengths) - ec
    blocks: list[list[int]] = [[] for _ in range(block_count)]
    pos = 0
    for i in range(max_data):
        for b in range(block_count):
            if i < lengths[b] - ec:
                blocks[b].append(codewords[pos])
                pos += 1
    for _ in range(ec):
        for b in range(block_count):
            blocks[b].append(codewords[pos])
            pos += 1
    data: list[int] = []
    for b in range(block_count):
        corrected = _rs_correct(blocks[b], ec)
        data.extend(corrected[:lengths[b] - ec])
    return data


class _BitReader:
    def __init__(self, bits: list[int]) -> None:
        self._bits = bits
        self._pos = 0

    def remaining(self) -> int:
        return len(self._bits) - self._pos

    def read(self, count: int) -> int:
        if count > self.remaining():
            raise ValueError('truncated data stream')
        value = 0
        for _ in range(count):
            value = (value << 1) | self._bits[self._pos]
            self._pos += 1
        return value


def _count_bits(version: int, mode: int) -> int:
    if mode == 1:
        if version <= 9:
            return 10
        return 12 if version <= 26 else 14
    if mode == 2:
        if version <= 9:
            return 9
        return 11 if version <= 26 else 13
    return 8 if version <= 9 else 16


def _decode_numeric(reader: _BitReader, count: int) -> str:
    parts: list[str] = []
    while count >= 3:
        value = reader.read(10)
        if value > 999:
            raise ValueError('invalid numeric group')
        parts.append(f'{value:03d}')
        count -= 3
    if count == 2:
        value = reader.read(7)
        if value > 99:
            raise ValueError('invalid numeric group')
        parts.append(f'{value:02d}')
    elif count == 1:
        value = reader.read(4)
        if value > 9:
            raise ValueError('invalid numeric group')
        parts.append(str(value))
    return ''.join(parts)


def _decode_alphanumeric(reader: _BitReader, count: int) -> str:
    parts: list[str] = []
    while count >= 2:
        value = reader.read(11)
        if value >= 45 * 45:
            raise ValueError('invalid alphanumeric pair')
        high, low = divmod(value, 45)
        parts.append(_ALNUM_CHARS[high] + _ALNUM_CHARS[low])
        count -= 2
    if count == 1:
        value = reader.read(6)
        if value >= 45:
            raise ValueError('invalid alphanumeric character')
        parts.append(_ALNUM_CHARS[value])
    return ''.join(parts)


def _parse_segments(bits: list[int], version: int) -> list[tuple[str, str]]:
    reader = _BitReader(bits)
    segments: list[tuple[str, str]] = []
    while reader.remaining() >= 4:
        mode = reader.read(4)
        if mode == 0:
            break
        if mode == 1:
            count = reader.read(_count_bits(version, 1))
            segments.append(('numeric', _decode_numeric(reader, count)))
        elif mode == 2:
            count = reader.read(_count_bits(version, 2))
            segments.append(('alphanumeric', _decode_alphanumeric(reader, count)))
        elif mode == 4:
            count = reader.read(_count_bits(version, 4))
            raw = bytes(reader.read(8) for _ in range(count))
            segments.append(('byte', raw.decode('iso-8859-1')))
        else:
            raise ValueError('unsupported mode indicator')
    return segments


def _decode_symbol(matrix: Sequence[Sequence[int]]) -> tuple[str, int, str, int, list[tuple[str, str]]]:
    n = _check_square(matrix)
    width = _quiet_zone_width(matrix, n)
    if width:
        matrix = [list(row[width:n - width]) for row in matrix[width:n - width]]
    n = _validate_matrix(matrix)
    version = (n - 21) // 4 + 1
    grid = [list(row) for row in matrix]
    _check_finder_patterns(grid, n)
    level, mask = _read_format(grid, n)
    func = _function_mask(n, version)
    bits = _read_codeword_bits(grid, n, func, mask)
    codewords = _bits_to_codewords(bits)
    data = _correct_stream(codewords, version, level)
    stream: list[int] = []
    for byte in data:
        for shift in range(7, -1, -1):
            stream.append((byte >> shift) & 1)
    segments = _parse_segments(stream, version)
    text = ''.join(segment_text for _, segment_text in segments)
    return text, version, level, mask, segments


def decode_matrix(matrix: Sequence[Sequence[int]]) -> str:
    text, _, _, _, _ = _decode_symbol(matrix)
    return text


def decode_info(matrix: Sequence[Sequence[int]]) -> dict[str, Any]:
    text, version, level, mask, segments = _decode_symbol(matrix)
    return {
        'text': text,
        'version': version,
        'level': level,
        'mask': mask,
        'segments': [{'mode': mode, 'text': segment_text} for mode, segment_text in segments],
    }
