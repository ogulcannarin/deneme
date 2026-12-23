import unittest
from fastapi import FastAPI
from fastapi.testclient import TestClient
import ariza_api
from ariza_api import create_app, app as module_app


def new_client():
    return TestClient(create_app())


def make_ticket(client, title='Arıza', **extra):
    body = {'title': title}
    body.update(extra)
    response = client.post('/tickets', json=body)
    assert response.status_code == 201, response.text
    return response.json()


class CreateTests(unittest.TestCase):
    def test_create_returns_201_with_defaults(self):
        '''POST /tickets 201 ve kaydı döndürür; id 1, status open, assignee null, notes boş liste, priority verilmezse normal.'''
        c = new_client()
        r = c.post('/tickets', json={'title': 'Asansör'})
        self.assertEqual(r.status_code, 201)
        body = r.json()
        self.assertEqual(body['id'], 1)
        self.assertEqual(body['title'], 'Asansör')
        self.assertEqual(body['priority'], 'normal')
        self.assertEqual(body['status'], 'open')
        self.assertIsNone(body['assignee'])
        self.assertEqual(body['notes'], [])

    def test_create_ids_increase(self):
        '''Ardışık oluşturulan kayıtların id değerleri 1, 2 olarak artar.'''
        c = new_client()
        first = make_ticket(c, 'Birinci')
        second = make_ticket(c, 'İkinci')
        self.assertEqual(first['id'], 1)
        self.assertEqual(second['id'], 2)

    def test_create_explicit_priority_high(self):
        '''priority high verilirse kayıtta priority high olarak saklanır.'''
        c = new_client()
        body = make_ticket(c, 'Yangın alarmı', priority='high')
        self.assertEqual(body['priority'], 'high')

    def test_create_priority_low(self):
        '''priority low kabul edilir ve kayıtta low olarak saklanır.'''
        c = new_client()
        body = make_ticket(c, 'Boya', priority='low')
        self.assertEqual(body['priority'], 'low')

    def test_invalid_priority_rejected(self):
        '''priority low, normal, high dışındaki bir değer 422 ile reddedilir ve kayıt oluşmaz.'''
        c = new_client()
        r = c.post('/tickets', json={'title': 'X', 'priority': 'urgent'})
        self.assertEqual(r.status_code, 422)
        self.assertEqual(c.get('/tickets').json(), [])

    def test_title_is_stripped(self):
        'POST /tickets gövde {"title": "   Su kaçağı  "} ile oluşturulan kaydın title alanı tam olarak "Su kaçağı" olmalı; baştaki ve sondaki boşluklar atılmalı.'
        c = new_client()
        body = make_ticket(c, '   Su kaçağı  ')
        self.assertEqual(body['title'], 'Su kaçağı')

    def test_title_100_chars_accepted(self):
        '''100 karakterlik title 201 ile kabul edilir.'''
        c = new_client()
        r = c.post('/tickets', json={'title': 'a' * 100})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['title'], 'a' * 100)

    def test_title_101_chars_rejected(self):
        '''101 karakterlik title 422 ile reddedilir.'''
        c = new_client()
        r = c.post('/tickets', json={'title': 'a' * 101})
        self.assertEqual(r.status_code, 422)

    def test_title_empty_rejected(self):
        '''Boş title (0 karakter) 422 ile reddedilir.'''
        c = new_client()
        r = c.post('/tickets', json={'title': ''})
        self.assertEqual(r.status_code, 422)

    def test_title_whitespace_only_rejected(self):
        '''Yalnız boşluklardan oluşan title 422 ile reddedilir.'''
        c = new_client()
        r = c.post('/tickets', json={'title': '     '})
        self.assertEqual(r.status_code, 422)

    def test_title_padded_to_100_accepted(self):
        '''Uzunluk boşluk atıldıktan sonra ölçülür: 100 karakter + baştaki ve sondaki boşluk kabul edilir ve 100 karakter saklanır.'''
        c = new_client()
        r = c.post('/tickets', json={'title': ' ' + 'b' * 100 + ' '})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['title'], 'b' * 100)

    def test_title_missing_rejected(self):
        '''title alanı yoksa 422 döner.'''
        c = new_client()
        r = c.post('/tickets', json={'priority': 'low'})
        self.assertEqual(r.status_code, 422)

    def test_title_wrong_type_rejected(self):
        '''title metin değilse (liste) 422 döner.'''
        c = new_client()
        r = c.post('/tickets', json={'title': ['Asansör']})
        self.assertEqual(r.status_code, 422)

    def test_invalid_create_changes_nothing(self):
        '''Reddedilen oluşturma kayıt eklemez; sonraki geçerli kayıt id 1 alır.'''
        c = new_client()
        c.post('/tickets', json={'title': '   '})
        c.post('/tickets', json={'title': 'a' * 101})
        self.assertEqual(c.get('/tickets').json(), [])
        body = make_ticket(c, 'Geçerli')
        self.assertEqual(body['id'], 1)


class ListTests(unittest.TestCase):
    def test_list_order_priority_then_id(self):
        '''Liste önce high, sonra normal, sonra low sırasıyla; aynı öncelikte küçük id önce gelir.'''
        c = new_client()
        make_ticket(c, 'L1', priority='low')
        make_ticket(c, 'N2', priority='normal')
        make_ticket(c, 'H3', priority='high')
        make_ticket(c, 'H4', priority='high')
        ids = [t['id'] for t in c.get('/tickets').json()]
        self.assertEqual(ids, [3, 4, 2, 1])

    def test_status_filter(self):
        '''status=open sorgusu yalnız open kayıtları döndürür.'''
        c = new_client()
        make_ticket(c, 'A')
        make_ticket(c, 'B')
        c.post('/tickets/1/assign', json={'assignee': 'Ali'})
        items = c.get('/tickets', params={'status': 'open'}).json()
        self.assertEqual([t['id'] for t in items], [2])

    def test_priority_filter(self):
        'GET /tickets?priority=low 200 ile JSON dizisi (her öğe "id" alanlı kayıt) döndürmeli; yalnız priority "low" olan kayıtlar, id\'ye göre artan sırada olmalı.'
        c = new_client()
        make_ticket(c, 'A', priority='low')
        make_ticket(c, 'B', priority='high')
        make_ticket(c, 'C', priority='low')
        items = c.get('/tickets', params={'priority': 'low'}).json()
        self.assertEqual([t['id'] for t in items], [1, 3])

    def test_both_filters_combined(self):
        'GET /tickets?status=open&priority=high 200 ile JSON dizisi (her öğe "id" alanlı kayıt) döndürmeli; yalnız hem status open hem priority high olan kayıtlar dönmeli.'
        c = new_client()
        make_ticket(c, 'A', priority='high')
        make_ticket(c, 'B', priority='low')
        make_ticket(c, 'C', priority='high')
        c.post('/tickets/1/assign', json={'assignee': 'Ali'})
        items = c.get('/tickets', params={'status': 'open', 'priority': 'high'}).json()
        self.assertEqual([t['id'] for t in items], [3])

    def test_empty_list_when_no_match(self):
        '''Eşleşen kayıt yoksa 200 ile boş liste döner.'''
        c = new_client()
        make_ticket(c, 'A')
        r = c.get('/tickets', params={'status': 'done'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), [])

    def test_invalid_query_values_422(self):
        '''Listede olmayan status veya priority sorgu değeri 422 ile reddedilir.'''
        c = new_client()
        make_ticket(c, 'A')
        self.assertEqual(c.get('/tickets', params={'status': 'closed'}).status_code, 422)
        self.assertEqual(c.get('/tickets', params={'priority': 'urgent'}).status_code, 422)


class GetTests(unittest.TestCase):
    def test_get_returns_ticket(self):
        'POST /tickets ile title "Birinci" ve "İkinci" (ikincisi priority "high") kayıtları açılmalı; GET /tickets/2 200 ile id, title, priority alanlı JSON nesnesi döndürmeli.'
        c = new_client()
        make_ticket(c, 'Birinci')
        make_ticket(c, 'İkinci', priority='high')
        r = c.get('/tickets/2')
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body['id'], 2)
        self.assertEqual(body['title'], 'İkinci')
        self.assertEqual(body['priority'], 'high')

    def test_get_missing_404(self):
        'GET /tickets/99 (olmayan id) 404 ile tam olarak {"detail": "ticket not found"} JSON gövdesi döndürmeli.'
        c = new_client()
        r = c.get('/tickets/99')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json(), {'detail': 'ticket not found'})


class AssignTests(unittest.TestCase):
    def test_assign_sets_assignee_in_progress(self):
        'POST /tickets ile kayıt 1 açılmalı; POST /tickets/1/assign gövde {"assignee": "Ayşe"} 200 ile assignee "Ayşe" ve status "in_progress" alanlı kaydı dönmeli; sonra GET /tickets/1 aynı status\'u vermeli.'
        c = new_client()
        make_ticket(c)
        r = c.post('/tickets/1/assign', json={'assignee': 'Ayşe'})
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body['assignee'], 'Ayşe')
        self.assertEqual(body['status'], 'in_progress')
        self.assertEqual(c.get('/tickets/1').json()['status'], 'in_progress')

    def test_assign_again_changes_assignee(self):
        'Kayıt 1 in_progress iken POST /tickets/1/assign gövde {"assignee": "Mehmet"} 200 ile assignee "Mehmet" ve status "in_progress" alanlı kayıt döndürmeli.'
        c = new_client()
        make_ticket(c)
        c.post('/tickets/1/assign', json={'assignee': 'Ayşe'})
        r = c.post('/tickets/1/assign', json={'assignee': 'Mehmet'})
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body['assignee'], 'Mehmet')
        self.assertEqual(body['status'], 'in_progress')

    def test_assign_done_409(self):
        'Kayıt 1 POST /tickets/1/done ile done yapıldıktan sonra POST /tickets/1/assign gövde {"assignee": "Mehmet"} 409 ile tam olarak {"detail": "ticket is done"} döndürmeli.'
        c = new_client()
        make_ticket(c)
        c.post('/tickets/1/assign', json={'assignee': 'Ayşe'})
        c.post('/tickets/1/done')
        r = c.post('/tickets/1/assign', json={'assignee': 'Mehmet'})
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'ticket is done'})

    def test_assign_missing_404(self):
        'POST /tickets/42/assign gövde {"assignee": "Ayşe"} (olmayan kayıt) 404 ile tam olarak {"detail": "ticket not found"} döndürmeli.'
        c = new_client()
        r = c.post('/tickets/42/assign', json={'assignee': 'Ayşe'})
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json(), {'detail': 'ticket not found'})

    def test_assignee_length_bounds(self):
        'POST /tickets/1/assign gövde {"assignee": s} için 1 ve 50 karakterli s 200; 0 karakterli "" ve 51 karakterli metin 422 ile reddedilmeli.'
        c = new_client()
        make_ticket(c)
        self.assertEqual(c.post('/tickets/1/assign', json={'assignee': 'a'}).status_code, 200)
        self.assertEqual(c.post('/tickets/1/assign', json={'assignee': 'b' * 50}).status_code, 200)
        self.assertEqual(c.post('/tickets/1/assign', json={'assignee': 'c' * 51}).status_code, 422)
        self.assertEqual(c.post('/tickets/1/assign', json={'assignee': ''}).status_code, 422)

    def test_invalid_assign_changes_nothing(self):
        'POST /tickets/1/assign gövde {"assignee": 51 karakterli metin} 422 ile reddedilmeli; ardından GET /tickets/1 status "open" ve assignee null göstermeli.'
        c = new_client()
        make_ticket(c)
        c.post('/tickets/1/assign', json={'assignee': 'x' * 51})
        body = c.get('/tickets/1').json()
        self.assertEqual(body['status'], 'open')
        self.assertIsNone(body['assignee'])

    def test_assign_missing_with_invalid_body_422(self):
        '''Olmayan kayıt ve geçersiz gövde birlikteyse önce gövde doğrulanır: 422 döner.'''
        c = new_client()
        r = c.post('/tickets/42/assign', json={'assignee': ''})
        self.assertEqual(r.status_code, 422)

    def test_done_ticket_invalid_assign_body_422(self):
        '''done kayıtta geçersiz gövdeyle atama 409 değil 422 döner; gövde doğrulaması önce yapılır.'''
        c = new_client()
        make_ticket(c)
        c.post('/tickets/1/assign', json={'assignee': 'Ayşe'})
        c.post('/tickets/1/done')
        r = c.post('/tickets/1/assign', json={'assignee': ''})
        self.assertEqual(r.status_code, 422)


class NotesTests(unittest.TestCase):
    def test_notes_appended_in_order(self):
        '''Notlar listenin sonuna eklenir; 201 ile kayıt döner ve notes sıralı kalır.'''
        c = new_client()
        make_ticket(c)
        r1 = c.post('/tickets/1/notes', json={'text': 'Birinci not'})
        self.assertEqual(r1.status_code, 201)
        self.assertEqual(r1.json()['id'], 1)
        r2 = c.post('/tickets/1/notes', json={'text': 'İkinci not'})
        self.assertEqual(r2.status_code, 201)
        self.assertEqual(r2.json()['notes'], ['Birinci not', 'İkinci not'])

    def test_note_allowed_on_done_ticket(self):
        '''done kayda not eklenebilir; 201 döner ve not listeye eklenir.'''
        c = new_client()
        make_ticket(c)
        c.post('/tickets/1/assign', json={'assignee': 'Ayşe'})
        c.post('/tickets/1/done')
        r = c.post('/tickets/1/notes', json={'text': 'Kapandıktan sonra'})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()['notes'], ['Kapandıktan sonra'])

    def test_note_length_bounds(self):
        '''Not metni 1 ve 500 karakter kabul edilir; 0 ve 501 karakter 422 ile reddedilir.'''
        c = new_client()
        make_ticket(c)
        self.assertEqual(c.post('/tickets/1/notes', json={'text': 'a'}).status_code, 201)
        self.assertEqual(c.post('/tickets/1/notes', json={'text': 'b' * 500}).status_code, 201)
        self.assertEqual(c.post('/tickets/1/notes', json={'text': 'c' * 501}).status_code, 422)
        self.assertEqual(c.post('/tickets/1/notes', json={'text': ''}).status_code, 422)

    def test_note_missing_404(self):
        '''Olmayan kayda not eklemek 404 ve {"detail": "ticket not found"} ile sonuçlanır.'''
        c = new_client()
        r = c.post('/tickets/7/notes', json={'text': 'Not'})
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json(), {'detail': 'ticket not found'})

    def test_invalid_note_changes_nothing(self):
        '''Geçersiz not metni kayda not eklemez; notes boş kalır.'''
        c = new_client()
        make_ticket(c)
        c.post('/tickets/1/notes', json={'text': 'd' * 501})
        self.assertEqual(c.get('/tickets/1').json()['notes'], [])


class DoneTests(unittest.TestCase):
    def test_done_open_409_not_assigned(self):
        '''open kaydı done yapmak 409 ve {"detail": "ticket is not assigned"} ile reddedilir; status open kalır.'''
        c = new_client()
        make_ticket(c)
        r = c.post('/tickets/1/done')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'ticket is not assigned'})
        self.assertEqual(c.get('/tickets/1').json()['status'], 'open')

    def test_done_in_progress_sets_done(self):
        '''in_progress kaydı done yapmak 200 döndürür ve status done olur.'''
        c = new_client()
        make_ticket(c)
        c.post('/tickets/1/assign', json={'assignee': 'Ayşe'})
        r = c.post('/tickets/1/done')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['status'], 'done')
        self.assertEqual(r.json()['assignee'], 'Ayşe')

    def test_done_again_409(self):
        '''Zaten done olan kaydı tekrar done yapmak 409 ve {"detail": "ticket is done"} ile reddedilir.'''
        c = new_client()
        make_ticket(c)
        c.post('/tickets/1/assign', json={'assignee': 'Ayşe'})
        c.post('/tickets/1/done')
        r = c.post('/tickets/1/done')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'ticket is done'})

    def test_done_missing_404(self):
        '''Olmayan kaydı done yapmak 404 ve {"detail": "ticket not found"} ile sonuçlanır.'''
        c = new_client()
        r = c.post('/tickets/5/done')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json(), {'detail': 'ticket not found'})


class ReopenTests(unittest.TestCase):
    def test_reopen_done_resets_assignee_keeps_notes(self):
        '''done kaydı reopen etmek status'u open yapar, assignee'yi null yapar, notları korur ve 200 döner.'''
        c = new_client()
        make_ticket(c)
        c.post('/tickets/1/assign', json={'assignee': 'Ayşe'})
        c.post('/tickets/1/notes', json={'text': 'Not bir'})
        c.post('/tickets/1/done')
        r = c.post('/tickets/1/reopen')
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body['status'], 'open')
        self.assertIsNone(body['assignee'])
        self.assertEqual(body['notes'], ['Not bir'])

    def test_reopen_open_409(self):
        '''open kaydı reopen etmek 409 ve {"detail": "ticket is not done"} ile reddedilir.'''
        c = new_client()
        make_ticket(c)
        r = c.post('/tickets/1/reopen')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'ticket is not done'})

    def test_reopen_in_progress_409(self):
        '''in_progress kaydı reopen etmek 409 ve {"detail": "ticket is not done"} ile reddedilir.'''
        c = new_client()
        make_ticket(c)
        c.post('/tickets/1/assign', json={'assignee': 'Ayşe'})
        r = c.post('/tickets/1/reopen')
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json(), {'detail': 'ticket is not done'})

    def test_reopen_missing_404(self):
        '''Olmayan kaydı reopen etmek 404 ve {"detail": "ticket not found"} ile sonuçlanır.'''
        c = new_client()
        r = c.post('/tickets/3/reopen')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json(), {'detail': 'ticket not found'})


class AppTests(unittest.TestCase):
    def test_create_app_returns_fastapi(self):
        '''create_app() bir fastapi.FastAPI örneği döndürür.'''
        self.assertIsInstance(create_app(), FastAPI)

    def test_apps_are_independent(self):
        '''Her create_app() çağrısı boş veriyle yeni bir uygulama verir; biri diğerinin verisini görmez ve id'ler 1'den başlar.'''
        first = new_client()
        make_ticket(first, 'Sadece birinde')
        second = new_client()
        self.assertEqual(second.get('/tickets').json(), [])
        body = make_ticket(second, 'Diğeri')
        self.assertEqual(body['id'], 1)

    def test_module_app_is_fastapi(self):
        '''Modül düzeyindeki app OpenAPI belgesinde /tickets ve /tickets/{tid}/assign yollarını sunar.'''
        r = TestClient(ariza_api.app).get('/openapi.json')
        self.assertEqual(r.status_code, 200)
        paths = r.json()['paths']
        self.assertIn('/tickets', paths)
        self.assertIn('/tickets/{tid}/assign', paths)

    def test_module_app_serves_empty_list(self):
        '''Modül düzeyindeki app GET /tickets isteğine boş liste ile 200 döner.'''
        r = TestClient(module_app).get('/tickets')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), [])
