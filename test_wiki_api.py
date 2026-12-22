import unittest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from wiki_api import create_app, app as module_app


def put(client, slug, title, body=''):
    return client.put('/pages/' + slug, json={'title': title, 'body': body})


class FactoryTests(unittest.TestCase):
    def test_create_app_returns_fastapi(self):
        'create_app() returns a FastAPI application instance.'
        self.assertIsInstance(create_app(), FastAPI)

    def test_each_call_gives_empty_independent_storage(self):
        'Each create_app() call gives an app with no pages; a page put into one app is not visible in another app.'
        first = TestClient(create_app())
        second = TestClient(create_app())
        self.assertEqual(second.get('/pages').json(), [])
        self.assertEqual(put(first, 'kurulum', 'Kurulum').status_code, 201)
        self.assertEqual(second.get('/pages').json(), [])
        self.assertEqual(first.get('/pages').json()[0]['slug'], 'kurulum')

    def test_module_app_is_fastapi_serving_pages(self):
        'Module-level app is a FastAPI instance whose GET /pages answers 200 with a list.'
        self.assertIsInstance(module_app, FastAPI)
        response = TestClient(module_app).get('/pages')
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)


class SlugTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())

    def test_valid_slugs_are_accepted(self):
        'Slugs of lowercase letter or digit groups joined by single hyphens (kurulum, api-rehberi-2, a, 0) give 201 on PUT.'
        for slug in ['kurulum', 'api-rehberi-2', 'a', '0', 'a1-b2']:
            with self.subTest(slug=slug):
                self.assertEqual(put(self.client, slug, 'T').status_code, 201)

    def test_slug_of_exactly_50_characters_is_accepted(self):
        'A slug of exactly 50 characters is accepted by PUT with 201.'
        self.assertEqual(put(self.client, 'a' * 50, 'T').status_code, 201)

    def test_slug_longer_than_50_is_rejected(self):
        'A slug of 51 characters gets 422 from PUT.'
        self.assertEqual(put(self.client, 'a' * 51, 'T').status_code, 422)

    def test_invalid_slugs_are_rejected_by_put(self):
        'Slugs with uppercase, double hyphen, leading hyphen, trailing hyphen or underscore get 422 from PUT.'
        for slug in ['Api', 'a--b', '-a', 'a-', 'a_b']:
            with self.subTest(slug=slug):
                self.assertEqual(put(self.client, slug, 'T').status_code, 422)

    def test_invalid_slug_on_get_is_page_not_found(self):
        'GET /pages/Api (slug with uppercase, invalid) returns 404 with JSON exactly {"detail": "page not found"}.'
        response = self.client.get('/pages/Api')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {'detail': 'page not found'})

    def test_invalid_slug_on_delete_is_page_not_found(self):
        'DELETE /pages/a_b (invalid slug containing underscore) returns 404 with JSON exactly {"detail": "page not found"}.'
        response = self.client.delete('/pages/a_b')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {'detail': 'page not found'})

    def test_invalid_slug_on_revert_is_page_not_found(self):
        'POST /pages/Api/revert/1 (invalid slug) returns 404 with JSON exactly {"detail": "page not found"}, checked before the revision number.'
        response = self.client.post('/pages/Api/revert/1')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {'detail': 'page not found'})


class PutTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())

    def test_create_returns_201_with_exact_fields(self):
        'PUT on a missing page creates it with 201 and exactly the fields slug, title, body, revision; the revision is 1.'
        response = put(self.client, 'kurulum', 'Kurulum', 'adim')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {'slug': 'kurulum', 'title': 'Kurulum', 'body': 'adim', 'revision': 1})

    def test_existing_page_gets_new_revision_with_200(self):
        'PUT on an existing page with a changed title adds revision 2 and responds 200 with the new current page.'
        put(self.client, 'kurulum', 'Kurulum', 'a')
        response = put(self.client, 'kurulum', 'Kurulum 2', 'a')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'slug': 'kurulum', 'title': 'Kurulum 2', 'body': 'a', 'revision': 2})

    def test_body_only_change_adds_revision(self):
        'PUT that changes only the body adds a new revision, so the response has revision 2.'
        put(self.client, 'p', 'T', 'a')
        response = put(self.client, 'p', 'T', 'b')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['revision'], 2)

    def test_unchanged_put_keeps_revision(self):
        'PUT /pages/p with the same title and body as the current revision returns 200 with the same revision; GET /pages/p/revisions then returns a list of {"revision", "title"} with only one item.'
        put(self.client, 'p', 'T', 'b')
        response = put(self.client, 'p', 'T', 'b')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['revision'], 1)
        self.assertEqual(len(self.client.get('/pages/p/revisions').json()), 1)

    def test_revision_numbers_increase_by_one(self):
        'Three distinct PUTs on one page give revision numbers 1, 2 and 3.'
        revs = [put(self.client, 'p', 'T' + str(i), 'b').json()['revision'] for i in range(3)]
        self.assertEqual(revs, [1, 2, 3])

    def test_title_length_limits(self):
        'Titles of 1 and 200 characters are accepted with 201; an empty title and a 201-character title give 422.'
        self.assertEqual(put(self.client, 'a', 'x').status_code, 201)
        self.assertEqual(put(self.client, 'b', 'x' * 200).status_code, 201)
        self.assertEqual(put(self.client, 'c', '').status_code, 422)
        self.assertEqual(put(self.client, 'd', 'x' * 201).status_code, 422)

    def test_empty_body_is_accepted(self):
        'A body that is the empty string is accepted: PUT gives 201.'
        self.assertEqual(put(self.client, 'p', 'T', '').status_code, 201)

    def test_missing_body_is_422(self):
        'PUT /pages/p with JSON {"title": "T"} and no "body" key returns 422.'
        response = self.client.put('/pages/p', json={'title': 'T'})
        self.assertEqual(response.status_code, 422)

    def test_missing_title_is_422(self):
        'PUT /pages/p with JSON {"body": "b"} and no "title" key returns 422.'
        response = self.client.put('/pages/p', json={'body': 'b'})
        self.assertEqual(response.status_code, 422)

    def test_non_text_body_is_422(self):
        'PUT /pages/p with JSON {"title": "T", "body": 5} (body is a number, not text) returns 422.'
        response = self.client.put('/pages/p', json={'title': 'T', 'body': 5})
        self.assertEqual(response.status_code, 422)


class ReadTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())

    def test_get_returns_current_page(self):
        'After two PUTs to /pages/p, GET /pages/p returns 200 with JSON keys exactly "slug", "title", "body", "revision", showing the latest title, body and revision.'
        put(self.client, 'p', 'T1', 'b1')
        put(self.client, 'p', 'T2', 'b2')
        response = self.client.get('/pages/p')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'slug': 'p', 'title': 'T2', 'body': 'b2', 'revision': 2})

    def test_get_missing_page_is_404(self):
        'GET /pages/nope for a nonexistent page returns 404 with JSON exactly {"detail": "page not found"}.'
        response = self.client.get('/pages/nope')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {'detail': 'page not found'})

    def test_pages_list_sorted_by_slug(self):
        'GET /pages gives 200 with {slug, title, revision} for every page, sorted by slug.'
        put(self.client, 'b-page', 'Bee')
        put(self.client, 'a-page', 'Ay')
        put(self.client, 'a-page', 'Ay2')
        put(self.client, 'c', 'Cee')
        response = self.client.get('/pages')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [
            {'slug': 'a-page', 'title': 'Ay2', 'revision': 2},
            {'slug': 'b-page', 'title': 'Bee', 'revision': 1},
            {'slug': 'c', 'title': 'Cee', 'revision': 1}])

    def test_pages_list_empty(self):
        'GET /pages on an app with no pages gives 200 with an empty list.'
        response = self.client.get('/pages')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])


class RevisionTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())
        put(self.client, 'p', 'T1', 'b1')
        put(self.client, 'p', 'T2', 'b2')
        put(self.client, 'p', 'T3', 'b3')

    def test_revisions_list_oldest_first(self):
        'GET /pages/p/revisions returns 200 with a list of objects with keys "revision" and "title", one per revision, ordered oldest first.'
        response = self.client.get('/pages/p/revisions')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [
            {'revision': 1, 'title': 'T1'},
            {'revision': 2, 'title': 'T2'},
            {'revision': 3, 'title': 'T3'}])

    def test_revision_detail(self):
        'GET /pages/p/revisions/1 returns 200 with JSON keys exactly "slug", "title", "body", "revision", holding the content of revision 1.'
        response = self.client.get('/pages/p/revisions/1')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'slug': 'p', 'title': 'T1', 'body': 'b1', 'revision': 1})

    def test_missing_revision_is_404(self):
        'GET revisions/4 and revisions/0 on a page with 3 revisions give 404 with detail revision not found.'
        for n in [4, 0]:
            with self.subTest(n=n):
                response = self.client.get('/pages/p/revisions/' + str(n))
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json(), {'detail': 'revision not found'})

    def test_revisions_of_missing_page_is_404(self):
        'GET revisions and GET revisions/1 of a missing page give 404 with detail page not found.'
        for path in ['/pages/nope/revisions', '/pages/nope/revisions/1']:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json(), {'detail': 'page not found'})


class RevertTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())
        put(self.client, 'p', 'T1', 'b1')
        put(self.client, 'p', 'T2', 'b2')
        put(self.client, 'p', 'T3', 'b3')

    def test_revert_adds_new_revision_keeping_history(self):
        'POST revert/1 adds revision 4 with revision 1 title and body, keeps all older revisions, and responds 200 with the current page.'
        response = self.client.post('/pages/p/revert/1')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'slug': 'p', 'title': 'T1', 'body': 'b1', 'revision': 4})
        revisions = self.client.get('/pages/p/revisions').json()
        self.assertEqual(revisions, [
            {'revision': 1, 'title': 'T1'},
            {'revision': 2, 'title': 'T2'},
            {'revision': 3, 'title': 'T3'},
            {'revision': 4, 'title': 'T1'}])

    def test_revert_to_identical_content_adds_nothing(self):
        'Reverting to a revision whose title and body equal the current ones responds 200 with the same revision and adds no revision.'
        put(self.client, 'q', 'X', 'y')
        response = self.client.post('/pages/q/revert/1')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['revision'], 1)
        self.assertEqual(len(self.client.get('/pages/q/revisions').json()), 1)

    def test_revert_missing_revision_is_404(self):
        'POST revert/9 and revert/0 on an existing page give 404 with detail revision not found.'
        for n in [9, 0]:
            with self.subTest(n=n):
                response = self.client.post('/pages/p/revert/' + str(n))
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json(), {'detail': 'revision not found'})

    def test_revert_missing_page_is_404(self):
        'POST revert/1 on a missing page gives 404 with detail page not found.'
        response = self.client.post('/pages/nope/revert/1')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {'detail': 'page not found'})

    def test_revert_missing_page_with_missing_revision_says_page_not_found(self):
        'When the page does not exist and revision 7 does not either, revert gives 404 with detail page not found, because the page check comes first.'
        response = self.client.post('/pages/nope/revert/7')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {'detail': 'page not found'})


class DeleteTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())
        put(self.client, 'p', 'T1', 'b1')
        put(self.client, 'p', 'T2', 'b2')

    def test_delete_returns_204_without_body(self):
        'DELETE of an existing page gives 204 with an empty body.'
        response = self.client.delete('/pages/p')
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b'')

    def test_delete_removes_page_and_history(self):
        'After DELETE the page, its revisions and its revision details give 404 page not found and leave the list empty; a new PUT starts at revision 1 with one revision.'
        self.client.delete('/pages/p')
        self.assertEqual(self.client.get('/pages/p').status_code, 404)
        self.assertEqual(self.client.get('/pages/p/revisions').status_code, 404)
        response = self.client.get('/pages/p/revisions/1')
        self.assertEqual(response.json(), {'detail': 'page not found'})
        self.assertEqual(self.client.get('/pages').json(), [])
        created = put(self.client, 'p', 'New', 'n')
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.json()['revision'], 1)
        self.assertEqual(self.client.get('/pages/p/revisions').json(), [{'revision': 1, 'title': 'New'}])

    def test_delete_missing_page_is_404(self):
        'DELETE of a missing page gives 404 with detail page not found.'
        response = self.client.delete('/pages/nope')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {'detail': 'page not found'})


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())
        put(self.client, 'zeta', 'Notes', 'Plain text about KURULUM steps')
        put(self.client, 'alpha', 'Kurulum rehberi', 'other')
        put(self.client, 'mid', 'Other', 'nothing here')

    def test_search_matches_title_or_body_ignoring_case(self):
        'GET /search?q=kurulum returns 200 with {slug, title} for pages whose current title or body contains q in any case, sorted by slug.'
        response = self.client.get('/search', params={'q': 'kurulum'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [
            {'slug': 'alpha', 'title': 'Kurulum rehberi'},
            {'slug': 'zeta', 'title': 'Notes'}])

    def test_search_uses_current_revision_only(self):
        'A term found only in an old revision of a page does not match that page.'
        put(self.client, 'old', 'T', 'secretword')
        put(self.client, 'old', 'T', 'changed')
        response = self.client.get('/search', params={'q': 'secretword'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_search_q_minimum_two_characters(self):
        'q of 2 characters is accepted with 200; q of 1 character gives 422.'
        self.assertEqual(self.client.get('/search', params={'q': 'ku'}).status_code, 200)
        self.assertEqual(self.client.get('/search', params={'q': 'k'}).status_code, 422)

    def test_search_empty_or_missing_q_is_422(self):
        'GET /search with an empty q or without q gives 422.'
        self.assertEqual(self.client.get('/search', params={'q': ''}).status_code, 422)
        self.assertEqual(self.client.get('/search').status_code, 422)

    def test_search_counts_spaces_in_q(self):
        'q is counted as sent: the 2-character q of a space and k is accepted and matched literally; a single space gives 422.'
        response = self.client.get('/search', params={'q': ' k'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [{'slug': 'zeta', 'title': 'Notes'}])
        self.assertEqual(self.client.get('/search', params={'q': ' '}).status_code, 422)

    def test_search_no_match_is_empty_list(self):
        'GET /search with a q that matches no current title or body gives 200 with an empty list.'
        response = self.client.get('/search', params={'q': 'zzz'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])


if __name__ == '__main__':
    unittest.main()
