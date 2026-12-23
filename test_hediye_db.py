import unittest
import uuid

from hediye_db import HediyeDB
from program_runner import run_program


def yeni_db():
    return HediyeDB("/tmp/hediye_" + uuid.uuid4().hex + ".db")


class HediyeDbKisiTest(unittest.TestCase):
    def test_db_kisi_butce_kalan(self):
        """kisi_ekle('Ayşe', 500) makes kalan('Ayşe') return 500."""
        db = yeni_db()
        db.kisi_ekle("Ayşe", 500)
        self.assertEqual(db.kalan("Ayşe"), 500)

    def test_db_kisi_bos_ad_hata(self):
        """kisi_ekle with the empty name '' raises ValueError."""
        db = yeni_db()
        with self.assertRaises(ValueError):
            db.kisi_ekle("", 100)

    def test_db_kisi_gecersiz_butce_hata(self):
        """kisi_ekle with budget 0, -1 or 2.5 raises ValueError; budget 1 is accepted."""
        db = yeni_db()
        for butce in (0, -1, 2.5):
            with self.assertRaises(ValueError):
                db.kisi_ekle("Ali", butce)
        db.kisi_ekle("Ali", 1)
        self.assertEqual(db.kalan("Ali"), 1)

    def test_db_kisi_tekrar_hata(self):
        """Adding an existing person again raises ValueError and keeps the first budget."""
        db = yeni_db()
        db.kisi_ekle("Ali", 100)
        with self.assertRaises(ValueError):
            db.kisi_ekle("Ali", 300)
        self.assertEqual(db.kalan("Ali"), 100)

    def test_db_ad_buyuk_kucuk_harf(self):
        """Names are compared exactly: 'Ayşe' and 'ayşe' are two people with their own budgets."""
        db = yeni_db()
        db.kisi_ekle("Ayşe", 500)
        db.kisi_ekle("ayşe", 300)
        self.assertEqual(db.kalan("Ayşe"), 500)
        self.assertEqual(db.kalan("ayşe"), 300)

    def test_db_bosluk_ad_kabul(self):
        """A name of only spaces is a name; ' Ali' is a different person from 'Ali'."""
        db = yeni_db()
        db.kisi_ekle("  ", 100)
        db.kisi_ekle("Ali", 200)
        db.kisi_ekle(" Ali", 300)
        self.assertEqual(db.kalan("  "), 100)
        self.assertEqual(db.kalan("Ali"), 200)
        self.assertEqual(db.kalan(" Ali"), 300)

    def test_db_yol_tablo_olusturur(self):
        """HediyeDB(path) on a new file creates the tables, so kisi_ekle and fikir_ekle work at once."""
        db = yeni_db()
        db.kisi_ekle("Ali", 100)
        self.assertEqual(db.fikir_ekle("Ali", "kitap", 10), 1)

    def test_db_kalan_bilinmeyen_kisi(self):
        """kalan for an unknown person raises KeyError."""
        db = yeni_db()
        with self.assertRaises(KeyError):
            db.kalan("Yok")

    def test_db_liste_bilinmeyen_kisi(self):
        """liste for an unknown person raises KeyError."""
        db = yeni_db()
        with self.assertRaises(KeyError):
            db.liste("Yok")

    def test_db_liste_bos(self):
        """liste for a person without gift ideas returns an empty list."""
        db = yeni_db()
        db.kisi_ekle("Ali", 100)
        self.assertEqual(db.liste("Ali"), [])


class HediyeDbFikirTest(unittest.TestCase):
    def test_db_fikir_no_ortak(self):
        """Idea numbers are shared by all people and start at 1: Ali 1, Can 2, Ali again 3."""
        db = yeni_db()
        db.kisi_ekle("Ali", 100)
        db.kisi_ekle("Can", 100)
        self.assertEqual(db.fikir_ekle("Ali", "kitap", 10), 1)
        self.assertEqual(db.fikir_ekle("Can", "saat", 20), 2)
        self.assertEqual(db.fikir_ekle("Ali", "kalem", 5), 3)

    def test_db_fikir_bilinmeyen_kisi(self):
        """fikir_ekle for an unknown person raises KeyError."""
        db = yeni_db()
        with self.assertRaises(KeyError):
            db.fikir_ekle("Yok", "kitap", 10)

    def test_db_fikir_gecersiz_hata(self):
        """fikir_ekle with an empty gift or price 0 raises ValueError; price 1 is accepted."""
        db = yeni_db()
        db.kisi_ekle("Ali", 100)
        with self.assertRaises(ValueError):
            db.fikir_ekle("Ali", "", 10)
        with self.assertRaises(ValueError):
            db.fikir_ekle("Ali", "kitap", 0)
        self.assertEqual(db.fikir_ekle("Ali", "kitap", 1), 1)

    def test_db_fikir_butce_asabilir(self):
        """An idea priced above the budget is added; kalan stays 100 because nothing is bought."""
        db = yeni_db()
        db.kisi_ekle("Ali", 100)
        self.assertEqual(db.fikir_ekle("Ali", "kitap", 150), 1)
        self.assertEqual(db.kalan("Ali"), 100)
        self.assertEqual(db.liste("Ali"), [(1, "kitap", 150, False)])

    def test_db_fikir_cok_kelime(self):
        """A gift name of several words is stored as one gift named 'kahve makinesi'."""
        db = yeni_db()
        db.kisi_ekle("Ali", 100)
        db.fikir_ekle("Ali", "kahve makinesi", 50)
        self.assertEqual(db.liste("Ali"), [(1, "kahve makinesi", 50, False)])

    def test_db_al_kalan_dondurur(self):
        """al(1) on a 120 idea with budget 500 returns 380, kalan is 380 and the idea is bought."""
        db = yeni_db()
        db.kisi_ekle("Ali", 500)
        db.fikir_ekle("Ali", "kitap", 120)
        self.assertEqual(db.al(1), 380)
        self.assertEqual(db.kalan("Ali"), 380)
        self.assertEqual(db.liste("Ali"), [(1, "kitap", 120, True)])

    def test_db_al_tam_butce_izinli(self):
        """al on a price equal to the remaining budget 100 is allowed and returns 0."""
        db = yeni_db()
        db.kisi_ekle("Ali", 100)
        db.fikir_ekle("Ali", "kitap", 100)
        self.assertEqual(db.al(1), 0)

    def test_db_al_butce_asimi_hata(self):
        """al raises ValueError when the price exceeds what remains (100 left, price 200); nothing changes."""
        db = yeni_db()
        db.kisi_ekle("Ali", 300)
        db.fikir_ekle("Ali", "kitap", 200)
        db.fikir_ekle("Ali", "saat", 200)
        self.assertEqual(db.al(1), 100)
        with self.assertRaises(ValueError):
            db.al(2)
        self.assertEqual(db.kalan("Ali"), 100)
        self.assertEqual(db.liste("Ali")[1], (2, "saat", 200, False))

    def test_db_al_iki_kez_hata(self):
        """al on an already bought idea raises ValueError and the budget stays 380."""
        db = yeni_db()
        db.kisi_ekle("Ali", 500)
        db.fikir_ekle("Ali", "kitap", 120)
        db.al(1)
        with self.assertRaises(ValueError):
            db.al(1)
        self.assertEqual(db.kalan("Ali"), 380)

    def test_db_al_bilinmeyen_no(self):
        """al with a number that does not exist raises KeyError."""
        db = yeni_db()
        with self.assertRaises(KeyError):
            db.al(99)

    def test_db_sil_alinmamis(self):
        """sil deletes an idea that is not bought, so liste no longer shows it."""
        db = yeni_db()
        db.kisi_ekle("Ali", 500)
        db.fikir_ekle("Ali", "kitap", 120)
        db.sil(1)
        self.assertEqual(db.liste("Ali"), [])

    def test_db_sil_alinmis_hata(self):
        """sil on a bought idea raises ValueError and the idea stays bought."""
        db = yeni_db()
        db.kisi_ekle("Ali", 500)
        db.fikir_ekle("Ali", "kitap", 120)
        db.al(1)
        with self.assertRaises(ValueError):
            db.sil(1)
        self.assertEqual(db.liste("Ali"), [(1, "kitap", 120, True)])

    def test_db_sil_bilinmeyen_no(self):
        """sil with a number that does not exist raises KeyError."""
        db = yeni_db()
        with self.assertRaises(KeyError):
            db.sil(99)

    def test_db_numara_yeniden_kullanilmaz(self):
        """After idea 1 is deleted, the next new idea gets number 2."""
        db = yeni_db()
        db.kisi_ekle("Ali", 100)
        db.fikir_ekle("Ali", "kitap", 10)
        db.sil(1)
        self.assertEqual(db.fikir_ekle("Ali", "kalem", 5), 2)

    def test_db_kalan_yalniz_alinanlar(self):
        """kalan equals the budget minus bought prices only; an idea that is not bought does not reduce it."""
        db = yeni_db()
        db.kisi_ekle("Ali", 500)
        db.fikir_ekle("Ali", "kitap", 120)
        self.assertEqual(db.kalan("Ali"), 500)

    def test_db_liste_kayitlar(self):
        """liste returns (no, hediye, fiyat, alindi) tuples of one person in number order."""
        db = yeni_db()
        db.kisi_ekle("Ali", 500)
        db.kisi_ekle("Can", 100)
        db.fikir_ekle("Ali", "kitap", 120)
        db.fikir_ekle("Can", "saat", 20)
        db.fikir_ekle("Ali", "kalem", 5)
        db.al(3)
        self.assertEqual(db.liste("Ali"), [(1, "kitap", 120, False), (3, "kalem", 5, True)])


class ProgramTest(unittest.TestCase):
    def test_program_kisi_eklenir(self):
        """kisi Ayşe 500 prints 'eklendi: Ayşe, bütçe 500 TL' and exits 0."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"], shows=["eklendi: Ayşe, bütçe 500 TL"], exit_code=0)

    def test_program_basarili_cikis_0(self):
        """A successful liste command ends with exit code 0 and shows 'kalan: 500 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ali", "500"], exit_code=0)
        run_program(self, "hediye.py", args=["liste", "Ali"], shows=["kalan: 500 TL"], exit_code=0)

    def test_program_cok_kelimeli_ad(self):
        """kisi with the several-word name 'Ayşe Nur' prints 'eklendi: Ayşe Nur, bütçe 500 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe Nur", "500"], shows=["eklendi: Ayşe Nur, bütçe 500 TL"])

    def test_program_cok_kelimeli_ad_liste(self):
        """The several-word name 'Ali Veli' works in fikir (prints '1. kitap (50 TL)') and liste (shows 'kalan: 300 TL')."""
        run_program(self, "hediye.py", args=["kisi", "Ali Veli", "300"])
        run_program(self, "hediye.py", args=["fikir", "Ali Veli", "kitap", "50"], shows=["1. kitap (50 TL)"])
        run_program(self, "hediye.py", args=["liste", "Ali Veli"], shows=["[ ] 1. kitap (50 TL)", "kalan: 300 TL"])

    def test_program_buyuk_kucuk_harf(self):
        """'ayşe' is a different person from 'Ayşe': kisi ayşe 300 is accepted and liste Ayşe still shows 'kalan: 500 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["kisi", "ayşe", "300"], shows=["eklendi: ayşe, bütçe 300 TL"])
        run_program(self, "hediye.py", args=["liste", "Ayşe"], shows=["kalan: 500 TL"])

    def test_program_bosluk_ayri_ad(self):
        """A name ' Ali' with a leading space is a different person: kisi ' Ali' 200 is accepted and liste Ali shows 'kalan: 100 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ali", "100"])
        run_program(self, "hediye.py", args=["kisi", " Ali", "200"], shows=["bütçe 200 TL"])
        run_program(self, "hediye.py", args=["liste", "Ali"], shows=["kalan: 100 TL"])

    def test_program_bos_kisi_adi_hata(self):
        """kisi with the empty name '' exits with code 2."""
        run_program(self, "hediye.py", args=["kisi", "", "500"], exit_code=2)

    def test_program_gecersiz_butce_hata(self):
        """kisi with budget 0, abc, -5 or 1.5 exits with code 2 and nothing is added: afterwards kisi Ayşe 500 is accepted."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "0"], exit_code=2)
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "abc"], exit_code=2)
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "-5"], exit_code=2)
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "1.5"], exit_code=2)
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"], shows=["eklendi: Ayşe, bütçe 500 TL"])

    def test_program_kisi_tekrar_hata(self):
        """kisi for an existing name exits with code 2 and the budget stays 500: liste shows 'kalan: 500 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "300"], exit_code=2)
        run_program(self, "hediye.py", args=["liste", "Ayşe"], shows=["kalan: 500 TL"])

    def test_program_fikir_eklenir(self):
        """fikir Ayşe kitap 120 prints '1. kitap (120 TL)'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "120"], shows=["1. kitap (120 TL)"])

    def test_program_fikir_cok_kelimeli_hediye(self):
        """fikir Ayşe 'kahve makinesi' 300 prints '1. kahve makinesi (300 TL)' and liste shows it as one gift."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kahve makinesi", "300"], shows=["1. kahve makinesi (300 TL)"])
        run_program(self, "hediye.py", args=["liste", "Ayşe"], shows=["[ ] 1. kahve makinesi (300 TL)"])

    def test_program_numara_ortak(self):
        """Idea numbers are shared by people: after Ayşe's idea 1, Can's idea is printed as '2. saat (80 TL)'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["kisi", "Can", "300"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "120"], shows=["1. kitap (120 TL)"])
        run_program(self, "hediye.py", args=["fikir", "Can", "saat", "80"], shows=["2. saat (80 TL)"])

    def test_program_silinen_numara_kullanilmaz(self):
        """After idea 1 is deleted, the next idea is printed as '2. saat (80 TL)'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "120"])
        run_program(self, "hediye.py", args=["sil", "1"], shows=["silindi: 1"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "saat", "80"], shows=["2. saat (80 TL)"])

    def test_program_butce_asan_fikir(self):
        """fikir with price 150 for a person with budget 100 is still added: prints '1. kitap (150 TL)'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "100"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "150"], shows=["1. kitap (150 TL)"])

    def test_program_fikir_bilinmeyen_kisi(self):
        """fikir for an unknown person shows 'kişi bulunamadı' and exits with code 2."""
        run_program(self, "hediye.py", args=["fikir", "Yok", "kitap", "120"], shows=["kişi bulunamadı"], exit_code=2)

    def test_program_fikir_gecersiz(self):
        """fikir with an empty gift name, price 0 or price abc exits with code 2 and adds nothing."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "", "100"], exit_code=2)
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "0"], exit_code=2)
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "abc"], exit_code=2)
        run_program(self, "hediye.py", args=["liste", "Ayşe"], hides=["kitap"], shows=["kalan: 500 TL"])

    def test_program_al_alindi(self):
        """al 1 on a 120 idea with budget 500 shows 'alındı, kalan: 380 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "120"])
        run_program(self, "hediye.py", args=["al", "1"], shows=["alındı, kalan: 380 TL"])

    def test_program_al_kalici(self):
        """A purchase is kept after a restart: a later liste shows '[x] 1. kitap (120 TL)' and 'kalan: 380 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "120"])
        run_program(self, "hediye.py", args=["al", "1"], shows=["alındı, kalan: 380 TL"])
        run_program(self, "hediye.py", args=["liste", "Ayşe"], shows=["[x] 1. kitap (120 TL)", "kalan: 380 TL"])

    def test_program_al_bilinmeyen_numara(self):
        """al 7 with no idea 7 shows 'fikir bulunamadı' and exits with code 2."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["al", "7"], shows=["fikir bulunamadı"], exit_code=2)

    def test_program_al_iki_kez(self):
        """al on an already bought idea exits with code 2 and the budget stays at 'kalan: 380 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "120"])
        run_program(self, "hediye.py", args=["al", "1"])
        run_program(self, "hediye.py", args=["al", "1"], exit_code=2)
        run_program(self, "hediye.py", args=["liste", "Ayşe"], shows=["kalan: 380 TL"])

    def test_program_al_butce_yetersiz(self):
        """al 1 with price 150 and budget 100 shows 'bütçe yetersiz', exits with code 2 and leaves the idea unbought."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "100"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "150"])
        run_program(self, "hediye.py", args=["al", "1"], shows=["bütçe yetersiz"], exit_code=2)
        run_program(self, "hediye.py", args=["liste", "Ayşe"], shows=["[ ] 1. kitap (150 TL)", "kalan: 100 TL"])

    def test_program_al_tam_butce(self):
        """al 1 with price 100 and remaining budget 100 is allowed and shows 'alındı, kalan: 0 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "100"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "100"])
        run_program(self, "hediye.py", args=["al", "1"], shows=["alındı, kalan: 0 TL"])

    def test_program_sil_silindi_ve_kalici(self):
        """sil 1 shows 'silindi: 1', and after a restart liste no longer shows 'kitap' and shows 'kalan: 500 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "120"])
        run_program(self, "hediye.py", args=["sil", "1"], shows=["silindi: 1"])
        run_program(self, "hediye.py", args=["liste", "Ayşe"], hides=["kitap"], shows=["kalan: 500 TL"])

    def test_program_sil_alinmis_hata(self):
        """sil 1 on a bought idea exits with code 2 and the gift stays: liste shows '[x] 1. kitap (120 TL)'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "120"])
        run_program(self, "hediye.py", args=["al", "1"])
        run_program(self, "hediye.py", args=["sil", "1"], exit_code=2)
        run_program(self, "hediye.py", args=["liste", "Ayşe"], shows=["[x] 1. kitap (120 TL)"])

    def test_program_sil_bilinmeyen_numara(self):
        """sil 9 with no idea 9 shows 'fikir bulunamadı' and exits with code 2."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["sil", "9"], shows=["fikir bulunamadı"], exit_code=2)

    def test_program_liste_bicimi(self):
        """liste prints '[ ] 1. kitap (120 TL)', '[x] 2. kahve (80 TL)' in number order and then 'kalan: 420 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "120"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kahve", "80"])
        run_program(self, "hediye.py", args=["al", "2"])
        run_program(self, "hediye.py", args=["liste", "Ayşe"], shows=["[ ] 1. kitap (120 TL)", "[x] 2. kahve (80 TL)", "kalan: 420 TL"])

    def test_program_liste_bos(self):
        """liste for a person without gifts ends with 'kalan: 500 TL'."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["liste", "Ayşe"], shows=["kalan: 500 TL"])

    def test_program_liste_bilinmeyen_kisi(self):
        """liste for an unknown person shows 'kişi bulunamadı' and exits with code 2."""
        run_program(self, "hediye.py", args=["liste", "Yok"], shows=["kişi bulunamadı"], exit_code=2)

    def test_program_hatali_komutlar(self):
        """Bad commands, missing or extra arguments and non-numbers each exit with code 2."""
        run_program(self, "hediye.py", args=["foo"], exit_code=2)
        run_program(self, "hediye.py", args=[], exit_code=2)
        run_program(self, "hediye.py", args=["kisi"], exit_code=2)
        run_program(self, "hediye.py", args=["liste", "Ali", "x"], exit_code=2)
        run_program(self, "hediye.py", args=["al", "abc"], exit_code=2)

    def test_program_kayit_yeniden_baslatma(self):
        """After the program is closed and started again, the person and the idea '1. kitap (120 TL)' are still listed."""
        run_program(self, "hediye.py", args=["kisi", "Ayşe", "500"])
        run_program(self, "hediye.py", args=["fikir", "Ayşe", "kitap", "120"])
        run_program(self, "hediye.py", args=["liste", "Ayşe"], shows=["[ ] 1. kitap (120 TL)", "kalan: 500 TL"])
