import unittest
from su_faturasi import compute_bills

TIERS = [(10.0, 2.0), (None, 3.5)]
FLAT = [(None, 1.0)]
THREE = [(5.0, 1.0), (15.0, 2.0), (None, 4.0)]


class FaturaTesti(unittest.TestCase):
    def test_bir_fatura_her_ay_sirayla_doner(self):
        'Her girdi ayi icin sirayla bir sonuc (ay, tuketim, tutar) donmeli.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 130.0, 'A1'), ('2026-03', 145.0, 'A1')], TIERS)
        self.assertEqual([s[0] for s in sonuc], ['2026-01', '2026-02', '2026-03'])

    def test_bos_girdi_bos_liste_doner(self):
        'Hic okuma yoksa bos liste donmeli.'
        self.assertEqual(compute_bills([], TIERS), [])

    def test_tuketim_ardisik_okumalarin_farkidir(self):
        'Bir ayin tuketimi, bir onceki bilinen okumanin farki olmali (100->130->145: 30 ve 15).'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 130.0, 'A1'), ('2026-03', 145.0, 'A1')], FLAT)
        self.assertAlmostEqual(sonuc[1][1], 30.0)
        self.assertAlmostEqual(sonuc[2][1], 15.0)

    def test_ayni_okuma_sifir_tuketim_verir(self):
        'Okuma bir oncekiyle ayni ise tuketim 0 ve tutar 0 olmali.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 100.0, 'A1')], TIERS)
        self.assertAlmostEqual(sonuc[1][1], 0.0)
        self.assertAlmostEqual(sonuc[1][2], 0.0)

    def test_kademeli_tutar_iki_kademeye_yayilir(self):
        '25 m3 tuketim, ilk 10 m3 2.0 ve kalan 15 m3 3.5 ile 72.5 tutmali.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 125.0, 'A1')], TIERS)
        self.assertAlmostEqual(sonuc[1][2], 72.5)

    def test_ust_sinir_tam_degerinde_dahil(self):
        'Tuketim tam 10 m3 (ust sinir) iken tum tuketim 2.0 kademesinden 20.0 tutmali.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 110.0, 'A1')], TIERS)
        self.assertAlmostEqual(sonuc[1][1], 10.0)
        self.assertAlmostEqual(sonuc[1][2], 20.0)

    def test_ust_sinirin_bir_ustunde_ikinci_kademe(self):
        'Tuketim 11 m3 iken 10 m3 x 2.0 + 1 m3 x 3.5 = 23.5 tutmali.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 111.0, 'A1')], TIERS)
        self.assertAlmostEqual(sonuc[1][2], 23.5)

    def test_uc_kademe_hesabi(self):
        '20 m3 tuketim: 5 x 1.0 + 10 x 2.0 + 5 x 4.0 = 45.0 tutmali.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 120.0, 'A1')], THREE)
        self.assertAlmostEqual(sonuc[1][2], 45.0)

    def test_kademe_siniri_her_ay_yeniden_baslar(self):
        'Kademe sinirlari aylik kumulatiftir: her ayda 10 m3 tuketim 20.0 tutmali (Mart ayinda da).'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 110.0, 'A1'), ('2026-03', 120.0, 'A1')], TIERS)
        self.assertAlmostEqual(sonuc[1][2], 20.0)
        self.assertAlmostEqual(sonuc[2][2], 20.0)

    def test_okunmayan_ay_none_doner(self):
        'Okunamayan ayin tuketimi ve tutari None olmali.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', None, 'A1'), ('2026-03', 130.0, 'A1')], TIERS)
        self.assertIsNone(sonuc[1][1])
        self.assertIsNone(sonuc[1][2])

    def test_okuma_bosluktan_sonra_tum_donemi_kapsar(self):
        'Bosluktan sonraki okunan ay, son bilinen okumadan itibaren tum donemi kapsamali: 130-100 = 30.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', None, 'A1'), ('2026-03', 130.0, 'A1')], FLAT)
        self.assertAlmostEqual(sonuc[2][1], 30.0)
        self.assertAlmostEqual(sonuc[2][2], 30.0)

    def test_bosluktan_sonra_kademeli_tutar(self):
        'Bosluktan sonra 25 m3 tuketim kademeli hesaplanmali: tuketim 25.0, tutar 72.5.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', None, 'A1'), ('2026-03', 125.0, 'A1')], TIERS)
        self.assertAlmostEqual(sonuc[2][1], 25.0)
        self.assertAlmostEqual(sonuc[2][2], 72.5)

    def test_sayac_degisiminde_tuketim_iki_sayacin_toplamidir(self):
        'Degisim ayinda tuketim (eski sayacin son-onceki fark) + yeni sayac okumasi: (120-100)+5 = 25.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 120.0, 'A1'), ('2026-03', 5.0, 'B2')], FLAT)
        self.assertAlmostEqual(sonuc[2][1], 25.0)

    def test_degisim_ayinda_tutar_pozitif_ve_kademeli(self):
        'Degisim ayinin tutari 25 m3 icin kademeli hesapla 72.5 olmali ve negatif olmamali.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 120.0, 'A1'), ('2026-03', 5.0, 'B2')], TIERS)
        self.assertAlmostEqual(sonuc[2][2], 72.5)
        self.assertGreaterEqual(sonuc[2][2], 0.0)

    def test_sayac_degisiminden_sonra_yeni_sayac_farki(self):
        'Degisimden sonra yeni sayacin ardisik okumalarinin farki tuketim olmali: 12-5 = 7.'
        sonuc = compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 120.0, 'A1'), ('2026-03', 5.0, 'B2'), ('2026-04', 12.0, 'B2')], FLAT)
        self.assertAlmostEqual(sonuc[3][1], 7.0)

    def test_ayni_sayacta_dusen_okuma_valueerror(self):
        'Ayni sayacta okuma bir oncekinden kucukse ValueError firlatilmali.'
        with self.assertRaises(ValueError):
            compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', 90.0, 'A1')], TIERS)

    def test_bosluktan_sonra_dusen_okuma_valueerror(self):
        'Okunmayan aydan sonra ayni sayacta son bilinen okumadan kucuk okuma ValueError firlatmali.'
        with self.assertRaises(ValueError):
            compute_bills([('2026-01', 100.0, 'A1'), ('2026-02', None, 'A1'), ('2026-03', 90.0, 'A1')], TIERS)
