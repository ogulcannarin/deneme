import unittest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from artirma_api import create_app
import artirma_api


def _client():
    return TestClient(create_app())


def _create(client, title='Vazo', start_price=10, min_step=None):
    body = {'title': title, 'start_price': start_price}
    if min_step is not None:
        body['min_step'] = min_step
    return client.post('/auctions', json=body)


def _make(client, start_price=10, min_step=None):
    return _create(client, start_price=start_price, min_step=min_step).json()['id']


def _bid(client, aid, bidder, amount):
    return client.post(f'/auctions/{aid}/bids', json={'bidder': bidder, 'amount': amount})


class AppFactoryTests(unittest.TestCase):
    def test_create_app_returns_fastapi_application(self):
        'create_app() ile olusturulan uygulama GET /auctions isteğine 200 ve bos liste yanitı verir.'
        r = TestClient(create_app()).get('/auctions')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), [])

    def test_create_app_returns_new_instance_each_call(self):
        'Her create_app() çağrısı yeni bir store açar: ikinci uygulamada ilk artırma yok ve id ler yeniden 1 den başlar.'
        first = TestClient(create_app())
        _create(first)
        _create(first)
        second = TestClient(create_app())
        self.assertEqual(second.get('/auctions').json(), [])
        self.assertEqual(_create(second).json()['id'], 1)

    def test_each_app_starts_with_empty_store(self):
        'Bir uygulamaya eklenen artırma diğer uygulamanın listesinde görünmez.'
        a = TestClient(create_app())
        b = TestClient(create_app())
        _create(a)
        self.assertEqual(b.get('/auctions').json(), [])

    def test_module_level_app_serves_get_auctions(self):
        'Modül düzeyindeki app GET /auctions isteğine 200 yanıt verir.'
        self.assertEqual(TestClient(artirma_api.app).get('/auctions').status_code, 200)

    def test_module_level_app_starts_empty(self):
        'Modül düzeyindeki app başlangıçta boş bir artırma listesi döndürür.'
        self.assertEqual(TestClient(artirma_api.app).get('/auctions').json(), [])


class CreateAuctionTests(unittest.TestCase):
    def test_create_returns_201_with_auction(self):
        'POST /auctions with {"title":"Vazo","start_price":10} returns 201 and the auction JSON with title "Vazo" and start_price 10.'
        r = _create(_client())
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['title'], 'Vazo')
        self.assertEqual(r.json()['start_price'], 10)

    def test_create_default_min_step_is_one(self):
        'min_step verilmezse artırmanın min_step alanı 1 olur.'
        r = _create(_client())
        self.assertEqual(r.json()['min_step'], 1)

    def test_create_ids_start_at_one_and_increase(self):
        'Artırma id değerleri 1 den başlayıp her yeni artırmada 1 artar.'
        c = _client()
        self.assertEqual(_create(c).json()['id'], 1)
        self.assertEqual(_create(c).json()['id'], 2)

    def test_create_auction_has_all_fields_and_initial_values(self):
        'Yeni artırma id, title, start_price, min_step, status, highest_bid ve bid_count alanlarını taşır; status open, highest_bid null, bid_count 0 dır.'
        r = _create(_client(), start_price=10, min_step=3).json()
        self.assertEqual(set(r.keys()), {'id', 'title', 'start_price', 'min_step', 'status', 'highest_bid', 'bid_count'})
        self.assertEqual(r['min_step'], 3)
        self.assertEqual(r['status'], 'open')
        self.assertIsNone(r['highest_bid'])
        self.assertEqual(r['bid_count'], 0)

    def test_create_empty_title_422(self):
        'Boş title ile POST /auctions 422 döndürür.'
        self.assertEqual(_create(_client(), title='').status_code, 422)

    def test_create_whitespace_title_422(self):
        'Yalnız boşluklardan oluşan title ile POST /auctions 422 döndürür.'
        self.assertEqual(_create(_client(), title='   ').status_code, 422)

    def test_create_start_price_one_accepted(self):
        'start_price 1 kabul edilir ve 201 döner.'
        self.assertEqual(_create(_client(), start_price=1).status_code, 201)

    def test_create_start_price_zero_422(self):
        'start_price 0 ise POST /auctions 422 döndürür.'
        self.assertEqual(_create(_client(), start_price=0).status_code, 422)

    def test_create_start_price_negative_422(self):
        'start_price negatif ise POST /auctions 422 döndürür.'
        self.assertEqual(_create(_client(), start_price=-5).status_code, 422)

    def test_create_min_step_one_accepted(self):
        'min_step 1 kabul edilir ve 201 döner.'
        self.assertEqual(_create(_client(), min_step=1).status_code, 201)

    def test_create_min_step_zero_422(self):
        'min_step 0 ise POST /auctions 422 döndürür.'
        self.assertEqual(_create(_client(), min_step=0).status_code, 422)


class ListAndGetTests(unittest.TestCase):
    def test_list_returns_id_order(self):
        'GET /auctions 200 döndürür ve artırmaları id sırasıyla listeler.'
        c = _client()
        for _ in range(3):
            _create(c)
        r = c.get('/auctions')
        self.assertEqual(r.status_code, 200)
        self.assertEqual([a['id'] for a in r.json()], [1, 2, 3])

    def test_list_empty_returns_empty_list(self):
        'Hiç artırma yokken GET /auctions boş liste döndürür.'
        r = _client().get('/auctions')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), [])

    def test_list_status_filter_open(self):
        'status=open yalnız açık artırmaları döndürür.'
        c = _client()
        _make(c)
        second = _make(c)
        c.post(f'/auctions/{second}/close')
        ids = [a['id'] for a in c.get('/auctions', params={'status': 'open'}).json()]
        self.assertEqual(ids, [1])

    def test_list_status_filter_closed(self):
        'status=closed yalnız kapalı artırmaları döndürür.'
        c = _client()
        first = _make(c)
        _make(c)
        c.post(f'/auctions/{first}/close')
        ids = [a['id'] for a in c.get('/auctions', params={'status': 'closed'}).json()]
        self.assertEqual(ids, [first])

    def test_list_invalid_status_422(self):
        'status open veya closed dışındaysa GET /auctions 422 döndürür.'
        self.assertEqual(_client().get('/auctions', params={'status': 'bilinmiyor'}).status_code, 422)

    def test_get_auction_returns_200(self):
        'GET /auctions/{id} 200 ve ilgili artırmayı döndürür.'
        c = _client()
        aid = _make(c, start_price=7)
        r = c.get(f'/auctions/{aid}')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['id'], aid)
        self.assertEqual(r.json()['start_price'], 7)

    def test_get_unknown_404(self):
        'GET /auctions/999 returns 404 when no auction with id 999 exists.'
        self.assertEqual(_client().get('/auctions/999').status_code, 404)


class BidTests(unittest.TestCase):
    def test_first_bid_at_start_price_accepted(self):
        'İlk teklif start_price ile tam eşitse 201 ile kabul edilir.'
        c = _client()
        aid = _make(c, start_price=10)
        self.assertEqual(_bid(c, aid, 'Ali', 10).status_code, 201)

    def test_first_bid_below_start_price_409(self):
        'İlk teklif start_price den düşükse 409 döner.'
        c = _client()
        aid = _make(c, start_price=10)
        self.assertEqual(_bid(c, aid, 'Ali', 9).status_code, 409)

    def test_bid_201_returns_updated_auction(self):
        'Kabul edilen teklif 201 ile güncel artırmayı döndürür: highest_bid ve bid_count güncellenmiştir.'
        c = _client()
        aid = _make(c, start_price=10)
        r = _bid(c, aid, 'Ali', 10)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['id'], aid)
        self.assertEqual(r.json()['highest_bid'], {'bidder': 'Ali', 'amount': 10})
        self.assertEqual(r.json()['bid_count'], 1)

    def test_next_bid_needs_min_step(self):
        'Sonraki teklif en yüksek teklif artı min_step e eşit veya büyük olmalıdır; daha düşüğü 409 döner.'
        c = _client()
        aid = _make(c, start_price=10, min_step=5)
        _bid(c, aid, 'Ali', 10)
        self.assertEqual(_bid(c, aid, 'Veli', 14).status_code, 409)
        self.assertEqual(_bid(c, aid, 'Veli', 15).status_code, 201)

    def test_default_min_step_applies_to_bids(self):
        'min_step verilmediyse sonraki teklif en yüksek teklif artı 1 olmalıdır.'
        c = _client()
        aid = _make(c, start_price=10)
        _bid(c, aid, 'Ali', 10)
        self.assertEqual(_bid(c, aid, 'Veli', 11).status_code, 201)
        self.assertEqual(_bid(c, aid, 'Mehmet', 11).status_code, 409)
        self.assertEqual(_bid(c, aid, 'Mehmet', 12).status_code, 201)

    def test_highest_bidder_cannot_bid_again_409(self):
        'En yüksek teklifin sahibi kendi teklifini artıramaz; 409 döner.'
        c = _client()
        aid = _make(c, start_price=10)
        _bid(c, aid, 'Ali', 10)
        self.assertEqual(_bid(c, aid, 'Ali', 100).status_code, 409)

    def test_bid_on_closed_auction_409(self):
        'Kapalı artırmaya geçerli bir teklif 409 döner.'
        c = _client()
        aid = _make(c, start_price=10)
        c.post(f'/auctions/{aid}/close')
        self.assertEqual(_bid(c, aid, 'Ali', 10).status_code, 409)

    def test_empty_bidder_422(self):
        'Boş bidder ile teklif 422 döner.'
        c = _client()
        aid = _make(c)
        self.assertEqual(_bid(c, aid, '', 10).status_code, 422)

    def test_bid_amount_zero_422(self):
        'Teklif tutarı 0 ise 422 döner.'
        c = _client()
        aid = _make(c)
        self.assertEqual(_bid(c, aid, 'Ali', 0).status_code, 422)

    def test_bid_amount_negative_422(self):
        'Teklif tutarı negatifse 422 döner.'
        c = _client()
        aid = _make(c)
        self.assertEqual(_bid(c, aid, 'Ali', -3).status_code, 422)

    def test_bid_amount_one_accepted(self):
        'start_price 1 iken 1 tutarında ilk teklif kabul edilir ve 201 döner.'
        c = _client()
        aid = _make(c, start_price=1)
        self.assertEqual(_bid(c, aid, 'Ali', 1).status_code, 201)

    def test_rejected_bid_changes_nothing(self):
        'Reddedilen teklif artırmanın en yüksek teklifini, teklif sayısını ve teklif listesini değiştirmez.'
        c = _client()
        aid = _make(c, start_price=10)
        _bid(c, aid, 'Ali', 10)
        self.assertEqual(_bid(c, aid, 'Veli', 5).status_code, 409)
        auction = c.get(f'/auctions/{aid}').json()
        self.assertEqual(auction['highest_bid'], {'bidder': 'Ali', 'amount': 10})
        self.assertEqual(auction['bid_count'], 1)
        self.assertEqual(len(c.get(f'/auctions/{aid}/bids').json()), 1)

    def test_bid_count_increments(self):
        'Her kabul edilen teklif bid_count değerini 1 artırır.'
        c = _client()
        aid = _make(c, start_price=10)
        _bid(c, aid, 'Ali', 10)
        r = _bid(c, aid, 'Veli', 12)
        self.assertEqual(r.json()['bid_count'], 2)

    def test_bid_unknown_auction_404(self):
        'Bilinmeyen artırmaya geçerli bir teklif 404 döndürür.'
        self.assertEqual(_bid(_client(), 999, 'Ali', 10).status_code, 404)

    def test_validation_before_unknown_404(self):
        'Geçersiz gövde ve bilinmeyen artırma birlikteyse önce 422 döner.'
        self.assertEqual(_bid(_client(), 999, 'Ali', 0).status_code, 422)

    def test_validation_before_closed_409(self):
        'Geçersiz gövde ve kapalı artırma birlikteyse önce 422 döner.'
        c = _client()
        aid = _make(c)
        c.post(f'/auctions/{aid}/close')
        self.assertEqual(_bid(c, aid, '', 10).status_code, 422)

    def test_bids_list_in_acceptance_order(self):
        'GET /auctions/{id}/bids kabul edilen teklifleri kabul sırasıyla bidder ve amount olarak listeler.'
        c = _client()
        aid = _make(c, start_price=10)
        _bid(c, aid, 'Ali', 10)
        _bid(c, aid, 'Veli', 12)
        _bid(c, aid, 'Mehmet', 15)
        r = c.get(f'/auctions/{aid}/bids')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), [{'bidder': 'Ali', 'amount': 10}, {'bidder': 'Veli', 'amount': 12}, {'bidder': 'Mehmet', 'amount': 15}])

    def test_bids_list_empty(self):
        'Teklifsiz artırmada GET /auctions/{id}/bids boş liste döndürür.'
        c = _client()
        aid = _make(c)
        r = c.get(f'/auctions/{aid}/bids')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), [])

    def test_bids_unknown_404(self):
        'GET /auctions/999/bids returns 404 when no auction with id 999 exists.'
        self.assertEqual(_client().get('/auctions/999/bids').status_code, 404)

    def test_auction_stays_open_until_closed_by_hand(self):
        'Teklif verilmiş artırma kendiliğinden kapanmaz; status open kalır.'
        c = _client()
        aid = _make(c, start_price=10)
        _bid(c, aid, 'Ali', 10)
        self.assertEqual(c.get(f'/auctions/{aid}').json()['status'], 'open')


class CloseTests(unittest.TestCase):
    def test_close_with_bids_returns_winner_and_price(self):
        'Teklifli artırmanın kapatılması en yüksek teklifin sahibini winner, tutarını price olarak döndürür.'
        c = _client()
        aid = _make(c, start_price=10)
        _bid(c, aid, 'Ali', 10)
        _bid(c, aid, 'Veli', 12)
        r = c.post(f'/auctions/{aid}/close')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'id': aid, 'winner': 'Veli', 'price': 12})

    def test_close_without_bids_returns_nulls(self):
        'Teklifsiz artırmanın kapatılması winner ve price alanlarını null döndürür.'
        c = _client()
        aid = _make(c)
        r = c.post(f'/auctions/{aid}/close')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'id': aid, 'winner': None, 'price': None})

    def test_close_makes_status_closed(self):
        'Kapatılan artırmanın status alanı closed olur.'
        c = _client()
        aid = _make(c)
        c.post(f'/auctions/{aid}/close')
        self.assertEqual(c.get(f'/auctions/{aid}').json()['status'], 'closed')

    def test_close_already_closed_409(self):
        'Zaten kapalı artırmayı tekrar kapatmak 409 döndürür.'
        c = _client()
        aid = _make(c)
        c.post(f'/auctions/{aid}/close')
        self.assertEqual(c.post(f'/auctions/{aid}/close').status_code, 409)

    def test_close_unknown_404(self):
        'POST /auctions/999/close returns 404 when no auction with id 999 exists.'
        self.assertEqual(_client().post('/auctions/999/close').status_code, 404)


class DeleteTests(unittest.TestCase):
    def test_delete_without_bids_204_and_removed(self):
        'Teklifsiz artırma silinir, DELETE 204 döner ve sonraki GET 404 verir.'
        c = _client()
        aid = _make(c)
        self.assertEqual(c.delete(f'/auctions/{aid}').status_code, 204)
        self.assertEqual(c.get(f'/auctions/{aid}').status_code, 404)

    def test_delete_with_bid_409_keeps_auction(self):
        'Teklif almış artırma silinemez: DELETE 409 döner ve artırma kalır.'
        c = _client()
        aid = _make(c, start_price=10)
        _bid(c, aid, 'Ali', 10)
        self.assertEqual(c.delete(f'/auctions/{aid}').status_code, 409)
        self.assertEqual(c.get(f'/auctions/{aid}').status_code, 200)

    def test_delete_closed_with_bid_409(self):
        'Teklif almış ve kapatılmış artırma da silinemez; DELETE 409 döner.'
        c = _client()
        aid = _make(c, start_price=10)
        _bid(c, aid, 'Ali', 10)
        c.post(f'/auctions/{aid}/close')
        self.assertEqual(c.delete(f'/auctions/{aid}').status_code, 409)

    def test_delete_unknown_404(self):
        'DELETE /auctions/999 returns 404 when no auction with id 999 exists.'
        self.assertEqual(_client().delete('/auctions/999').status_code, 404)

    def test_deleted_id_not_reused(self):
        'Silinen artırmanın id si yeni artırmaya verilmez.'
        c = _client()
        first = _make(c)
        c.delete(f'/auctions/{first}')
        second = _make(c)
        self.assertNotEqual(second, first)
        self.assertEqual(second, 2)

    def test_unknown_auction_404_on_all_endpoints(self):
        'With no auction 999: GET /auctions/999, GET /auctions/999/bids, POST /auctions/999/bids with {"bidder":"Ali","amount":10}, POST /auctions/999/close and DELETE /auctions/999 all return 404.'
        c = _client()
        self.assertEqual(c.get('/auctions/999').status_code, 404)
        self.assertEqual(c.get('/auctions/999/bids').status_code, 404)
        self.assertEqual(_bid(c, 999, 'Ali', 10).status_code, 404)
        self.assertEqual(c.post('/auctions/999/close').status_code, 404)
        self.assertEqual(c.delete('/auctions/999').status_code, 404)
