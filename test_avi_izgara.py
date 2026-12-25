import unittest

from avi_izgara import Izgara
from avi_ara import bul
from avi_metin import coz, kalan

G = ["ABC", "DEF", "GHI"]


class IzgaraTests(unittest.TestCase):
    def test_bos_liste_valueerror(self):
        """Boş satır listesi ile Izgara oluşturulunca ValueError fırlatılır."""
        with self.assertRaises(ValueError):
            Izgara([])

    def test_bos_satir_valueerror(self):
        """Satırlardan biri boş metin ise Izgara ValueError fırlatır."""
        with self.assertRaises(ValueError):
            Izgara([""])
        with self.assertRaises(ValueError):
            Izgara(["AB", ""])

    def test_farkli_uzunluk_valueerror(self):
        """Satırların uzunlukları farklıysa Izgara ValueError fırlatır."""
        with self.assertRaises(ValueError):
            Izgara(["AB", "ABC"])
        with self.assertRaises(ValueError):
            Izgara(["ABC", "AB"])

    def test_satir_ve_sutun_sayisi(self):
        """satir_sayisi satır sayısını, sutun_sayisi sütun sayısını verir."""
        g = Izgara(["ABC", "DEF"])
        self.assertEqual(g.satir_sayisi, 2)
        self.assertEqual(g.sutun_sayisi, 3)
        g1 = Izgara(["Q"])
        self.assertEqual(g1.satir_sayisi, 1)
        self.assertEqual(g1.sutun_sayisi, 1)

    def test_harf_koordinat_sifirdan(self):
        """harf(satir, sutun) satır ve sütunu 0'dan başlayarak sayar ve o hücrenin harfini verir."""
        g = Izgara(["ABC", "DEF"])
        self.assertEqual(g.harf(0, 0), "A")
        self.assertEqual(g.harf(0, 2), "C")
        self.assertEqual(g.harf(1, 0), "D")
        self.assertEqual(g.harf(1, 2), "F")

    def test_harf_disari_indexerror(self):
        """harf, ızgara dışındaki (negatifler dahil) satır veya sütun için IndexError fırlatır."""
        g = Izgara(["ABC", "DEF"])
        for r, c in [(2, 0), (0, 3), (-1, 0), (0, -1), (5, 5)]:
            with self.assertRaises(IndexError):
                g.harf(r, c)


class BulTests(unittest.TestCase):
    def test_yatay_saga(self):
        """Kelime soldan sağa okunuyorsa (satir, sutun, 'D') demeti döner."""
        self.assertEqual(bul(Izgara(G), "ABC"), [(0, 0, "D")])

    def test_sola_ters(self):
        """Kelime sağdan sola okunuyorsa 'B' yönüyle, ilk harfin yeriyle bulunur."""
        self.assertEqual(bul(Izgara(G), "CBA"), [(0, 2, "B")])

    def test_asagi(self):
        """Kelime yukarıdan aşağıya okunuyorsa 'G' yönüyle bulunur."""
        self.assertEqual(bul(Izgara(G), "ADG"), [(0, 0, "G")])

    def test_yukari(self):
        """Kelime aşağıdan yukarıya okunuyorsa 'K' yönüyle bulunur."""
        self.assertEqual(bul(Izgara(G), "GDA"), [(2, 0, "K")])

    def test_sag_asagi(self):
        """Kelime sağ-aşağı çapraz okunuyorsa 'GD' yönüyle bulunur."""
        self.assertEqual(bul(Izgara(G), "AEI"), [(0, 0, "GD")])

    def test_sol_asagi(self):
        """Kelime sol-aşağı çapraz okunuyorsa 'GB' yönüyle bulunur."""
        self.assertEqual(bul(Izgara(G), "CEG"), [(0, 2, "GB")])

    def test_sag_yukari(self):
        """Kelime sağ-yukarı çapraz okunuyorsa 'KD' yönüyle bulunur."""
        self.assertEqual(bul(Izgara(G), "GEC"), [(2, 0, "KD")])

    def test_sol_yukari(self):
        """Kelime sol-yukarı çapraz okunuyorsa 'KB' yönüyle bulunur."""
        self.assertEqual(bul(Izgara(G), "IEA"), [(2, 2, "KB")])

    def test_bulunamayan_bos_liste(self):
        """Izgarada hiç geçmeyen kelime için bul boş liste döndürür."""
        self.assertEqual(bul(Izgara(G), "XYZ"), [])

    def test_siralama_tam_liste(self):
        """Sonuçlar satır, sütun, sonra D,B,G,K,GD,GB,KD,KB sırasına göre sıralanır."""
        g = Izgara(["AA", "AA"])
        beklenen = [
            (0, 0, "D"), (0, 0, "G"), (0, 0, "GD"),
            (0, 1, "B"), (0, 1, "G"), (0, 1, "GB"),
            (1, 0, "D"), (1, 0, "K"), (1, 0, "KD"),
            (1, 1, "B"), (1, 1, "K"), (1, 1, "KB"),
        ]
        self.assertEqual(bul(g, "AA"), beklenen)

    def test_tek_harf_d_yonu(self):
        """Tek harfli kelime, her geçtiği hücre için bir kez ve 'D' yönüyle bulunur."""
        self.assertEqual(bul(Izgara(G), "E"), [(1, 1, "D")])
        g = Izgara(["AA", "AA"])
        self.assertEqual(bul(g, "A"), [(0, 0, "D"), (0, 1, "D"), (1, 0, "D"), (1, 1, "D")])

    def test_palindrom_iki_yon(self):
        """Tersten okunuşu aynı olan kelime hem 'D' hem 'B' yönünde, farklı başlangıçlarla bulunur."""
        self.assertEqual(bul(Izgara(["ABA"]), "ABA"), [(0, 0, "D"), (0, 2, "B")])

    def test_buyuk_kucuk_harf(self):
        """Harfler tam yazıldığı gibi karşılaştırılır; büyük-küçük harf farkı eşleşmez."""
        g = Izgara(["Ab"])
        self.assertEqual(bul(g, "a"), [])
        self.assertEqual(bul(g, "A"), [(0, 0, "D")])

    def test_bos_kelime_valueerror(self):
        """Boş kelime ile bul ValueError fırlatır."""
        with self.assertRaises(ValueError):
            bul(Izgara(G), "")


class CozTests(unittest.TestCase):
    def test_coz_tek_kelime(self):
        'coz(Izgara(["ABC","DEF","GHI"]), ["ABC"]) returns the str "ABC\\n...\\n...": rows joined by a single newline, no trailing newline, non-word cells as ".".'
        self.assertEqual(coz(Izgara(G), ["ABC"]), "ABC\n...\n...")

    def test_coz_kelime_listesi_bos(self):
        'coz(Izgara(["ABC","DEF","GHI"]), []) returns the str "...\\n...\\n...": rows joined by a single newline, no trailing newline, every cell ".".'
        self.assertEqual(coz(Izgara(G), []), "...\n...\n...")

    def test_coz_birden_fazla_kelime(self):
        'coz(Izgara(["ABC","DEF","GHI"]), ["ABC","GEC"]) returns the str "ABC\\n.E.\\nG..": rows joined by a single newline, no trailing newline, non-word cells as ".".'
        self.assertEqual(coz(Izgara(G), ["ABC", "GEC"]), "ABC\n.E.\nG..")

    def test_coz_bulunmayan_kelime_etkisiz(self):
        """Izgarada bulunmayan kelimeler coz sonucunu değiştirmez."""
        self.assertEqual(coz(Izgara(G), ["XYZ", "ABC"]), coz(Izgara(G), ["ABC"]))

    def test_coz_bos_kelime_valueerror(self):
        """coz, kelimeler içinde boş kelime varsa ValueError fırlatır."""
        with self.assertRaises(ValueError):
            coz(Izgara(G), [""])
        with self.assertRaises(ValueError):
            coz(Izgara(G), ["ABC", ""])


class KalanTests(unittest.TestCase):
    def test_kalan_tek_kelime(self):
        """kalan(ABC/DEF/GHI, ['ABC']) kullanılmayan harfleri soldan sağa, yukarıdan aşağıya birleştirir: 'DEFGHI'."""
        self.assertEqual(kalan(Izgara(G), ["ABC"]), "DEFGHI")

    def test_kalan_kelime_listesi_bos(self):
        """kalan(ABC/DEF/GHI, []) tüm harfleri soldan sağa, yukarıdan aşağıya birleştirir: 'ABCDEFGHI'."""
        self.assertEqual(kalan(Izgara(G), []), "ABCDEFGHI")

    def test_kalan_diagonal_ve_birden_fazla(self):
        """ABC/DEF/GHI için kalan, ['GEC'] ile 'ABDFHI', ['ABC','GEC'] ile 'DFHI' döndürür."""
        self.assertEqual(kalan(Izgara(G), ["GEC"]), "ABDFHI")
        self.assertEqual(kalan(Izgara(G), ["ABC", "GEC"]), "DFHI")

    def test_kalan_hepsi_kapali_bos(self):
        """Bütün hücreler kelimelerle kapanırsa kalan boş metin döndürür."""
        self.assertEqual(kalan(Izgara(G), ["ABC", "DEF", "GHI"]), "")

    def test_kalan_bulunmayan_etkisiz(self):
        """ABC/DEF/GHI için kalan(['XYZ']) 'ABCDEFGHI' verir ve XYZ eklenince kalan(['ABC']) ile aynıdır."""
        self.assertEqual(kalan(Izgara(G), ["XYZ"]), "ABCDEFGHI")
        self.assertEqual(kalan(Izgara(G), ["XYZ", "ABC"]), kalan(Izgara(G), ["ABC"]))

    def test_kalan_bos_kelime_valueerror(self):
        """kalan, kelimeler içinde boş kelime varsa ValueError fırlatır."""
        with self.assertRaises(ValueError):
            kalan(Izgara(G), [""])
        with self.assertRaises(ValueError):
            kalan(Izgara(G), ["ABC", ""])
