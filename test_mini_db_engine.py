import unittest
import uuid

from mini_db_engine import Database, product_title


def new_path():
    return '/tmp/mdb_test_' + uuid.uuid4().hex + '.db'


def make_db():
    path = new_path()
    db = Database(path)
    db.create_table('users', ['id', 'name', 'age'])
    return path, db


def add(db, id_, name, age):
    sql = "INSERT INTO users (id, name, age) VALUES (%d, '%s', %d)" % (id_, name, age)
    return db.execute(sql)


def insert_people(db):
    add(db, 1, 'Ali', 30)
    add(db, 2, 'Veli', 40)
    add(db, 3, 'Ali', 25)


def all_rows(db):
    return sorted(db.execute('SELECT * FROM users'))


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        self.path, self.db = make_db()

    def tearDown(self):
        self.db.close()

    def reopen(self):
        self.db.close()
        self.db = Database(self.path)
        return self.db

    def test_kapatip_acinca_veri_kalir(self):
        """Kapatilip yeniden acilan veritabaninda, kapanmadan once eklenen tum satirlar bulunur."""
        insert_people(self.db)
        db = self.reopen()
        self.assertEqual(all_rows(db), [(1, 'Ali', 30), (2, 'Veli', 40), (3, 'Ali', 25)])

    def test_guncelleme_ve_silme_kalir(self):
        "After UPDATE users SET name = 'Zeynep' WHERE id = 2 and DELETE FROM users WHERE id = 3, reopening the database shows rows as (id, name, age) tuples; execute returns a list of tuples."
        insert_people(self.db)
        self.db.execute("UPDATE users SET name = 'Zeynep' WHERE id = 2")
        self.db.execute('DELETE FROM users WHERE id = 3')
        db = self.reopen()
        self.assertEqual(all_rows(db), [(1, 'Ali', 30), (2, 'Zeynep', 40)])

    def test_tamamlanmayan_ifade_degisiklik_birakmaz(self):
        """Hata veren (tamamlanmayan) ifadeler degisiklik birakmaz; onceki satirlar yeniden acilinca aynen durur."""
        add(self.db, 1, 'Ali', 30)
        with self.assertRaises(ValueError):
            self.db.execute("UPDATE users SET name = 'X' WHERE id = 1 AND")
        with self.assertRaises(ValueError):
            self.db.execute("INSERT INTO users (id, name, age) VALUES (2, 'Veli')")
        db = self.reopen()
        self.assertEqual(all_rows(db), [(1, 'Ali', 30)])

    def test_indeks_yeniden_acilinca_sorgu_dogru(self):
        """Indeksli bir sutun uzerindeki sorgu, veritabani yeniden acildiktan sonra da dogru satirlari dondurur."""
        self.db.create_index('users', 'name')
        insert_people(self.db)
        db = self.reopen()
        rows = sorted(db.execute("SELECT id FROM users WHERE name = 'Ali'"))
        self.assertEqual(rows, [(1,), (3,)])


class InsertTests(unittest.TestCase):
    def setUp(self):
        self.path, self.db = make_db()

    def tearDown(self):
        self.db.close()

    def test_insert_satir_ekler_ve_1_doner(self):
        "INSERT returns the affected row count as int 1; then SELECT * FROM users returns a list of (id, name, age) tuples, e.g. [(1, 'Ali', 30)]."
        n = self.db.execute("INSERT INTO users (id, name, age) VALUES (1, 'Ali', 30)")
        self.assertEqual(n, 1)
        self.assertEqual(self.db.execute('SELECT * FROM users'), [(1, 'Ali', 30)])

    def test_insert_sutunlari_ada_gore_eslestirir(self):
        "INSERT INTO users (age, name, id) VALUES (30, 'Ali', 1) maps values by column name; SELECT * FROM users then returns list of (id, name, age) tuples, e.g. [(1, 'Ali', 30)]."
        self.db.execute("INSERT INTO users (age, name, id) VALUES (30, 'Ali', 1)")
        self.assertEqual(self.db.execute('SELECT * FROM users'), [(1, 'Ali', 30)])

    def test_ayni_satir_iki_kez_eklenince_iki_kayit(self):
        """Ayni degerlerle iki kez INSERT yapilinca tabloda iki ayri satir olur."""
        add(self.db, 1, 'Ali', 30)
        add(self.db, 1, 'Ali', 30)
        self.assertEqual(all_rows(self.db), [(1, 'Ali', 30), (1, 'Ali', 30)])

    def test_tek_tirnak_kacisi_korunur(self):
        'Text literal \'O\'\'Brien\' is stored as O\'Brien; SELECT name FROM users returns a list of 1-tuples, e.g. [("O\'Brien",)].'
        self.db.execute("INSERT INTO users (id, name, age) VALUES (1, 'O''Brien', 30)")
        self.assertEqual(self.db.execute('SELECT name FROM users'), [("O'Brien",)])

    def test_eksik_deger_sayisi_valueerror(self):
        """Sutun sayisi ile deger sayisi uyusmayan INSERT ValueError verir ve satir eklenmez."""
        with self.assertRaises(ValueError):
            self.db.execute("INSERT INTO users (id, name, age) VALUES (1, 'Ali')")
        self.assertEqual(all_rows(self.db), [])


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.path, self.db = make_db()

    def tearDown(self):
        self.db.close()

    def test_update_eslesen_satirlari_degistirir(self):
        """UPDATE yalnizca WHERE kosuluna uyan satirlari degistirir ve etkilenen satir sayisini doner."""
        insert_people(self.db)
        n = self.db.execute("UPDATE users SET name = 'Zeynep' WHERE id = 2")
        self.assertEqual(n, 1)
        self.assertEqual(all_rows(self.db), [(1, 'Ali', 30), (2, 'Zeynep', 40), (3, 'Ali', 25)])

    def test_update_where_yoksa_tum_satirlar(self):
        'UPDATE users SET age = 50 without WHERE updates all rows and returns the affected row count as int; all rows are then (id, name, age) tuples.'
        insert_people(self.db)
        n = self.db.execute('UPDATE users SET age = 50')
        self.assertEqual(n, 3)
        self.assertEqual(all_rows(self.db), [(1, 'Ali', 50), (2, 'Veli', 50), (3, 'Ali', 50)])

    def test_update_eslesme_yoksa_sifir(self):
        """UPDATE hicbir satir eslesmezse 0 doner ve tablo degismez."""
        insert_people(self.db)
        n = self.db.execute('UPDATE users SET age = 1 WHERE id = 99')
        self.assertEqual(n, 0)
        self.assertEqual(all_rows(self.db), [(1, 'Ali', 30), (2, 'Veli', 40), (3, 'Ali', 25)])

    def test_update_birden_fazla_sutun(self):
        """UPDATE SET ile birden fazla sutun ayni anda degistirilir."""
        insert_people(self.db)
        n = self.db.execute("UPDATE users SET name = 'Zeynep', age = 99 WHERE id = 1")
        self.assertEqual(n, 1)
        self.assertIn((1, 'Zeynep', 99), all_rows(self.db))

    def test_update_and_kosulu(self):
        """WHERE icindeki AND kosulu iki kosulun de saglanmasini ister."""
        insert_people(self.db)
        n = self.db.execute("UPDATE users SET age = 31 WHERE name = 'Ali' AND age = 30")
        self.assertEqual(n, 1)
        self.assertEqual(all_rows(self.db), [(1, 'Ali', 31), (2, 'Veli', 40), (3, 'Ali', 25)])


class DeleteTests(unittest.TestCase):
    def setUp(self):
        self.path, self.db = make_db()

    def tearDown(self):
        self.db.close()

    def test_delete_eslesen_satirlari_siler(self):
        """DELETE yalnizca WHERE kosuluna uyan satirlari siler ve silinen satir sayisini doner."""
        insert_people(self.db)
        n = self.db.execute("DELETE FROM users WHERE name = 'Ali'")
        self.assertEqual(n, 2)
        self.assertEqual(all_rows(self.db), [(2, 'Veli', 40)])

    def test_delete_where_yoksa_tum_satirlar(self):
        'DELETE FROM users without WHERE deletes all rows and returns the deleted row count as int; then SELECT * FROM users returns an empty list.'
        insert_people(self.db)
        n = self.db.execute('DELETE FROM users')
        self.assertEqual(n, 3)
        self.assertEqual(self.db.execute('SELECT * FROM users'), [])

    def test_delete_eslesme_yoksa_sifir(self):
        """DELETE hicbir satir eslesmezse 0 doner ve satirlar kalir."""
        insert_people(self.db)
        n = self.db.execute('DELETE FROM users WHERE id = 99')
        self.assertEqual(n, 0)
        self.assertEqual(len(all_rows(self.db)), 3)

    def test_delete_esik_degeri_dahil(self):
        """DELETE WHERE age >= 18 yasi tam 18 olan satiri da siler; 17 yasindaki satir kalir."""
        add(self.db, 1, 'A', 17)
        add(self.db, 2, 'B', 18)
        add(self.db, 3, 'C', 19)
        n = self.db.execute('DELETE FROM users WHERE age >= 18')
        self.assertEqual(n, 2)
        self.assertEqual(all_rows(self.db), [(1, 'A', 17)])


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.path, self.db = make_db()

    def tearDown(self):
        self.db.close()

    def test_karsilastirma_operatorleri_sinirda(self):
        "SELECT id FROM users WHERE age OP 18 for OP in =, !=, <, <=, >, >= returns a list of 1-tuples (id,) of matching rows, e.g. [(2,)] for '='."
        add(self.db, 1, 'A', 17)
        add(self.db, 2, 'B', 18)
        add(self.db, 3, 'C', 19)
        cases = {'=': [2], '!=': [1, 3], '<': [1], '<=': [1, 2], '>': [3], '>=': [2, 3]}
        for op, expected in cases.items():
            with self.subTest(op=op):
                rows = self.db.execute('SELECT id FROM users WHERE age %s 18' % op)
                self.assertEqual(sorted(r[0] for r in rows), expected)


class SelectTests(unittest.TestCase):
    def setUp(self):
        self.path, self.db = make_db()

    def tearDown(self):
        self.db.close()

    def test_select_star_tablo_sutun_sirasi(self):
        "SELECT * FROM users returns a list of tuples in table column order (id, name, age), e.g. [(1, 'Ali', 30), (2, 'Veli', 40), (3, 'Ali', 25)] for the standard three rows."
        insert_people(self.db)
        rows = self.db.execute('SELECT * FROM users')
        self.assertTrue(all(len(r) == 3 for r in rows))
        self.assertEqual(sorted(rows), [(1, 'Ali', 30), (2, 'Veli', 40), (3, 'Ali', 25)])

    def test_select_belirli_sutunlar_istenen_sirada(self):
        """SELECT name, id, yazilan sutun sirasiyla demetler dondurur."""
        insert_people(self.db)
        self.assertEqual(self.db.execute("SELECT name, id FROM users WHERE id = 2"), [('Veli', 2)])

    def test_select_where_eslesen_satirlar(self):
        """SELECT WHERE yalnizca kosula uyan satirlari dondurur."""
        insert_people(self.db)
        rows = self.db.execute("SELECT id FROM users WHERE name = 'Ali'")
        self.assertEqual(sorted(rows), [(1,), (3,)])

    def test_select_and_kosulu(self):
        """SELECT WHERE icindeki AND iki kosulu birlikte uygular."""
        insert_people(self.db)
        rows = self.db.execute("SELECT id FROM users WHERE name = 'Ali' AND age > 26")
        self.assertEqual(rows, [(1,)])

    def test_select_eslesme_yoksa_bos_liste(self):
        """SELECT hicbir satir eslesmezse bos liste dondurur."""
        insert_people(self.db)
        self.assertEqual(self.db.execute('SELECT * FROM users WHERE id = 99'), [])


class IndexTests(unittest.TestCase):
    def setUp(self):
        self.path, self.db = make_db()

    def tearDown(self):
        self.db.close()

    def test_indeks_sorgu_sonucunu_degistirmez(self):
        """Bir sutuna indeks eklenmesi, o sutuna gore yapilan sorgularin sonucunu degistirmez."""
        insert_people(self.db)
        q1 = "SELECT id FROM users WHERE name = 'Ali'"
        q2 = 'SELECT id FROM users WHERE age > 26'
        before = (sorted(self.db.execute(q1)), sorted(self.db.execute(q2)))
        self.db.create_index('users', 'name')
        self.db.create_index('users', 'age')
        after = (sorted(self.db.execute(q1)), sorted(self.db.execute(q2)))
        self.assertEqual(after, before)
        self.assertEqual(after, ([(1,), (3,)], [(1,), (2,)]))

    def test_indeks_guncelleme_ve_silme_sonrasi_dogru(self):
        "After create_index on name, then DELETE FROM users WHERE id = 1, SELECT id FROM users WHERE name = 'Ali' returns a list of 1-tuples (id,), and WHERE name = 'Veli' returns an empty list."
        self.db.create_index('users', 'name')
        insert_people(self.db)
        self.db.execute("UPDATE users SET name = 'Ali' WHERE id = 2")
        self.db.execute('DELETE FROM users WHERE id = 1')
        add(self.db, 4, 'Ali', 20)
        ali = sorted(self.db.execute("SELECT id FROM users WHERE name = 'Ali'"))
        veli = self.db.execute("SELECT id FROM users WHERE name = 'Veli'")
        self.assertEqual(ali, [(2,), (3,), (4,)])
        self.assertEqual(veli, [])


class ErrorTests(unittest.TestCase):
    def setUp(self):
        self.path, self.db = make_db()

    def tearDown(self):
        self.db.close()

    def test_desteklenmeyen_veya_bozuk_sql_valueerror(self):
        """Desteklenmeyen veya bozuk SQL metni ValueError hatasi verir."""
        statements = [
            'DROP TABLE users',
            'SELECT FROM users',
            'INSERT INTO users (id) VALUES',
            'UPDATE users SET',
            'DELETE users',
        ]
        for sql in statements:
            with self.subTest(sql=sql):
                with self.assertRaises(ValueError):
                    self.db.execute(sql)


class TitleTests(unittest.TestCase):
    def test_urun_adi_product_title_degeri(self):
        """product_title() tam olarak 'Mini Veritabanı Motoru' metnini dondurur."""
        self.assertEqual(product_title(), 'Mini Veritabanı Motoru')
