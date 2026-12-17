import unittest

from outgo_record import Expense
from outgo_repo import ExpenseRepo
from outgo_service import ExpenseService


class ExpenseRecordTests(unittest.TestCase):
    def test_alanlar_ve_esitlik(self):
        """Expense dört özniteliği aynı adlarla saklar; dört alanı eşit iki kayıt eşittir, bir alan farklıysa eşit değildir."""
        a = Expense(1, '2024-03-05', 'food', 250)
        b = Expense(1, '2024-03-05', 'food', 250)
        c = Expense(1, '2024-03-05', 'food', 251)
        self.assertEqual((a.id, a.day, a.category, a.cents), (1, '2024-03-05', 'food', 250))
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_id_sinir_degerleri(self):
        """id 0 ValueError fırlatır; id 1 kabul edilir."""
        self.assertEqual(Expense(1, '2024-01-01', 'food', 1).id, 1)
        with self.assertRaises(ValueError):
            Expense(0, '2024-01-01', 'food', 1)

    def test_gecerli_gun_sinirlari(self):
        """2024-01-01 ve 2024-12-31 gibi ay 01-12, gün 01-31 sınırındaki günler kabul edilir."""
        self.assertEqual(Expense(1, '2024-01-01', 'food', 1).day, '2024-01-01')
        self.assertEqual(Expense(2, '2024-12-31', 'food', 1).day, '2024-12-31')

    def test_gecersiz_gun_reddedilir(self):
        """Biçimi YYYY-AA-GG olmayan, ay 00/13 veya gün 00/32 olan günler ValueError fırlatır."""
        bad = ['2024-00-10', '2024-13-10', '2024-01-00', '2024-01-32', '2024-1-01', '20240101', '2024-01-1']
        for day in bad:
            with self.subTest(day=day):
                with self.assertRaises(ValueError):
                    Expense(1, day, 'food', 1)

    def test_takvim_denetimi_yok(self):
        """2024-02-31 gibi takvimde olmayan ama biçimi ve aralığı uygun bir gün kabul edilir."""
        self.assertEqual(Expense(1, '2024-02-31', 'food', 1).day, '2024-02-31')

    def test_kategori_kabul_ve_red(self):
        """Yalnız küçük a-z harflerinden oluşan boş olmayan kategori kabul edilir; boş veya başka karakter içeren ValueError fırlatır."""
        self.assertEqual(Expense(1, '2024-01-01', 'a', 1).category, 'a')
        self.assertEqual(Expense(2, '2024-01-01', 'food', 1).category, 'food')
        bad = ['', 'Food', 'food1', 'fo od', 'food-x', 'ş']
        for cat in bad:
            with self.subTest(category=cat):
                with self.assertRaises(ValueError):
                    Expense(1, '2024-01-01', cat, 1)

    def test_cents_sinir_degerleri(self):
        """cents 1 kabul edilir; cents 0 ValueError fırlatır."""
        self.assertEqual(Expense(1, '2024-01-01', 'food', 1).cents, 1)
        with self.assertRaises(ValueError):
            Expense(1, '2024-01-01', 'food', 0)


class ExpenseRepoTests(unittest.TestCase):
    def test_ayni_id_eklenemez(self):
        """Aynı id ile ikinci kayıt eklemek ValueError fırlatır."""
        repo = ExpenseRepo()
        repo.add(Expense(1, '2024-01-01', 'food', 100))
        with self.assertRaises(ValueError):
            repo.add(Expense(1, '2024-02-01', 'rent', 200))

    def test_remove_siler_ve_yoksa_keyerror(self):
        """remove(id) kaydı siler; olmayan id için KeyError fırlatır, silinen id bir daha KeyError verir."""
        repo = ExpenseRepo()
        repo.add(Expense(1, '2024-01-01', 'food', 100))
        repo.remove(1)
        self.assertEqual(repo.all(), [])
        with self.assertRaises(KeyError):
            repo.remove(1)
        with self.assertRaises(KeyError):
            repo.remove(99)

    def test_all_gun_sonra_id_sirali(self):
        """all() kayıtları önce day, eşitlikte id artan sırada döndürür."""
        repo = ExpenseRepo()
        repo.add(Expense(3, '2024-01-05', 'food', 10))
        repo.add(Expense(1, '2024-01-09', 'rent', 20))
        repo.add(Expense(2, '2024-01-05', 'fuel', 30))
        self.assertEqual([e.id for e in repo.all()], [2, 3, 1])

    def test_to_csv_bicimi(self):
        """to_csv ilk satır tam olarak 'id,day,category,cents', sonra her kayıt id sırasıyla bir satır; satırlar \\n ile birleşir, sonda satır sonu yok."""
        repo = ExpenseRepo()
        repo.add(Expense(2, '2024-01-09', 'rent', 20))
        repo.add(Expense(1, '2024-01-05', 'food', 10))
        expected = 'id,day,category,cents\n1,2024-01-05,food,10\n2,2024-01-09,rent,20'
        self.assertEqual(repo.to_csv(), expected)

    def test_bos_depo_csv_yalniz_baslik(self):
        """Boş depo için to_csv yalnızca 'id,day,category,cents' satırını döndürür."""
        self.assertEqual(ExpenseRepo().to_csv(), 'id,day,category,cents')

    def test_csv_gidis_donus(self):
        """from_csv(to_csv()) aynı kayıtları içeren bir depo üretir."""
        repo = ExpenseRepo()
        repo.add(Expense(1, '2024-01-05', 'food', 10))
        repo.add(Expense(2, '2024-02-01', 'rent', 500))
        back = ExpenseRepo.from_csv(repo.to_csv())
        self.assertEqual(back.all(), repo.all())
        self.assertEqual(back.to_csv(), repo.to_csv())

    def test_from_csv_yanlis_baslik(self):
        """Başlık tam olarak 'id,day,category,cents' değilse from_csv ValueError fırlatır."""
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv('id,day,category,amount\n1,2024-01-05,food,10')

    def test_from_csv_alan_sayisi(self):
        """Veri satırı tam 4 alan içermezse from_csv ValueError fırlatır."""
        header = 'id,day,category,cents\n'
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(header + '1,2024-01-05,food')
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(header + '1,2024-01-05,food,10,extra')

    def test_from_csv_sayi_alani(self):
        """id veya cents tam sayı değilse from_csv ValueError fırlatır."""
        header = 'id,day,category,cents\n'
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(header + 'x,2024-01-05,food,10')
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(header + '1,2024-01-05,food,1.5')

    def test_from_csv_gecersiz_kayit(self):
        """Kayıt Expense kurallarına uymuyorsa (cents 0, geçersiz gün) from_csv ValueError fırlatır."""
        header = 'id,day,category,cents\n'
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(header + '1,2024-01-05,food,0')
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(header + '1,2024-13-05,food,10')

    def test_from_csv_tekrar_eden_id(self):
        """Aynı id iki veri satırında geçerse from_csv ValueError fırlatır."""
        text = 'id,day,category,cents\n1,2024-01-05,food,10\n1,2024-01-06,rent,20'
        with self.assertRaises(ValueError):
            ExpenseRepo.from_csv(text)


class ExpenseServiceTests(unittest.TestCase):
    def test_repo_ozniteligi(self):
        """ExpenseService verilen depoya 'repo' özniteliğiyle erişim sağlar."""
        repo = ExpenseRepo()
        service = ExpenseService(repo)
        self.assertIs(service.repo, repo)

    def test_record_ilk_id_bir(self):
        "ExpenseService.record(day, category, cents) boş depoda day='2024-03-05' gibi YYYY-AA-GG metniyle çağrılır; ilk kaydı id=1 ile oluşturup depoya ekler ve aynı Expense nesnesini döndürür."
        repo = ExpenseRepo()
        service = ExpenseService(repo)
        made = service.record('2024-03-05', 'food', 250)
        self.assertEqual(made, Expense(1, '2024-03-05', 'food', 250))
        self.assertEqual(repo.all(), [made])

    def test_record_id_en_buyuk_arti_bir(self):
        "ExpenseService.record(day, category, cents) çağrıları day='2024-01-02' ve '2024-01-03' gibi YYYY-AA-GG metinlerle yapılır; yeni id her zaman mevcut en büyük id + 1 olur."
        repo = ExpenseRepo()
        repo.add(Expense(5, '2024-01-01', 'food', 10))
        service = ExpenseService(repo)
        self.assertEqual(service.record('2024-01-02', 'rent', 20).id, 6)
        self.assertEqual(service.record('2024-01-03', 'fuel', 30).id, 7)

    def test_month_total_toplam(self):
        """month_total o aydaki harcamaların cents toplamını döndürür; diğer aylar dahil edilmez."""
        service = ExpenseService(ExpenseRepo())
        service.record('2024-03-01', 'food', 100)
        service.record('2024-03-31', 'rent', 250)
        service.record('2024-04-01', 'food', 999)
        self.assertEqual(service.month_total('2024-03'), 350)

    def test_month_total_yoksa_sifir(self):
        "ExpenseService.month_total(month) month='2024-05' gibi YYYY-AA metniyle çağrılır; depoda kayıt day='2024-03-01' gibi YYYY-AA-GG biçiminde eklenir; o ayda kayıt yoksa 0 döner."
        service = ExpenseService(ExpenseRepo())
        service.record('2024-03-01', 'food', 100)
        self.assertEqual(service.month_total('2024-05'), 0)

    def test_month_sinir_aylar(self):
        "ExpenseService.month_total(month) YYYY-AA biçiminde çağrılır: '2024-01' ve '2024-12' kabul edilir (günler '2024-01-10', '2024-12-10'); '2024-00' ve '2024-13' ValueError fırlatır."
        service = ExpenseService(ExpenseRepo())
        service.record('2024-01-10', 'food', 5)
        service.record('2024-12-10', 'food', 7)
        self.assertEqual(service.month_total('2024-01'), 5)
        self.assertEqual(service.month_total('2024-12'), 7)
        with self.assertRaises(ValueError):
            service.month_total('2024-00')
        with self.assertRaises(ValueError):
            service.month_total('2024-13')

    def test_month_biçim_hatasi(self):
        """YYYY-AA biçimine uymayan ay metni month_total için ValueError fırlatır."""
        service = ExpenseService(ExpenseRepo())
        for month in ['2024-1', '24-01', '2024/01', '202401']:
            with self.subTest(month=month):
                with self.assertRaises(ValueError):
                    service.month_total(month)

    def test_by_category_toplamlar(self):
        """by_category o ayın kategori toplamlarını döndürür; harcaması olmayan kategori yer almaz."""
        service = ExpenseService(ExpenseRepo())
        service.record('2024-03-01', 'food', 100)
        service.record('2024-03-02', 'food', 50)
        service.record('2024-03-03', 'rent', 800)
        service.record('2024-04-01', 'fuel', 30)
        self.assertEqual(service.by_category('2024-03'), {'food': 150, 'rent': 800})

    def test_largest_siralama_ve_esitlik(self):
        """largest(n) en büyük n harcamayı cents azalan, eşitlikte id artan sırada döndürür."""
        service = ExpenseService(ExpenseRepo())
        service.record('2024-01-01', 'food', 100)
        service.record('2024-01-02', 'rent', 500)
        service.record('2024-01-03', 'fuel', 100)
        service.record('2024-01-04', 'gas', 300)
        result = service.largest(3)
        self.assertEqual([e.id for e in result], [2, 4, 1])
        self.assertEqual(len(service.largest(2)), 2)

    def test_largest_sifir_bos_liste(self):
        "ExpenseService.largest(n) n=0 ile çağrılır (kayıt day='2024-01-01' gibi YYYY-AA-GG ile eklenmiş); boş list[Expense] döner; n<0 ise ValueError."
        service = ExpenseService(ExpenseRepo())
        service.record('2024-01-01', 'food', 100)
        self.assertEqual(service.largest(0), [])

    def test_largest_negatif_hata(self):
        """largest(n) n 0'dan küçükse ValueError fırlatır."""
        service = ExpenseService(ExpenseRepo())
        with self.assertRaises(ValueError):
            service.largest(-1)
