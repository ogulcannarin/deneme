import unittest
from packing_list import PackingList
from program_runner import run_program


class PackingListTests(unittest.TestCase):
    def test_new_list_missing_empty(self):
        'Yeni bir PackingList icin missing() tam olarak [] dondurur.'
        self.assertEqual(PackingList().missing(), [])

    def test_added_item_missing(self):
        'add("pasaport") sonrasi missing() tam olarak ["pasaport"] dondurur.'
        lst = PackingList()
        lst.add('pasaport')
        self.assertEqual(lst.missing(), ['pasaport'])

    def test_missing_keeps_add_order(self):
        'missing() eksik ogeleri eklenme sirasiyla dondurur: pasaport, şarj aleti, güneş kremi.'
        lst = PackingList()
        lst.add('pasaport')
        lst.add('şarj aleti')
        lst.add('güneş kremi')
        self.assertEqual(lst.missing(), ['pasaport', 'şarj aleti', 'güneş kremi'])

    def test_packed_item_not_missing(self):
        "PackingList sınıfında add(name), pack(name) ve missing() olmalı; 'pasaport' ekleyip pack('pasaport') sonrası missing() ['şarj aleti'] gibi kalan adların listesini (str listesi) döndürmeli."
        lst = PackingList()
        lst.add('pasaport')
        lst.add('şarj aleti')
        lst.pack('pasaport')
        self.assertEqual(lst.missing(), ['şarj aleti'])

    def test_all_packed_missing_empty(self):
        'PackingList\'te add("pasaport") ve add("şarj aleti") eklenip pack("pasaport") ve pack("şarj aleti") cagrilinca missing() tam olarak [] dondurur.'
        lst = PackingList()
        lst.add('pasaport')
        lst.add('şarj aleti')
        lst.pack('pasaport')
        lst.pack('şarj aleti')
        self.assertEqual(lst.missing(), [])

    def test_multiword_name_single_item(self):
        'add("güneş kremi") tek oge ekler; missing() onu tek eleman olarak ["güneş kremi"] dondurur.'
        lst = PackingList()
        lst.add('güneş kremi')
        self.assertEqual(lst.missing(), ['güneş kremi'])

    def test_multiword_packed_single_item(self):
        "PackingList.add('güneş kremi') ile çok kelimeli ad tek öğe olarak eklenmeli; pack('güneş kremi') sonrası missing() tam olarak [] döndürmeli (boşlukla bölünmemeli)."
        lst = PackingList()
        lst.add('güneş kremi')
        lst.pack('güneş kremi')
        self.assertEqual(lst.missing(), [])


class PackingProgramTests(unittest.TestCase):
    def test_program_ekle_liste_gosterir(self):
        'ekle ile iki oge eklenir; liste satirlari tam olarak "güneş kremi - eksik" ve "pasaport - eksik" gosterir.'
        run_program(self, 'packing_app.py', stdin='ekle güneş kremi\nekle pasaport\nliste\nçık\n', shows=['güneş kremi - eksik', 'pasaport - eksik'])

    def test_program_isaretle_paketlendi(self):
        'Komut adi "işaretle" (Türkçe harflerle): "işaretle pasaport" sonrasi liste "pasaport - paketlendi" satirini gosterir; isaretlenmeyen "güneş kremi - eksik" kalir.'
        run_program(self, 'packing_app.py', stdin='ekle pasaport\nekle güneş kremi\nişaretle pasaport\nliste\nçık\n', shows=['pasaport - paketlendi', 'güneş kremi - eksik'])

    def test_program_eksikler_paketlenmemisler(self):
        'eksikler komutu paketlenmemis ogeleri her satirda ad olarak gosterir: pasaport ve şarj aleti.'
        run_program(self, 'packing_app.py', stdin='ekle pasaport\nekle güneş kremi\nekle şarj aleti\nişaretle güneş kremi\neksikler\nçık\n', shows=['pasaport', 'şarj aleti'])

    def test_program_paketlenen_eksiklerde_yok(self):
        'Pack edilen pasaport eksikler komutunda da kalmaz; eksikler komutu sarj aleti satirini gosterir.'
        run_program(self, 'packing_app.py', stdin='ekle pasaport\nekle şarj aleti\nişaretle pasaport\neksikler\nçık\n', shows=['şarj aleti'])

    def test_program_cok_kelimeli_ad(self):
        'Komut adi "işaretle" (Türkçe harflerle): "ekle güneş kremi" ve "işaretle güneş kremi" sonrası liste tek oge olarak "güneş kremi - paketlendi" satirini gosterir.'
        run_program(self, 'packing_app.py', stdin='ekle güneş kremi\nişaretle güneş kremi\nliste\nçık\n', shows=['güneş kremi - paketlendi'])
