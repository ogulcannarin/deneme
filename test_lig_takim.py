import unittest
from lig_takim import Takim
from lig_mac import mac_coz
from lig_tablo import Lig
from lig_rapor import tablo_metni


def lig_kur(*adlar):
    lig = Lig()
    for ad in adlar:
        lig.takim_ekle(ad)
    return lig


def satir_bul(tablo, ad):
    for r in tablo:
        if r["takim"] == ad:
            return r
    raise KeyError(ad)


class TakimTests(unittest.TestCase):
    def test_bos_ad_valueerror(self):
        """Takim('') ve yalnız boşluklu ad ValueError fırlatır."""
        with self.assertRaises(ValueError):
            Takim("")
        with self.assertRaises(ValueError):
            Takim("   ")

    def test_ad_bas_son_bosluk_atilir(self):
        """Takim('  Kara Kartal  ').ad değeri 'Kara Kartal' olur (baş ve sondaki boşluklar atılır)."""
        self.assertEqual(Takim("  Kara Kartal  ").ad, "Kara Kartal")

    def test_baslangic_degerleri(self):
        """Yeni takımda oynanan, galibiyet, beraberlik, maglubiyet, atilan, yenilen, averaj ve puan 0'dır."""
        t = Takim("A")
        self.assertEqual(t.oynanan, 0)
        self.assertEqual(t.galibiyet, 0)
        self.assertEqual(t.beraberlik, 0)
        self.assertEqual(t.maglubiyet, 0)
        self.assertEqual(t.atilan, 0)
        self.assertEqual(t.yenilen, 0)
        self.assertEqual(t.averaj, 0)
        self.assertEqual(t.puan, 0)

    def test_averaj_atilan_eksi_yenilen(self):
        """Averaj, atilan eksi yenilen değeridir: 2 atıp 5 yiyen takımın averajı -3'tür."""
        t = Takim("A")
        t.sonuc_isle(2, 5)
        self.assertEqual(t.averaj, -3)

    def test_puan_3_1_0(self):
        """Puan galibiyet başına 3, beraberlik başına 1, mağlubiyet başına 0'dır (sırasıyla 3, 4, 4)."""
        t = Takim("A")
        t.sonuc_isle(2, 1)
        self.assertEqual(t.puan, 3)
        t.sonuc_isle(1, 1)
        self.assertEqual(t.puan, 4)
        t.sonuc_isle(0, 1)
        self.assertEqual(t.puan, 4)

    def test_galibiyet_kaydi(self):
        """sonuc_isle(3, 1) oynanan ve galibiyeti 1 artırır, atilan 3, yenilen 1 olur, diğer sayılar 0 kalır."""
        t = Takim("A")
        t.sonuc_isle(3, 1)
        self.assertEqual(t.oynanan, 1)
        self.assertEqual(t.galibiyet, 1)
        self.assertEqual(t.beraberlik, 0)
        self.assertEqual(t.maglubiyet, 0)
        self.assertEqual(t.atilan, 3)
        self.assertEqual(t.yenilen, 1)

    def test_beraberlik_kaydi(self):
        """sonuc_isle(0, 0) yalnızca beraberliği 1 artırır ve oynanan 1 olur."""
        t = Takim("A")
        t.sonuc_isle(0, 0)
        self.assertEqual(t.oynanan, 1)
        self.assertEqual(t.beraberlik, 1)
        self.assertEqual(t.galibiyet, 0)
        self.assertEqual(t.maglubiyet, 0)
        self.assertEqual(t.atilan, 0)
        self.assertEqual(t.yenilen, 0)

    def test_maglubiyet_kaydi(self):
        """sonuc_isle(0, 2) mağlubiyeti 1 artırır, yenilen 2 olur."""
        t = Takim("A")
        t.sonuc_isle(0, 2)
        self.assertEqual(t.oynanan, 1)
        self.assertEqual(t.maglubiyet, 1)
        self.assertEqual(t.galibiyet, 0)
        self.assertEqual(t.beraberlik, 0)
        self.assertEqual(t.atilan, 0)
        self.assertEqual(t.yenilen, 2)

    def test_birden_fazla_mac_toplami(self):
        """Dört maçın sonuçları birikir: oynanan 4, G2 B1 M1, atilan 7, yenilen 6, averaj 1, puan 7."""
        t = Takim("A")
        t.sonuc_isle(2, 0)
        t.sonuc_isle(1, 1)
        t.sonuc_isle(0, 3)
        t.sonuc_isle(4, 2)
        self.assertEqual(t.oynanan, 4)
        self.assertEqual(t.galibiyet, 2)
        self.assertEqual(t.beraberlik, 1)
        self.assertEqual(t.maglubiyet, 1)
        self.assertEqual(t.atilan, 7)
        self.assertEqual(t.yenilen, 6)
        self.assertEqual(t.averaj, 1)
        self.assertEqual(t.puan, 7)


class MacCozTests(unittest.TestCase):
    def test_temel_satir_cozumleme(self):
        """'Kara Kartal 2-1 Mavi Yıldız' (ev_takim, ev_gol, dep_gol, dep_takim) dörtlüsüne tam sayı gollerle çevrilir."""
        self.assertEqual(mac_coz("Kara Kartal 2-1 Mavi Yıldız"), ("Kara Kartal", 2, 1, "Mavi Yıldız"))

    def test_cok_haneli_gol(self):
        """'A 12-3 B' gollerini 12 ve 3 tam sayısı olarak verir."""
        self.assertEqual(mac_coz("A 12-3 B"), ("A", 12, 3, "B"))

    def test_tire_bosluksuz(self):
        """'A 0-0 B' satırı ('A', 0, 0, 'B') olarak çözülür."""
        self.assertEqual(mac_coz("A 0-0 B"), ("A", 0, 0, "B"))

    def test_cok_kelimeli_bosluklu_tire(self):
        """'Kara Kartal 0 - 0 Mavi Yıldız' geçerlidir ve takım adları ('Kara Kartal', 'Mavi Yıldız') olarak döner."""
        self.assertEqual(mac_coz("Kara Kartal 0 - 0 Mavi Yıldız"), ("Kara Kartal", 0, 0, "Mavi Yıldız"))

    def test_tire_ad_icinde(self):
        """'Kara-Kartal 1-0 Mavi Yıldız' satırında ad 'Kara-Kartal' kalır; skor tek basamaklı tire-basamak grubudur."""
        self.assertEqual(mac_coz("Kara-Kartal 1-0 Mavi Yıldız"), ("Kara-Kartal", 1, 0, "Mavi Yıldız"))

    def test_bicimsiz_satir_valueerror(self):
        """Biçime uymayan satırlar (boş, skor yok, takım eksik, geçersiz skor) ValueError fırlatır."""
        for satir in ["", "Kara Kartal", "A 2 B", "A 2-1", "2-1 B", "A x-1 B", "Kara Kartal Mavi Yıldız"]:
            with self.subTest(satir=satir):
                with self.assertRaises(ValueError):
                    mac_coz(satir)

    def test_ayni_takim_valueerror(self):
        """Ev sahibi ve deplasman aynı takım olduğunda ValueError fırlatılır (boşluk farkı önemli değil)."""
        with self.assertRaises(ValueError):
            mac_coz("Kara Kartal 1-0 Kara Kartal")
        with self.assertRaises(ValueError):
            mac_coz("Kara Kartal 1-0   Kara Kartal  ")


class LigTests(unittest.TestCase):
    def test_takim_ekle_bos_valueerror(self):
        """Lig.takim_ekle boş veya yalnız boşluklu ad için ValueError fırlatır."""
        lig = Lig()
        with self.assertRaises(ValueError):
            lig.takim_ekle("   ")

    def test_takim_ekle_tekrar_valueerror(self):
        """Aynı adlı takım ikinci kez eklenirse ValueError fırlatılır (baş/son boşluk farkı önemli değil)."""
        lig = lig_kur("A")
        with self.assertRaises(ValueError):
            lig.takim_ekle("A")
        with self.assertRaises(ValueError):
            lig.takim_ekle("A ")

    def test_takim_ekle_buyuk_kucuk_farkli(self):
        """'Kara Kartal' ve 'kara kartal' farklı takımlardır; ikisi de eklenebilir ve tabloda iki satır olur."""
        lig = lig_kur("Kara Kartal", "kara kartal")
        self.assertEqual(len(lig.tablo()), 2)

    def test_takim_adi_tablo_kirpilir(self):
        """Takim eklerken baş ve sondaki boşluklar atılır; tablodaki takim değeri 'Kara Kartal' olur."""
        lig = lig_kur("  Kara Kartal ")
        self.assertEqual(lig.tablo()[0]["takim"], "Kara Kartal")

    def test_mac_ekle_iki_takim_kaydi(self):
        """'A 2-1 B': A O1 G1 AG2 YG1 AV1 P3; B O1 M1 AG1 YG2 AV-1 P0 olur."""
        lig = lig_kur("A", "B")
        lig.mac_ekle("A 2-1 B")
        a = satir_bul(lig.tablo(), "A")
        b = satir_bul(lig.tablo(), "B")
        self.assertEqual((a["O"], a["G"], a["B"], a["M"], a["AG"], a["YG"], a["AV"], a["P"]), (1, 1, 0, 0, 2, 1, 1, 3))
        self.assertEqual((b["O"], b["G"], b["B"], b["M"], b["AG"], b["YG"], b["AV"], b["P"]), (1, 0, 0, 1, 1, 2, -1, 0))

    def test_mac_ekle_beraberlik_kaydi(self):
        """'A 1-1 B' her iki takıma beraberlik yazar: B 1 ve P 1."""
        lig = lig_kur("A", "B")
        lig.mac_ekle("A 1-1 B")
        for ad in ["A", "B"]:
            r = satir_bul(lig.tablo(), ad)
            self.assertEqual(r["B"], 1)
            self.assertEqual(r["P"], 1)
            self.assertEqual(r["O"], 1)

    def test_eksik_takim_keyerror(self):
        'Lig.mac_ekle, ligde olmayan takımı içeren maçta KeyError fırlatmalı (örn. "A 1-0 C" ve "Z 1-0 B", A ve B ligde); hiçbir takımın sayısı değişmemeli.'
        lig = lig_kur("A", "B")
        onceki = lig.tablo()
        with self.assertRaises(KeyError):
            lig.mac_ekle("A 1-0 C")
        with self.assertRaises(KeyError):
            lig.mac_ekle("Z 1-0 B")
        self.assertEqual(lig.tablo(), onceki)

    def test_ayni_eslesme_valueerror(self):
        'Lig.mac_ekle aynı ev sahibi-deplasman eşleşmesi ("A 1-0 B" sonra "A 2-0 B") ikinci kez gelirse ValueError fırlatmalı; A\'nın tablo() satırında "O" 1 kalmalı.'
        lig = lig_kur("A", "B")
        lig.mac_ekle("A 1-0 B")
        with self.assertRaises(ValueError):
            lig.mac_ekle("A 2-0 B")
        self.assertEqual(satir_bul(lig.tablo(), "A")["O"], 1)

    def test_rovans_izinli(self):
        """Yerleri değişen rövanş kabul edilir: A 1-0 B ve sonra 'B 0-3 A' ile A O2 G2 AG4 YG0 P6 olur."""
        lig = lig_kur("A", "B")
        lig.mac_ekle("A 1-0 B")
        lig.mac_ekle("B 0-3 A")
        a = satir_bul(lig.tablo(), "A")
        b = satir_bul(lig.tablo(), "B")
        self.assertEqual((a["O"], a["G"], a["AG"], a["YG"], a["P"]), (2, 2, 4, 0, 6))
        self.assertEqual((b["O"], b["M"], b["AG"], b["YG"], b["P"]), (2, 2, 0, 4, 0))

    def test_hatali_mac_degistirmez(self):
        'Önce "A 2-1 B" girilir; sonra "A 3-0" (ValueError), "A 1-0 A" (ValueError), "A 1-0 Z" (KeyError), "A 4-0 B" (ValueError) hiçbir tablo() değerini değiştirmez.'
        lig = lig_kur("A", "B")
        lig.mac_ekle("A 2-1 B")
        onceki = lig.tablo()
        for satir in ["A 3-0", "A 1-0 A"]:
            with self.assertRaises(ValueError):
                lig.mac_ekle(satir)
            self.assertEqual(lig.tablo(), onceki)
        with self.assertRaises(KeyError):
            lig.mac_ekle("A 1-0 Z")
        self.assertEqual(lig.tablo(), onceki)
        with self.assertRaises(ValueError):
            lig.mac_ekle("A 4-0 B")
        self.assertEqual(lig.tablo(), onceki)

    def test_tablo_anahtarlari(self):
        'Lig.tablo() her öğe için tam olarak "sira", "takim", "O", "G", "B", "M", "AG", "YG", "AV", "P" anahtarlarını içeren bir sözlük listesi döndürmeli ("A 1-0 B" sonrası).'
        lig = lig_kur("A", "B")
        lig.mac_ekle("A 1-0 B")
        for r in lig.tablo():
            self.assertEqual(set(r.keys()), {"sira", "takim", "O", "G", "B", "M", "AG", "YG", "AV", "P"})

    def test_tablo_puan_siralamasi(self):
        'Lig.tablo() sözlük listesi döndürmeli; "A 1-0 B" ve "C 0-0 D" sonrası takım sırası A, C, D, B ve "sira" değerleri 1,2,3,4 olmalı (puan, averaj, atılan, alfabetik).'
        lig = lig_kur("A", "B", "C", "D")
        lig.mac_ekle("A 1-0 B")
        lig.mac_ekle("C 0-0 D")
        tb = lig.tablo()
        self.assertEqual([r["takim"] for r in tb], ["A", "C", "D", "B"])
        self.assertEqual([r["sira"] for r in tb], [1, 2, 3, 4])

    def test_puan_oynanandan_once(self):
        """Puan oynanan sayısından önce gelir: 'A 0-0 C', 'C 0-0 A', 'B 1-0 D' sonrası sıra B, A, C, D olmalı (A ve C daha çok maç yaptı)."""
        lig = lig_kur("A", "B", "C", "D")
        lig.mac_ekle("A 0-0 C")
        lig.mac_ekle("C 0-0 A")
        lig.mac_ekle("B 1-0 D")
        self.assertEqual([r["takim"] for r in lig.tablo()], ["B", "A", "C", "D"])

    def test_averaj_atilandan_once(self):
        """Puan eşitken averaj atılan golden önce gelir: 'X 3-2 Y' ve 'Z 2-0 W' sonrası sıra Z, X, Y, W olmalı."""
        lig = lig_kur("X", "Y", "Z", "W")
        lig.mac_ekle("X 3-2 Y")
        lig.mac_ekle("Z 2-0 W")
        self.assertEqual([r["takim"] for r in lig.tablo()], ["Z", "X", "Y", "W"])

    def test_averaj_siralamasi(self):
        'Lig.tablo() puan eşitken averaja göre büyükten küçüğe sıralamalı; "A 2-0 C" ve "B 5-0 D" sonrası takım sırası B, A, C, D olmalı.'
        lig = lig_kur("A", "B", "C", "D")
        lig.mac_ekle("A 2-0 C")
        lig.mac_ekle("B 5-0 D")
        self.assertEqual([r["takim"] for r in lig.tablo()], ["B", "A", "C", "D"])

    def test_atilan_siralamasi(self):
        'Lig.tablo() puan ve averaj eşitken atılan gole göre büyükten küçüğe sıralamalı; "A 1-0 B" ve "C 3-2 D" sonrası takım sırası C, A, D, B olmalı.'
        lig = lig_kur("A", "B", "C", "D")
        lig.mac_ekle("A 1-0 B")
        lig.mac_ekle("C 3-2 D")
        self.assertEqual([r["takim"] for r in lig.tablo()], ["C", "A", "D", "B"])

    def test_alfabetik_kod_noktasi_sirasi(self):
        """Her şey eşitken takım adları kod noktası sırasıyla dizilir: 'Zeta' (Z) 'Çınar'dan (Ç) önce gelir."""
        lig = lig_kur("Çınar", "Zeta")
        self.assertEqual([r["takim"] for r in lig.tablo()], ["Zeta", "Çınar"])

    def test_tablo_bos_lig(self):
        """Takımı olmayan ligde tablo() boş listedir."""
        self.assertEqual(Lig().tablo(), [])

    def test_lider_ilk_takim(self):
        """lider() tablonun ilk takımının adını döner: A 2-0 B sonrası 'A'."""
        lig = lig_kur("A", "B")
        lig.mac_ekle("A 2-0 B")
        self.assertEqual(lig.lider(), "A")

    def test_lider_bos_lig_none(self):
        """Takımı olmayan ligde lider() None döner."""
        self.assertIsNone(Lig().lider())


class TabloMetniTests(unittest.TestCase):
    def test_tablo_metni_bicimi(self):
        """Girdi: 'Kara Kartal 3-1 Mavi', 'Kara Kartal 0-0 Sari'. Satır: '1. Kara Kartal O:2 G:1 B:1 M:0 3-1 +2 P:4'; fark 0 '0', negatif '-2'; satırlar \\n ile, sonda satır sonu olmadan birleşir."""
        lig = lig_kur("Kara Kartal", "Mavi", "Sari")
        lig.mac_ekle("Kara Kartal 3-1 Mavi")
        lig.mac_ekle("Kara Kartal 0-0 Sari")
        beklenen = ("1. Kara Kartal O:2 G:1 B:1 M:0 3-1 +2 P:4\n"
                    "2. Sari O:1 G:0 B:1 M:0 0-0 0 P:1\n"
                    "3. Mavi O:1 G:0 B:0 M:1 1-3 -2 P:0")
        self.assertEqual(tablo_metni(lig), beklenen)

    def test_tablo_metni_bos_lig(self):
        """Takımı olmayan ligde tablo_metni boş metin ('') döner."""
        self.assertEqual(tablo_metni(Lig()), "")


if __name__ == "__main__":
    unittest.main()
