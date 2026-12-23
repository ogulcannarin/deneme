import datetime
import unittest
from nobet_kisi import Kisi
from nobet_plan import planla
from nobet_rapor import ozet, metin


def g(n):
    return datetime.date(2027, 3, n)


class KisiTests(unittest.TestCase):
    def test_kisi_adla_olusur(self):
        """Kisi(ad) ile oluşturulan nesnenin ad özniteliği verilen adı tutar (r1)."""
        self.assertEqual(Kisi('Ali').ad, 'Ali')

    def test_bos_ad_hatasi(self):
        """Ad boş ya da yalnız boşluklardan oluşuyorsa Kisi ValueError fırlatır (r2)."""
        for ad in ['', '   ']:
            with self.assertRaises(ValueError):
                Kisi(ad)

    def test_ad_saklanir(self):
        "Kisi(ad) oluşturulduğunda `ad` özniteliği verilen metni aynen saklar; örneğin 'Ali Yılmaz' girilince `ad` tam olarak 'Ali Yılmaz' olmalı (kırpma ya da büyük harf dönüşümü yok)."
        self.assertEqual(Kisi('Ali Yılmaz').ad, 'Ali Yılmaz')

    def test_izinler_varsayilan_bos(self):
        """izinler verilmezse Kisi.izinler boş bir demettir (r4)."""
        self.assertEqual(Kisi('Ali').izinler, ())

    def test_izinler_tekrarsiz_sirali_demet(self):
        """Kisi.izinler tekrarsız, eskiden yeniye sıralı ve tuple tipindedir (r4)."""
        k = Kisi('Ali', [g(3), g(1), g(3), g(2)])
        self.assertIsInstance(k.izinler, tuple)
        self.assertEqual(k.izinler, (g(1), g(2), g(3)))

    def test_musait_izin_gunu_false(self):
        """musait(gun) kişi o gün izinliyse False döndürür (r5)."""
        k = Kisi('Ali', [g(2)])
        self.assertFalse(k.musait(g(2)))

    def test_musait_diger_gun_true(self):
        """musait(gun) kişi o gün izinli değilse True döndürür (r5)."""
        k = Kisi('Ali', [g(2)])
        self.assertTrue(k.musait(g(1)))
        self.assertTrue(k.musait(g(3)))


class PlanTests(unittest.TestCase):
    def test_planla_sirali_gunler(self):
        """planla baslangıc gününden başlayarak gun_sayisi ardışık datetime.date günü listeler (r6, r24)."""
        r = planla([Kisi('Ali'), Kisi('Veli')], g(1), 4)
        self.assertEqual(len(r), 4)
        self.assertEqual([x[0] for x in r], [g(1), g(2), g(3), g(4)])
        for x in r:
            self.assertIsInstance(x[0], datetime.date)

    def test_her_gun_tek_kayit(self):
        """Plandaki her gün tam bir (gun, ad) kaydıdır ve ad kişi adlarından biridir (r7)."""
        r = planla([Kisi('Ali'), Kisi('Veli')], g(1), 5)
        self.assertEqual(len(r), 5)
        self.assertEqual(len(set(x[0] for x in r)), 5)
        for x in r:
            self.assertEqual(len(x), 2)
            self.assertIn(x[1], ('Ali', 'Veli'))

    def test_esitlikte_liste_sirasi(self):
        """Nöbet sayıları eşitken kisiler listesinde önce gelen kişi seçilir; sayılar dengelenir (r9, r10)."""
        r = planla([Kisi('Ali'), Kisi('Veli')], g(1), 4)
        self.assertEqual(r, [(g(1), 'Ali'), (g(2), 'Veli'), (g(3), 'Ali'), (g(4), 'Veli')])

    def test_en_az_nobet_secilir(self):
        """Seçim o ana kadar en az nöbet tutan kişiye yapılır; üç kişi sırayla dönerek nöbet tutar (r9)."""
        r = planla([Kisi('A'), Kisi('B'), Kisi('C')], g(1), 6)
        self.assertEqual([x[1] for x in r], ['A', 'B', 'C', 'A', 'B', 'C'])

    def test_izinli_ve_onceki_gun_nobetci_secilemez(self):
        """İzinli olan VE önceki gün nöbet tutan kişi o gün seçilemez; diğer kişi seçilir (r8, q4)."""
        r = planla([Kisi('Ali', [g(2)]), Kisi('Veli')], g(1), 3)
        self.assertEqual(r[0], (g(1), 'Ali'))
        self.assertEqual(r[1], (g(2), 'Veli'))
        self.assertEqual(r[2], (g(3), 'Ali'))

    def test_yalniz_izin_secilemez_yapmaz(self):
        """Yalnız izinli olmak yetmez: önceki gün nöbet tutmayan izinli kişi o gün seçilebilir (q4)."""
        r = planla([Kisi('Veli'), Kisi('Ali', [g(2)])], g(1), 2)
        self.assertEqual(r, [(g(1), 'Veli'), (g(2), 'Ali')])

    def test_yalniz_onceki_gun_nobeti_secilemez_yapmaz(self):
        """Yalnız önceki gün nöbet tutmak yetmez: izinli değilse aynı kişi ardışık günlerde seçilebilir (q4)."""
        r = planla([Kisi('Ali')], g(1), 2)
        self.assertEqual(r, [(g(1), 'Ali'), (g(2), 'Ali')])

    def test_hic_kimse_yoksa_none(self):
        """Seçilebilecek kimse yoksa o gün ad None olur ve ertesi gün önceki nöbetçi sayılmaz (r11)."""
        r = planla([Kisi('Ali', [g(2)])], g(1), 3)
        self.assertEqual(r, [(g(1), 'Ali'), (g(2), None), (g(3), 'Ali')])

    def test_gun_sayisi_bir_kabul(self):
        """gun_sayisi tam 1 iken tek günlük plan döner (r14 sınır değeri)."""
        self.assertEqual(planla([Kisi('Ali')], g(1), 1), [(g(1), 'Ali')])

    def test_gun_sayisi_sifir_hata(self):
        """gun_sayisi 0 ise planla ValueError fırlatır (r14 sınır dışı)."""
        with self.assertRaises(ValueError):
            planla([Kisi('Ali')], g(1), 0)

    def test_gun_sayisi_eksi_hata(self):
        """gun_sayisi -1 ise planla ValueError fırlatır (r14)."""
        with self.assertRaises(ValueError):
            planla([Kisi('Ali')], g(1), -1)

    def test_bos_kisiler_hata(self):
        """kisiler boşsa planla ValueError fırlatır (r12)."""
        with self.assertRaises(ValueError):
            planla([], g(1), 2)

    def test_tekrarli_ad_hata(self):
        """kisiler içinde aynı ad iki kez varsa planla ValueError fırlatır (r13)."""
        with self.assertRaises(ValueError):
            planla([Kisi('Ali'), Kisi('Ali', [g(2)])], g(1), 2)


PLAN = [(g(1), 'Ali'), (g(2), 'Veli'), (g(3), 'Ali'), (g(6), 'Ali'), (g(7), 'Veli'), (g(8), None)]


class RaporTests(unittest.TestCase):
    def test_fonksiyonlar_dogru_modullerde(self):
        """planla, ozet ve metin import edilir ve her biri kendi sonucunu döndürür (r26, r27)."""
        self.assertEqual(planla([Kisi('Ali')], g(1), 1), [(g(1), 'Ali')])
        self.assertEqual(ozet([(g(1), 'Ali')], [Kisi('Ali')]), [('Ali', 1, 0)])
        self.assertEqual(metin([(g(1), 'Ali')]), '2027-03-01 Pzt Ali')

    def test_ozet_toplam_hafta_sonu(self):
        """ozet her kişi için (ad, toplam, hafta_sonu) verir; None kayıtları sayılmaz (r15, r16, r17)."""
        self.assertEqual(ozet(PLAN, [Kisi('Ali'), Kisi('Veli')]), [('Ali', 3, 1), ('Veli', 2, 1)])

    def test_ozet_kisi_sirasi(self):
        """ozet çıktısı kisiler listesindeki sırayı izler (r15)."""
        self.assertEqual(ozet(PLAN, [Kisi('Veli'), Kisi('Ali')]), [('Veli', 2, 1), ('Ali', 3, 1)])

    def test_ozet_cumartesi_pazar_sayimi(self):
        """hafta_sonu yalnız cumartesi ve pazar nöbetlerini sayar; cuma sayılmaz (r17)."""
        plan = [(g(5), 'Ali'), (g(6), 'Ali'), (g(7), 'Ali')]
        self.assertEqual(ozet(plan, [Kisi('Ali')]), [('Ali', 3, 2)])

    def test_ozet_sifir_kisi(self):
        """Hiç nöbeti olmayan kişi (ad, 0, 0) olarak çıktıda yer alır (r18)."""
        self.assertEqual(ozet([(g(1), 'Ali')], [Kisi('Ali'), Kisi('Can')]), [('Ali', 1, 0), ('Can', 0, 0)])
        self.assertEqual(ozet([], [Kisi('Can')]), [('Can', 0, 0)])

    def test_metin_satir_bicimi(self):
        """metin her gün için 'YYYY-AA-GG Gün Ad' biçiminde satır üretir ve satırları satır sonu ile ayırır (r19, r22)."""
        self.assertEqual(metin([(g(1), 'Ali'), (g(3), 'Veli')]), '2027-03-01 Pzt Ali\n2027-03-03 Çar Veli')

    def test_gun_kisaltmalari(self):
        """Pazartesi'den Pazar'a gün kısaltmaları Pzt, Sal, Çar, Per, Cum, Cmt, Paz'dır (r20)."""
        lines = ['2027-03-01 Pzt A', '2027-03-02 Sal A', '2027-03-03 Çar A', '2027-03-04 Per A',
                 '2027-03-05 Cum A', '2027-03-06 Cmt A', '2027-03-07 Paz A']
        self.assertEqual(metin([(g(i), 'A') for i in range(1, 8)]), '\n'.join(lines))

    def test_nobetci_yok_cizgi(self):
        """Nöbetçi yoksa (ad None) satırda ad yerine --- yazılır (r21)."""
        self.assertEqual(metin([(g(1), None), (g(2), 'Veli')]), '2027-03-01 Pzt ---\n2027-03-02 Sal Veli')

    def test_metin_sonda_satir_sonu_yok(self):
        """Metnin sonunda satır sonu bulunmaz; tek günlük planda metin tek satırdır (r22)."""
        self.assertEqual(metin([(g(1), 'Ali')]), '2027-03-01 Pzt Ali')
        text = metin([(g(1), 'Ali'), (g(2), 'Veli')])
        self.assertFalse(text.endswith('\n'))

    def test_bos_plan_bos_metin(self):
        """Plan boşsa metin boş bir metin ('') döndürür (r23)."""
        self.assertEqual(metin([]), '')


if __name__ == '__main__':
    unittest.main()
