import unittest
from kart_kutu import yeni_kutu, dogru_mu, sira_anahtari
from program_runner import run_program


class KutuKurallari(unittest.TestCase):
    def test_dogru_bir_sonraki_kutu(self):
        """Doğru cevapta kutu bir artar: yeni_kutu(1, True) 2, yeni_kutu(3, True) 4 döndürür."""
        self.assertEqual(yeni_kutu(1, True), 2)
        self.assertEqual(yeni_kutu(3, True), 4)

    def test_dogru_en_fazla_bes(self):
        """Doğru cevapta kutu en fazla 5 olur: yeni_kutu(4, True) 5 ve yeni_kutu(5, True) 5 döndürür."""
        self.assertEqual(yeni_kutu(4, True), 5)
        self.assertEqual(yeni_kutu(5, True), 5)

    def test_yanlis_kutu_bir(self):
        """Yanlış cevapta sonuç 1'dir: yeni_kutu(1, False), (3, False) ve (5, False) hepsi 1 döndürür."""
        self.assertEqual(yeni_kutu(1, False), 1)
        self.assertEqual(yeni_kutu(3, False), 1)
        self.assertEqual(yeni_kutu(5, False), 1)

    def test_kutu_sinir_disi_hata(self):
        """Kutu 0 veya 6 ise yeni_kutu ValueError fırlatır."""
        with self.assertRaises(ValueError):
            yeni_kutu(0, True)
        with self.assertRaises(ValueError):
            yeni_kutu(6, False)

    def test_kutu_tam_sayi_degil_hata(self):
        """Kutu tam sayı değilse (metin '2' veya None) yeni_kutu ValueError fırlatır."""
        with self.assertRaises(ValueError):
            yeni_kutu('2', True)
        with self.assertRaises(ValueError):
            yeni_kutu(None, True)

    def test_dogru_mu_harf_ve_bosluk(self):
        """dogru_mu büyük/küçük harf ve baştaki/sondaki boşlukları yok sayar: dogru_mu('  EV ', 'ev') True."""
        self.assertTrue(dogru_mu('  EV ', 'ev'))

    def test_dogru_mu_yanlis(self):
        """Yanlış cevap için dogru_mu False döndürür: dogru_mu('masa', 'ev, konut') False."""
        self.assertFalse(dogru_mu('masa', 'ev, konut'))

    def test_dogru_mu_virgul(self):
        """Virgülle ayrılmış anlamın herhangi biri doğrudur: 'ev' ve 'konut' için dogru_mu('konut', 'ev, konut') ve dogru_mu('ev', 'ev, konut') True."""
        self.assertTrue(dogru_mu('konut', 'ev, konut'))
        self.assertTrue(dogru_mu('ev', 'ev, konut'))

    def test_dogru_mu_bos_cevap(self):
        """Boş cevap yanlıştır: dogru_mu('', 'ev') ve dogru_mu('   ', 'ev') False."""
        self.assertFalse(dogru_mu('', 'ev'))
        self.assertFalse(dogru_mu('   ', 'ev'))

    def test_sira_anahtari_turkce(self):
        """Sıralama Türk alfabesine göredir: sorted(['dal', 'çay']) yerine sira_anahtari ile ['çay', 'dal'] ve ['ılık', 'iki'] sırası çıkar."""
        self.assertEqual(sorted(['dal', 'çay'], key=sira_anahtari), ['çay', 'dal'])
        self.assertEqual(sorted(['iki', 'ılık'], key=sira_anahtari), ['ılık', 'iki'])


class KartProgrami(unittest.TestCase):
    def test_ekle_kayit_sonraki_acilista(self):
        """ekle 'ev' kelimesini 'eklendi: ev' yazarak ekler; kelime kutu 1'de başlar ve program yeniden açılınca 'liste' onu '1 ev = ev' olarak gösterir."""
        run_program(self, "kart.py", args=["ekle", "ev", "ev"], shows=["eklendi: ev"])
        run_program(self, "kart.py", args=["liste"], shows=["1 ev = ev"])

    def test_anlam_virgul_tek_anlam(self):
        """Virgüllü anlam ('ev, konut') tek anlam olarak saklanır ve liste '1 ev = ev, konut' satırını gösterir."""
        run_program(self, "kart.py", args=["ekle", "ev", "ev, konut"], shows=["eklendi: ev"])
        run_program(self, "kart.py", args=["liste"], shows=["1 ev = ev, konut"])

    def test_anlam_bosluklu_birden_cok_kelime(self):
        """ekle elma kırmızı meyve komutunda kalan kelimeler boşlukla birleşip anlam olur: liste '1 elma = kırmızı meyve' gösterir."""
        run_program(self, "kart.py", args=["ekle", "elma", "kırmızı", "meyve"], shows=["eklendi: elma"])
        run_program(self, "kart.py", args=["liste"], shows=["1 elma = kırmızı meyve"])

    def test_ekle_ayni_kelime_hata(self):
        """Var olan kelimeyi tekrar eklemek 'kelime zaten var' yazar, çıkış kodu 2'dir ve kayıt değişmez."""
        run_program(self, "kart.py", args=["ekle", "ev", "a"], shows=["eklendi: ev"])
        run_program(self, "kart.py", args=["ekle", "ev", "b"], exit_code=2, shows=["kelime zaten var"], hides=["eklendi: ev"])
        run_program(self, "kart.py", args=["liste"], shows=["1 ev = a"], hides=["1 ev = b"])

    def test_liste_bos(self):
        """Hiç kelime yokken 'liste' 'Kelime yok.' yazar."""
        run_program(self, "kart.py", args=["liste"], shows=["Kelime yok."])

    def test_dosya_yok_bos_liste(self):
        """kartlar.json hiç yokken bu boş liste sayılır: 'liste' hata vermeden 'Kelime yok.' yazar."""
        run_program(self, "kart.py", args=["liste"], exit_code=0, shows=["Kelime yok."])

    def test_liste_turkce_siralama(self):
        """liste önce kutuya, sonra Türk alfabesine göre kelimeye göre sıralanmış satırlar yazar: '1 çay = tea', '1 dal = dal', '2 araba = car', '2 zar = x' satırları gösterilir."""
        run_program(self, "kart.py", args=["liste"], files={"kartlar.json": '[{"kelime": "zar", "anlam": "x", "kutu": 2}, {"kelime": "dal", "anlam": "dal", "kutu": 1}, {"kelime": "araba", "anlam": "car", "kutu": 2}, {"kelime": "çay", "anlam": "tea", "kutu": 1}]'}, shows=["1 çay = tea", "1 dal = dal", "2 araba = car", "2 zar = x"])

    def test_sil_siler(self):
        """sil mevcut kelimeyi siler ve 'silindi: elma' yazar; sonra liste 'Kelime yok.' gösterir."""
        run_program(self, "kart.py", args=["ekle", "elma", "x"], shows=["eklendi: elma"])
        run_program(self, "kart.py", args=["sil", "elma"], shows=["silindi: elma"])
        run_program(self, "kart.py", args=["liste"], shows=["Kelime yok."], hides=["elma"])

    def test_sil_bulunamadi(self):
        """Olmayan kelimeyi silmek 'kelime bulunamadı' yazar ve çıkış kodu 2'dir."""
        run_program(self, "kart.py", args=["sil", "yok"], exit_code=2, shows=["kelime bulunamadı"])

    def test_calis_dogru_kutu_artar(self):
        """calis '<kelime>?' sorar; doğru cevap 'doğru' yazar, sonuç '1/1' olur ve kutu 1'den 2'ye çıkar: liste '2 ev = ev, konut' gösterir."""
        run_program(self, "kart.py", args=["ekle", "ev", "ev, konut"], shows=["eklendi: ev"])
        run_program(self, "kart.py", args=["calis"], stdin="Konut\n", shows=["ev?", "doğru", "sonuç: 1/1"])
        run_program(self, "kart.py", args=["liste"], shows=["2 ev = ev, konut"])

    def test_calis_yanlis_kutu_bir(self):
        """Yanlış cevap 'yanlış: <anlam>' yazar ve kutuyu 1'e düşürür: doğru sonra yanlış cevaptan sonra liste '1 ev = ev' gösterir."""
        run_program(self, "kart.py", args=["ekle", "ev", "ev"], shows=["eklendi: ev"])
        run_program(self, "kart.py", args=["calis"], stdin="ev\n", shows=["sonuç: 1/1"])
        run_program(self, "kart.py", args=["calis"], stdin="x\n", shows=["yanlış: ev", "sonuç: 0/1"])
        run_program(self, "kart.py", args=["liste"], shows=["1 ev = ev"])

    def test_calis_kutu_bes_kalir(self):
        """Kutu 5'teyken doğru cevap kutuyu 5'te tutar: doğru cevaptan sonra liste '5 ev = ev' gösterir."""
        run_program(self, "kart.py", args=["calis"], files={"kartlar.json": '[{"kelime": "ev", "anlam": "ev", "kutu": 5}]'}, stdin="ev\n", shows=["doğru", "sonuç: 1/1"])
        run_program(self, "kart.py", args=["liste"], shows=["5 ev = ev"])

    def test_calis_sonuc_sayisi(self):
        """calis sonunda 'sonuç: <doğru>/<sorulan>' yazar: bir yanlış ve bir doğru cevapta 'sonuç: 1/2' ve 'yanlış: x' gösterir."""
        run_program(self, "kart.py", args=["ekle", "a", "x"], shows=["eklendi: a"])
        run_program(self, "kart.py", args=["ekle", "b", "y"], shows=["eklendi: b"])
        run_program(self, "kart.py", args=["calis"], stdin="no\ny\n", shows=["a?", "yanlış: x", "b?", "doğru", "sonuç: 1/2"])

    def test_calis_erken_bitis(self):
        """Girdi erken biterse cevaplanmamış kelimeler değişmez, cevaplananlar kaydedilir ve sonuç yalnız cevaplananları sayar: 'sonuç: 1/1', liste '2 a = x' ve '1 b = y' gösterir."""
        run_program(self, "kart.py", args=["ekle", "a", "x"], shows=["eklendi: a"])
        run_program(self, "kart.py", args=["ekle", "b", "y"], shows=["eklendi: b"])
        run_program(self, "kart.py", args=["ekle", "c", "z"], shows=["eklendi: c"])
        run_program(self, "kart.py", args=["calis"], stdin="x\n", shows=["sonuç: 1/1"])
        run_program(self, "kart.py", args=["liste"], shows=["2 a = x", "1 b = y", "1 c = z"])

    def test_calis_bos(self):
        """Hiç kelime yokken calis 'Kelime yok.' yazar."""
        run_program(self, "kart.py", args=["calis"], shows=["Kelime yok."])

    def test_bozuk_metin(self):
        """kartlar.json geçerli JSON değilse 'kayıt dosyası okunamadı' yazılır, çıkış kodu 2'dir, traceback gösterilmez ve dosya değişmez."""
        run_program(self, "kart.py", args=["liste"], files={"kartlar.json": "{bozuk"}, exit_code=2, shows=["kayıt dosyası okunamadı"], hides=["Traceback"], creates={"kartlar.json": ["{bozuk"]})

    def test_bozuk_yapi(self):
        """Geçerli JSON ama yanlış yapıdaki kartlar.json (kelime, anlam, kutu listesi değil) 'kayıt dosyası okunamadı' ile çıkış kodu 2 verir ve dosya değişmez."""
        run_program(self, "kart.py", args=["ekle", "x", "y"], files={"kartlar.json": '{"a": 1}'}, exit_code=2, shows=["kayıt dosyası okunamadı"], hides=["Traceback"], creates={"kartlar.json": ['"a": 1']})
