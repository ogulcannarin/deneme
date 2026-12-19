import dataclasses
import unittest

from flight_legs import Leg, clock
from flight_board import Board
from trip_search import find_trip, describe

NL = chr(10)


def leg(number, origin, dest, depart, arrive):
    return Leg(number, origin, dest, depart, arrive)


def board_with(*legs):
    board = Board()
    for item in legs:
        board.add(item)
    return board


class TestLeg(unittest.TestCase):
    def test_leg_fields_in_order(self):
        '''Leg alanları sırasıyla number, origin, dest, depart, arrive olur ve verilen değerleri saklar.'''
        names = [f.name for f in dataclasses.fields(Leg)]
        self.assertEqual(names, ['number', 'origin', 'dest', 'depart', 'arrive'])
        item = leg('TK1', 'IST', 'ESB', 605, 670)
        self.assertEqual(item.number, 'TK1')
        self.assertEqual(item.origin, 'IST')
        self.assertEqual(item.dest, 'ESB')
        self.assertEqual(item.depart, 605)
        self.assertEqual(item.arrive, 670)

    def test_leg_is_frozen(self):
        '''Leg alanına atama AttributeError fırlatır (dondurulmuş örnek).'''
        item = leg('TK1', 'IST', 'ESB', 605, 670)
        with self.assertRaises(AttributeError):
            item.depart = 700

    def test_arrive_equal_depart_rejected(self):
        '''arrive, depart ile eşitse Leg oluşturma ValueError fırlatır.'''
        with self.assertRaises(ValueError):
            leg('TK1', 'IST', 'ESB', 605, 605)

    def test_arrive_before_depart_rejected(self):
        '''arrive, depart'tan küçükse Leg oluşturma ValueError fırlatır.'''
        with self.assertRaises(ValueError):
            leg('TK1', 'IST', 'ESB', 605, 604)

    def test_arrive_one_minute_after_accepted(self):
        '''arrive, depart'tan tam 1 dakika sonraysa Leg kabul edilir ve değerini korur.'''
        item = leg('TK1', 'IST', 'ESB', 605, 606)
        self.assertEqual(item.arrive, 606)

    def test_same_origin_dest_rejected(self):
        '''origin ile dest aynıysa Leg oluşturma ValueError fırlatır.'''
        with self.assertRaises(ValueError):
            leg('TK1', 'IST', 'IST', 605, 670)

    def test_negative_depart_rejected(self):
        '''depart -1 ise Leg oluşturma ValueError fırlatır.'''
        with self.assertRaises(ValueError):
            leg('TK1', 'IST', 'ESB', -1, 60)

    def test_depart_zero_accepted(self):
        '''depart 0 ise Leg kabul edilir.'''
        item = leg('TK1', 'IST', 'ESB', 0, 60)
        self.assertEqual(item.depart, 0)


class TestClock(unittest.TestCase):
    def test_clock_day_zero_format(self):
        '''clock(605) '10:05', clock(0) '00:00', clock(1439) '23:59' döner; 0. günde ek yoktur.'''
        self.assertEqual(clock(605), '10:05')
        self.assertEqual(clock(0), '00:00')
        self.assertEqual(clock(1439), '23:59')

    def test_clock_day_one_suffix(self):
        '''clock(1505) '01:05+1', clock(1440) '00:00+1' döner.'''
        self.assertEqual(clock(1505), '01:05+1')
        self.assertEqual(clock(1440), '00:00+1')

    def test_clock_day_two_suffix(self):
        '''clock(2880) '00:00+2', clock(2885) '00:05+2', clock(2945) '01:05+2' döner.'''
        self.assertEqual(clock(2880), '00:00+2')
        self.assertEqual(clock(2885), '00:05+2')
        self.assertEqual(clock(2945), '01:05+2')


class TestBoard(unittest.TestCase):
    def test_add_then_departures_contains_leg(self):
        '''add sonrası, uçuşun origin havalimanından departures o uçuşu içerir.'''
        item = leg('TK1', 'IST', 'ESB', 605, 670)
        board = board_with(item)
        self.assertEqual(board.departures('IST'), [item])

    def test_add_duplicate_number_raises(self):
        '''Panoda zaten olan bir numarayla add çağrısı ValueError fırlatır.'''
        board = board_with(leg('TK1', 'IST', 'ESB', 605, 670))
        with self.assertRaises(ValueError):
            board.add(leg('TK1', 'IST', 'ANK', 700, 800))

    def test_cancel_returns_leg_and_removes(self):
        '''cancel('TK1') silinen Leg'i döndürür ve uçuş artık kalkışlarda görünmez.'''
        item = leg('TK1', 'IST', 'ESB', 605, 670)
        board = board_with(item)
        self.assertEqual(board.cancel('TK1'), item)
        self.assertEqual(board.departures('IST'), [])

    def test_cancel_unknown_raises(self):
        '''Panoda olmayan bir numara için cancel KeyError fırlatır.'''
        board = Board()
        with self.assertRaises(KeyError):
            board.cancel('TK1')

    def test_departures_filters_by_origin(self):
        '''departures('IST') yalnız origin'i IST olan uçuşları döndürür, IST'ye inenleri değil.'''
        board = board_with(
            leg('TK1', 'IST', 'ESB', 600, 660),
            leg('TK3', 'ESB', 'IST', 610, 700),
        )
        self.assertEqual([x.number for x in board.departures('IST')], ['TK1'])

    def test_departures_airport_is_case_sensitive(self):
        '''Havalimanı kodu büyük/küçük harfe duyarlıdır: departures('ist') origin'i 'IST' olan uçuşu eşleştirmez.'''
        board = board_with(leg('TK1', 'IST', 'ESB', 600, 660))
        self.assertEqual(board.departures('ist'), [])

    def test_departures_after_default_includes_zero(self):
        '''after verilmezse varsayılan 0'dır ve depart 0 olan uçuş dahil edilir.'''
        board = board_with(leg('TK0', 'IST', 'ESB', 0, 50))
        self.assertEqual([x.number for x in board.departures('IST')], ['TK0'])

    def test_departures_after_inclusive_edge(self):
        '''departures(airport, 600) depart 600 olan uçuşu dahil eder, 500 olanı hariç tutar; 601 hiçbirini dahil etmez.'''
        board = board_with(
            leg('TK4', 'IST', 'ESB', 500, 560),
            leg('TK1', 'IST', 'ESB', 600, 660),
        )
        self.assertEqual([x.number for x in board.departures('IST', 600)], ['TK1'])
        self.assertEqual(board.departures('IST', 601), [])

    def test_departures_sorted_by_depart_then_number(self):
        '''departures kalkış dakikasına göre, eşitse uçuş numarasına göre sıralanır.'''
        board = board_with(
            leg('TK2', 'IST', 'ANK', 600, 700),
            leg('TK1', 'IST', 'ESB', 600, 660),
            leg('TK4', 'IST', 'ESB', 500, 560),
        )
        self.assertEqual([x.number for x in board.departures('IST')], ['TK4', 'TK1', 'TK2'])


class TestFindTrip(unittest.TestCase):
    def test_direct_flight_found(self):
        '''Tek doğrudan uçuş, find_trip tarafından tek elemanlı liste olarak döndürülür.'''
        item = leg('TK1', 'IST', 'ESB', 600, 660)
        board = board_with(item)
        self.assertEqual(find_trip(board, 'IST', 'ESB', 0, 0), [item])

    def test_first_leg_must_depart_at_or_after_ready_at(self):
        '''ready_at'ten bir dakika önce kalkan ilk uçuş kullanılmaz; tam ready_at'te kalkan kullanılır.'''
        early = board_with(leg('TK1', 'IST', 'ESB', 599, 650))
        self.assertIsNone(find_trip(early, 'IST', 'ESB', 600, 0))
        exact = board_with(leg('TK1', 'IST', 'ESB', 600, 650))
        self.assertEqual([x.number for x in find_trip(exact, 'IST', 'ESB', 600, 0)], ['TK1'])

    def test_connection_exactly_min_accepted(self):
        '''min_connection 40 ile, 10:00 varış ve 10:40 kalkış (tam 40 dakika) geçerli bağlantıdır.'''
        board = board_with(
            leg('TK1', 'IST', 'ESB', 500, 600),
            leg('TK2', 'ESB', 'ANK', 640, 700),
        )
        trip = find_trip(board, 'IST', 'ANK', 0, 40)
        self.assertEqual([x.number for x in trip], ['TK1', 'TK2'])

    def test_connection_one_less_rejected(self):
        '''min_connection 40 ile, 10:00 varış ve 10:39 kalkış (39 dakika) geçersizdir; yolculuk bulunamaz.'''
        board = board_with(
            leg('TK1', 'IST', 'ESB', 500, 600),
            leg('TK2', 'ESB', 'ANK', 639, 700),
        )
        self.assertIsNone(find_trip(board, 'IST', 'ANK', 0, 40))

    def test_min_connection_zero_same_minute(self):
        '''min_connection 0 iken, önceki uçuşun varış dakikasında kalkan uçuş geçerli bağlantıdır.'''
        board = board_with(
            leg('TK1', 'IST', 'ESB', 500, 600),
            leg('TK2', 'ESB', 'ANK', 600, 700),
        )
        self.assertEqual([x.number for x in find_trip(board, 'IST', 'ANK', 0, 0)], ['TK1', 'TK2'])

    def test_chain_requires_consecutive_airports(self):
        '''İkinci uçuş, birincinin varış havalimanından farklı bir yerden kalkıyorsa zincir kurulmaz; yolculuk yoktur.'''
        board = board_with(
            leg('TK1', 'IST', 'ESB', 600, 650),
            leg('TK2', 'XYZ', 'ANK', 700, 800),
        )
        self.assertIsNone(find_trip(board, 'IST', 'ANK', 0, 0))

    def test_earliest_arrival_wins(self):
        '''Doğrudan uçuş 900'de, iki uçuşlu yolculuk 800'de varıyorsa 800 varışlı yolculuk döner.'''
        board = board_with(
            leg('TK1', 'IST', 'ANK', 600, 900),
            leg('TK2', 'IST', 'ESB', 600, 700),
            leg('TK3', 'ESB', 'ANK', 720, 800),
        )
        self.assertEqual([x.number for x in find_trip(board, 'IST', 'ANK', 0, 0)], ['TK2', 'TK3'])

    def test_earlier_arrival_beats_fewer_legs(self):
        '''İki uçuşlu yolculuk 900'de, doğrudan uçuş 950'de varıyorsa iki uçuşlu yolculuk seçilir.'''
        board = board_with(
            leg('TK1', 'IST', 'ANK', 600, 950),
            leg('TK2', 'IST', 'ESB', 600, 610),
            leg('TK3', 'ESB', 'ANK', 620, 900),
        )
        self.assertEqual([x.number for x in find_trip(board, 'IST', 'ANK', 0, 0)], ['TK2', 'TK3'])

    def test_fewer_legs_on_equal_arrival(self):
        '''Varış 800'de eşitse doğrudan uçuş, iki uçuşlu yolculuğa tercih edilir.'''
        board = board_with(
            leg('TK1', 'IST', 'ANK', 600, 800),
            leg('TK2', 'IST', 'ESB', 600, 650),
            leg('TK3', 'ESB', 'ANK', 660, 800),
        )
        self.assertEqual([x.number for x in find_trip(board, 'IST', 'ANK', 0, 0)], ['TK1'])

    def test_later_first_departure_on_tie(self):
        '''Varış ve uçuş sayısı eşitse ilk kalkışı daha geç olan (600, 500 yerine) yolculuk döner.'''
        board = board_with(
            leg('TK1', 'IST', 'ANK', 500, 800),
            leg('TK2', 'IST', 'ANK', 600, 800),
        )
        self.assertEqual([x.number for x in find_trip(board, 'IST', 'ANK', 0, 0)], ['TK2'])

    def test_no_trip_returns_none(self):
        '''Hiçbir uçuş zinciri dest'e ulaşmıyorsa find_trip None döndürür.'''
        board = board_with(leg('TK1', 'IST', 'ESB', 600, 650))
        self.assertIsNone(find_trip(board, 'IST', 'ANK', 0, 0))

    def test_origin_equals_dest_returns_empty(self):
        '''origin dest'e eşitse find_trip boş liste döndürür; pano boş olsa bile.'''
        self.assertEqual(find_trip(Board(), 'IST', 'IST', 0, 0), [])
        board = board_with(leg('TK1', 'IST', 'ESB', 600, 650))
        self.assertEqual(find_trip(board, 'IST', 'IST', 0, 0), [])

    def test_cancelled_leg_not_used(self):
        '''TK1 iptal edildikten sonra find_trip iki uçuşlu TK2 ve TK3 yolculuğunu döndürür.'''
        board = board_with(
            leg('TK1', 'IST', 'ANK', 600, 800),
            leg('TK2', 'IST', 'ESB', 600, 650),
            leg('TK3', 'ESB', 'ANK', 700, 900),
        )
        board.cancel('TK1')
        self.assertEqual([x.number for x in find_trip(board, 'IST', 'ANK', 0, 0)], ['TK2', 'TK3'])

    def test_find_trip_leaves_board_unchanged(self):
        '''find_trip panodaki uçuşları ekleyip silmez ve değiştirmez.'''
        board = board_with(
            leg('TK1', 'IST', 'ANK', 600, 800),
            leg('TK2', 'IST', 'ESB', 600, 650),
            leg('TK3', 'ESB', 'ANK', 660, 800),
        )
        before = [x.number for x in board.departures('IST')] + [x.number for x in board.departures('ESB')]
        find_trip(board, 'IST', 'ANK', 0, 0)
        after = [x.number for x in board.departures('IST')] + [x.number for x in board.departures('ESB')]
        self.assertEqual(before, after)


class TestDescribe(unittest.TestCase):
    def test_describe_single_leg_line(self):
        '''Tek uçuş 'TK1 IST 10:05 -> ESB 11:10' satırına dönüşür; saatler clock ile yazılır.'''
        self.assertEqual(describe([leg('TK1', 'IST', 'ESB', 605, 670)]), 'TK1 IST 10:05 -> ESB 11:10')

    def test_describe_wait_line(self):
        '''Aktarmada iki boşlukla başlayan '  wait 45 min at ESB' satırı iki uçuş arasına eklenir.'''
        trip = [
            leg('TK1', 'IST', 'ESB', 605, 670),
            leg('TK2', 'ESB', 'ANK', 715, 800),
        ]
        expected = 'TK1 IST 10:05 -> ESB 11:10' + NL + '  wait 45 min at ESB' + NL + 'TK2 ESB 11:55 -> ANK 13:20'
        self.assertEqual(describe(trip), expected)

    def test_describe_joins_lines_with_newline(self):
        'describe(trip) with two legs returns a string whose split on "\\n" gives 3 lines; the 2nd line is exactly \'  wait 45 min at ESB\' (a list of str, so len() works).'
        trip = [
            leg('TK1', 'IST', 'ESB', 605, 670),
            leg('TK2', 'ESB', 'ANK', 715, 800),
        ]
        lines = describe(trip).split(NL)
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[1], '  wait 45 min at ESB')

    def test_describe_empty_trip(self):
        '''Boş yolculuk için describe boş string döndürür.'''
        self.assertEqual(describe([]), '')

    def test_describe_next_day_suffix(self):
        "describe([leg TK9 ESB->IST, depart 1400, arrive 1505]) returns exactly 'TK9 ESB 23:20 -> IST 01:05+1' (times formatted via clock(), '+N' suffix on later days)."
        trip = [leg('TK9', 'ESB', 'IST', 1400, 1505)]
        self.assertEqual(describe(trip), 'TK9 ESB 23:20 -> IST 01:05+1')
