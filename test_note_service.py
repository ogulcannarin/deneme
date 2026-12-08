import unittest
import uuid

from fastapi.testclient import TestClient

from note_service import NoteService
from note_api import create_app


def _db_path():
    return '/tmp/notes_' + uuid.uuid4().hex + '.db'


class NoteServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = NoteService(_db_path())

    def test_create_returns_integer_id_and_get_returns_note(self):
        '''create('Baslik', 'Icerik') returns an int id; get(id) returns {'id': id, 'title': 'Baslik', 'content': 'Icerik'}.'''
        note_id = self.service.create('Baslik', 'Icerik')
        self.assertIsInstance(note_id, int)
        self.assertEqual(
            self.service.get(note_id),
            {'id': note_id, 'title': 'Baslik', 'content': 'Icerik'},
        )

    def test_create_strips_title_and_accepts_empty_content(self):
        '''create('  Alis  ', '') stores the title 'Alis' (stripped) and the content '' (empty content allowed).'''
        note_id = self.service.create('  Alis  ', '')
        note = self.service.get(note_id)
        self.assertEqual(note['title'], 'Alis')
        self.assertEqual(note['content'], '')

    def test_create_rejects_empty_or_spaces_title(self):
        '''create('', 'x') and create('   ', 'x') raise ValueError: a title empty after stripping whitespace is invalid.'''
        with self.assertRaises(ValueError):
            self.service.create('', 'x')
        with self.assertRaises(ValueError):
            self.service.create('   ', 'x')

    def test_title_length_limit_counts_stripped_title(self):
        '''A 100-character title is accepted, 101 characters raise ValueError; surrounding spaces do not count and are stripped (' '+'b'*100+' ' is stored as 'b'*100).'''
        self.assertIsInstance(self.service.create('a' * 100, ''), int)
        with self.assertRaises(ValueError):
            self.service.create('a' * 101, '')
        note_id = self.service.create(' ' + 'b' * 100 + ' ', 'x')
        self.assertEqual(self.service.get(note_id)['title'], 'b' * 100)

    def test_list_notes_in_id_order(self):
        '''After creating 'Birinci', 'Ikinci', 'Ucuncu' in that order, list_notes() returns them in id ascending order as dicts with keys id, title, content.'''
        ids = [self.service.create(t, '') for t in ('Birinci', 'Ikinci', 'Ucuncu')]
        notes = self.service.list_notes()
        self.assertEqual([n['id'] for n in notes], ids)
        self.assertEqual([n['title'] for n in notes], ['Birinci', 'Ikinci', 'Ucuncu'])

    def test_get_returns_note_and_unknown_raises_keyerror(self):
        '''get(id) of a note created with title 'Baslik' and content 'Icerik' returns keys id, title, content; get(999) for an unknown id raises KeyError.'''
        note_id = self.service.create('Baslik', 'Icerik')
        note = self.service.get(note_id)
        self.assertEqual(set(note.keys()), {'id', 'title', 'content'})
        self.assertEqual(note['title'], 'Baslik')
        self.assertEqual(note['content'], 'Icerik')
        with self.assertRaises(KeyError):
            self.service.get(999)

    def test_update_changes_title_and_content(self):
        '''A note created with title 'Eski' and content 'eski icerik', after update(id, 'Yeni', 'yeni icerik'), has title 'Yeni' and content 'yeni icerik'.'''
        note_id = self.service.create('Eski', 'eski icerik')
        self.service.update(note_id, 'Yeni', 'yeni icerik')
        self.assertEqual(
            self.service.get(note_id),
            {'id': note_id, 'title': 'Yeni', 'content': 'yeni icerik'},
        )

    def test_update_unknown_raises_keyerror(self):
        '''update(999, 'x', 'y') for an unknown id raises KeyError.'''
        with self.assertRaises(KeyError):
            self.service.update(999, 'x', 'y')

    def test_delete_removes_note_and_unknown_raises_keyerror(self):
        '''After delete(id), get(id) raises KeyError; delete(999) for an unknown id raises KeyError.'''
        note_id = self.service.create('X', 'y')
        self.service.delete(note_id)
        with self.assertRaises(KeyError):
            self.service.get(note_id)
        with self.assertRaises(KeyError):
            self.service.delete(999)

    def test_search_case_insensitive_id_order(self):
        '''With titles 'Alpha note', 'gamma', 'beta ALPHA' created in that order, search('alpha') returns the notes 'Alpha note' and 'beta ALPHA' in id order; search('ALPHA') returns the same.'''
        self.service.create('Alpha note', '')
        self.service.create('gamma', '')
        self.service.create('beta ALPHA', '')
        for query in ('alpha', 'ALPHA'):
            titles = [n['title'] for n in self.service.search(query)]
            self.assertEqual(titles, ['Alpha note', 'beta ALPHA'])

    def test_search_unicode_casefold(self):
        '''A title 'Straße' is found by search('STRASSE') because matching uses Python casefold on title and query.'''
        note_id = self.service.create('Straße', '')
        self.assertEqual([n['id'] for n in self.service.search('STRASSE')], [note_id])

    def test_search_empty_query_returns_all(self):
        '''search('') returns all notes in id order (empty query matches every title).'''
        ids = [self.service.create(t, '') for t in ('one', 'two')]
        self.assertEqual([n['id'] for n in self.service.search('')], ids)

    def test_data_survives_new_instance(self):
        '''A note 'Kalici' created by one NoteService on a file path is listed with title 'Kalici' ('title' key) by a new NoteService instance on the same path.'''
        path = _db_path()
        NoteService(path).create('Kalici', '')
        titles = [n['title'] for n in NoteService(path).list_notes()]
        self.assertEqual(titles, ['Kalici'])


class NoteApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app(_db_path()))

    def test_post_returns_201_with_id(self):
        '''POST /notes with title 'Baslik' and content 'Icerik' returns status 201 and a JSON body with an integer 'id'.'''
        r = self.client.post('/notes', json={'title': 'Baslik', 'content': 'Icerik'})
        self.assertEqual(r.status_code, 201)
        self.assertIsInstance(r.json()['id'], int)

    def test_post_invalid_title_returns_422(self):
        '''POST /notes with title '   ', with a 101-character title, or without a title returns status 422.'''
        self.assertEqual(self.client.post('/notes', json={'title': '   ', 'content': 'x'}).status_code, 422)
        self.assertEqual(self.client.post('/notes', json={'title': 'a' * 101, 'content': ''}).status_code, 422)
        self.assertEqual(self.client.post('/notes', json={'content': 'x'}).status_code, 422)

    def test_get_list_and_unknown_404(self):
        '''GET /notes lists notes with keys id, title, content in id order; GET /notes/{id} returns the note; GET /notes/999 returns 404.'''
        first = self.client.post('/notes', json={'title': 'Birinci', 'content': 'a'}).json()['id']
        second = self.client.post('/notes', json={'title': 'Ikinci', 'content': 'b'}).json()['id']
        listing = self.client.get('/notes').json()
        self.assertEqual([n['id'] for n in listing], [first, second])
        self.assertEqual(set(listing[0].keys()), {'id', 'title', 'content'})
        one = self.client.get('/notes/' + str(first))
        self.assertEqual(one.status_code, 200)
        self.assertEqual(one.json(), {'id': first, 'title': 'Birinci', 'content': 'a'})
        self.assertEqual(self.client.get('/notes/999').status_code, 404)

    def test_put_updates_and_validates(self):
        '''PUT /notes/{id} with JSON body {title, content} returns 200 and {id, title, content}; a blank title or a missing content gives 422; PUT /notes/999 (unknown id) gives 404.'''
        note_id = self.client.post('/notes', json={'title': 'Eski', 'content': 'eski'}).json()['id']
        r = self.client.put('/notes/' + str(note_id), json={'title': 'Yeni', 'content': 'yeni icerik'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'id': note_id, 'title': 'Yeni', 'content': 'yeni icerik'})
        bad = self.client.put('/notes/' + str(note_id), json={'title': '   ', 'content': 'x'})
        self.assertEqual(bad.status_code, 422)
        missing = self.client.put('/notes/' + str(note_id), json={'title': 'Yeni'})
        self.assertEqual(missing.status_code, 422)
        self.assertEqual(
            self.client.put('/notes/999', json={'title': 'x', 'content': 'y'}).status_code, 404
        )

    def test_delete_returns_204_then_404(self):
        '''DELETE /notes/{id} returns 204 with no body; afterwards GET of that id returns 404, and DELETE of an unknown id (e.g. /notes/999) returns 404.'''
        note_id = self.client.post('/notes', json={'title': 'Sil', 'content': ''}).json()['id']
        self.assertEqual(self.client.delete('/notes/' + str(note_id)).status_code, 204)
        self.assertEqual(self.client.get('/notes/' + str(note_id)).status_code, 404)
        self.assertEqual(self.client.delete('/notes/999').status_code, 404)

    def test_api_search_by_title(self):
        '''GET /notes/search?q=... returns a JSON list of note objects (with 'title') in id order, matching titles case-insensitively; an empty q= returns all notes.'''
        for t in ('Alpha note', 'gamma', 'beta ALPHA'):
            self.client.post('/notes', json={'title': t, 'content': ''})
        found = self.client.get('/notes/search', params={'q': 'alpha'}).json()
        self.assertEqual([n['title'] for n in found], ['Alpha note', 'beta ALPHA'])
        everything = self.client.get('/notes/search', params={'q': ''}).json()
        self.assertEqual([n['title'] for n in everything], ['Alpha note', 'gamma', 'beta ALPHA'])

    def test_swagger_docs_available(self):
        '''GET /docs returns status 200; GET /openapi.json returns a JSON object whose 'paths' key contains '/notes'.'''
        self.assertEqual(self.client.get('/docs').status_code, 200)
        spec = self.client.get('/openapi.json').json()
        self.assertIn('paths', spec)
        self.assertIn('/notes', spec['paths'])


if __name__ == '__main__':
    unittest.main()
