import unittest

from fastapi.testclient import TestClient

from sinif_oylama_api import create_app


class PollTestBase(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())

    def open_poll(self, options):
        response = self.client.post('/polls', json={'options': options})
        self.assertEqual(response.status_code, 201)
        return response.json()['id']

    def close_poll(self, poll_id):
        response = self.client.post('/polls/' + str(poll_id) + '/close')
        self.assertEqual(response.status_code, 200)

    def vote(self, poll_id, student, option):
        return self.client.post(
            '/polls/' + str(poll_id) + '/votes',
            json={'student': student, 'option': option},
        )

    def results(self, poll_id):
        return self.client.get('/polls/' + str(poll_id) + '/results')


class CreatePollTests(PollTestBase):
    def test_create_poll_returns_201_open_with_options(self):
        'POST /polls with JSON {"options": ["A","B"]} returns 201 with JSON keys id (integer), options ([\'A\',\'B\']) and open (true).'
        response = self.client.post('/polls', json={'options': ['A', 'B']})
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertEqual(body['options'], ['A', 'B'])
        self.assertIs(body['open'], True)
        self.assertIsInstance(body['id'], int)

    def test_create_poll_accepts_three_options(self):
        'POST /polls with JSON {"options": ["A","B","C"]} returns 201 and the JSON key options equals [\'A\',\'B\',\'C\'] unchanged.'
        response = self.client.post('/polls', json={'options': ['A', 'B', 'C']})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['options'], ['A', 'B', 'C'])

    def test_create_poll_with_one_option_refused(self):
        'POST /polls with JSON {"options": ["A"]} (one option, fewer than two) returns 422.'
        response = self.client.post('/polls', json={'options': ['A']})
        self.assertEqual(response.status_code, 422)

    def test_create_poll_with_empty_options_refused(self):
        'POST /polls with JSON {"options": []} (empty list) returns 422.'
        response = self.client.post('/polls', json={'options': []})
        self.assertEqual(response.status_code, 422)

    def test_create_poll_without_options_refused(self):
        'POST /polls with an empty JSON body {} (no options key) returns 422.'
        response = self.client.post('/polls', json={})
        self.assertEqual(response.status_code, 422)


class ClosePollTests(PollTestBase):
    def test_close_poll_returns_closed(self):
        """Acik oylama kapatilinca 200 doner; id ayni kalir ve open false olur."""
        poll_id = self.open_poll(['A', 'B'])
        response = self.client.post('/polls/' + str(poll_id) + '/close')
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body['id'], poll_id)
        self.assertIs(body['open'], False)


class VoteTests(PollTestBase):
    def test_vote_on_open_poll_is_accepted(self):
        'POST /polls/{poll_id}/votes with JSON {"student": "ali", "option": "A"} on an open poll returns 200 with JSON keys poll_id, student (\'ali\') and option (\'A\').'
        poll_id = self.open_poll(['A', 'B'])
        response = self.vote(poll_id, 'ali', 'A')
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body['poll_id'], poll_id)
        self.assertEqual(body['student'], 'ali')
        self.assertEqual(body['option'], 'A')

    def test_each_student_vote_is_counted(self):
        """Iki farkli ogrencinin oylari kapanista ayri ayri sayilir: counts {'A':1,'B':1}."""
        poll_id = self.open_poll(['A', 'B'])
        self.vote(poll_id, 'ali', 'A')
        self.vote(poll_id, 'veli', 'B')
        self.close_poll(poll_id)
        self.assertEqual(self.results(poll_id).json()['counts'], {'A': 1, 'B': 1})

    def test_same_student_changes_vote(self):
        """Ayni student ikinci oy verirse ilk oy degisir: 200 doner ve kapanista counts {'A':0,'B':1}."""
        poll_id = self.open_poll(['A', 'B'])
        self.vote(poll_id, 'ali', 'A')
        response = self.vote(poll_id, 'ali', 'B')
        self.assertEqual(response.status_code, 200)
        self.close_poll(poll_id)
        self.assertEqual(self.results(poll_id).json()['counts'], {'A': 0, 'B': 1})

    def test_changed_vote_keeps_single_vote(self):
        """Oy uc kez degistirilse de tek oy kalir; sonuc JSON'unda 'counts' anahtari her secenegi sayar ve counts['B'] 1 olur, toplam 1."""
        poll_id = self.open_poll(['A', 'B', 'C'])
        self.vote(poll_id, 'ali', 'A')
        self.vote(poll_id, 'ali', 'C')
        self.vote(poll_id, 'ali', 'B')
        self.close_poll(poll_id)
        counts = self.results(poll_id).json()['counts']
        self.assertEqual(sum(counts.values()), 1)
        self.assertEqual(counts['B'], 1)

    def test_vote_for_unknown_option_refused(self):
        """Oylamada olmayan secenek icin oy 422 ile reddedilir."""
        poll_id = self.open_poll(['A', 'B'])
        response = self.vote(poll_id, 'ali', 'Z')
        self.assertEqual(response.status_code, 422)

    def test_refused_option_does_not_change_earlier_vote(self):
        """Gecersiz secenekli oy 422 ile reddedilir ve ogrencinin onceki oyu degismez: counts {'A':1,'B':0}."""
        poll_id = self.open_poll(['A', 'B'])
        self.vote(poll_id, 'ali', 'A')
        response = self.vote(poll_id, 'ali', 'Z')
        self.assertEqual(response.status_code, 422)
        self.close_poll(poll_id)
        self.assertEqual(self.results(poll_id).json()['counts'], {'A': 1, 'B': 0})

    def test_vote_without_student_refused(self):
        """student alani olmayan oy 422 ile reddedilir."""
        poll_id = self.open_poll(['A', 'B'])
        response = self.client.post('/polls/' + str(poll_id) + '/votes', json={'option': 'A'})
        self.assertEqual(response.status_code, 422)

    def test_vote_without_option_refused(self):
        """option alani olmayan oy 422 ile reddedilir."""
        poll_id = self.open_poll(['A', 'B'])
        response = self.client.post('/polls/' + str(poll_id) + '/votes', json={'student': 'ali'})
        self.assertEqual(response.status_code, 422)

    def test_new_vote_on_closed_poll_refused(self):
        """Kapali oylamaya yeni oy verilirse 409 doner."""
        poll_id = self.open_poll(['A', 'B'])
        self.close_poll(poll_id)
        response = self.vote(poll_id, 'ali', 'A')
        self.assertEqual(response.status_code, 409)

    def test_rejected_vote_on_closed_poll_leaves_counts(self):
        """Kapali oylamada reddedilen oy sonuclari degistirmez: counts {'A':1,'B':0}."""
        poll_id = self.open_poll(['A', 'B'])
        self.vote(poll_id, 'ali', 'A')
        self.close_poll(poll_id)
        self.vote(poll_id, 'veli', 'B')
        self.assertEqual(self.results(poll_id).json()['counts'], {'A': 1, 'B': 0})

    def test_vote_change_on_closed_poll_refused(self):
        """Kapandiktan sonra mevcut oy degistirilemez: 409 doner ve counts {'A':1,'B':0} kalir."""
        poll_id = self.open_poll(['A', 'B'])
        self.vote(poll_id, 'ali', 'A')
        self.close_poll(poll_id)
        response = self.vote(poll_id, 'ali', 'B')
        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.results(poll_id).json()['counts'], {'A': 1, 'B': 0})


class ResultsTests(PollTestBase):
    def test_results_of_open_poll_refused_with_409(self):
        """Acik oylamanin sonucu istenirse 409 doner; ogretmen ve ogrenci ayrimi yapilmaz."""
        poll_id = self.open_poll(['A', 'B'])
        self.assertEqual(self.results(poll_id).status_code, 409)

    def test_open_poll_results_hide_counts(self):
        """Acik oylamada 409 cevabinda counts alani bulunmaz."""
        poll_id = self.open_poll(['A', 'B'])
        self.vote(poll_id, 'ali', 'A')
        response = self.results(poll_id)
        self.assertEqual(response.status_code, 409)
        self.assertNotIn('counts', response.json())

    def test_closed_poll_results_count_each_option(self):
        """Kapali oylamada her secenegin oy sayisi counts icinde doner: {'A':2,'B':0,'C':1}."""
        poll_id = self.open_poll(['A', 'B', 'C'])
        self.vote(poll_id, 'ali', 'A')
        self.vote(poll_id, 'veli', 'A')
        self.vote(poll_id, 'ayse', 'C')
        self.close_poll(poll_id)
        response = self.results(poll_id)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['counts'], {'A': 2, 'B': 0, 'C': 1})

    def test_options_without_votes_show_zero(self):
        """Hic oy almayan secenekler sifir sayisiyla counts icinde yer alir: {'A':0,'B':0}."""
        poll_id = self.open_poll(['A', 'B'])
        self.close_poll(poll_id)
        self.assertEqual(self.results(poll_id).json()['counts'], {'A': 0, 'B': 0})

    def test_closed_results_contain_poll_id(self):
        """Kapali oylamanin sonuc cevabindaki id, oylamanin id'sine esittir."""
        poll_id = self.open_poll(['A', 'B'])
        self.close_poll(poll_id)
        self.assertEqual(self.results(poll_id).json()['id'], poll_id)
