import unittest

from spend_record import Expense
from spend_repo import ExpenseRepo
from spend_service import ExpenseService

NL = chr(10)
HEADER = 'id,day,category,cents'


def ex(i, day, cat, cents):
    return Expense(i, day, cat, cents)


def repo_with(*items):
    repo = ExpenseRepo()
    for item in items:
        repo.add(item)
    return repo


class ExpenseRecordTests(unittest.TestCase):
    def test_alanlar_ve_esitlik(self):
        "Expense(id, day, category, cents) öznitelikleri aynı adla tutulur; örnek: Expense(1,'2024-01-05','food',250); dört alan eşitse kayıtlar eşit, bir alan farklıysa eşit değil."
        e = ex(1, '2024-01-05', 'food', 250)
        self.assertEqual(e.id, 1)
        self.assertEqual(e.day, '2024-01-05')
        self.assertEqual(e.category, 'food')
        self.assertEqual(e.cents, 250)
        self.assertEqual(e, ex(1, '2024-01-05', 'food', 250))
        self.assertNotEqual(e, ex(1, '2024-01-05', 'food', 251))
        self.assertNotEqual(e, ex(2, '2024-01-05', 'food', 250))

    def test_id_en_az_bir(self):
        """id 0 ise ValueError fırlatır; id 1 kabul edilir."""
        with self.assertRaises(ValueError):
            ex(0, '2024-01-05', 'food', 100)
        self.assertEqual(ex(1, '2024-01-05', 'food', 100).id, 1)

    def test_gun_bicimi_hatali(self):
        """day YYYY-AA-GG biçiminde değilse (2024-1-05, 20240105, 2024-01-5, abcd-ef-gh) ValueError fırlatır."""
        for bad in ['2024-1-05', '20240105', '2024-01-5', 'abcd-ef-gh']:
            with self.assertRaises(ValueError):
                ex(1, bad, 'food', 100)

    def test_ay_siniri(self):
        "day 'YYYY-AA-GG' biçiminde; ay '00' ve '13' ValueError verir (ör. '2024-00-10', '2024-13-10'); ay '01' ve '12' kabul edilir ('2024-01-10', '2024-12-10'), day değeri aynen saklanır."
        for bad in ['2024-00-10', '2024-13-10']:
            with self.assertRaises(ValueError):
                ex(1, bad, 'food', 100)
        self.assertEqual(ex(1, '2024-01-10', 'food', 100).day, '2024-01-10')
        self.assertEqual(ex(1, '2024-12-10', 'food', 100).day, '2024-12-10')

    def test_gun_siniri(self):
        "day 'YYYY-AA-GG' biçiminde; gün '00' ve '32' ValueError verir (ör. '2024-01-00', '2024-01-32'); gün '01' ve '31' kabul edilir ('2024-01-01', '2024-01-31'), day değeri aynen saklanır."
        for bad in ['2024-01-00', '2024-01-32']:
            with self.assertRaises(ValueError):
                ex(1, bad, 'food', 100)
        self.assertEqual(ex(1, '2024-01-01', 'food', 100).day, '2024-01-01')
        self.assertEqual(ex(1, '2024-01-31', 'food', 100).day, '2024-01-31')

    def test_takvim_denetimi_yok(self):
        """day takvimde geçersiz ama ay 01-12 ve gün 01-31 aralığında olan 2024-02-31 değerini kabul eder."""
        self.assertEqual(ex(1, '2024-02-31', 'food', 100).day, '2024-02-31')

    def test_kategori(self):
        """category boş, büyük harf, rakam, boşluk, tire veya ç içeriyorsa ValueError fırlatır; yalnız a-z harfleri olan a ve food kabul edilir."""
        for bad in ['', 'Food', 'food1', 'ye mek', 'food-x', 'çay']:
            with self.assertRaises(ValueError):
                ex(1, '2024-01-05', bad, 100)
        self.assertEqual(ex(1, '2024-01-05', 'a', 100).category, 'a')
        self.assertEqual(ex(1, '2024-01-05', 'food', 100).category, 'food')

    def test_cents_siniri(self):
        """cents 0 ve -5 ise ValueError fırlatır; cents 1 kabul edilir."""
        for bad in [0, -5]:
            with self.assertRaises(ValueError):
                ex(1, '2024-01-05', 'food', bad)
        self.assertEqual(ex(1, '2024-01-05', 'food', 1).cents, 1)


class ExpenseRepoTests(unittest.TestCase):
    def test_add_ayni_id(self):
        "ExpenseRepo.add aynı id'li ikinci kaydı ValueError ile reddeder (ör. ilk kayıt '2024-01-05' günlü); depoda tek kayıt kalır ve günü '2024-01-05' olarak değişmez."
        repo = repo_with(ex(1, '2024-01-05', 'food', 100))
        with self.assertRaises(ValueError):
            repo.add(ex(1, '2024-01-06', 'rent', 200))
        self.assertEqual(len(repo.all()), 1)
        self.assertEqual(repo.all()[0].day, '2024-01-05')

    def test_remove_yok_id(self):
        """remove, depoda olmayan bir id için KeyError fırlatır."""
        repo = repo_with(ex(1, '2024-01-05', 'food', 100))
        with self.assertRaises(KeyError):
            repo.remove(2)

    def test_remove_kaldirir(self):
        """remove var olan kaydı siler; sonra all() o kaydı içermez."""
        repo = repo_with(ex(1, '2024-01-05', 'food', 100), ex(2, '2024-01-06', 'rent', 200))
        repo.remove(1)
        self.assertEqual([e.id for e in repo.all()], [2])

    def test_all_gune_gore(self):
        """all() kayıtları day'e göre, eşit günde id'ye göre artan sıralar; id sırası gün sırasından farklı verilir."""
        repo = repo_with(ex(2, '2024-01-05', 'food', 100), ex(1, '2024-01-09', 'food', 100), ex(3, '2024-01-05', 'rent', 100))
        self.assertEqual([e.id for e in repo.all()], [2, 3, 1])

    def test_to_csv_bicimi(self):
        """to_csv ilk satırı tam olarak 'id,day,category,cents' yapar, sonra her kayıt id sırasıyla bir satır; satırlar chr(10) ile birleşir, sonda satır sonu yoktur."""
        repo = repo_with(ex(2, '2024-01-05', 'rent', 900), ex(1, '2024-01-09', 'food', 250))
        expected = HEADER + NL + '1,2024-01-09,food,250' + NL + '2,2024-01-05,rent,900'
        self.assertEqual(repo.to_csv(), expected)

    def test_to_csv_bos_depo(self):
        """Boş depo için to_csv yalnız 'id,day,category,cents' başlık satırını döndürür."""
        self.assertEqual(ExpenseRepo().to_csv(), HEADER)

    def test_from_csv_geri_okuma(self):
        """from_csv(to_csv()) aynı kayıtları içeren bir ExpenseRepo üretir; all() sonuçları eşittir."""
        repo = repo_with(ex(2, '2024-01-05', 'rent', 900), ex(1, '2024-01-09', 'food', 250))
        back = ExpenseRepo.from_csv(repo.to_csv())
        self.assertEqual(back.all(), repo.all())

    def test_from_csv_baslik(self):
        """from_csv başlık satırı tam olarak 'id,day,category,cents' değilse ValueError fırlatır."""
        for header in ['ID,day,category,cents', 'id,day,category', 'id,day,category,cents,x']:
            text = header + NL + '1,2024-01-05,food,250'
            with self.assertRaises(ValueError):
                ExpenseRepo.from_csv(text)

    def test_from_csv_alan_sayisi(self):
        """from_csv veri satırı tam 4 alan değilse (3 alan veya 5 alan) ValueError fırlatır."""
        for row in ['1,2024-01-05,food', '1,2024-01-05,food,250,9']:
            with self.assertRaises(ValueError):
                ExpenseRepo.from_csv(HEADER + NL + row)

    def test_from_csv_tam_sayi(self):
        """from_csv id veya cents alanı tam sayı değilse (2.5, boş, abc) ValueError fırlatır."""
        for row in ['1,2024-01-05,food,2.5', '1,2024-01-05,food,', 'x,2024-01-05,food,250']:
            with self.assertRaises(ValueError):
                ExpenseRepo.from_csv(HEADER + NL + row)

    def test_from_csv_gecersiz_kayit(self):
        """from_csv satır Expense kurallarını bozarsa ValueError fırlatır: ay 13, kategori Food, cents 0."""
        for row in ['1,2024-13-05,food,250', '1,2024-01-05,Food,250', '1,2024-01-05,food,0']:
            with self.assertRaises(ValueError):
                ExpenseRepo.from_csv(HEADER + NL + row)

    def test_from_csv_tekrar_id(self):
        """from_csv aynı id iki veri satırında geçerse ValueError fırlatır."""
        text = HEADER + NL + '1,2024-01-05,food,250' + NL + '1,2024-01-06,rent,300'
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(text)


class ExpenseServiceTests(unittest.TestCase):
    def test_repo_ozniteligi(self):
        """ExpenseService(repo) verilen depoyu repo özniteliğiyle sunar."""
        repo = ExpenseRepo()
        self.assertIs(ExpenseService(repo).repo, repo)

    def test_record_ilk_kayit(self):
        "Boş depoda ExpenseService.record('2024-01-05','food',250) id=1 olan Expense döndürür, öznitelikleri eşleşir ve svc.repo.all() tam olarak [dönen kayıt] listesini verir."
        svc = ExpenseService(ExpenseRepo())
        e = svc.record('2024-01-05', 'food', 250)
        self.assertEqual(e.id, 1)
        self.assertEqual(e.day, '2024-01-05')
        self.assertEqual(e.category, 'food')
        self.assertEqual(e.cents, 250)
        self.assertEqual(svc.repo.all(), [e])

    def test_record_sonraki_id(self):
        """Girdi formatları '2024-01-15', '2024-01-16', '2024-01-18' (food, rent, food; cents 100, 200, 300); depoda id 5 varsa yeni id'ler 6, 7, 8 olur."""
        svc = ExpenseService(repo_with(ex(5, '2024-01-01', 'food', 50)))
        self.assertEqual(svc.record('2024-01-15', 'food', 100).id, 6)
        self.assertEqual(svc.record('2024-01-16', 'rent', 200).id, 7)
        self.assertEqual(svc.record('2024-01-18', 'food', 300).id, 8)

    def test_record_gecersiz_girdi(self):
        """record geçersiz gün (2024-13-01), kategori (Food) veya cents (0) ile ValueError fırlatır ve depoya hiçbir kayıt eklemez."""
        svc = ExpenseService(ExpenseRepo())
        for day, cat, cents in [('2024-13-01', 'food', 100), ('2024-01-05', 'Food', 100), ('2024-01-05', 'food', 0)]:
            with self.assertRaises(ValueError):
                svc.record(day, cat, cents)
        self.assertEqual(svc.repo.all(), [])

    def test_month_total_toplam(self):
        """Girdi formatları '2024-01-03', '2024-01-10', '2024-01-20' (ocak, cents 100, 200, 300) ve '2024-02-01' (şubat, cents 1000); month_total('2024-01') 600, month_total('2024-02') 1000 döner."""
        svc = ExpenseService(repo_with(ex(1, '2024-01-03', 'food', 100), ex(2, '2024-01-10', 'food', 200), ex(3, '2024-01-20', 'rent', 300), ex(4, '2024-02-01', 'food', 1000)))
        self.assertEqual(svc.month_total('2024-01'), 600)
        self.assertEqual(svc.month_total('2024-02'), 1000)

    def test_month_total_bos_ay(self):
        """Girdi formatı '2024-06-01' (cents 500); kayıt olmayan '2024-05' ayı için month_total 0 döner."""
        svc = ExpenseService(repo_with(ex(1, '2024-06-01', 'food', 500)))
        self.assertEqual(svc.month_total('2024-05'), 0)

    def test_month_total_bicim(self):
        """month YYYY-AA biçiminde değilse ('2024-1', '2024-13', '2024-00', '202401', '2024-01-01') ValueError fırlatır; '2024-01' ve '2024-12' kabul edilir."""
        svc = ExpenseService(ExpenseRepo())
        for bad in ['2024-1', '2024-13', '2024-00', '202401', '2024-01-01']:
            with self.assertRaises(ValueError):
                svc.month_total(bad)
        self.assertEqual(svc.month_total('2024-01'), 0)
        self.assertEqual(svc.month_total('2024-12'), 0)

    def test_by_category_toplamlar(self):
        """Girdi formatları '2024-01-03', '2024-01-10', '2024-01-20', '2024-02-01' (food 100, food 200, rent 200 ocakta; food 999 şubatta); by_category('2024-01') tam olarak {'food': 300, 'rent': 200} döner."""
        svc = ExpenseService(repo_with(ex(1, '2024-01-03', 'food', 100), ex(2, '2024-01-10', 'food', 200), ex(3, '2024-01-20', 'rent', 200), ex(4, '2024-02-01', 'food', 999)))
        self.assertEqual(svc.by_category('2024-01'), {'food': 300, 'rent': 200})
        self.assertEqual(svc.by_category('2024-02'), {'food': 999})

    def test_by_category_yok_kategori(self):
        """Girdi formatları '2024-01', '2024-01-03', '2024-02-01' (food 100 ocakta, rent 500 şubatta); by_category('2024-01') yalnız {'food': 100} döner, rent yer almaz; kayıtsız ay için boş dict döner."""
        svc = ExpenseService(repo_with(ex(1, '2024-01-03', 'food', 100), ex(2, '2024-02-01', 'rent', 500)))
        result = svc.by_category('2024-01')
        self.assertEqual(result, {'food': 100})
        self.assertNotIn('rent', result)
        self.assertEqual(svc.by_category('2024-03'), {})

    def test_by_category_bicim(self):
        """by_category month YYYY-AA biçiminde değilse ('2024-1', '2024-13') ValueError fırlatır."""
        svc = ExpenseService(ExpenseRepo())
        for bad in ['2024-1', '2024-13']:
            with self.assertRaises(ValueError):
                svc.by_category(bad)

    def test_largest_siralama(self):
        "Depoda (id1, 2024-01-04, 100), (id2, 2024-01-01, 300), (id3, 2024-01-03, 200), (id4, 2024-01-02, 50) varken largest(3) id'leri cents azalan sırayla [2, 3, 1] döndürür."
        svc = ExpenseService(repo_with(ex(1, '2024-01-04', 'food', 100), ex(2, '2024-01-01', 'food', 300), ex(3, '2024-01-03', 'rent', 200), ex(4, '2024-01-02', 'rent', 50)))
        self.assertEqual([e.id for e in svc.largest(3)], [2, 3, 1])

    def test_largest_esitlik_id(self):
        """Girdi formatları '2024-01-01', '2024-01-02', '2024-01-04' (id1 01-02 cents 500; id2 01-04 cents 900; id3 01-01 cents 500); eşit cents'te id artan: largest(3) id'leri [2, 1, 3] döner."""
        svc = ExpenseService(repo_with(ex(1, '2024-01-02', 'food', 500), ex(2, '2024-01-04', 'food', 900), ex(3, '2024-01-01', 'rent', 500)))
        self.assertEqual([e.id for e in svc.largest(3)], [2, 1, 3])

    def test_largest_sifir_ve_fazla(self):
        """Girdi formatları '2024-01-01', '2024-01-02' (cents 100 ve 200); largest(0) boş liste, largest(5) iki kaydın tümünü döner, largest(-1) ValueError fırlatır."""
        svc = ExpenseService(repo_with(ex(1, '2024-01-01', 'food', 100), ex(2, '2024-01-02', 'rent', 200)))
        self.assertEqual(svc.largest(0), [])
        self.assertEqual([e.id for e in svc.largest(5)], [2, 1])
        with self.assertRaises(ValueError):
            svc.largest(-1)


if __name__ == '__main__':
    unittest.main()
