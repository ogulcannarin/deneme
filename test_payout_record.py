import unittest
from payout_record import Expense
from payout_repo import ExpenseRepo
from payout_service import ExpenseService


def make_service():
    return ExpenseService(ExpenseRepo())


def seeded_service(rows):
    repo = ExpenseRepo()
    for row in rows:
        repo.add(Expense(*row))
    return ExpenseService(repo)


class ExpenseRecordTests(unittest.TestCase):
    def test_expense_attributes_and_equality(self):
        "Expense(id, day, category, cents) öznitelikleri saklar; Expense(3,'2024-05-10','food',250) ile aynı dört alanlı kayıt eşittir; cents 251 olan kayıt eşit değildir."
        e = Expense(3, '2024-05-10', 'food', 250)
        self.assertEqual(e.id, 3)
        self.assertEqual(e.day, '2024-05-10')
        self.assertEqual(e.category, 'food')
        self.assertEqual(e.cents, 250)
        self.assertEqual(Expense(3, '2024-05-10', 'food', 250), e)
        self.assertNotEqual(Expense(3, '2024-05-10', 'food', 251), e)

    def test_id_must_be_at_least_one(self):
        '''id 1 kabul edilir; id 0 ve negatif id ValueError fırlatır.'''
        self.assertEqual(Expense(1, '2024-01-01', 'food', 1).id, 1)
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                Expense(bad, '2024-01-01', 'food', 1)

    def test_day_accepts_valid_boundaries(self):
        '''day YYYY-AA-GG biçimindedir; 2024-01-01, 2024-12-31 ve takvimde olmayan 2024-02-31 kabul edilir.'''
        for day in ('2024-01-01', '2024-12-31', '2024-02-31'):
            self.assertEqual(Expense(1, day, 'food', 1).day, day)

    def test_day_rejects_month_outside_1_12(self):
        '''Ay 00 ve 13 olan day ValueError fırlatır.'''
        for day in ('2024-00-10', '2024-13-10'):
            with self.assertRaises(ValueError):
                Expense(1, day, 'food', 1)

    def test_day_rejects_day_outside_1_31(self):
        "Expense day '2024-05-01' ve '2024-05-31' kabul eder; '2024-05-00' ve '2024-05-32' için ValueError fırlatır."
        self.assertEqual(Expense(1, '2024-05-01', 'food', 1).day, '2024-05-01')
        self.assertEqual(Expense(1, '2024-05-31', 'food', 1).day, '2024-05-31')
        for day in ('2024-05-00', '2024-05-32'):
            with self.assertRaises(ValueError):
                Expense(1, day, 'food', 1)

    def test_day_rejects_wrong_shape(self):
        '''YYYY-AA-GG biçimi dışındaki day ('2024/05/10', '24-05-10', '2024-5-10', '') ValueError fırlatır.'''
        for day in ('2024/05/10', '24-05-10', '2024-5-10', ''):
            with self.assertRaises(ValueError):
                Expense(1, day, 'food', 1)

    def test_category_accepts_lowercase_letters(self):
        '''Yalnız küçük a-z harflerinden oluşan category ('a', 'food') kabul edilir.'''
        self.assertEqual(Expense(1, '2024-01-01', 'a', 1).category, 'a')
        self.assertEqual(Expense(1, '2024-01-01', 'food', 1).category, 'food')

    def test_category_rejects_empty_or_other_characters(self):
        '''Boş category veya a-z dışında karakter içeren ('', 'Food', 'food1', 'ye mek', 'çay') ValueError fırlatır.'''
        for cat in ('', 'Food', 'food1', 'ye mek', 'çay'):
            with self.assertRaises(ValueError):
                Expense(1, '2024-01-01', cat, 1)

    def test_cents_one_accepted_below_one_rejected(self):
        '''cents 1 kabul edilir; 0 ve -5 ValueError fırlatır.'''
        self.assertEqual(Expense(1, '2024-01-01', 'food', 1).cents, 1)
        for bad in (0, -5):
            with self.assertRaises(ValueError):
                Expense(1, '2024-01-01', 'food', bad)


class ExpenseRepoTests(unittest.TestCase):
    def test_add_and_all_sorted_by_day_then_id(self):
        '''all() kayıtları day sırasına, eşitlikte id sırasına göre döndürür.'''
        repo = ExpenseRepo()
        repo.add(Expense(1, '2024-06-01', 'food', 10))
        repo.add(Expense(2, '2024-06-01', 'rent', 20))
        repo.add(Expense(3, '2024-05-01', 'fun', 30))
        self.assertEqual([e.id for e in repo.all()], [3, 1, 2])

    def test_add_duplicate_id_raises(self):
        '''Aynı id ile ikinci add ValueError fırlatır.'''
        repo = ExpenseRepo()
        repo.add(Expense(1, '2024-05-01', 'food', 10))
        with self.assertRaises(ValueError):
            repo.add(Expense(1, '2024-06-01', 'rent', 20))

    def test_remove_existing_record(self):
        '''remove(id) var olan kaydı siler; all() artık o kaydı içermez.'''
        repo = ExpenseRepo()
        repo.add(Expense(1, '2024-05-01', 'food', 10))
        repo.add(Expense(2, '2024-05-02', 'rent', 20))
        repo.remove(1)
        self.assertEqual([e.id for e in repo.all()], [2])

    def test_remove_missing_id_raises_key_error(self):
        '''Olmayan id ile remove KeyError fırlatır.'''
        repo = ExpenseRepo()
        repo.add(Expense(1, '2024-05-01', 'food', 10))
        with self.assertRaises(KeyError):
            repo.remove(2)

    def test_to_csv_exact_text(self):
        '''to_csv ilk satırda tam id,day,category,cents, sonra her kaydı id sırasıyla bir satırda verir; satırlar \\n ile birleşir, sonda satır sonu yoktur.'''
        repo = ExpenseRepo()
        repo.add(Expense(2, '2024-05-11', 'food', 300))
        repo.add(Expense(1, '2024-05-10', 'rent', 1000))
        self.assertEqual(repo.to_csv(), 'id,day,category,cents\n1,2024-05-10,rent,1000\n2,2024-05-11,food,300')

    def test_to_csv_empty_repo_only_header(self):
        '''Boş depoda to_csv yalnız başlık satırını 'id,day,category,cents' olarak döndürür.'''
        self.assertEqual(ExpenseRepo().to_csv(), 'id,day,category,cents')

    def test_to_csv_orders_by_id(self):
        "to_csv().split('\\n') çıktısında 2. satır '1,2024-05-12,food,10', 3. satır '2,2024-05-10,rent,20' olmalı; satırlar day değil id sırasıyla."
        repo = ExpenseRepo()
        repo.add(Expense(1, '2024-05-12', 'food', 10))
        repo.add(Expense(2, '2024-05-10', 'rent', 20))
        lines = repo.to_csv().split('\n')
        self.assertEqual(lines[1], '1,2024-05-12,food,10')
        self.assertEqual(lines[2], '2,2024-05-10,rent,20')

    def test_from_csv_round_trip(self):
        '''from_csv(to_csv()) aynı kayıtları all() sırasıyla geri verir.'''
        repo = ExpenseRepo()
        repo.add(Expense(1, '2024-05-12', 'food', 10))
        repo.add(Expense(2, '2024-05-10', 'rent', 2000))
        back = ExpenseRepo.from_csv(repo.to_csv())
        self.assertEqual(back.all(), repo.all())

    def test_from_csv_header_only_gives_empty_repo(self):
        '''Yalnız başlık içeren metin boş bir depo üretir.'''
        self.assertEqual(ExpenseRepo.from_csv('id,day,category,cents').all(), [])

    def test_from_csv_wrong_header_raises(self):
        '''Başlık tam id,day,category,cents değilse ValueError fırlatır.'''
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv('id,day,category,amount\n1,2024-05-10,food,250')
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv('day,id,category,cents\n1,2024-05-10,food,250')

    def test_from_csv_field_count_raises(self):
        '''Veri satırı tam 4 alan içermezse ValueError fırlatır.'''
        header = 'id,day,category,cents\n'
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(header + '1,2024-05-10,food')
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(header + '1,2024-05-10,food,250,extra')

    def test_from_csv_rejects_non_plain_integers(self):
        '''id veya cents yalnız düz rakamlardan oluşmazsa ('x', '1.5', ' 5', '+5') ValueError fırlatır.'''
        header = 'id,day,category,cents\n'
        for bad in ('x', '1.5', ' 5', '+5'):
            with self.assertRaises(ValueError):
                ExpenseRepo.from_csv(header + bad + ',2024-05-10,food,250')
            with self.assertRaises(ValueError):
                ExpenseRepo.from_csv(header + '1,2024-05-10,food,' + bad)

    def test_from_csv_invalid_record_raises(self):
        '''Expense kurallarını ihlal eden satır (ay 13, büyük harfli kategori, cents 0) ValueError fırlatır.'''
        header = 'id,day,category,cents\n'
        for line in ('1,2024-13-01,food,250', '1,2024-05-01,Food,250', '1,2024-05-01,food,0'):
            with self.assertRaises(ValueError):
                ExpenseRepo.from_csv(header + line)

    def test_from_csv_duplicate_id_raises(self):
        '''Aynı id iki kez geçen metin ValueError fırlatır.'''
        text = 'id,day,category,cents\n1,2024-05-01,food,10\n1,2024-05-02,rent,20'
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(text)


class ExpenseServiceTests(unittest.TestCase):
    def test_record_first_id_is_one(self):
        "Boş ExpenseRepo ile ExpenseService.record('2024-05-10','food',250) çağrısı id=1 olan Expense döndürür."
        svc = make_service()
        self.assertEqual(svc.record('2024-05-10', 'food', 250).id, 1)

    def test_record_id_is_max_plus_one(self):
        "id'leri 1 ve 5 olan depoda record('2024-05-03','fun',30) çağrısının döndürdüğü Expense id'si 6 olmalı."
        svc = seeded_service([(1, '2024-05-01', 'food', 10), (5, '2024-05-02', 'rent', 20)])
        self.assertEqual(svc.record('2024-05-03', 'fun', 30).id, 6)

    def test_record_returns_and_stores(self):
        "record('2024-05-10','food',250) id=1 olan Expense(1,'2024-05-10','food',250) döndürür ve svc.repo.all() tam olarak [döndürülen kayıt] listesi olur."
        svc = make_service()
        created = svc.record('2024-05-10', 'food', 250)
        self.assertEqual(created, Expense(1, '2024-05-10', 'food', 250))
        self.assertEqual(svc.repo.all(), [created])

    def test_record_invalid_day_raises(self):
        "record day '2024-13-10', category 'Food' veya cents 0 ile çağrılırsa ValueError fırlatır (geçerli biçim: day YYYY-AA-GG, category yalnız a-z, cents>=1)."
        svc = make_service()
        with self.assertRaises(ValueError):
            svc.record('2024-13-10', 'food', 250)
        with self.assertRaises(ValueError):
            svc.record('2024-05-10', 'Food', 250)
        with self.assertRaises(ValueError):
            svc.record('2024-05-10', 'food', 0)

    def test_month_total_sums_month(self):
        "month_total('2024-05') (YYYY-AA argümanı) yalnız day'i '2024-05-' ile başlayan kayıtların cents toplamını int olarak döndürür; diğer aylar hariç."
        svc = seeded_service([
            (1, '2024-05-01', 'food', 100),
            (2, '2024-05-31', 'rent', 50),
            (3, '2024-06-01', 'fun', 999),
            (4, '2024-04-30', 'food', 7),
        ])
        self.assertEqual(svc.month_total('2024-05'), 150)

    def test_month_total_zero_when_no_expense(self):
        "Harcama olmayan '2023-01' ayı için month_total('2023-01') int 0 döndürür."
        svc = seeded_service([(1, '2024-05-01', 'food', 100)])
        self.assertEqual(svc.month_total('2023-01'), 0)

    def test_month_total_rejects_bad_format(self):
        '''YYYY-AA biçimi dışındaki month, month_total ve by_category için ValueError fırlatır.'''
        svc = make_service()
        for bad in ('2024-1', '2024/05', '202405', '24-05', '2024-5'):
            with self.assertRaises(ValueError):
                svc.month_total(bad)
            with self.assertRaises(ValueError):
                svc.by_category(bad)

    def test_month_number_must_be_01_to_12(self):
        "month_total ve by_category '2024-01' ve '2024-12' kabul eder, by_category('2024-12') {'rent': toplam} dict'i döner; '2024-00' ve '2024-13' için ikisi de ValueError fırlatır."
        svc = seeded_service([(1, '2024-01-15', 'food', 10), (2, '2024-12-31', 'rent', 20)])
        self.assertEqual(svc.month_total('2024-01'), 10)
        self.assertEqual(svc.month_total('2024-12'), 20)
        self.assertEqual(svc.by_category('2024-12'), {'rent': 20})
        for bad in ('2024-00', '2024-13'):
            with self.assertRaises(ValueError):
                svc.month_total(bad)
            with self.assertRaises(ValueError):
                svc.by_category(bad)

    def test_by_category_sums_per_category(self):
        "by_category('2024-05') anahtarları kategori adı (str), değerleri o ayın cents toplamı (int) olan dict[str,int] döndürür."
        svc = seeded_service([
            (1, '2024-05-01', 'food', 100),
            (2, '2024-05-02', 'food', 50),
            (3, '2024-05-03', 'rent', 900),
        ])
        self.assertEqual(svc.by_category('2024-05'), {'food': 150, 'rent': 900})

    def test_by_category_omits_absent_categories(self):
        "by_category('2024-05') sonucu dict olup, yalnız '2024-06' ayında harcaması olan 'fun' anahtarını içermez (anahtar yok)."
        svc = seeded_service([(1, '2024-05-01', 'food', 100), (2, '2024-06-01', 'fun', 70)])
        result = svc.by_category('2024-05')
        self.assertEqual(result, {'food': 100})
        self.assertNotIn('fun', result)

    def test_by_category_rejects_bad_month(self):
        '''by_category geçersiz ay ('2024-13', '2024/05') ile ValueError fırlatır.'''
        svc = make_service()
        with self.assertRaises(ValueError):
            svc.by_category('2024-13')
        with self.assertRaises(ValueError):
            svc.by_category('2024/05')

    def test_largest_order_cents_desc_then_id_asc(self):
        '''largest(n) cents azalan, eşitlikte id artan sıralar.'''
        svc = seeded_service([
            (1, '2024-05-01', 'food', 500),
            (2, '2024-05-02', 'rent', 900),
            (3, '2024-05-03', 'fun', 900),
            (4, '2024-05-04', 'gift', 100),
        ])
        self.assertEqual([e.id for e in svc.largest(3)], [2, 3, 1])

    def test_largest_more_than_available(self):
        '''n mevcut harcama sayısından büyükse largest tüm harcamaları döndürür.'''
        svc = seeded_service([(1, '2024-05-01', 'food', 500), (2, '2024-05-02', 'rent', 900)])
        self.assertEqual([e.id for e in svc.largest(10)], [2, 1])

    def test_largest_zero_returns_empty_list(self):
        '''largest(0) boş liste döndürür.'''
        svc = seeded_service([(1, '2024-05-01', 'food', 500)])
        self.assertEqual(svc.largest(0), [])

    def test_largest_negative_raises(self):
        '''largest(-1) ValueError fırlatır.'''
        svc = seeded_service([(1, '2024-05-01', 'food', 500)])
        with self.assertRaises(ValueError):
            svc.largest(-1)


if __name__ == '__main__':
    unittest.main()
