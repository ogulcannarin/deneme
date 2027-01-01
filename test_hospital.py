import unittest
from hospital import Hospital

ICU = 'Yoğun Bakım'
GEN = 'Dahiliye'


def make_hospital():
    return Hospital([(ICU, {'icu': 2}), (GEN, {'standard': 2})])


class HospitalTest(unittest.TestCase):

    def test_admit_places_in_free_bed_of_ward_and_type(self):
        """Hospital([(servis, {tür: adet})]) ile kurulan serviste boş yatağa yerleşen hasta için admit yatak kimliği (str) döner; rapor 'occupied' alanı 1 sayar."""
        h = make_hospital()
        bed = h.admit('p1', GEN, 'standard', 3)
        self.assertIsInstance(bed, str)
        self.assertEqual(h.occupancy_report()[(GEN, 'standard')]['occupied'], 1)

    def test_admit_gives_distinct_bed_ids(self):
        """Hospital([('A', {'standard': 2})]) ile iki boş yatak; iki hasta için admit'in döndürdüğü yatak kimlikleri birbirinden farklıdır."""
        h = Hospital([('A', {'standard': 2})])
        a = h.admit('p1', 'A', 'standard', 3)
        b = h.admit('p2', 'A', 'standard', 3)
        self.assertNotEqual(a, b)

    def test_full_type_waits_without_fallback_to_other_type(self):
        """Hospital([('Servis', {'standard': 1, 'icu': 1})]); standard dolu iken admit None döner ve 'icu' yatağı 'free' alanında boş kalır."""
        h = Hospital([('Servis', {'standard': 1, 'icu': 1})])
        h.admit('p1', 'Servis', 'standard', 3)
        self.assertIsNone(h.admit('p2', 'Servis', 'standard', 3))
        self.assertEqual(h.occupancy_report()[('Servis', 'icu')]['free'], 1)

    def test_full_ward_does_not_use_other_ward_bed(self):
        """Hospital([('A', {'standard': 1}), ('B', {'standard': 1})]); A dolu iken admit None döner; B'nin 'free' alanı 1 kalır."""
        h = Hospital([('A', {'standard': 1}), ('B', {'standard': 1})])
        h.admit('p1', 'A', 'standard', 3)
        self.assertIsNone(h.admit('p2', 'A', 'standard', 3))
        self.assertEqual(h.occupancy_report()[('B', 'standard')]['free'], 1)

    def test_discharge_marks_bed_cleaning(self):
        """Hospital([('A', {'standard': 1})]); discharge boşalan yatağın kimliğini (str) döndürür; rapor 'cleaning'=1, 'free'=0."""
        h = Hospital([('A', {'standard': 1})])
        bed = h.admit('p1', 'A', 'standard', 3)
        freed = h.discharge('p1')
        self.assertEqual(freed, bed)
        r = h.occupancy_report()[('A', 'standard')]
        self.assertEqual(r['cleaning'], 1)
        self.assertEqual(r['free'], 0)

    def test_discharged_bed_not_given_before_cleaning(self):
        """Hospital([('A', {'standard': 1})]); taburculuktan sonra mark_cleaned çağrılmadan admit None döner (yatak yeni hastaya verilmez)."""
        h = Hospital([('A', {'standard': 1})])
        h.admit('p1', 'A', 'standard', 3)
        h.discharge('p1')
        self.assertIsNone(h.admit('p2', 'A', 'standard', 3))

    def test_mark_cleaned_makes_bed_available(self):
        """Hospital([('A', {'standard': 1})]); mark_cleaned sonrası bekleyen hasta yoksa admit aynı yatak kimliğini (str) verir."""
        h = Hospital([('A', {'standard': 1})])
        bed = h.admit('p1', 'A', 'standard', 3)
        h.discharge('p1')
        h.mark_cleaned(bed)
        self.assertEqual(h.admit('p2', 'A', 'standard', 3), bed)

    def test_icu_waiting_list_most_severe_first(self):
        """Hospital([(ad, {'icu': 1})]); icu bekleyenleri ciddiyete göre sıralanır (1 en ciddi): sev 3,1,2 için waiting_list ['b','c','a']."""
        h = Hospital([(ICU, {'icu': 1})])
        h.admit('p0', ICU, 'icu', 2)
        for pid, sev in (('a', 3), ('b', 1), ('c', 2)):
            self.assertIsNone(h.admit(pid, ICU, 'icu', sev))
        self.assertEqual(h.waiting_list(ICU, 'icu'), ['b', 'c', 'a'])

    def test_non_icu_waiting_list_keeps_arrival_order(self):
        """Hospital([('Dahiliye', {'standard': 1})]); ciddiyet bakılmadan standard bekleyenler geliş sırasıyla listelenir: ['a','b','c']."""
        h = Hospital([(GEN, {'standard': 1})])
        h.admit('p0', GEN, 'standard', 3)
        for pid, sev in (('a', 3), ('b', 1), ('c', 2)):
            self.assertIsNone(h.admit(pid, GEN, 'standard', sev))
        self.assertEqual(h.waiting_list(GEN, 'standard'), ['a', 'b', 'c'])

    def test_mark_cleaned_admits_most_severe_icu_waiting(self):
        """Hospital([(ad, {'icu': 1})]); icu yatağı temizlenince en ciddi bekleyen ('b', sev 1) o yatak kimliğini alır; kalan waiting_list ['c','a']."""
        h = Hospital([(ICU, {'icu': 1})])
        bed = h.admit('p0', ICU, 'icu', 2)
        for pid, sev in (('a', 3), ('b', 1), ('c', 2)):
            h.admit(pid, ICU, 'icu', sev)
        h.discharge('p0')
        h.mark_cleaned(bed)
        self.assertEqual(h.waiting_list(ICU, 'icu'), ['c', 'a'])
        self.assertEqual(h.discharge('b'), bed)

    def test_mark_cleaned_admits_first_waiting_standard(self):
        """Hospital([('Dahiliye', {'standard': 1})]); temizlenen standard yatağa geliş sırasında ilk bekleyen 'a' yerleşir; 'b' waiting_list'te kalır."""
        h = Hospital([(GEN, {'standard': 1})])
        bed = h.admit('p0', GEN, 'standard', 3)
        h.admit('a', GEN, 'standard', 3)
        h.admit('b', GEN, 'standard', 1)
        h.discharge('p0')
        h.mark_cleaned(bed)
        self.assertEqual(h.discharge('a'), bed)
        self.assertEqual(h.waiting_list(GEN, 'standard'), ['b'])

    def test_mark_cleaned_does_not_admit_other_type(self):
        """Hospital([(ICU, {'icu': 1}), (GEN, {'standard': 1})]); temizlenen icu yatağına standard bekleyen 'w' yerleşmez; 'w' bekler, icu 'free' alanı 1."""
        h = Hospital([(ICU, {'icu': 1}), (GEN, {'standard': 1})])
        icu_bed = h.admit('p0', ICU, 'icu', 1)
        h.admit('p1', GEN, 'standard', 3)
        self.assertIsNone(h.admit('w', GEN, 'standard', 3))
        h.discharge('p0')
        h.mark_cleaned(icu_bed)
        self.assertEqual(h.waiting_list(GEN, 'standard'), ['w'])
        self.assertEqual(h.occupancy_report()[(ICU, 'icu')]['free'], 1)

    def test_transfer_moves_patient_to_free_bed(self):
        """Hospital([('A', {'standard': 1}), ('B', {'standard': 1})]); nakil yeni yatak kimliğini (str) döner; A raporunda 'cleaning'=1, B'de 'occupied'=1."""
        h = Hospital([('A', {'standard': 1}), ('B', {'standard': 1})])
        h.admit('p1', 'A', 'standard', 3)
        new_bed = h.transfer('p1', 'B', 'standard')
        self.assertIsInstance(new_bed, str)
        r = h.occupancy_report()
        self.assertEqual(r[('A', 'standard')]['cleaning'], 1)
        self.assertEqual(r[('B', 'standard')]['occupied'], 1)

    def test_transfer_refused_returns_none_and_keeps_bed(self):
        """Hospital([('A', {'standard': 1}), ('B', {'standard': 1})]); hedefte boş yatak yoksa transfer None döner; hasta eski yatağında kalır (discharge eski yatak kimliğini verir)."""
        h = Hospital([('A', {'standard': 1}), ('B', {'standard': 1})])
        bed = h.admit('p1', 'A', 'standard', 3)
        h.admit('p2', 'B', 'standard', 3)
        self.assertIsNone(h.transfer('p1', 'B', 'standard'))
        self.assertEqual(h.discharge('p1'), bed)

    def test_transfer_refused_keeps_occupancy(self):
        """Hospital([('A', {'standard': 1}), ('B', {'standard': 1})]); reddedilen transfer doluluk raporunu değiştirmez: önce ve sonra rapor aynıdır."""
        h = Hospital([('A', {'standard': 1}), ('B', {'standard': 1})])
        h.admit('p1', 'A', 'standard', 3)
        h.admit('p2', 'B', 'standard', 3)
        before = h.occupancy_report()
        self.assertIsNone(h.transfer('p1', 'B', 'standard'))
        self.assertEqual(h.occupancy_report(), before)

    def test_transfer_old_bed_cleaning_until_marked(self):
        """Hospital([('A', {'standard': 1}), ('B', {'standard': 1})]); nakilden boşalan eski yatak mark_cleaned çağrılana kadar verilmez (admit None), sonra yeniden verilir."""
        h = Hospital([('A', {'standard': 1}), ('B', {'standard': 1})])
        old = h.admit('p1', 'A', 'standard', 3)
        h.transfer('p1', 'B', 'standard')
        self.assertIsNone(h.admit('p2', 'A', 'standard', 3))
        h.mark_cleaned(old)
        self.assertEqual(h.discharge('p2'), old)

    def test_occupancy_report_counts(self):
        """make_hospital() ile (ICU 'icu':2, GEN 'standard':2): rapor her (servis, tür) için total, occupied, cleaning, free, waiting sayılarını verir: ICU {2,1,1,0,1}, GEN {2,0,0,2,0}."""
        h = make_hospital()
        h.admit('p1', ICU, 'icu', 1)
        h.admit('p2', ICU, 'icu', 2)
        h.admit('p3', ICU, 'icu', 3)
        h.discharge('p1')
        r = h.occupancy_report()
        self.assertEqual(r[(ICU, 'icu')], {'total': 2, 'occupied': 1, 'cleaning': 1, 'free': 0, 'waiting': 1})
        self.assertEqual(r[(GEN, 'standard')], {'total': 2, 'occupied': 0, 'cleaning': 0, 'free': 2, 'waiting': 0})

    def test_occupancy_report_keys(self):
        """make_hospital() ile kurulan hastanenin doluluk raporu anahtarları tam olarak (servis, yatak türü) çiftleridir: (Yoğun Bakım, icu) ve (Dahiliye, standard)."""
        keys = set(make_hospital().occupancy_report().keys())
        self.assertEqual(keys, {(ICU, 'icu'), (GEN, 'standard')})
