import unittest
from qr_image import png_to_matrix, matrix_to_png

_SIG = bytes([137, 80, 78, 71, 13, 10, 26, 10])
_PAL4 = [(255, 0, 0), (255, 255, 255), (0, 0, 0), (255, 255, 0)]
_PAL2 = [(255, 0, 0), (255, 255, 255)]
_CRC_TABLE = []
for _n in range(256):
    _c = _n
    for _ in range(8):
        _c = (_c >> 1) ^ 0xEDB88320 if _c & 1 else _c >> 1
    _CRC_TABLE.append(_c)


def _crc32(data):
    crc = 0xFFFFFFFF
    for byte in data:
        crc = _CRC_TABLE[(crc ^ byte) & 0xFF] ^ (crc >> 8)
    return crc ^ 0xFFFFFFFF


def _chunk(ctype, body):
    return len(body).to_bytes(4, 'big') + ctype + body + _crc32(ctype + body).to_bytes(4, 'big')


def _zlib_stored(raw):
    out = bytearray([0x78, 0x01])
    pos = 0
    while True:
        block = raw[pos:pos + 65535]
        pos += len(block)
        final = pos >= len(raw)
        size = len(block)
        out.append(1 if final else 0)
        out += size.to_bytes(2, 'little') + (size ^ 0xFFFF).to_bytes(2, 'little')
        out += block
        if final:
            break
    a, b = 1, 0
    for x in raw:
        a = (a + x) % 65521
        b = (b + a) % 65521
    out += ((b << 16) | a).to_bytes(4, 'big')
    return bytes(out)


def _pack(vals, depth):
    if depth == 16:
        return b''.join(v.to_bytes(2, 'big') for v in vals)
    if depth == 8:
        return bytes(vals)
    per = 8 // depth
    out = bytearray()
    for i in range(0, len(vals), per):
        byte = 0
        for j in range(per):
            v = vals[i + j] if i + j < len(vals) else 0
            byte |= v << (8 - depth * (j + 1))
        out.append(byte)
    return bytes(out)


def _png(width, height, ctype, depth, flat_rows, palette=None, trns=None):
    ihdr = width.to_bytes(4, 'big') + height.to_bytes(4, 'big') + bytes([depth, ctype, 0, 0, 0])
    raw = bytearray()
    for vals in flat_rows:
        raw.append(0)
        raw += _pack(vals, depth)
    out = bytearray(_SIG) + _chunk(b'IHDR', ihdr)
    if palette is not None:
        out += _chunk(b'PLTE', bytes([c for entry in palette for c in entry]))
    if trns is not None:
        out += _chunk(b'tRNS', bytes(trns))
    out += _chunk(b'IDAT', _zlib_stored(bytes(raw)))
    out += _chunk(b'IEND', b'')
    return bytes(out)


def _symbol(n, seed=12345):
    state = seed
    m = []
    for r in range(n):
        row = []
        for c in range(n):
            state = (state * 1103515245 + 12345) % 2147483648
            row.append((state >> 16) & 1)
        m.append(row)
    for r0, c0 in ((0, 0), (0, n - 7), (n - 7, 0)):
        for r in range(-1, 8):
            for c in range(-1, 8):
                rr = r0 + r
                cc = c0 + c
                if 0 <= rr < n and 0 <= cc < n:
                    if 0 <= r <= 6 and 0 <= c <= 6:
                        m[rr][cc] = 1 if (r in (0, 6) or c in (0, 6) or (2 <= r <= 4 and 2 <= c <= 4)) else 0
                    else:
                        m[rr][cc] = 0
    for i in range(8, n - 8):
        m[6][i] = 1 if i % 2 == 0 else 0
        m[i][6] = 1 if i % 2 == 0 else 0
    return m


def _kind_samples(kind, ctype, depth, r, c, over):
    if over is not None and kind in over:
        return tuple(over[kind])
    m = (1 << depth) - 1
    dark = kind == 'D'
    if ctype == 0:
        return (0,) if dark else (m,)
    if ctype == 2:
        return (0, 0, 0) if dark else (m, m, m)
    if ctype == 3:
        if dark:
            return (0,)
        if kind == 'T':
            return (2,)
        return (1,) if depth == 1 or (r + c) % 2 == 0 else (3,)
    if ctype == 4:
        if dark:
            return (0, m)
        return (0, 0) if kind == 'T' else (m, m)
    if dark:
        return (0, 0, 0, m)
    return (0, 0, 0, 0) if kind == 'T' else (m, m, m, m)


def _image(matrix, k, ctype, depth, quiet=4, transparent=(), over=None):
    n = len(matrix)
    total = n + 2 * quiet
    tset = set(transparent)
    grid = []
    for i in range(total):
        grow = []
        for j in range(total):
            r, c = i - quiet, j - quiet
            kind = 'L'
            if 0 <= r < n and 0 <= c < n:
                kind = 'D' if matrix[r][c] else 'L'
                if (r, c) in tset:
                    kind = 'T'
            grow.append(_kind_samples(kind, ctype, depth, r, c, over))
        grid.append(grow)
    flat = []
    for i in range(total):
        row = []
        for cell in grid[i]:
            row.extend(cell * k)
        for _ in range(k):
            flat.append(row)
    palette = None
    trns = None
    if ctype == 3:
        palette = _PAL2 if depth == 1 else _PAL4
        trns = None if depth == 1 else [255, 255, 0]
    return _png(total * k, total * k, ctype, depth, flat, palette, trns)


def _transparent_cells(m):
    n = len(m)
    return [(r, c) for r in range(9, n) for c in range(9, n) if m[r][c] == 1 and (r + c) % 3 == 0]


def _zeroed(m, cells):
    out = [list(row) for row in m]
    for r, c in cells:
        out[r][c] = 0
    return out


def _write(name, data):
    path = '/tmp/qr_feature_' + name + '.png'
    with open(path, 'wb') as handle:
        handle.write(data)
    return path


class _Path:
    def __init__(self, path):
        self._path = path

    def __fspath__(self):
        return self._path


class QrImageTests(unittest.TestCase):
    def test_rows_are_top_to_bottom_and_zero_one_lists(self):
        '''Sonuç satırları üstten alta, her satır soldan sağa 0/1 değerli liste; koyu modül 1, açık modül 0.'''
        m = _symbol(21)
        got = png_to_matrix(_image(m, 3, 0, 8))
        self.assertIsInstance(got, list)
        self.assertEqual(got, m)
        for row in got:
            self.assertIsInstance(row, list)
            for v in row:
                self.assertIn(v, (0, 1))

    def test_quiet_zone_is_excluded(self):
        '''Sessiz bölge matrise girmez: kenar genişliği 1, 4 veya 10 modül olsun, sonuç yalnız 21x21 sembolüdür.'''
        m = _symbol(21)
        for q in (1, 4, 10):
            got = png_to_matrix(_image(m, 2, 0, 8, quiet=q))
            self.assertEqual(len(got), 21)
            self.assertEqual(got, m)

    def test_every_version_1_to_40_is_decoded(self):
        '''Sürüm 1'den 40'a kadar tüm semboller (21..177 modül, 4'er adım) doğru matrisle çözülür.'''
        for n in range(21, 178, 4):
            with self.subTest(n=n):
                self.assertEqual(png_to_matrix(_image(_symbol(n), 2, 0, 8)), _symbol(n))

    def test_versions_outside_1_to_40_raise_valueerror(self):
        '''17 ve 181 modüllük, ayrıca 4'ün katı olmayan 23 ve 185 modüllük semboller ValueError verir.'''
        for n in (17, 23, 181, 185):
            with self.subTest(n=n):
                with self.assertRaises(ValueError):
                    png_to_matrix(_image(_symbol(n), 2, 0, 8))

    def test_module_size_is_read_from_image(self):
        '''Modül başına piksel sayısı görüntüden bulunur: 1, 2, 3, 5 ve 7 piksel için sürüm 2 matrisi aynı çıkar.'''
        m = _symbol(25)
        for k in (1, 2, 3, 5, 7):
            with self.subTest(k=k):
                self.assertEqual(png_to_matrix(_image(m, k, 0, 8)), m)

    def test_non_png_input_raises_valueerror(self):
        '''PNG olmayan girdi (boş, metin, JPEG, GIF başlığı) ValueError verir.'''
        inputs = [b'', b'hello world', bytes([255, 216, 255, 224]) + bytes(20), b'GIF89a' + bytes(20)]
        for data in inputs:
            with self.subTest(data=data[:6]):
                with self.assertRaises(ValueError):
                    png_to_matrix(data)

    def test_image_without_symbol_raises_valueerror(self):
        '''QR sembolü bulunamayan PNG (tamamen beyaz 40x40 ya da 7 modüllük kare, 28x28 siyah) ValueError verir.'''
        white = _png(40, 40, 0, 8, [[255] * 40 for _ in range(40)])
        black = _png(28, 28, 0, 8, [[0] * 28 for _ in range(28)])
        with self.assertRaises(ValueError):
            png_to_matrix(white)
        with self.assertRaises(ValueError):
            png_to_matrix(black)

    def test_symbol_without_finder_pattern_raises_valueerror(self):
        '''Konum (finder) desenlerinden biri bozuksa sembol bulunamadı sayılır ve ValueError verilir.'''
        m = _symbol(21)
        m[3][3] = 0
        with self.assertRaises(ValueError):
            png_to_matrix(_image(m, 2, 0, 8))

    def test_grayscale_all_bit_depths(self):
        '''Gri tonlu PNG 1, 2, 4, 8 ve 16 bit derinliklerde doğru matrisi verir.'''
        m = _symbol(21)
        for depth in (1, 2, 4, 8, 16):
            with self.subTest(depth=depth):
                self.assertEqual(png_to_matrix(_image(m, 2, 0, depth)), m)

    def test_gray_threshold_is_half_of_maximum(self):
        '''Parlaklık en yüksek değerin yarısından küçükse koyu (1); değilse açık (0). 1,2,4,8,16 bit için sınır değerler (koyu (max-1)//2, açık max//2+1) doğru sınıflanır.'''
        m = _symbol(21)
        for depth in (1, 2, 4, 8, 16):
            with self.subTest(depth=depth):
                mx = (1 << depth) - 1
                dark = (mx - 1) // 2
                light = mx // 2 + 1
                over = {'D': (dark,), 'L': (light,)}
                self.assertEqual(png_to_matrix(_image(m, 2, 0, depth, over=over)), m)

    def test_rgb_bit_depths_8_and_16(self):
        '''RGB PNG 8 ve 16 bit derinliklerde doğru matrisi verir.'''
        m = _symbol(21)
        for depth in (8, 16):
            with self.subTest(depth=depth):
                self.assertEqual(png_to_matrix(_image(m, 2, 2, depth)), m)

    def test_rgb_pure_red_dark_and_yellow_light(self):
        '''RGB'de saf kırmızı koyu (1), saf sarı açık (0) sayılır.'''
        m = _symbol(21)
        over = {'D': (255, 0, 0), 'L': (255, 255, 0)}
        self.assertEqual(png_to_matrix(_image(m, 2, 2, 8, over=over)), m)

    def test_palette_bit_depths_1_2_4_8(self):
        '''Paletli PNG 1, 2, 4 ve 8 bit derinliklerde doğru matrisi verir.'''
        m = _symbol(21)
        for depth in (1, 2, 4, 8):
            with self.subTest(depth=depth):
                self.assertEqual(png_to_matrix(_image(m, 2, 3, depth)), m)

    def test_gray_alpha_bit_depths_8_and_16(self):
        '''Gri+alfa PNG 8 ve 16 bit derinliklerde doğru matrisi verir.'''
        m = _symbol(21)
        for depth in (8, 16):
            with self.subTest(depth=depth):
                self.assertEqual(png_to_matrix(_image(m, 2, 4, depth)), m)

    def test_rgba_bit_depths_8_and_16(self):
        '''RGBA PNG 8 ve 16 bit derinliklerde doğru matrisi verir.'''
        m = _symbol(21)
        for depth in (8, 16):
            with self.subTest(depth=depth):
                self.assertEqual(png_to_matrix(_image(m, 2, 6, depth)), m)

    def test_fully_transparent_pixel_is_light(self):
        '''Tamamen saydam (alfa 0) piksel açık sayılır: koyu renkli olsa bile sonuçta 0 olur (palet, gri+alfa, RGBA).'''
        m = _symbol(21)
        cells = _transparent_cells(m)
        self.assertTrue(cells)
        expected = _zeroed(m, cells)
        for ctype, depth in ((3, 2), (3, 4), (3, 8), (4, 8), (4, 16), (6, 8), (6, 16)):
            with self.subTest(ctype=ctype, depth=depth):
                self.assertEqual(png_to_matrix(_image(m, 2, ctype, depth, transparent=cells)), expected)

    def test_path_str_decodes_file_content(self):
        '''Dosya yolu (str) verildiğinde dosya okunur ve içeriği bellekteki PNG ile aynı matrisi verir.'''
        m = _symbol(21)
        path = _write('str', _image(m, 2, 0, 8))
        self.assertEqual(png_to_matrix(path), m)

    def test_path_pathlike_decodes_file_content(self):
        '''os.PathLike gibi (__fspath__ ile) nesne verildiğinde dosya okunur ve aynı matris döner.'''
        m = _symbol(25)
        path = _write('pathlike', _image(m, 3, 0, 8))
        self.assertEqual(png_to_matrix(_Path(path)), m)

    def test_file_and_memory_inputs_give_same_matrix(self):
        '''Aynı PNG dosya yoluyla ve bayt olarak verildiğinde sonuç aynıdır (RGB görüntü dahil).'''
        m = _symbol(21)
        png = _image(m, 2, 2, 8)
        path = _write('rgb', png)
        self.assertEqual(png_to_matrix(path), png_to_matrix(png))

    def test_missing_path_raises_valueerror(self):
        '''Var olmayan dosya yolu verildiğinde ValueError verilir.'''
        with self.assertRaises(ValueError):
            png_to_matrix('/tmp/qr_feature_missing_404_xyz.png')

    def test_directory_path_raises_valueerror(self):
        '''Okunamayan yol (dizin '/tmp') verildiğinde ValueError verilir.'''
        with self.assertRaises(ValueError):
            png_to_matrix('/tmp')

    def test_file_with_non_png_raises_valueerror(self):
        '''Dosya içeriği PNG değilse (metin) ValueError verilir.'''
        path = _write('text', b'hello world')
        with self.assertRaises(ValueError):
            png_to_matrix(path)

    def test_file_without_symbol_raises_valueerror(self):
        '''Dosyadaki PNG'de QR sembolü yoksa ValueError verilir.'''
        path = _write('blank', _png(40, 40, 0, 8, [[255] * 40 for _ in range(40)]))
        with self.assertRaises(ValueError):
            png_to_matrix(path)

    def test_bytearray_and_memoryview_decode_as_before(self):
        '''bytearray ve memoryview girdileri bayt girdisi gibi aynı matrisi verir.'''
        m = _symbol(21)
        png = _image(m, 2, 0, 8)
        self.assertEqual(png_to_matrix(bytearray(png)), m)
        self.assertEqual(png_to_matrix(memoryview(png)), m)

    def test_other_input_types_raise_valueerror(self):
        '''bytes, bytearray, memoryview, str ve os.PathLike dışındaki türler (int, float, None, liste, sözlük) ValueError verir.'''
        for data in (5, 1.5, None, [1, 2], {}):
            with self.subTest(data=data):
                with self.assertRaises(ValueError):
                    png_to_matrix(data)

    def test_str_that_is_not_a_path_raises_valueerror(self):
        '''Dosya olmayan, PNG metni içeren bir str girdi ValueError verir.'''
        with self.assertRaises(ValueError):
            png_to_matrix('PNG text that is not a file name')


class MatrixToPngTests(unittest.TestCase):
    def test_matrix_to_png_returns_png_file_bytes(self):
        '''matrix_to_png bayt (bytes) türünde, PNG imzasıyla başlayan bir dosya içeriği döndürür.'''
        png = matrix_to_png(_symbol(21))
        self.assertIsInstance(png, bytes)
        self.assertEqual(png[:8], _SIG)

    def test_image_size_is_matrix_plus_border_times_scale(self):
        '''Genişlik ve yükseklik (matris boyu + 2 x border) x scale pikseldir: (21,3,2)->75, (1,5,0)->5, (10,2,3)->32.'''
        cases = ((21, 3, 2, 75), (1, 5, 0, 5), (10, 2, 3, 32))
        for n, scale, border, size in cases:
            with self.subTest(n=n, scale=scale, border=border):
                png = matrix_to_png(_symbol(n), scale=scale, border=border)
                self.assertEqual(int.from_bytes(png[16:20], 'big'), size)
                self.assertEqual(int.from_bytes(png[20:24], 'big'), size)

    def test_default_scale_4_and_border_4(self):
        '''Varsayılan scale 4 ve border 4'tür: 21 modüllük matris için görüntü 116x116 piksel olur.'''
        png = matrix_to_png(_symbol(21))
        self.assertEqual(int.from_bytes(png[16:20], 'big'), 116)
        self.assertEqual(int.from_bytes(png[20:24], 'big'), 116)

    def test_scale_1_and_border_0_are_accepted(self):
        '''scale 1 ve border 0 kabul edilir: 3x3 sıfır matrisi 3x3 piksel PNG olur.'''
        png = matrix_to_png([[0, 0, 0], [0, 0, 0], [0, 0, 0]], scale=1, border=0)
        self.assertEqual(png[:8], _SIG)
        self.assertEqual(int.from_bytes(png[16:20], 'big'), 3)
        self.assertEqual(int.from_bytes(png[20:24], 'big'), 3)

    def test_any_square_matrix_is_drawn(self):
        '''Geçerli QR olmayan kare matrisler (1x1, 4x4 sıfır, 4x4 bir, 33x33) da çizilir; boyut (n + 2 x border) x scale olur.'''
        cases = ([[1]], [[0] * 4 for _ in range(4)], [[1] * 4 for _ in range(4)], _symbol(33))
        for m in cases:
            n = len(m)
            with self.subTest(n=n):
                png = matrix_to_png(m, scale=2, border=1)
                self.assertEqual(png[:8], _SIG)
                self.assertEqual(int.from_bytes(png[16:20], 'big'), (n + 2) * 2)
                self.assertEqual(int.from_bytes(png[20:24], 'big'), (n + 2) * 2)

    def test_valid_qr_round_trip_default_settings(self):
        '''Geçerli QR sembolü varsayılan scale ve border ile çizilip png_to_matrix'e verilince aynı matris döner; koyu modül 1, açık modül 0.'''
        for n in (21, 25, 29):
            with self.subTest(n=n):
                self.assertEqual(png_to_matrix(matrix_to_png(_symbol(n))), _symbol(n))

    def test_round_trip_with_other_scale_and_border(self):
        '''Geçerli QR sembolü scale 2 ve border 1, ayrıca scale 5 ve border 4 ile çizilip çözülünce aynı matrisi verir.'''
        m = _symbol(21)
        self.assertEqual(png_to_matrix(matrix_to_png(m, scale=2, border=1)), m)
        self.assertEqual(png_to_matrix(matrix_to_png(m, scale=5, border=4)), m)

    def test_input_matrix_is_not_modified(self):
        '''matrix_to_png girdi matrisini değiştirmez: çağrıdan önceki ve sonraki içerik aynıdır.'''
        m = _symbol(21)
        before = [list(row) for row in m]
        matrix_to_png(m)
        self.assertEqual(m, before)

    def test_empty_matrix_raises_valueerror(self):
        '''Boş matris ([]) ValueError verir.'''
        with self.assertRaises(ValueError):
            matrix_to_png([])

    def test_non_square_matrix_raises_valueerror(self):
        '''Kare olmayan matris (3 satır, her satır 2 sütun; ya da 1 satır, 2 sütun) ValueError verir.'''
        with self.assertRaises(ValueError):
            matrix_to_png([[0, 1], [1, 0], [0, 0]])
        with self.assertRaises(ValueError):
            matrix_to_png([[1, 0]])

    def test_value_other_than_0_1_raises_valueerror(self):
        '''0 ve 1 dışında değer içeren matris (2 ya da -1) ValueError verir.'''
        with self.assertRaises(ValueError):
            matrix_to_png([[1, 2], [0, 1]])
        with self.assertRaises(ValueError):
            matrix_to_png([[1, -1], [0, 0]])

    def test_scale_below_1_raises_valueerror(self):
        '''scale 1'den küçükse (0 ve -1) ValueError verilir.'''
        m = _symbol(21)
        for scale in (0, -1):
            with self.subTest(scale=scale):
                with self.assertRaises(ValueError):
                    matrix_to_png(m, scale=scale)

    def test_border_below_0_raises_valueerror(self):
        '''border 0'dan küçükse (-1) ValueError verilir.'''
        with self.assertRaises(ValueError):
            matrix_to_png(_symbol(21), border=-1)


if __name__ == '__main__':
    unittest.main()
