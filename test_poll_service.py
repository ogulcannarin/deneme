import unittest
from poll_service import PollService
from poll_api import handle


def svc():
    return PollService()


def body_ok():
    return {'question': 'Q', 'options': ['a', 'b']}


def vote_body(voter='ann', option='a'):
    return {'voter': voter, 'option': option}


def setup_poll(options=('a', 'b')):
    s = svc()
    pid = s.create('Q', list(options))
    return s, pid


def vpath(pid):
    return '/polls/{}/votes'.format(pid)


def cpath(pid):
    return '/polls/{}/close'.format(pid)


def gpath(pid):
    return '/polls/{}'.format(pid)


def opath(pid):
    return '/polls/{}/options'.format(pid)


def ppath(pid):
    return '/polls/{}/percentages'.format(pid)


class ServiceCreateTests(unittest.TestCase):
    def test_first_id_is_1(self):
        '''create ilk anket icin 1 kimligini dondurur.'''
        self.assertEqual(svc().create('Q', ['a', 'b']), 1)

    def test_ids_increment_by_one(self):
        '''create kimlikleri 1, 2, 3 sirasiyla 1 artarak dondurur.'''
        s = svc()
        self.assertEqual(s.create('Q', ['a', 'b']), 1)
        self.assertEqual(s.create('Q', ['a', 'b']), 2)
        self.assertEqual(s.create('Q', ['a', 'b']), 3)

    def test_two_options_accepted(self):
        '''create tam 2 secenekle kabul edilir ve kimlik 1 doner.'''
        self.assertEqual(svc().create('Q', ['a', 'b']), 1)

    def test_one_option_raises(self):
        '''create 1 secenekle ValueError verir.'''
        with self.assertRaises(ValueError):
            svc().create('Q', ['a'])

    def test_no_option_raises(self):
        '''create bos secenek listesiyle ValueError verir.'''
        with self.assertRaises(ValueError):
            svc().create('Q', [])

    def test_empty_question_raises(self):
        '''create bos soru (tam '') ile ValueError verir.'''
        with self.assertRaises(ValueError):
            svc().create('', ['a', 'b'])

    def test_whitespace_question_accepted(self):
        '''create ' ' sorusunu bos saymaz, kimlik 1 doner.'''
        self.assertEqual(svc().create(' ', ['a', 'b']), 1)

    def test_empty_option_raises(self):
        '''create bos secenek ('') ile ValueError verir.'''
        with self.assertRaises(ValueError):
            svc().create('Q', ['a', ''])

    def test_whitespace_option_accepted(self):
        '''create ' ' secenegini bos saymaz, kimlik 1 doner.'''
        self.assertEqual(svc().create('Q', ['a', ' ']), 1)

    def test_duplicate_options_raise(self):
        '''create tekrar eden secenekler icin ValueError verir.'''
        with self.assertRaises(ValueError):
            svc().create('Q', ['a', 'a'])

    def test_case_different_options_accepted(self):
        '''create 'Red' ve 'red' seceneklerini tam metin esitligiyle farkli sayar, kimlik 1 doner.'''
        self.assertEqual(svc().create('Q', ['Red', 'red']), 1)


class ServiceVoteTests(unittest.TestCase):
    def test_vote_counts_one_vote(self):
        '''vote bir oy kaydeder: secilen secenek sonucunda 1 gorunur.'''
        s, pid = setup_poll()
        s.vote(pid, 'ann', 'a')
        self.assertEqual(s.results(pid)['a'], 1)

    def test_votes_accumulate(self):
        '''iki farkli secmen ayni secenege oy verirse sayi 2 olur.'''
        s, pid = setup_poll()
        s.vote(pid, 'ann', 'a')
        s.vote(pid, 'bob', 'a')
        self.assertEqual(s.results(pid)['a'], 2)

    def test_vote_unknown_poll_keyerror(self):
        '''vote olmayan anket kimligi icin KeyError verir.'''
        with self.assertRaises(KeyError):
            svc().vote(999, 'ann', 'a')

    def test_vote_unknown_option_raises(self):
        '''vote ankette olmayan secenek icin ValueError verir.'''
        s, pid = setup_poll()
        with self.assertRaises(ValueError):
            s.vote(pid, 'ann', 'zz')

    def test_vote_empty_voter_raises(self):
        '''vote bos secmen ('') icin ValueError verir.'''
        s, pid = setup_poll()
        with self.assertRaises(ValueError):
            s.vote(pid, '', 'a')

    def test_whitespace_voter_accepted(self):
        '''vote ' ' secmenini bos saymaz, sayi 1 olur.'''
        s, pid = setup_poll()
        s.vote(pid, ' ', 'a')
        self.assertEqual(s.results(pid)['a'], 1)

    def test_same_voter_twice_replaces(self):
        '''acik ankette ayni secmen ikinci kez oy verirse hata olmaz; eski oy silinir, yeni secenek sayilir.'''
        s, pid = setup_poll()
        s.vote(pid, 'ann', 'a')
        s.vote(pid, 'ann', 'b')
        self.assertEqual(s.results(pid), {'a': 0, 'b': 1})

    def test_same_voter_same_option_unchanged(self):
        '''ayni secmen ayni secenege yeniden oy verirse sonuc degismez (a: 1).'''
        s, pid = setup_poll()
        s.vote(pid, 'ann', 'a')
        s.vote(pid, 'ann', 'a')
        self.assertEqual(s.results(pid), {'a': 1, 'b': 0})

    def test_repeat_vote_counted_once(self):
        '''yeniden oy veren secmenin oyu bir kez sayilir: toplam 2, a: 1, b: 1.'''
        s, pid = setup_poll()
        s.vote(pid, 'ann', 'a')
        s.vote(pid, 'bob', 'a')
        s.vote(pid, 'ann', 'b')
        self.assertEqual(s.results(pid), {'a': 1, 'b': 1})

    def test_repeat_unknown_option_keeps_vote(self):
        '''acik ankette yeniden oy icin bilinmeyen secenek ValueError verir ve eski oy degismez.'''
        s, pid = setup_poll()
        s.vote(pid, 'ann', 'a')
        with self.assertRaises(ValueError):
            s.vote(pid, 'ann', 'zz')
        self.assertEqual(s.results(pid), {'a': 1, 'b': 0})

    def test_repeat_closed_poll_keeps_vote(self):
        '''kapali anket icin oy degistirme ValueError verir ve eski oy degismez.'''
        s, pid = setup_poll()
        s.vote(pid, 'ann', 'a')
        s.close(pid)
        with self.assertRaises(ValueError):
            s.vote(pid, 'ann', 'b')
        self.assertEqual(s.results(pid), {'a': 1, 'b': 0})

    def test_same_voter_other_poll_allowed(self):
        '''ayni secmen baska bir ankette oy verebilir.'''
        s = svc()
        p1 = s.create('Q1', ['a', 'b'])
        p2 = s.create('Q2', ['a', 'b'])
        s.vote(p1, 'ann', 'a')
        s.vote(p2, 'ann', 'a')
        self.assertEqual(s.results(p2)['a'], 1)

    def test_vote_closed_poll_raises(self):
        '''kapali ankete oy verilirse ValueError verir.'''
        s, pid = setup_poll()
        s.close(pid)
        with self.assertRaises(ValueError):
            s.vote(pid, 'ann', 'a')


class ServiceCloseTests(unittest.TestCase):
    def test_close_makes_closed(self):
        '''close anketi kapatir: is_open False olur.'''
        s, pid = setup_poll()
        s.close(pid)
        self.assertFalse(s.is_open(pid))

    def test_close_unknown_poll_keyerror(self):
        '''close olmayan anket icin KeyError verir.'''
        with self.assertRaises(KeyError):
            svc().close(999)

    def test_close_twice_no_error(self):
        '''zaten kapali anketi tekrar kapatmak hata vermez.'''
        s, pid = setup_poll()
        s.close(pid)
        s.close(pid)
        self.assertFalse(s.is_open(pid))


class ServiceResultsTests(unittest.TestCase):
    def test_results_zero_for_no_votes(self):
        '''oy almayan secenekler sonuclarda 0 olarak yer alir.'''
        s, pid = setup_poll(('a', 'b', 'c'))
        self.assertEqual(s.results(pid), {'a': 0, 'b': 0, 'c': 0})

    def test_results_counts_votes(self):
        '''sonuclar her secenegin oy sayisini verir.'''
        s, pid = setup_poll()
        s.vote(pid, 'ann', 'a')
        s.vote(pid, 'bob', 'a')
        s.vote(pid, 'cid', 'b')
        self.assertEqual(s.results(pid), {'a': 2, 'b': 1})

    def test_results_unknown_poll_keyerror(self):
        '''results olmayan anket icin KeyError verir.'''
        with self.assertRaises(KeyError):
            svc().results(999)


class ServiceWinnerTests(unittest.TestCase):
    def test_winner_most_votes(self):
        '''winner en cok oy alan secenegi dondurur.'''
        s, pid = setup_poll(('a', 'b', 'c'))
        s.vote(pid, 'ann', 'b')
        s.vote(pid, 'bob', 'b')
        s.vote(pid, 'cid', 'a')
        self.assertEqual(s.winner(pid), 'b')

    def test_winner_none_without_votes(self):
        '''hic oy yoksa winner None doner.'''
        s, pid = setup_poll()
        self.assertIsNone(s.winner(pid))

    def test_winner_tie_none(self):
        '''en yuksek oyda esitlik varsa winner None doner.'''
        s, pid = setup_poll(('a', 'b', 'c'))
        s.vote(pid, 'ann', 'a')
        s.vote(pid, 'bob', 'b')
        s.vote(pid, 'cid', 'c')
        s.vote(pid, 'dan', 'c')
        s.vote(pid, 'eve', 'a')
        self.assertIsNone(s.winner(pid))

    def test_winner_unknown_poll_keyerror(self):
        '''winner olmayan anket icin KeyError verir.'''
        with self.assertRaises(KeyError):
            svc().winner(999)


class ServiceIsOpenTests(unittest.TestCase):
    def test_is_open_true_for_new_poll(self):
        '''yeni anket aciktir: is_open True.'''
        s, pid = setup_poll()
        self.assertIs(s.is_open(pid), True)

    def test_is_open_false_after_close(self):
        '''kapatildiktan sonra is_open False.'''
        s, pid = setup_poll()
        s.close(pid)
        self.assertIs(s.is_open(pid), False)

    def test_is_open_unknown_poll_keyerror(self):
        '''is_open olmayan anket icin KeyError verir.'''
        with self.assertRaises(KeyError):
            svc().is_open(999)


class ApiCreateTests(unittest.TestCase):
    def _bad(self, body):
        status, out = handle(svc(), 'POST', '/polls', body)
        self.assertEqual(status, 400)

    def test_create_returns_201_id(self):
        '''POST /polls gecerli veriyle (201, {'id': 1}) dondurur.'''
        self.assertEqual(handle(svc(), 'POST', '/polls', body_ok()), (201, {'id': 1}))

    def test_create_second_id_2(self):
        '''ikinci POST /polls (201, {'id': 2}) dondurur.'''
        s = svc()
        handle(s, 'POST', '/polls', body_ok())
        self.assertEqual(handle(s, 'POST', '/polls', body_ok()), (201, {'id': 2}))

    def test_create_missing_question_400(self):
        '''question alani eksikse 400.'''
        self._bad({'options': ['a', 'b']})

    def test_create_missing_options_400(self):
        '''options alani eksikse 400.'''
        self._bad({'question': 'Q'})

    def test_create_one_option_400(self):
        '''1 secenekli anket 400 ile reddedilir.'''
        self._bad({'question': 'Q', 'options': ['a']})

    def test_create_empty_question_400(self):
        '''bos soru ('') 400 ile reddedilir.'''
        self._bad({'question': '', 'options': ['a', 'b']})

    def test_create_empty_option_400(self):
        '''bos secenek ('') 400 ile reddedilir.'''
        self._bad({'question': 'Q', 'options': ['a', '']})

    def test_create_duplicate_option_400(self):
        '''tekrar eden secenek 400 ile reddedilir.'''
        self._bad({'question': 'Q', 'options': ['a', 'a']})

    def test_create_wrong_question_type_400(self):
        '''soru metin degilse (sayi) 400 doner.'''
        self._bad({'question': 5, 'options': ['a', 'b']})

    def test_create_options_string_400(self):
        '''options liste degil metin ise 400 doner.'''
        self._bad({'question': 'Q', 'options': 'ab'})

    def test_create_non_dict_body_400(self):
        '''govde sozluk degilse (None veya liste) 400 doner.'''
        self._bad(None)
        self._bad(['Q'])

    def test_create_whitespace_question_201(self):
        '''soru ' ' bos sayilmaz, 201 doner.'''
        status, out = handle(svc(), 'POST', '/polls', {'question': ' ', 'options': ['a', 'b']})
        self.assertEqual(status, 201)


class ApiVoteTests(unittest.TestCase):
    def test_vote_returns_201_results(self):
        '''oy basariliysa (201, {'results': ...}) doner.'''
        s, pid = setup_poll()
        self.assertEqual(handle(s, 'POST', vpath(pid), vote_body('ann', 'a')), (201, {'results': {'a': 1, 'b': 0}}))

    def test_vote_change_returns_200_results(self):
        '''ayni secmen farkli secenek secerse (200, {'results': ...}) doner ve oy degisir.'''
        s, pid = setup_poll()
        handle(s, 'POST', vpath(pid), vote_body('ann', 'a'))
        self.assertEqual(handle(s, 'POST', vpath(pid), vote_body('ann', 'b')), (200, {'results': {'a': 0, 'b': 1}}))

    def test_vote_second_voter_201(self):
        '''farkli bir secmenin ilk oyu 201 doner.'''
        s, pid = setup_poll()
        handle(s, 'POST', vpath(pid), vote_body('ann', 'a'))
        status, out = handle(s, 'POST', vpath(pid), vote_body('bob', 'b'))
        self.assertEqual(status, 201)

    def test_vote_missing_poll_404(self):
        '''olmayan ankete oy 404 doner.'''
        status, out = handle(svc(), 'POST', vpath(99), vote_body())
        self.assertEqual(status, 404)

    def test_vote_missing_poll_before_invalid_option(self):
        '''anket yoksa, secenek de gecersiz olsa bile 404 doner (once anket kontrolu).'''
        status, out = handle(svc(), 'POST', vpath(99), {'voter': '', 'option': 'zz'})
        self.assertEqual(status, 404)

    def test_vote_invalid_option_409(self):
        '''ankette olmayan secenek icin 409 doner.'''
        s, pid = setup_poll()
        status, out = handle(s, 'POST', vpath(pid), vote_body('ann', 'zz'))
        self.assertEqual(status, 409)

    def test_vote_change_invalid_option_409_keeps_vote(self):
        '''yeniden oy icin gecersiz secenek 409 doner ve eski oy korunur.'''
        s, pid = setup_poll()
        handle(s, 'POST', vpath(pid), vote_body('ann', 'a'))
        status, out = handle(s, 'POST', vpath(pid), vote_body('ann', 'zz'))
        self.assertEqual(status, 409)
        self.assertEqual(s.results(pid), {'a': 1, 'b': 0})

    def test_vote_empty_voter_409(self):
        '''bos secmen ('') icin 409 doner.'''
        s, pid = setup_poll()
        status, out = handle(s, 'POST', vpath(pid), vote_body('', 'a'))
        self.assertEqual(status, 409)

    def test_vote_change_closed_409(self):
        '''kapali ankette oy degistirme 409 doner.'''
        s, pid = setup_poll()
        handle(s, 'POST', vpath(pid), vote_body('ann', 'a'))
        s.close(pid)
        status, out = handle(s, 'POST', vpath(pid), vote_body('ann', 'b'))
        self.assertEqual(status, 409)

    def test_vote_closed_409(self):
        '''kapali ankete oy 409 doner.'''
        s, pid = setup_poll()
        s.close(pid)
        status, out = handle(s, 'POST', vpath(pid), vote_body('ann', 'a'))
        self.assertEqual(status, 409)

    def test_vote_missing_voter_field_409(self):
        '''voter alani eksikse 409 doner.'''
        s, pid = setup_poll()
        status, out = handle(s, 'POST', vpath(pid), {'option': 'a'})
        self.assertEqual(status, 409)

    def test_vote_missing_option_field_409(self):
        '''option alani eksikse 409 doner.'''
        s, pid = setup_poll()
        status, out = handle(s, 'POST', vpath(pid), {'voter': 'ann'})
        self.assertEqual(status, 409)

    def test_vote_wrong_type_409(self):
        '''voter metin degilse (sayi) 409 doner.'''
        s, pid = setup_poll()
        status, out = handle(s, 'POST', vpath(pid), {'voter': 5, 'option': 'a'})
        self.assertEqual(status, 409)

    def test_vote_body_none_409(self):
        '''govde yoksa (None) alanlar eksik sayilir: 409 doner.'''
        s, pid = setup_poll()
        status, out = handle(s, 'POST', vpath(pid))
        self.assertEqual(status, 409)

    def test_vote_whitespace_voter_201(self):
        '''voter ' ' bos sayilmaz, oy 201 ile kabul edilir.'''
        s, pid = setup_poll()
        status, out = handle(s, 'POST', vpath(pid), vote_body(' ', 'a'))
        self.assertEqual(status, 201)


class ApiCloseTests(unittest.TestCase):
    def test_close_returns_winner(self):
        '''close (200, {'winner': secenek}) doner.'''
        s, pid = setup_poll()
        handle(s, 'POST', vpath(pid), vote_body('ann', 'a'))
        self.assertEqual(handle(s, 'POST', cpath(pid)), (200, {'winner': 'a'}))

    def test_close_no_votes_winner_none(self):
        '''oy yokken close (200, {'winner': None}) doner.'''
        s, pid = setup_poll()
        self.assertEqual(handle(s, 'POST', cpath(pid)), (200, {'winner': None}))

    def test_close_missing_404(self):
        '''olmayan anketi kapatma 404 doner.'''
        status, out = handle(svc(), 'POST', cpath(99))
        self.assertEqual(status, 404)

    def test_close_twice_200(self):
        '''kapali anketi tekrar kapatma 200 doner.'''
        s, pid = setup_poll()
        handle(s, 'POST', cpath(pid))
        status, out = handle(s, 'POST', cpath(pid))
        self.assertEqual(status, 200)


class ApiGetTests(unittest.TestCase):
    def test_get_returns_fields(self):
        '''GET anket (200, {'question', 'open', 'results'}) doner.'''
        s = svc()
        pid = s.create('Why?', ['a', 'b'])
        handle(s, 'POST', vpath(pid), vote_body('ann', 'a'))
        self.assertEqual(handle(s, 'GET', gpath(pid)),
                         (200, {'question': 'Why?', 'open': True, 'results': {'a': 1, 'b': 0}}))

    def test_get_open_false_after_close(self):
        '''kapatilan anket icin GET open alanini False yapar.'''
        s, pid = setup_poll()
        handle(s, 'POST', cpath(pid))
        status, out = handle(s, 'GET', gpath(pid))
        self.assertIs(out['open'], False)

    def test_get_missing_404(self):
        '''olmayan anket icin GET 404 doner.'''
        status, out = handle(svc(), 'GET', gpath(99))
        self.assertEqual(status, 404)


class ApiRouteTests(unittest.TestCase):
    def test_non_numeric_id_404(self):
        '''sayi olmayan <id> icin her yol 404 doner.'''
        s, pid = setup_poll()
        self.assertEqual(handle(s, 'GET', '/polls/abc')[0], 404)
        self.assertEqual(handle(s, 'POST', '/polls/abc/votes', vote_body())[0], 404)
        self.assertEqual(handle(s, 'POST', '/polls/abc/close')[0], 404)

    def test_unknown_path_404(self):
        '''tanimsiz yollar 404 doner.'''
        s, pid = setup_poll()
        self.assertEqual(handle(s, 'GET', '/other')[0], 404)
        self.assertEqual(handle(s, 'GET', '/polls/{}/unknown'.format(pid))[0], 404)
        self.assertEqual(handle(s, 'POST', '/polls/{}/unknown'.format(pid))[0], 404)

    def test_wrong_method_404(self):
        '''desteklenmeyen yontemler 404 doner.'''
        s, pid = setup_poll()
        self.assertEqual(handle(s, 'DELETE', '/polls')[0], 404)
        self.assertEqual(handle(s, 'GET', '/polls')[0], 404)
        self.assertEqual(handle(s, 'PUT', gpath(pid))[0], 404)
        self.assertEqual(handle(s, 'DELETE', gpath(pid))[0], 404)

    def test_get_votes_path_404(self):
        '''GET /polls/<id>/votes desteklenmez, 404 doner.'''
        s, pid = setup_poll()
        self.assertEqual(handle(s, 'GET', vpath(pid))[0], 404)

    def test_error_body_form(self):
        '''her hata yanitinin govdesi tam olarak {'error': metin} bicimindedir.'''
        s, pid = setup_poll()
        outputs = [
            handle(s, 'GET', gpath(99)),
            handle(s, 'POST', '/polls', None),
            handle(s, 'POST', vpath(pid), vote_body('ann', 'zz')),
            handle(s, 'DELETE', '/polls'),
        ]
        for status, out in outputs:
            self.assertIsInstance(status, int)
            self.assertEqual(set(out.keys()), {'error'})
            self.assertIsInstance(out['error'], str)


class ServiceOptionTests(unittest.TestCase):
    def test_options_insertion_order(self):
        '''options anketin seceneklerini eklenme sirasiyla metin listesi olarak dondurur.'''
        s, pid = setup_poll(('b', 'a'))
        self.assertEqual(s.options(pid), ['b', 'a'])

    def test_options_returns_copy(self):
        '''options'in dondurdugu listeyi degistirmek anketi etkilemez.'''
        s, pid = setup_poll()
        lst = s.options(pid)
        lst.append('zz')
        self.assertEqual(s.options(pid), ['a', 'b'])

    def test_add_option_appends_and_returns_list(self):
        '''add_option seceneği sona ekler ve güncel secenek listesini dondurur.'''
        s, pid = setup_poll()
        self.assertEqual(s.add_option(pid, 'c'), ['a', 'b', 'c'])
        self.assertEqual(s.options(pid), ['a', 'b', 'c'])

    def test_add_option_unknown_poll_keyerror(self):
        '''add_option olmayan anket icin KeyError verir.'''
        with self.assertRaises(KeyError):
            svc().add_option(999, 'c')

    def test_add_option_empty_raises(self):
        '''add_option bos secenek ('') icin ValueError verir.'''
        s, pid = setup_poll()
        with self.assertRaises(ValueError):
            s.add_option(pid, '')

    def test_add_option_non_string_raises(self):
        '''add_option metin olmayan secenek icin ValueError verir.'''
        s, pid = setup_poll()
        with self.assertRaises(ValueError):
            s.add_option(pid, 5)
        with self.assertRaises(ValueError):
            s.add_option(pid, None)

    def test_add_option_whitespace_accepted(self):
        '''add_option ' ' secenegini bos saymaz ve ekler.'''
        s, pid = setup_poll()
        self.assertEqual(s.add_option(pid, ' '), ['a', 'b', ' '])

    def test_add_option_duplicate_raises(self):
        '''add_option ankette zaten olan secenek (tam metin esit) icin ValueError verir.'''
        s, pid = setup_poll()
        with self.assertRaises(ValueError):
            s.add_option(pid, 'a')
        self.assertEqual(s.options(pid), ['a', 'b'])

    def test_add_option_case_different_accepted(self):
        '''add_option 'A' secenegini 'a' ile farkli sayar ve ekler.'''
        s, pid = setup_poll()
        self.assertEqual(s.add_option(pid, 'A'), ['a', 'b', 'A'])

    def test_add_option_closed_raises_and_keeps_options(self):
        '''kapali ankete add_option ValueError verir ve secenekler degismez.'''
        s, pid = setup_poll()
        s.close(pid)
        with self.assertRaises(ValueError):
            s.add_option(pid, 'c')
        self.assertEqual(s.options(pid), ['a', 'b'])

    def test_added_option_zero_in_results(self):
        '''eklenen secenek sonuclarda 0 oyla gorunur.'''
        s, pid = setup_poll()
        s.add_option(pid, 'c')
        self.assertEqual(s.results(pid), {'a': 0, 'b': 0, 'c': 0})

    def test_added_option_can_be_voted(self):
        '''eklenen secenege oy verilebilir ve sayisi 1 olur.'''
        s, pid = setup_poll()
        s.add_option(pid, 'c')
        s.vote(pid, 'ann', 'c')
        self.assertEqual(s.results(pid)['c'], 1)

    def test_percentages_rounding(self):
        '''percentages oy x 100 / toplam oy degerini round(..., 1) ile verir: 2 ve 1 oy icin 66.7 ve 33.3.'''
        s, pid = setup_poll()
        s.vote(pid, 'ann', 'a')
        s.vote(pid, 'bob', 'a')
        s.vote(pid, 'cid', 'b')
        self.assertEqual(s.percentages(pid), {'a': 66.7, 'b': 33.3})

    def test_percentages_rounding_one_sixth(self):
        '''percentages 1 oy / 6 toplam icin 16.7, 5 oy / 6 toplam icin 83.3 verir.'''
        s, pid = setup_poll()
        s.vote(pid, 'x', 'a')
        for i in range(5):
            s.vote(pid, 'v' + str(i), 'b')
        self.assertEqual(s.percentages(pid), {'a': 16.7, 'b': 83.3})

    def test_percentages_zero_without_votes(self):
        '''oy yokken percentages her secenek icin 0.0 verir.'''
        s, pid = setup_poll()
        self.assertEqual(s.percentages(pid), {'a': 0.0, 'b': 0.0})

    def test_percentages_includes_new_option(self):
        '''percentages eklenen secenegi 0.0 ile icerir.'''
        s, pid = setup_poll()
        s.add_option(pid, 'c')
        s.vote(pid, 'ann', 'a')
        self.assertEqual(s.percentages(pid), {'a': 100.0, 'b': 0.0, 'c': 0.0})

    def test_percentages_unknown_poll_keyerror(self):
        '''percentages olmayan anket icin KeyError verir.'''
        with self.assertRaises(KeyError):
            svc().percentages(999)


class ApiOptionTests(unittest.TestCase):
    def test_add_option_returns_201_options(self):
        '''POST options gecerli secenekle (201, {'options': guncel liste}) doner.'''
        s, pid = setup_poll()
        self.assertEqual(handle(s, 'POST', opath(pid), {'option': 'c'}), (201, {'options': ['a', 'b', 'c']}))

    def test_add_option_unknown_poll_404(self):
        '''POST options olmayan anket icin 404 doner.'''
        status, out = handle(svc(), 'POST', opath(99), {'option': 'c'})
        self.assertEqual(status, 404)

    def test_add_option_unknown_poll_before_bad_body(self):
        '''anket yoksa govde gecersiz olsa bile 404 doner (once anket kontrolu).'''
        status, out = handle(svc(), 'POST', opath(99), None)
        self.assertEqual(status, 404)

    def test_add_option_bad_body_400(self):
        '''govde sozluk degilse, option yoksa, bos, metin degilse veya zaten varsa 400 doner.'''
        s, pid = setup_poll()
        bodies = [None, ['c'], {}, {'option': ''}, {'option': 5}, {'option': 'a'}]
        for body in bodies:
            status, out = handle(s, 'POST', opath(pid), body)
            self.assertEqual(status, 400)
        self.assertEqual(s.options(pid), ['a', 'b'])

    def test_add_option_space_accepted_201(self):
        '''option ' ' bos sayilmaz, 201 doner.'''
        s, pid = setup_poll()
        status, out = handle(s, 'POST', opath(pid), {'option': ' '})
        self.assertEqual(status, 201)

    def test_add_option_closed_409(self):
        '''kapali ankete yeni secenek 409 doner.'''
        s, pid = setup_poll()
        s.close(pid)
        status, out = handle(s, 'POST', opath(pid), {'option': 'c'})
        self.assertEqual(status, 409)
        self.assertEqual(s.options(pid), ['a', 'b'])

    def test_add_option_duplicate_closed_400(self):
        '''kapali ankette zaten var olan secenek icin 400 doner (400 kontrolu 409'dan once).'''
        s, pid = setup_poll()
        s.close(pid)
        status, out = handle(s, 'POST', opath(pid), {'option': 'a'})
        self.assertEqual(status, 400)

    def test_add_option_error_body_form(self):
        '''yeni yollarin hata govdesi {'error': metin} bicimindedir.'''
        s, pid = setup_poll()
        s.close(pid)
        outputs = [
            handle(s, 'POST', opath(99), {'option': 'c'}),
            handle(s, 'POST', opath(pid), {'option': 'a'}),
            handle(s, 'POST', opath(pid), {'option': 'c'}),
            handle(s, 'GET', ppath(99)),
        ]
        for status, out in outputs:
            self.assertIn(status, (400, 404, 409))
            self.assertEqual(set(out.keys()), {'error'})
            self.assertIsInstance(out['error'], str)

    def test_added_option_votable_via_api(self):
        '''API ile eklenen secenege POST votes ile oy verilebilir (201).'''
        s, pid = setup_poll()
        handle(s, 'POST', opath(pid), {'option': 'c'})
        status, out = handle(s, 'POST', vpath(pid), vote_body('ann', 'c'))
        self.assertEqual((status, out), (201, {'results': {'a': 0, 'b': 0, 'c': 1}}))

    def test_percentages_returns_200(self):
        '''GET percentages (200, {'percentages': {...}}) doner.'''
        s, pid = setup_poll()
        handle(s, 'POST', vpath(pid), vote_body('ann', 'a'))
        self.assertEqual(handle(s, 'GET', ppath(pid)), (200, {'percentages': {'a': 100.0, 'b': 0.0}}))

    def test_percentages_zero_votes_api(self):
        '''oy yokken GET percentages tum secenekleri 0.0 gosterir.'''
        s, pid = setup_poll()
        self.assertEqual(handle(s, 'GET', ppath(pid)), (200, {'percentages': {'a': 0.0, 'b': 0.0}}))

    def test_percentages_unknown_poll_404(self):
        '''olmayan anket icin GET percentages 404 doner.'''
        status, out = handle(svc(), 'GET', ppath(99))
        self.assertEqual(status, 404)

    def test_new_routes_wrong_method_404(self):
        '''GET options ve POST percentages desteklenmez, 404 doner.'''
        s, pid = setup_poll()
        self.assertEqual(handle(s, 'GET', opath(pid))[0], 404)
        self.assertEqual(handle(s, 'POST', ppath(pid), {})[0], 404)

    def test_new_routes_non_numeric_id_404(self):
        '''sayi olmayan <id> icin yeni yollar 404 doner.'''
        s, pid = setup_poll()
        self.assertEqual(handle(s, 'POST', '/polls/abc/options', {'option': 'c'})[0], 404)
        self.assertEqual(handle(s, 'GET', '/polls/abc/percentages')[0], 404)


if __name__ == '__main__':
    unittest.main()
