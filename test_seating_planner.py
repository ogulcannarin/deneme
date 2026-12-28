import unittest

from seating_planner import seat_guests, format_table_list


def flat(plan):
    result = []
    for names in plan.values():
        result.extend(names)
    return result


def table_of(plan, name):
    for table, names in plan.items():
        if name in names:
            return table
    return None


class SeatingTests(unittest.TestCase):

    def test_her_misafir_tek_masada(self):
        """Her davetli tam olarak bir masaya yerlesir (r1)."""
        plan = seat_guests({'T1': 3, 'T2': 2}, ['A', 'B', 'C', 'D', 'E'])
        names = flat(plan)
        self.assertEqual(sorted(names), ['A', 'B', 'C', 'D', 'E'])
        self.assertEqual(len(names), len(set(names)))

    def test_masa_kapasitesi_asilmaz(self):
        """Hicbir masada kapasiteden fazla kisi oturmaz (r2)."""
        plan = seat_guests({'T1': 2, 'T2': 2}, ['A', 'B', 'C', 'D'])
        self.assertTrue(len(plan['T1']) <= 2)
        self.assertTrue(len(plan['T2']) <= 2)
        self.assertEqual(len(flat(plan)), 4)

    def test_tam_kapasite_kabul(self):
        """Masa kapasitesi tam dolulukta kabul edilir: 2 kisilik masaya 2 kisi oturur (r2)."""
        plan = seat_guests({'T1': 2}, ['A', 'B'])
        self.assertEqual(sorted(plan['T1']), ['A', 'B'])

    def test_toplam_koltuk_yetersiz_hata(self):
        """Davetli sayisi toplam koltuktan fazlaysa ValueError verilir ve kimse oturtulmaz (r2, q2)."""
        with self.assertRaises(ValueError):
            seat_guests({'T1': 1}, ['A', 'B'])

    def test_aile_ayni_masada(self):
        """Aile uyeleri ayni tek masaya oturur (r3)."""
        plan = seat_guests({'T1': 2, 'T2': 3}, ['A', 'B', 'C', 'D'], families=[['A', 'B']])
        self.assertEqual(table_of(plan, 'A'), table_of(plan, 'B'))
        self.assertIsNotNone(table_of(plan, 'A'))

    def test_aile_masaya_sigmiyor_hata(self):
        """Hicbir masaya sigmayan bir aile icin ValueError verilir (r3, q2, q7)."""
        with self.assertRaises(ValueError):
            seat_guests({'T1': 2, 'T2': 3}, ['A', 'B', 'C', 'D', 'E'], families=[['A', 'B', 'C', 'D']])

    def test_ayri_tutulanlar_farkli_masa(self):
        """Birbiriyle oturmak istemeyen iki davetli farkli masalara oturur (r4)."""
        plan = seat_guests({'T1': 2, 'T2': 2}, ['A', 'B'], avoid=[('A', 'B')])
        self.assertNotEqual(table_of(plan, 'A'), table_of(plan, 'B'))

    def test_ayri_tutulanlar_ucuncu_masa(self):
        """Ayri tutulan ciftler, uc davetli ve iki masa varken de ayni masaya konmaz (r4)."""
        plan = seat_guests({'T1': 2, 'T2': 1}, ['A', 'B', 'C'], avoid=[('A', 'B')])
        self.assertNotEqual(table_of(plan, 'A'), table_of(plan, 'B'))
        self.assertEqual(sorted(flat(plan)), ['A', 'B', 'C'])

    def test_gelmeyen_yerlesmez(self):
        """Gelmeyeceğini bildiren davetli hicbir masada listelenmez (r1, r5)."""
        plan = seat_guests({'T1': 3}, ['A', 'B', 'C'], declined={'C'})
        self.assertEqual(sorted(flat(plan)), ['A', 'B'])

    def test_gelmeyenin_koltugu_bosalir(self):
        """Gelmeyenin koltugu bos kalir ve baska davetli oturabilir: 2 kisilik masada C gelmeyince A ve B oturur (q4, r5)."""
        plan = seat_guests({'T1': 2}, ['A', 'B', 'C'], declined={'C'})
        self.assertEqual(sorted(plan['T1']), ['A', 'B'])

    def test_aile_ici_ayri_istek_bolunur(self):
        """Ailede birbirini istemeyen iki uye, aile bolunerek farkli masalara oturur (q8)."""
        plan = seat_guests({'T1': 2, 'T2': 2}, ['A', 'B', 'C'], families=[['A', 'B']], avoid=[('A', 'B')])
        self.assertNotEqual(table_of(plan, 'A'), table_of(plan, 'B'))
        self.assertEqual(sorted(flat(plan)), ['A', 'B', 'C'])

    def test_aile_ve_ayri_birlikte(self):
        """Aile birlikte oturur, ayri tutulan davetli ailenin masasina konmaz (r3, r4)."""
        plan = seat_guests({'T1': 2, 'T2': 2}, ['A', 'B', 'C'], families=[['A', 'B']], avoid=[('A', 'C')])
        self.assertEqual(table_of(plan, 'A'), table_of(plan, 'B'))
        self.assertNotEqual(table_of(plan, 'A'), table_of(plan, 'C'))

    def test_seat_sonucu_listeye_gider(self):
        """format_table_list bir str dondurur; seat_guests({'T1': 2}, ['B','A']) sonucu icin tam olarak 'T1: A, B' (q5, r6)."""
        plan = seat_guests({'T1': 2}, ['B', 'A'])
        self.assertEqual(format_table_list(plan), 'T1: A, B')

    def test_masa_listesi_satirlari(self):
        """format_table_list bir str dondurur; her masa icin satir yeni satir karakteriyle ayrilir: '<masa>: <misafir>, <misafir>' (q5, r6)."""
        plan = {'T1': ['Ali', 'Ayse'], 'T2': ['Zeynep']}
        lines = format_table_list(plan).splitlines()
        self.assertEqual(lines, ['T1: Ali, Ayse', 'T2: Zeynep'])

    def test_masa_listesi_sirali(self):
        """format_table_list bir str dondurur (satirlar yeni satir karakteriyle ayrilir); masa satirlari masa adina, misafir adlari alfabetik siralanir (q5, r6)."""
        plan = {'T2': ['Zeynep', 'Ali'], 'T1': ['Mehmet']}
        lines = format_table_list(plan).splitlines()
        self.assertEqual(lines, ['T1: Mehmet', 'T2: Ali, Zeynep'])
