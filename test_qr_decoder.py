import unittest
from qr_decoder import decode_matrix, decode_info

_EXP = [0] * 512
_LOG = [0] * 256
_v = 1
for _i in range(255):
    _EXP[_i] = _v
    _LOG[_v] = _i
    _v <<= 1
    if _v & 0x100:
        _v ^= 0x11D
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _gmul(a, b):
    if a == 0 or b == 0:
        return 0
    return _EXP[_LOG[a] + _LOG[b]]


def _pmul(p, q):
    r = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            r[i + j] ^= _gmul(a, b)
    return r


def _rs_encode(data, ec):
    gen = [1]
    for i in range(ec):
        gen = _pmul(gen, [1, _EXP[i]])
    rem = list(data) + [0] * ec
    for i in range(len(data)):
        coef = rem[i]
        if coef:
            for j in range(1, len(gen)):
                rem[i + j] ^= _gmul(gen[j], coef)
    return rem[len(data):]


_ECC = {
    (1, 'L'): (7, [(1, 19)]),
    (1, 'M'): (10, [(1, 16)]),
    (1, 'Q'): (13, [(1, 13)]),
    (1, 'H'): (17, [(1, 9)]),
    (2, 'L'): (10, [(1, 34)]),
    (2, 'M'): (16, [(1, 28)]),
    (2, 'Q'): (22, [(1, 22)]),
    (2, 'H'): (28, [(1, 16)]),
    (40, 'L'): (30, [(19, 118), (6, 119)]),
}
_ALIGN = {1: [], 2: [6, 18], 40: [6, 30, 58, 86, 114, 142, 170]}
_CHARS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'
_LEVEL_CODE = {'L': 1, 'M': 0, 'Q': 3, 'H': 2}
_CC = {'num': (10, 12, 14), 'alnum': (9, 11, 13), 'byte': (8, 16, 16)}
_P1 = [(0, 8), (1, 8), (2, 8), (3, 8), (4, 8), (5, 8), (7, 8), (8, 8),
       (8, 7), (8, 5), (8, 4), (8, 3), (8, 2), (8, 1), (8, 0)]


def _p2(n):
    return [(n - 1 - b, 8) for b in range(7)] + [(8, n - 15 + b) for b in range(7, 15)]


def _bits_of(value, width):
    return [(value >> (width - 1 - k)) & 1 for k in range(width)]


def _cc(version, kind):
    idx = 0 if version <= 9 else (1 if version <= 26 else 2)
    return _CC[kind][idx]


def _stream(parts, version):
    bits = []
    for mode, payload in parts:
        if mode == 'num':
            bits += _bits_of(1, 4) + _bits_of(len(payload), _cc(version, 'num'))
            for k in range(0, len(payload), 3):
                g = payload[k:k + 3]
                bits += _bits_of(int(g), {3: 10, 2: 7, 1: 4}[len(g)])
        elif mode == 'alnum':
            bits += _bits_of(2, 4) + _bits_of(len(payload), _cc(version, 'alnum'))
            for k in range(0, len(payload), 2):
                g = payload[k:k + 2]
                if len(g) == 2:
                    bits += _bits_of(_CHARS.index(g[0]) * 45 + _CHARS.index(g[1]), 11)
                else:
                    bits += _bits_of(_CHARS.index(g[0]), 6)
        else:
            bits += _bits_of(4, 4) + _bits_of(len(payload), _cc(version, 'byte'))
            for byte in payload:
                bits += _bits_of(byte, 8)
    return bits


def _format_value(code, mask):
    bits = (code << 3) | mask
    r = bits << 10
    for i in range(14, 9, -1):
        if (r >> i) & 1:
            r ^= 0x537 << (i - 10)
    return ((bits << 10) | (r & 0x3FF)) ^ 0x5412


def _mask_bit(mask, i, j):
    if mask == 0:
        t = (i + j) % 2 == 0
    elif mask == 1:
        t = i % 2 == 0
    elif mask == 2:
        t = j % 3 == 0
    elif mask == 3:
        t = (i + j) % 3 == 0
    elif mask == 4:
        t = (i // 2 + j // 3) % 2 == 0
    elif mask == 5:
        t = (i * j) % 2 + (i * j) % 3 == 0
    elif mask == 6:
        t = ((i * j) % 2 + (i * j) % 3) % 2 == 0
    else:
        t = ((i + j) % 2 + (i * j) % 3) % 2 == 0
    return 1 if t else 0


def _function_mask(n, version):
    f = [[False] * n for _ in range(n)]
    for r in range(9):
        for c in range(9):
            f[r][c] = True
    for r in range(9):
        for c in range(n - 8, n):
            f[r][c] = True
    for r in range(n - 8, n):
        for c in range(9):
            f[r][c] = True
    for i in range(n):
        f[6][i] = True
        f[i][6] = True
    centers = _ALIGN[version]
    for r in centers:
        for c in centers:
            if (r <= 8 and c <= 8) or (r <= 8 and c >= n - 9) or (r >= n - 9 and c <= 8):
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    f[r + dr][c + dc] = True
    if version >= 7:
        for i in range(6):
            for k in range(3):
                f[i][n - 11 + k] = True
                f[n - 11 + k][i] = True
    return f


def _data_positions(n, func):
    out = []
    col = n - 1
    upward = True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(n - 1, -1, -1) if upward else range(n)
        for r in rows:
            for c in (col, col - 1):
                if not func[r][c]:
                    out.append((r, c))
        upward = not upward
        col -= 2
    return out


def _draw_patterns(m, n, version):
    for r0, c0 in ((0, 0), (0, n - 7), (n - 7, 0)):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r = r0 + dr
                c = c0 + dc
                if 0 <= r < n and 0 <= c < n:
                    inside = 0 <= dr <= 6 and 0 <= dc <= 6
                    dark = inside and (dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4))
                    m[r][c] = 1 if dark else 0
    for i in range(8, n - 8):
        m[6][i] = 1 if i % 2 == 0 else 0
        m[i][6] = 1 if i % 2 == 0 else 0
    centers = _ALIGN[version]
    for r in centers:
        for c in centers:
            if (r <= 8 and c <= 8) or (r <= 8 and c >= n - 9) or (r >= n - 9 and c <= 8):
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    m[r + dr][c + dc] = 0 if max(abs(dr), abs(dc)) == 1 else 1


def _render(n, version, sbits, code, mask):
    m = [[0] * n for _ in range(n)]
    _draw_patterns(m, n, version)
    fv = _format_value(code, mask)
    p2 = _p2(n)
    for b in range(15):
        bit = (fv >> b) & 1
        r, c = _P1[b]
        m[r][c] = bit
        r, c = p2[b]
        m[r][c] = bit
    m[n - 8][8] = 1
    cells = _data_positions(n, _function_mask(n, version))
    for k, (r, c) in enumerate(cells):
        bit = sbits[k] if k < len(sbits) else 0
        m[r][c] = bit ^ _mask_bit(mask, r, c)
    return m


def build_symbol(parts, version, level, mask=0):
    n = 17 + 4 * version
    ec, groups = _ECC[(version, level)]
    blocks = []
    for count, size in groups:
        blocks.extend([size] * count)
    total_data = sum(blocks)
    cap = total_data * 8
    bits = _stream(parts, version)
    if len(bits) > cap:
        raise ValueError('payload too long for symbol')
    bits += [0] * min(4, cap - len(bits))
    while len(bits) % 8:
        bits.append(0)
    data = []
    for k in range(0, len(bits), 8):
        v = 0
        for bit in bits[k:k + 8]:
            v = (v << 1) | bit
        data.append(v)
    pad = [0xEC, 0x11]
    k = 0
    while len(data) < total_data:
        data.append(pad[k % 2])
        k += 1
    dblocks = []
    pos = 0
    for size in blocks:
        dblocks.append(data[pos:pos + size])
        pos += size
    eblocks = [_rs_encode(d, ec) for d in dblocks]
    stream = []
    for i in range(max(blocks)):
        for d in dblocks:
            if i < len(d):
                stream.append(d[i])
    for i in range(ec):
        for e in eblocks:
            stream.append(e[i])
    sbits = []
    for byte in stream:
        sbits += _bits_of(byte, 8)
    return _render(n, version, sbits, _LEVEL_CODE[level], mask)


def _data_cells(version):
    n = 17 + 4 * version
    return _data_positions(n, _function_mask(n, version))


def _flip(m, cells):
    for r, c in cells:
        m[r][c] ^= 1


def _flip_codewords(m, version, indices):
    cells = _data_cells(version)
    for k in indices:
        _flip(m, cells[8 * k:8 * k + 8])


def _copy(m):
    return [row[:] for row in m]


def _frame(m, w):
    n = len(m)
    t = n + 2 * w
    out = [[0] * t for _ in range(t)]
    for r in range(n):
        for c in range(n):
            out[r + w][c + w] = m[r][c]
    return out


class QrDecoderAcceptanceTests(unittest.TestCase):

    def test_metin_tipi_ve_sayisal_mod(self):
        'Sayisal modlu v1-M sembolu 0123456789 metnini str olarak dondurur.'
        m = build_symbol([('num', '0123456789')], 1, 'M')
        out = decode_matrix(m)
        self.assertIsInstance(out, str)
        self.assertEqual(out, '0123456789')

    def test_sayisal_artik_gruplar(self):
        'Sayisal segment 3li gruplar ve 1 ya da 2 haneli artik gruplarla cozulur: 12345 ve 1234 aynen doner.'
        self.assertEqual(decode_matrix(build_symbol([('num', '12345')], 1, 'L')), '12345')
        self.assertEqual(decode_matrix(build_symbol([('num', '1234')], 1, 'Q')), '1234')

    def test_alfanumerik_mod(self):
        'Alfanumerik segment iki karakterlik ciftler ve tek artik karakterle cozulur: AC-42 ve HELLO WORLD $%*+-./: dogru doner.'
        self.assertEqual(decode_matrix(build_symbol([('alnum', 'AC-42')], 1, 'Q')), 'AC-42')
        self.assertEqual(decode_matrix(build_symbol([('alnum', 'HELLO WORLD $%*+-./:')], 2, 'Q')), 'HELLO WORLD $%*+-./:')

    def test_bayt_mod_iso_8859_1(self):
        'Bayt modu baytlari ISO-8859-1 ile cozer: b a9 74 e9 kodlu veri \xe9t\xe9 metnine donusur.'
        out = decode_matrix(build_symbol([('byte', bytes([0xE9, 0x74, 0xE9]))], 1, 'H'))
        self.assertEqual(out, '\xe9t\xe9')

    def test_segmentler_sirali(self):
        'Sayisal, alfanumerik ve bayt segmentleri sembolde sirasiyla birlesir: 123ABx donmeli.'
        parts = [('num', '123'), ('alnum', 'AB'), ('byte', b'x')]
        self.assertEqual(decode_matrix(build_symbol(parts, 2, 'M')), '123ABx')

    def test_dort_hata_duzeltme_seviyesi(self):
        'L, M, Q ve H hata duzeltme seviyelerinin her biri ile uretilen v1 sembolu 2024 metnini dondurur.'
        for level in 'LMQH':
            with self.subTest(level=level):
                self.assertEqual(decode_matrix(build_symbol([('num', '2024')], 1, level)), '2024')

    def test_sekiz_maske_deseni(self):
        'Maske desenlerinin her biri (0 ile 7) ile uretilen sembol AC-42 metnini dogru cozer.'
        for mask in range(8):
            with self.subTest(mask=mask):
                m = build_symbol([('alnum', 'AC-42')], 1, 'L', mask)
                self.assertEqual(decode_matrix(m), 'AC-42')

    def test_surum_1_ve_40(self):
        "Sürüm 1 (21x21, L) sayısal '0123456789' ve sürüm 40 (177x177, L, 25 blok) bayt modunda 'ABCDEFGHIJ'x20 ASCII sembolleri, metin olarak tam döner."
        self.assertEqual(decode_matrix(build_symbol([('num', '0123456789')], 1, 'L')), '0123456789')
        payload = ('ABCDEFGHIJ' * 20).encode('ascii')
        self.assertEqual(decode_matrix(build_symbol([('byte', payload)], 40, 'L')), payload.decode('ascii'))

    def test_surum_siniri_disinda_kenar(self):
        'Kenar 17 (surum 0) ve 181 (surum 41) icin ValueError verilir.'
        with self.assertRaises(ValueError):
            decode_matrix([[0] * 17 for _ in range(17)])
        with self.assertRaises(ValueError):
            decode_matrix([[0] * 181 for _ in range(181)])

    def test_gecersiz_kenar_uzunlugu(self):
        'Kenar 20 ve 22 (21+4*(surum-1) bicimi disinda) icin ValueError verilir.'
        with self.assertRaises(ValueError):
            decode_matrix([[0] * 20 for _ in range(20)])
        with self.assertRaises(ValueError):
            decode_matrix([[0] * 22 for _ in range(22)])

    def test_kare_olmayan_matris(self):
        "Sürüm 1 L alfanümerik 'AC-42' sembolü 'AC-42' döner; her satırının son sütunu atılmış (kare olmayan) matris ValueError fırlatır."
        m = build_symbol([('alnum', 'AC-42')], 1, 'L')
        self.assertEqual(decode_matrix(m), 'AC-42')
        with self.assertRaises(ValueError):
            decode_matrix([row[:-1] for row in m])

    def test_bos_matris(self):
        'Bos matris icin ValueError verilir.'
        with self.assertRaises(ValueError):
            decode_matrix([])

    def test_satir_sirasi_ust_alt(self):
        'Satirlar ustten alta siralidir: satir sirasi ters cevrilen matris AC-42 metnini vermez (ValueError ya da farkli metin).'
        m = build_symbol([('alnum', 'AC-42')], 1, 'L')
        self.assertEqual(decode_matrix(m), 'AC-42')
        reversed_rows = m[::-1]
        try:
            out = decode_matrix(reversed_rows)
        except ValueError:
            return
        self.assertNotEqual(out, 'AC-42')

    def test_sutun_sirasi_sol_sag(self):
        'Her satirda sutunlar soldan saga siralidir: sutun sirasi ters cevrilen matris AC-42 metnini vermez (ValueError ya da farkli metin).'
        m = build_symbol([('alnum', 'AC-42')], 1, 'L')
        self.assertEqual(decode_matrix(m), 'AC-42')
        mirrored = [row[::-1] for row in m]
        try:
            out = decode_matrix(mirrored)
        except ValueError:
            return
        self.assertNotEqual(out, 'AC-42')

    def test_koyu_1_acik_0(self):
        'Deger 1 koyu, 0 acik modüldur: tum modüller ters cevrilen sembol AC-42 metnini vermez (ValueError ya da farkli metin).'
        m = build_symbol([('alnum', 'AC-42')], 1, 'L')
        self.assertEqual(decode_matrix(m), 'AC-42')
        inverted = [[1 - x for x in row] for row in m]
        try:
            out = decode_matrix(inverted)
        except ValueError:
            return
        self.assertNotEqual(out, 'AC-42')

    def test_hata_duzeltme_kapasitesi_sinirinda(self):
        'v1-M sembolunde 5 kod sozcugu (duzeltme kapasitesi) bozulsa da AC-42 metni dogru cozulur.'
        m = _copy(build_symbol([('alnum', 'AC-42')], 1, 'M'))
        _flip_codewords(m, 1, [0, 4, 9, 15, 25])
        self.assertEqual(decode_matrix(m), 'AC-42')

    def test_kapasite_asiminda_hata(self):
        'v1-M sembolunde 6 kod sozcugu bozulursa (kapasite asimi) ValueError verilir.'
        m = _copy(build_symbol([('alnum', 'AC-42')], 1, 'M'))
        _flip_codewords(m, 1, [0, 4, 9, 15, 20, 25])
        with self.assertRaises(ValueError):
            decode_matrix(m)

    def test_bicim_bilgisi_tek_hata(self):
        'Bicim bilgisinin bir kopyasindaki tek bozuk modul duzeltilir: v1-L AC-42 sembolu yine dogru cozulur.'
        m = _copy(build_symbol([('alnum', 'AC-42')], 1, 'L'))
        m[0][8] ^= 1
        self.assertEqual(decode_matrix(m), 'AC-42')

    def test_sessiz_bolge_cerceve_atilir(self):
        'Dort kenari de ayni genislikte tamamen 0 olan cerceve (genislik 1 ve 4) atilir; icerideki v1-L AC-42 sembolu AC-42 olarak cozulur.'
        m = build_symbol([('alnum', 'AC-42')], 1, 'L')
        self.assertEqual(decode_matrix(_frame(m, 1)), 'AC-42')
        self.assertEqual(decode_matrix(_frame(m, 4)), 'AC-42')

    def test_sessiz_bolge_buyuk_cerceve(self):
        'Genislik 10 olan sessiz bolge cercevesi atilir: v1-Q 2024 sembolu 41x41 matristen 2024 olarak cozulur.'
        m = build_symbol([('num', '2024')], 1, 'Q')
        self.assertEqual(decode_matrix(_frame(m, 10)), '2024')

    def test_cerceve_kenari_dolu(self):
        "Temiz çerçeveli sembol decode_matrix ile 'AC-42' olarak çözülür; çerçevenin sağ kenarında satır 5, sütun 24 hücresine 1 konursa ValueError verilir."
        m = build_symbol([('alnum', 'AC-42')], 1, 'L')
        framed = _frame(m, 2)
        self.assertEqual(decode_matrix(framed), 'AC-42')
        dirty = _copy(framed)
        dirty[5][24] = 1
        with self.assertRaises(ValueError):
            decode_matrix(dirty)

    def test_esit_olmayan_cerceve(self):
        'Cerceve genislikleri esit degilse (ust 1, alt 3, sol 1, sag 3) ValueError verilir; ayni sembol esit cerceveyle (2) AC-42 doner.'
        m = build_symbol([('alnum', 'AC-42')], 1, 'L')
        self.assertEqual(decode_matrix(_frame(m, 2)), 'AC-42')
        uneq = [[0] * 25 for _ in range(25)]
        for r in range(21):
            for c in range(21):
                uneq[r + 1][c + 1] = m[r][c]
        with self.assertRaises(ValueError):
            decode_matrix(uneq)

    def test_tamamen_sifir_matris(self):
        'Cerceve atildiktan sonra hicbir sey kalmayan tamamen 0 matris ValueError verir; ayni sembol cerceveli (4) AC-42 doner.'
        m = build_symbol([('alnum', 'AC-42')], 1, 'L')
        self.assertEqual(decode_matrix(_frame(m, 4)), 'AC-42')
        with self.assertRaises(ValueError):
            decode_matrix([[0] * 29 for _ in range(29)])

    def test_kalan_boyut_gecersiz(self):
        'Cerceve atildiktan sonra kalan boyut 23 (gecersiz) ise ValueError verilir; kalan 21 boyutlu sembol cerceveli AC-42 doner.'
        m = build_symbol([('alnum', 'AC-42')], 1, 'L')
        self.assertEqual(decode_matrix(_frame(m, 1)), 'AC-42')
        inner = [[1] * 23 for _ in range(23)]
        with self.assertRaises(ValueError):
            decode_matrix(_frame(inner, 1))


class QrDecodeInfoTests(unittest.TestCase):

    def test_info_anahtarlar(self):
        'decode_info bir dict dondurur; anahtarlari tam olarak text, version, level, mask ve segments, segments de bir liste.'
        info = decode_info(build_symbol([('alnum', 'AC-42')], 1, 'L'))
        self.assertIsInstance(info, dict)
        self.assertEqual(set(info.keys()), {'text', 'version', 'level', 'mask', 'segments'})
        self.assertIsInstance(info['segments'], list)

    def test_info_metin_ayni(self):
        'decode_info["text"] decode_matrix ile ayni metindir: v1-M sayisal 2024 icin ikisi de 2024 doner.'
        m = build_symbol([('num', '2024')], 1, 'M')
        self.assertEqual(decode_info(m)['text'], decode_matrix(m))
        self.assertEqual(decode_info(m)['text'], '2024')

    def test_info_surum(self):
        'version sembol surumudur (int): v1 icin 1, v2 icin 2 ve v40 icin 40 doner.'
        cases = ((1, [('num', '1')]), (2, [('num', '1')]), (40, [('byte', b'A')]))
        for version, parts in cases:
            with self.subTest(version=version):
                info = decode_info(build_symbol(parts, version, 'L'))
                self.assertIsInstance(info['version'], int)
                self.assertEqual(info['version'], version)

    def test_info_seviye(self):
        'level hata duzeltme seviyesidir: L, M, Q ve H icin ayri ayri "L", "M", "Q" ve "H" doner.'
        for level in 'LMQH':
            with self.subTest(level=level):
                info = decode_info(build_symbol([('num', '2024')], 1, level))
                self.assertEqual(info['level'], level)

    def test_info_maske(self):
        'mask 0-7 arasi maske numarasidir: her maske ile uretilen sembol icin decode_info ayni numarayi verir.'
        for mask in range(8):
            with self.subTest(mask=mask):
                info = decode_info(build_symbol([('alnum', 'AC-42')], 1, 'L', mask))
                self.assertIsInstance(info['mask'], int)
                self.assertEqual(info['mask'], mask)

    def test_info_segmentler_sirali(self):
        'segments koddaki sirayla {"mode", "text"} sozlukleri doner: sayisal 123, alfanumerik AB, bayt x.'
        parts = [('num', '123'), ('alnum', 'AB'), ('byte', b'x')]
        info = decode_info(build_symbol(parts, 2, 'M'))
        self.assertEqual(info['segments'], [
            {'mode': 'numeric', 'text': '123'},
            {'mode': 'alphanumeric', 'text': 'AB'},
            {'mode': 'byte', 'text': 'x'},
        ])

    def test_info_segment_birlesimi(self):
        'Segment metinleri sirayla birlestirilince decode_matrix metni olusur: 123ABx icin 123, AB ve x ayri ayri doner.'
        parts = [('num', '123'), ('alnum', 'AB'), ('byte', b'x')]
        m = build_symbol(parts, 2, 'M')
        info = decode_info(m)
        texts = [seg['text'] for seg in info['segments']]
        self.assertEqual(texts, ['123', 'AB', 'x'])
        self.assertEqual(''.join(texts), decode_matrix(m))

    def test_info_segment_yok(self):
        'Kodda hic veri segmenti yoksa segments bos liste ve text bos metin olur.'
        info = decode_info(build_symbol([], 1, 'L'))
        self.assertEqual(info['segments'], [])
        self.assertEqual(info['text'], '')

    def test_info_gecersiz_girdi(self):
        'decode_info, decode_matrix ile ayni gecersiz girdilerde ValueError verir: bos matris, 17, 20 ve 181 kenarli matrisler, kare olmayan matris.'
        m = build_symbol([('alnum', 'AC-42')], 1, 'L')
        bad = [
            [],
            [[0] * 17 for _ in range(17)],
            [[0] * 20 for _ in range(20)],
            [[0] * 181 for _ in range(181)],
            [row[:-1] for row in m],
        ]
        for matrix in bad:
            with self.subTest(size=len(matrix)):
                with self.assertRaises(ValueError):
                    decode_info(matrix)

    def test_info_cerceve_kabul(self):
        'decode_info genislik 2 sessiz bolge cercevesini kabul eder ve icerideki AC-42 sembolunu AC-42 olarak cozer.'
        m = build_symbol([('alnum', 'AC-42')], 1, 'L')
        self.assertEqual(decode_info(_frame(m, 2))['text'], 'AC-42')


if __name__ == '__main__':
    unittest.main()
