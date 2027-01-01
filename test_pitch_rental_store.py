import datetime
import unittest
import uuid

from program_runner import run_program
from pitch_rental_store import Rental

D = datetime.date(2024, 5, 1)
E = datetime.date(2024, 5, 2)


def fresh():
    return Rental('/tmp/halisaha_' + uuid.uuid4().hex + '.db')


class RentalTests(unittest.TestCase):
    def test_book_id_dondurur(self):
        """book bir tam sayı kimlik döndürür ve iki rezervasyonun kimlikleri farklıdır."""
        r = fresh()
        a = r.book(1, 'Ali', D, 18, 1000, 200)
        b = r.book(2, 'Veli', D, 18, 1000, 200)
        self.assertIsInstance(a, int)
        self.assertIsInstance(b, int)
        self.assertNotEqual(a, b)

    def test_iki_saha_kabul(self):
        """Saha 1 ve saha 2 rezervasyonda kabul edilir; schedule iki sahayı da listeler."""
        r = fresh()
        r.book(1, 'Ali', D, 18, 1000, 200)
        r.book(2, 'Veli', D, 19, 1000, 200)
        rows = r.schedule(D)
        self.assertEqual([row[1] for row in rows], [1, 2])

    def test_pitch_sifir_ve_uc_reddedilir(self):
        """Saha numarası 1 veya 2 dışındaysa (0 ve 3) book ValueError verir."""
        r = fresh()
        with self.assertRaises(ValueError):
            r.book(0, 'Ali', D, 18, 1000, 200)
        with self.assertRaises(ValueError):
            r.book(3, 'Ali', D, 18, 1000, 200)

    def test_cok_kelimeli_isim(self):
        """'Ali Veli' gibi çok kelimeli isim tek isim olarak schedule içinde aynen saklanır."""
        r = fresh()
        r.book(1, 'Ali Veli', D, 18, 1000, 200)
        self.assertEqual(r.schedule(D)[0][3], 'Ali Veli')

    def test_ayni_saha_ayni_saat_reddedilir(self):
        """Aynı saha aynı gün ve aynı saatte ikinci kez rezerve edilirse book ValueError verir."""
        r = fresh()
        r.book(1, 'Ali', D, 18, 1000, 200)
        with self.assertRaises(ValueError):
            r.book(1, 'Veli', D, 18, 900, 0)

    def test_red_sonrasi_degisiklik_yok(self):
        "Çakışan rezervasyon ValueError verir, veri değişmez; schedule(gün) liste döndürür: (id, saha, saat, ad, kapora, borç) demetleri; tek satır, ad indeksi 3 = 'Ali'."
        r = fresh()
        r.book(1, 'Ali', D, 18, 1000, 200)
        with self.assertRaises(ValueError):
            r.book(1, 'Veli', D, 18, 900, 0)
        rows = r.schedule(D)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][3], 'Ali')

    def test_farkli_saha_ayni_saat_kabul(self):
        """Farklı sahalar aynı gün ve aynı saatte rezerve edilebilir."""
        r = fresh()
        r.book(1, 'Ali', D, 18, 1000, 200)
        r.book(2, 'Veli', D, 18, 1000, 200)
        self.assertEqual(len(r.schedule(D)), 2)

    def test_ayni_saha_farkli_saat_kabul(self):
        """Aynı saha aynı gün fakat farklı saatte kabul edilir."""
        r = fresh()
        r.book(1, 'Ali', D, 18, 1000, 200)
        r.book(1, 'Veli', D, 19, 1000, 200)
        self.assertEqual(len(r.schedule(D)), 2)

    def test_ayni_saha_farkli_gun_kabul(self):
        """Aynı saha aynı saatte fakat farklı günde kabul edilir."""
        r = fresh()
        r.book(1, 'Ali', D, 18, 1000, 200)
        r.book(1, 'Veli', E, 18, 1000, 200)
        self.assertEqual(len(r.schedule(E)), 1)

    def test_saat_sinirlari_kabul(self):
        """Saat 0 ve saat 23 tam saat olarak kabul edilir."""
        r = fresh()
        r.book(1, 'Ali', D, 0, 1000, 200)
        r.book(1, 'Veli', D, 23, 1000, 200)
        hours = sorted(row[2] for row in r.schedule(D))
        self.assertEqual(hours, [0, 23])

    def test_saat_disi_reddedilir(self):
        """Saat 24 ve saat -1 aralık dışıdır; book ValueError verir."""
        r = fresh()
        with self.assertRaises(ValueError):
            r.book(1, 'Ali', D, 24, 1000, 200)
        with self.assertRaises(ValueError):
            r.book(1, 'Ali', D, -1, 1000, 200)

    def test_balance_fiyat_eksi_kapora(self):
        """balance, fiyat eksi kaporayı döndürür: 1000 - 200 = 800."""
        r = fresh()
        bid = r.book(1, 'Ali', D, 18, 1000, 200)
        self.assertEqual(r.balance(bid), 800)

    def test_balance_tam_odeme_sifir(self):
        """Kapora fiyata eşitse kalan borç 0 olur."""
        r = fresh()
        bid = r.book(1, 'Ali', D, 18, 1000, 1000)
        self.assertEqual(r.balance(bid), 0)

    def test_depozito_sifir_kabul(self):
        """Kapora 0 ile rezervasyon kabul edilir ve kalan borç fiyata eşittir."""
        r = fresh()
        bid = r.book(1, 'Ali', D, 18, 750, 0)
        self.assertEqual(r.balance(bid), 750)

    def test_kapora_kaydedilir(self):
        """Her rezervasyonla girilen kapora schedule satırında saklanan değer olarak görünür."""
        r = fresh()
        r.book(1, 'Ali', D, 18, 1000, 300)
        self.assertEqual(r.schedule(D)[0][4], 300)

    def test_schedule_alanlari(self):
        "Rental.schedule(day) returns a list of tuples (id, pitch, hour, customer_name, deposit, price-deposit); book(2, 'Ali Veli', day, 18, 1000, 200) gives (id, 2, 18, 'Ali Veli', 200, 800)."
        r = fresh()
        bid = r.book(2, 'Ali Veli', D, 18, 1000, 200)
        self.assertEqual(r.schedule(D), [(bid, 2, 18, 'Ali Veli', 200, 800)])

    def test_schedule_sirali_ve_alanlar(self):
        """schedule satırları önce saha, sonra saate göre sıralıdır."""
        r = fresh()
        r.book(2, 'C', D, 9, 100, 0)
        r.book(1, 'B', D, 20, 100, 0)
        r.book(1, 'A', D, 8, 100, 0)
        keys = [(row[1], row[2]) for row in r.schedule(D)]
        self.assertEqual(keys, [(1, 8), (1, 20), (2, 9)])

    def test_schedule_sadece_o_gun(self):
        """schedule yalnızca istenen günün rezervasyonlarını listeler."""
        r = fresh()
        r.book(1, 'Ali', D, 18, 1000, 200)
        r.book(1, 'Veli', E, 18, 1000, 200)
        rows = r.schedule(D)
        self.assertEqual([row[3] for row in rows], ['Ali'])

    def test_schedule_bos_liste(self):
        """Rezervasyonu olmayan günde schedule boş liste döndürür."""
        r = fresh()
        self.assertEqual(r.schedule(D), [])

    def test_cancel_listeden_cikarir(self):
        """İptal edilen rezervasyon gün listesinden çıkar; diğer rezervasyon kalır."""
        r = fresh()
        a = r.book(1, 'Ali', D, 18, 1000, 200)
        r.book(2, 'Veli', D, 18, 1000, 200)
        r.cancel(a)
        rows = r.schedule(D)
        self.assertEqual([row[3] for row in rows], ['Veli'])

    def test_cancel_slotu_bosaltir(self):
        "After cancel(id), the same pitch, day and hour can be booked with customer name 'Veli' via Rental.book, and schedule(day)[0][3] is 'Veli'."
        r = fresh()
        a = r.book(1, 'Ali', D, 18, 1000, 200)
        r.cancel(a)
        r.book(1, 'Veli', D, 18, 900, 0)
        self.assertEqual(r.schedule(D)[0][3], 'Veli')

    def test_cancel_bilinmeyen_id(self):
        """Var olmayan rezervasyon kimliğiyle cancel KeyError verir."""
        r = fresh()
        with self.assertRaises(KeyError):
            r.cancel(999)

    def test_balance_bilinmeyen_id(self):
        """Var olmayan rezervasyon kimliğiyle balance KeyError verir."""
        r = fresh()
        with self.assertRaises(KeyError):
            r.balance(999)

    def test_balance_iptal_sonrasi_bilinmeyen(self):
        """İptal edilen rezervasyonun kalan borcu sorulursa KeyError verilir."""
        r = fresh()
        a = r.book(1, 'Ali', D, 18, 1000, 200)
        r.cancel(a)
        with self.assertRaises(KeyError):
            r.balance(a)

    def test_cancel_diger_kayitlari_etkilemez(self):
        """İptal yalnızca ilgili rezervasyonu siler; diğer rezervasyonların kalan borcu aynı kalır."""
        r = fresh()
        a = r.book(1, 'Ali', D, 18, 1000, 200)
        b = r.book(2, 'Veli', D, 18, 500, 100)
        r.cancel(a)
        self.assertEqual(r.balance(b), 400)

    def test_kalicilik_yeni_ornek(self):
        "Rental(path) with a file path persists bookings: a booking with customer name 'Ali Veli' made by one Rental instance appears in schedule(day)[0][3] of a new Rental(same path) instance."
        path = '/tmp/halisaha_' + uuid.uuid4().hex + '.db'
        Rental(path).book(1, 'Ali Veli', D, 18, 1000, 200)
        rows = Rental(path).schedule(D)
        self.assertEqual(rows[0][3], 'Ali Veli')


class ProgramTests(unittest.TestCase):
    def test_program_rezervasyon_listede(self):
        """Rezervasyon 'Booked: id 1' yazar; sonraki açılışta gün listesinde 'Ali Veli', 'hour 18' ve 'debt 800' görünür."""
        run_program(self, "halisaha_cli.py", args=["book", "1", "Ali Veli", "2024-05-01", "18", "1000", "200"], shows=["Booked: id 1"])
        run_program(self, "halisaha_cli.py", args=["schedule", "2024-05-01"], shows=["Ali Veli", "hour 18", "debt 800"])

    def test_program_cok_kelimeli_isim_yazarak(self):
        """Yazılı satırda 'book 1 Ali Veli ...' komutu ile kaydedilen 'Ali Veli' isim gün listesinde tam görünür."""
        run_program(self, "halisaha_cli.py", stdin="book 1 Ali Veli 2024-05-01 18 1000 200\nschedule 2024-05-01\nquit\n", shows=["Booked: id 1", "Ali Veli"])

    def test_program_kalan_borc(self):
        """'balance 1' komutu 'Remaining debt: 800' yazar (fiyat 1000, kapora 200)."""
        run_program(self, "halisaha_cli.py", args=["book", "1", "Ali", "2024-05-01", "18", "1000", "200"], shows=["Booked: id 1"])
        run_program(self, "halisaha_cli.py", args=["balance", "1"], shows=["Remaining debt: 800"])

    def test_program_cift_rezervasyon_reddi(self):
        """Aynı saha aynı gün ve saatte ikinci rezervasyon 'Error:' ile reddedilir; 'Booked:' yazılmaz ve ilk kayıt listede kalır."""
        run_program(self, "halisaha_cli.py", args=["book", "1", "Ali Veli", "2024-05-01", "18", "1000", "200"], shows=["Booked: id 1"])
        run_program(self, "halisaha_cli.py", args=["book", "1", "Veli Can", "2024-05-01", "18", "900", "0"], shows=["Error:"], hides=["Booked:"])
        run_program(self, "halisaha_cli.py", args=["schedule", "2024-05-01"], shows=["Ali Veli"], hides=["Veli Can"])

    def test_program_iki_saha_ayni_saat(self):
        """Saha 1 ve saha 2 aynı gün ve saatte ikisi de 'Booked:' alır; listede iki satır 'pitch 1' ve 'pitch 2' görünür."""
        run_program(self, "halisaha_cli.py", args=["book", "1", "Ali Veli", "2024-05-01", "18", "1000", "200"], shows=["Booked: id 1"])
        run_program(self, "halisaha_cli.py", args=["book", "2", "Veli Can", "2024-05-01", "18", "900", "0"], shows=["Booked: id 2"])
        run_program(self, "halisaha_cli.py", args=["schedule", "2024-05-01"], shows=["pitch 1", "pitch 2", "Ali Veli", "Veli Can"])

    def test_program_iptal(self):
        """'cancel 1' 'Cancelled: id 1' yazar; sonraki gün listesinde 'Ali Veli' artık görünmez."""
        run_program(self, "halisaha_cli.py", args=["book", "1", "Ali Veli", "2024-05-01", "18", "1000", "200"], shows=["Booked: id 1"])
        run_program(self, "halisaha_cli.py", args=["cancel", "1"], shows=["Cancelled: id 1"])
        run_program(self, "halisaha_cli.py", args=["schedule", "2024-05-01"], hides=["Ali Veli"])

    def test_program_yeniden_baslatma(self):
        """Program kapatılıp yeniden açıldığında önceki rezervasyon 'Ali Veli' ile listede hâlâ görünür."""
        run_program(self, "halisaha_cli.py", args=["book", "2", "Ali Veli", "2024-05-01", "20", "1000", "500"], shows=["Booked: id 1"])
        run_program(self, "halisaha_cli.py", args=["schedule", "2024-05-01"], shows=["Ali Veli", "hour 20"])

    def test_program_komut_satiri(self):
        """Komut satırından tek komut çalışır; geçersiz saat 24 ile 'Error:' yazılır ve 'Booked:' yazılmaz."""
        run_program(self, "halisaha_cli.py", args=["book", "1", "Ali", "2024-05-01", "24", "1000", "200"], shows=["Error:"], hides=["Booked:"])

    def test_program_kalici_iki_saha_ve_kapora(self):
        """Saha 1 'Veli Can' ve saha 2 'Ali Veli' (kapora 300) iki ayrı açılışta kaydedilir; sonraki schedule 'pitch 1', 'pitch 2', 'Veli Can', 'Ali Veli', 'deposit 300', 'debt 700' gösterir."""
        run_program(self, "halisaha_cli.py", args=["book", "1", "Veli Can", "2024-05-01", "18", "1000", "0"], shows=["Booked: id 1"])
        run_program(self, "halisaha_cli.py", args=["book", "2", "Ali Veli", "2024-05-01", "19", "1000", "300"], shows=["Booked: id 2"])
        run_program(self, "halisaha_cli.py", args=["schedule", "2024-05-01"], shows=["pitch 1", "pitch 2", "Veli Can", "Ali Veli", "deposit 300", "debt 700"])

    def test_program_yazili_satir_girisi(self):
        """Yazılı girişte 'balance 1' sonrası 'Remaining debt: 800' yazılır ve 'quit' ile program biter."""
        run_program(self, "halisaha_cli.py", stdin="book 1 Ali 2024-05-01 18 1000 200\nbalance 1\nquit\n", shows=["Booked: id 1", "Remaining debt: 800"])
