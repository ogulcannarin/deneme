import unittest

from fastapi.testclient import TestClient

from kayip_esya_api import app
from lost_items import ItemStore
from program_runner import run_program


class StoreTests(unittest.TestCase):
    def test_store_add_returns_new_item_not_delivered(self):
        "kayip_esya_api.py icinde ItemStore sinifi; add('kirmizi canta store-s1') dict doner: 'id' tam sayi, 'description' ayni metin, 'delivered' False."
        store = ItemStore()
        item = store.add('kirmizi canta store-s1')
        self.assertIsInstance(item['id'], int)
        self.assertEqual(item['description'], 'kirmizi canta store-s1')
        self.assertIs(item['delivered'], False)

    def test_store_deliver_unknown_id_raises_key_error(self):
        'ItemStore.deliver var olmayan id ile KeyError firlatir.'
        store = ItemStore()
        with self.assertRaises(KeyError):
            store.deliver(12345)

    def test_store_deliver_twice_raises_value_error(self):
        "ItemStore.add('saat store-s3') ile eklenen esya deliver(id) ile teslim edilir; ikinci deliver(id) ValueError firlatir ve list_items()[0]['delivered'] True kalir."
        store = ItemStore()
        item = store.add('saat store-s3')
        store.deliver(item['id'])
        with self.assertRaises(ValueError):
            store.deliver(item['id'])
        self.assertIs(store.list_items()[0]['delivered'], True)


class CreateItemTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_create_returns_201_with_id_description_and_not_delivered(self):
        'POST /items kaydi 201 ile dondurur; govde id (tam sayi), description ve delivered false icerir.'
        r = self.client.post('/items', json={'description': 'Mavi sirt cantasi rec-a1'})
        self.assertEqual(r.status_code, 201)
        body = r.json()
        self.assertIsInstance(body['id'], int)
        self.assertEqual(body['description'], 'Mavi sirt cantasi rec-a1')
        self.assertIs(body['delivered'], False)

    def test_create_gives_distinct_ids(self):
        'POST /items govdesi {"description": ...} ile iki kez cagrilir; iki yanitin id alanlari birbirinden farkli olur.'
        first = self.client.post('/items', json={'description': 'anahtar rec-a2'}).json()
        second = self.client.post('/items', json={'description': 'semsiye rec-a2'}).json()
        self.assertNotEqual(first['id'], second['id'])

    def test_create_without_description_gives_422(self):
        'POST /items govdesi {} ise description eksik oldugu icin yanit HTTP 422 olur.'
        r = self.client.post('/items', json={})
        self.assertEqual(r.status_code, 422)

    def test_create_with_empty_description_gives_422(self):
        'POST /items govdesi {"description": ""} ise bos metin reddedilir ve yanit HTTP 422 olur.'
        r = self.client.post('/items', json={'description': ''})
        self.assertEqual(r.status_code, 422)


class ListItemTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_list_shows_recorded_item_with_its_fields(self):
        'GET /items JSON listesi kaydedilen eşyayi id, description ve delivered false ile icerir.'
        created = self.client.post('/items', json={'description': 'gri semsiye list-b1'}).json()
        items = self.client.get('/items').json()
        self.assertIsInstance(items, list)
        match = [i for i in items if i['id'] == created['id']]
        self.assertEqual(len(match), 1)
        self.assertEqual(match[0]['description'], 'gri semsiye list-b1')
        self.assertIs(match[0]['delivered'], False)

    def test_list_shows_delivered_item_with_delivered_true(self):
        'POST /items/{id}/deliver ile teslim edilen eşya GET /items JSON listesinde kalir; nesnede delivered true olur.'
        created = self.client.post('/items', json={'description': 'telefon list-b2'}).json()
        self.client.post('/items/%d/deliver' % created['id'])
        items = self.client.get('/items').json()
        match = [i for i in items if i['id'] == created['id']]
        self.assertEqual(len(match), 1)
        self.assertIs(match[0]['delivered'], True)


class SearchItemTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_search_is_case_insensitive_substring_of_description(self):
        'GET /items?q=WALLET-T07 description icinde buyuk/kucuk harf farki olmadan alt dize olarak arar; sonuc JSON listesidir, nesnelerde id alani vardir.'
        created = self.client.post('/items', json={'description': 'Black wallet-t07'}).json()
        items = self.client.get('/items', params={'q': 'WALLET-T07'}).json()
        self.assertIn(created['id'], [i['id'] for i in items])

    def test_search_with_several_words_matches_description(self):
        'GET /items?q=leather wallet-t08 (birden fazla kelime) JSON listesi doner; description icinde bu metin gecen eşyanin id alani listede olur.'
        created = self.client.post('/items', json={'description': 'black leather wallet-t08'}).json()
        items = self.client.get('/items', params={'q': 'leather wallet-t08'}).json()
        self.assertIn(created['id'], [i['id'] for i in items])

    def test_search_without_match_gives_no_items(self):
        'GET /items?q=umbrella-t09 eslesme yoksa yanit JSON bos listesi [] olur.'
        self.client.post('/items', json={'description': 'keys-t09'})
        items = self.client.get('/items', params={'q': 'umbrella-t09'}).json()
        self.assertEqual(items, [])

    def test_search_includes_delivered_items_with_flag(self):
        'Teslim edilmis bir eşya GET /items?q=search-t10 sonucunda bulunur; sonuc JSON listesidir, nesnede id ve delivered true vardir.'
        created = self.client.post('/items', json={'description': 'pasaport search-t10'}).json()
        self.client.post('/items/%d/deliver' % created['id'])
        items = self.client.get('/items', params={'q': 'search-t10'}).json()
        match = [i for i in items if i['id'] == created['id']]
        self.assertEqual(len(match), 1)
        self.assertIs(match[0]['delivered'], True)


class DeliverItemTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_deliver_sets_delivered_true_and_returns_200(self):
        'POST /items/{id}/deliver eşyayi teslim edilmis yapar; yanit HTTP 200, govdede id ayni ve delivered true.'
        created = self.client.post('/items', json={'description': 'saat deliver-c1'}).json()
        r = self.client.post('/items/%d/deliver' % created['id'])
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body['id'], created['id'])
        self.assertIs(body['delivered'], True)

    def test_deliver_unknown_id_gives_404(self):
        'POST /items/999999999/deliver yolunda var olmayan id icin istek HTTP 404 donmelidir.'
        r = self.client.post('/items/999999999/deliver')
        self.assertEqual(r.status_code, 404)

    def test_deliver_twice_gives_409(self):
        'Teslim edilmis bir eşyaya POST /items/{id}/deliver ile ikinci kez istek atilirsa yanit HTTP 409 olur.'
        created = self.client.post('/items', json={'description': 'cuzdan deliver-c3'}).json()
        self.client.post('/items/%d/deliver' % created['id'])
        r = self.client.post('/items/%d/deliver' % created['id'])
        self.assertEqual(r.status_code, 409)

    def test_second_delivery_keeps_item_delivered_and_unchanged(self):
        'Reddedilen ikinci POST /items/{id}/deliver eşyayi degistirmez: GET /items JSON listesinde delivered true ve description ayni kalir.'
        created = self.client.post('/items', json={'description': 'gozluk deliver-c4'}).json()
        self.client.post('/items/%d/deliver' % created['id'])
        self.client.post('/items/%d/deliver' % created['id'])
        items = self.client.get('/items').json()
        match = [i for i in items if i['id'] == created['id']]
        self.assertEqual(len(match), 1)
        self.assertIs(match[0]['delivered'], True)
        self.assertEqual(match[0]['description'], 'gozluk deliver-c4')


class ProgramTests(unittest.TestCase):
    def test_program_list_shows_each_item_with_id_description_and_status(self):
        'stdin add Mavi sirt cantasi, add anahtar, list: cikti 1. Mavi sirt cantasi - delivered: no ve 2. anahtar - delivered: no satirlarini icerir.'
        run_program(self, "kayip_esya_api.py", stdin="add Mavi sirt cantasi\nadd anahtar\nlist\nquit\n", shows=["1. Mavi sirt cantasi - delivered: no", "2. anahtar - delivered: no"])

    def test_program_search_shows_only_matching_items(self):
        'stdin add Mavi sirt cantasi, add anahtar, search SIRT CANTASI: cikti 1. Mavi sirt cantasi - delivered: no icerir, 2. anahtar icermez.'
        run_program(self, "kayip_esya_api.py", stdin="add Mavi sirt cantasi\nadd anahtar\nsearch SIRT CANTASI\nquit\n", shows=["1. Mavi sirt cantasi - delivered: no"], hides=["2. anahtar"])

    def test_program_deliver_changes_status_shown_by_list(self):
        'stdin add saat, deliver 1, list: cikti item 1 delivered ve 1. saat - delivered: yes satirlarini icerir.'
        run_program(self, "kayip_esya_api.py", stdin="add saat\ndeliver 1\nlist\nquit\n", shows=["item 1 delivered", "1. saat - delivered: yes"])

    def test_program_second_delivery_is_rejected_and_item_stays_delivered(self):
        'stdin add saat, deliver 1, deliver 1, list: cikti item 1 is already delivered ve 1. saat - delivered: yes icerir.'
        run_program(self, "kayip_esya_api.py", stdin="add saat\ndeliver 1\ndeliver 1\nlist\nquit\n", shows=["item 1 is already delivered", "1. saat - delivered: yes"])

    def test_program_unknown_id_is_reported(self):
        'stdin deliver 9: cikti no item with id 9 icerir.'
        run_program(self, "kayip_esya_api.py", stdin="deliver 9\nquit\n", shows=["no item with id 9"])

    def test_program_empty_description_is_not_recorded(self):
        'stdin add (metinsiz), list: cikti usage: add <description> ve sonra no items icerir.'
        run_program(self, "kayip_esya_api.py", stdin="add\nlist\nquit\n", shows=["usage: add <description>", "no items"])

    def test_program_data_is_not_kept_after_program_ends(self):
        'stdin add saat: cikti added 1: saat; program kapanip yeniden basladiginda stdin list cikti no items olur ve saat gorunmez.'
        run_program(self, "kayip_esya_api.py", stdin="add saat\nquit\n", shows=["added 1: saat"])
        run_program(self, "kayip_esya_api.py", stdin="list\nquit\n", shows=["no items"], hides=["saat"])


if __name__ == '__main__':
    unittest.main()
