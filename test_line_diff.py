import unittest

from line_diff import diff, apply, stats


def lcs_len(a, b):
    n = len(a)
    m = len(b)
    t = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            if a[i] == b[j]:
                t[i][j] = t[i + 1][j + 1] + 1
            else:
                t[i][j] = max(t[i + 1][j], t[i][j + 1])
    return t[0][0]


def old_side(ops):
    return [line for op, line in ops if op in ('=', '-')]


def new_side(ops):
    return [line for op, line in ops if op in ('=', '+')]


def big_inputs():
    a = ['s%d' % ((i * i) % 37) for i in range(300)]
    b = ['s%d' % ((i * 5 + 3) % 37) for i in range(250)]
    return a, b


class DiffTests(unittest.TestCase):
    def test_ornek_diff_tam_olarak_beklenen(self):
        'diff([x,y,z],[x,q,z]) tam olarak [(=,x),(-,y),(+,q),(=,z)] dondurmeli.'
        result = diff(['x', 'y', 'z'], ['x', 'q', 'z'])
        self.assertEqual(result, [('=', 'x'), ('-', 'y'), ('+', 'q'), ('=', 'z')])

    def test_islem_kodlari_yalniz_uclu(self):
        'Her islem iki elemanli bir demet olmali ve kodu yalniz =, - veya + olmali.'
        ops = diff(['a', 'b', 'c'], ['b', 'd'])
        for op in ops:
            self.assertEqual(len(op), 2)
            self.assertIn(op[0], ('=', '-', '+'))

    def test_bos_girdiler(self):
        'diff([],[]) bos liste dondurmeli; bos a ile dolu b yalniz + islemleri vermeli.'
        self.assertEqual(diff([], []), [])
        self.assertEqual(diff([], ['p', 'q']), [('+', 'p'), ('+', 'q')])
        self.assertEqual(diff(['p'], []), [('-', 'p')])

    def test_ayni_listeler_yalniz_esittir(self):
        'Ayni iki listenin farki satir sayisi kadar = islemi olmali ve baska islem icermemeli.'
        a = ['u', 'v', 'w']
        self.assertEqual(diff(a, list(a)), [('=', 'u'), ('=', 'v'), ('=', 'w')])

    def test_eski_metin_geri_kazanilir(self):
        'diff sonucundaki = ve - islemlerinin sirayla satirlari a listesine esit olmali.'
        a = ['a', 'b', 'a', 'c', 'd']
        b = ['b', 'a', 'd', 'e', 'c']
        self.assertEqual(old_side(diff(a, b)), a)

    def test_yeni_metin_geri_kazanilir(self):
        'diff sonucundaki = ve + islemlerinin sirayla satirlari b listesine esit olmali.'
        a = ['a', 'b', 'a', 'c', 'd']
        b = ['b', 'a', 'd', 'e', 'c']
        self.assertEqual(new_side(diff(a, b)), b)

    def test_esit_sayisi_lcs_uzunluguna_esit(self):
        'diff sonucundaki = islemlerinin sayisi a ile b arasindaki LCS uzunluguna esit olmali.'
        pairs = [
            (['x', 'y', 'z'], ['x', 'q', 'z']),
            (['a', 'b', 'a', 'b'], ['b', 'a', 'b', 'a']),
            (['a', 'a', 'b'], ['a']),
            (['p', 'q', 'r', 's'], ['s', 'r', 'q', 'p']),
        ]
        for a, b in pairs:
            equal_count = sum(1 for op in diff(a, b) if op[0] == '=')
            self.assertEqual(equal_count, lcs_len(a, b))

    def test_tekrarli_satirlar_lcs(self):
        'Tekrarli satirlarda [a,a] ile [a] icin tam bir = ve bir - olmali, + olmamali.'
        ops = diff(['a', 'a'], ['a'])
        self.assertEqual(sum(1 for op in ops if op[0] == '='), 1)
        self.assertEqual(sum(1 for op in ops if op[0] == '-'), 1)
        self.assertEqual(sum(1 for op in ops if op[0] == '+'), 0)

    def test_degisiklik_blogunda_once_silme_sonra_ekleme(self):
        'a=[x,y,z,w], b=[v,x,u,z,t] icin tam olarak +v,=x,-y,+u,=z,-w,+t sirasi donmeli (her blokta once -, sonra +).'
        a = ['x', 'y', 'z', 'w']
        b = ['v', 'x', 'u', 'z', 't']
        expected = [('+', 'v'), ('=', 'x'), ('-', 'y'), ('+', 'u'), ('=', 'z'), ('-', 'w'), ('+', 't')]
        self.assertEqual(diff(a, b), expected)

    def test_ekleme_sonrasi_silme_gelmez(self):
        'Hicbir + islemi hemen ardindan bir - islemi tasimamali.'
        pairs = [
            (['p', 'q'], ['r', 's']),
            (['x', 'y', 'z'], ['w', 'x', 'v', 'z']),
            (['a', 'b', 'c', 'd'], ['c', 'x', 'd', 'y']),
        ]
        for a, b in pairs:
            ops = diff(a, b)
            for k in range(len(ops) - 1):
                self.assertFalse(ops[k][0] == '+' and ops[k + 1][0] == '-')

    def test_yuz_satirdan_buyuk_girdi_dogru_fark(self):
        'Yuz satirdan uzun iki girdide eski ve yeni metin geri kazanilmali ve = sayisi LCS uzunluguna esit olmali.'
        a, b = big_inputs()
        ops = diff(a, b)
        self.assertEqual(old_side(ops), a)
        self.assertEqual(new_side(ops), b)
        self.assertEqual(sum(1 for op in ops if op[0] == '='), lcs_len(a, b))

    def test_apply_ornek_uygular(self):
        'apply ornek islemleri x,y,z listesine uygulayinca x,q,z listesini vermeli.'
        ops = [('=', 'x'), ('-', 'y'), ('+', 'q'), ('=', 'z')]
        self.assertEqual(apply(['x', 'y', 'z'], ops), ['x', 'q', 'z'])

    def test_apply_diff_ile_b_yi_verir(self):
        'apply(a, diff(a, b)) sonucu b listesine esit olmali.'
        a = ['a', 'b', 'c', 'a']
        b = ['c', 'a', 'b', 'd']
        self.assertEqual(apply(a, diff(a, b)), b)

    def test_apply_yeni_liste_dondurur_ve_a_degismez(self):
        'apply yeni bir liste dondurmeli ve girdi listesi a degismeden kalmali.'
        a = ['x', 'y', 'z']
        original = list(a)
        ops = [('=', 'x'), ('-', 'y'), ('+', 'q'), ('=', 'z')]
        result = apply(a, ops)
        self.assertIsNot(result, a)
        self.assertEqual(result, ['x', 'q', 'z'])
        self.assertEqual(a, original)

    def test_apply_esit_satir_eslesmezse_hata(self):
        'apply, = islemi a nin sonraki satirini tutmazsa ValueError vermeli.'
        with self.assertRaises(ValueError):
            apply(['x'], [('=', 'y')])

    def test_apply_silme_eslesmezse_hata(self):
        'apply, - islemi a nin sonraki satirini tutmazsa ValueError vermeli.'
        with self.assertRaises(ValueError):
            apply(['x'], [('-', 'y')])

    def test_apply_a_tuketilmezse_hata(self):
        'Islemler a nin tum satirlarini tuketmezse apply ValueError vermeli.'
        with self.assertRaises(ValueError):
            apply(['x', 'y'], [('=', 'x')])

    def test_apply_a_fazla_islem_hata(self):
        'a bittikten sonra gelen = islemi ValueError vermeli.'
        with self.assertRaises(ValueError):
            apply(['x'], [('=', 'x'), ('=', 'y')])

    def test_apply_bos_a_ekleme(self):
        'Bos a ve yalniz + islemleriyle apply, eklenen satirlari sirayla donmeli; bos islemler bos liste vermeli.'
        self.assertEqual(apply([], [('+', 'n')]), ['n'])
        self.assertEqual(apply([], []), [])

    def test_apply_bilinmeyen_islem_hata(self):
        'Bilinmeyen islem turu ValueError vermeli.'
        with self.assertRaises(ValueError):
            apply(['x'], [('?', 'x')])

    def test_stats_ornek(self):
        'stats ornek fark icin added=1, removed=1, unchanged=2 donmeli.'
        ops = diff(['x', 'y', 'z'], ['x', 'q', 'z'])
        self.assertEqual(stats(ops), {'added': 1, 'removed': 1, 'unchanged': 2})

    def test_stats_bos(self):
        'Bos islem listesi icin stats added, removed ve unchanged anahtarlarini sifir ile dondurmeli.'
        self.assertEqual(stats([]), {'added': 0, 'removed': 0, 'unchanged': 0})

    def test_stats_sayimlari_toplam(self):
        'stats added = len(b)-LCS, removed = len(a)-LCS, unchanged = LCS olmali.'
        a = ['a', 'b', 'c', 'd', 'e']
        b = ['b', 'x', 'd', 'e', 'y', 'z']
        lcs = lcs_len(a, b)
        self.assertEqual(stats(diff(a, b)), {'added': len(b) - lcs, 'removed': len(a) - lcs, 'unchanged': lcs})


if __name__ == '__main__':
    unittest.main()
