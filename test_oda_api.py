import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from oda_api import app as module_app
from oda_api import create_app


def new_client():
    return TestClient(create_app())


def add_room(client, name='Alpha', capacity=10):
    return client.post('/rooms', json={'name': name, 'capacity': capacity})


def book(client, room_id, start='2024-05-01T10:00', end='2024-05-01T11:00',
         attendees=2, title='Standup'):
    body = {'title': title, 'start': start, 'end': end, 'attendees': attendees}
    return client.post('/rooms/' + str(room_id) + '/bookings', json=body)


def detail_of(response):
    return response.json().get('detail')


def room_list(client, query=''):
    return client.get('/rooms' + query).json()


def booking_ids(client, room_id, query=''):
    data = client.get('/rooms/' + str(room_id) + '/bookings' + query).json()
    return [item['id'] for item in data]


def setup(capacity=10):
    client = new_client()
    room_id = add_room(client, 'Alpha', capacity).json()['id']
    return client, room_id


class AppTests(unittest.TestCase):
    def test_create_app_returns_fastapi(self):
        '''create_app() returns a FastAPI application.'''
        self.assertIsInstance(create_app(), FastAPI)

    def test_module_app_is_empty_fastapi(self):
        '''Module-level app is a FastAPI application whose GET /rooms gives 200 and an empty list.'''
        self.assertIsInstance(module_app, FastAPI)
        response = TestClient(module_app).get('/rooms')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_each_app_starts_empty_and_separate(self):
        '''Each create_app() call gives a new app with empty data; rooms added to one app are not seen in another.'''
        first = new_client()
        add_room(first, 'Alpha', 10)
        second = new_client()
        self.assertEqual(room_list(second), [])
        self.assertEqual(len(room_list(first)), 1)


class RoomCreateTests(unittest.TestCase):
    def test_create_room_201_body(self):
        '''POST /rooms with a valid body gives 201 and {id, name, capacity}; the first id is 1.'''
        response = add_room(new_client(), 'Alpha', 10)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {'id': 1, 'name': 'Alpha', 'capacity': 10})

    def test_room_ids_start_at_one_and_increase(self):
        '''Room ids start at 1 and increase by one for each new room.'''
        client = new_client()
        ids = [add_room(client, n, 5).json()['id'] for n in ['A', 'B', 'C']]
        self.assertEqual(ids, [1, 2, 3])

    def test_name_is_trimmed_in_response_and_storage(self):
        "POST /rooms with name '  Alpha  ' returns 201 and JSON key 'name' equal to 'Alpha'; GET /rooms then lists the room with name 'Alpha' (spaces removed)."
        client = new_client()
        response = add_room(client, '  Alpha  ', 10)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['name'], 'Alpha')
        self.assertEqual(room_list(client)[0]['name'], 'Alpha')

    def test_name_of_50_chars_accepted(self):
        '''A room name of exactly 50 characters is accepted with 201.'''
        response = add_room(new_client(), 'x' * 50, 5)
        self.assertEqual(response.status_code, 201)

    def test_name_of_51_chars_rejected(self):
        '''A room name of 51 characters gives 422 and no room is saved.'''
        client = new_client()
        self.assertEqual(add_room(client, 'x' * 51, 5).status_code, 422)
        self.assertEqual(room_list(client), [])

    def test_name_length_counted_after_trim(self):
        '''Surrounding spaces do not count: 50 letters padded with spaces is accepted and stored as 50 characters; 51 letters padded with spaces gives 422.'''
        client = new_client()
        ok = add_room(client, ' ' + 'x' * 50 + ' ', 5)
        self.assertEqual(ok.status_code, 201)
        self.assertEqual(len(ok.json()['name']), 50)
        self.assertEqual(add_room(client, ' ' + 'y' * 51 + ' ', 5).status_code, 422)

    def test_blank_name_rejected(self):
        '''A room name that is empty or only spaces gives 422 and nothing is saved.'''
        client = new_client()
        self.assertEqual(add_room(client, '', 5).status_code, 422)
        self.assertEqual(add_room(client, '   ', 5).status_code, 422)
        self.assertEqual(room_list(client), [])

    def test_name_missing_or_wrong_type_rejected(self):
        '''A missing room name, or a list as name, gives 422 and nothing is saved.'''
        client = new_client()
        self.assertEqual(client.post('/rooms', json={'capacity': 5}).status_code, 422)
        self.assertEqual(client.post('/rooms', json={'name': ['A'], 'capacity': 5}).status_code, 422)
        self.assertEqual(room_list(client), [])

    def test_capacity_lower_bound(self):
        '''Capacity 1 is accepted with 201; capacity 0 gives 422 and nothing is saved.'''
        client = new_client()
        self.assertEqual(add_room(client, 'A', 1).status_code, 201)
        self.assertEqual(add_room(client, 'B', 0).status_code, 422)
        self.assertEqual(len(room_list(client)), 1)

    def test_capacity_upper_bound(self):
        '''Capacity 500 is accepted with 201; capacity 501 gives 422 and nothing is saved.'''
        client = new_client()
        self.assertEqual(add_room(client, 'A', 500).status_code, 201)
        self.assertEqual(add_room(client, 'B', 501).status_code, 422)
        self.assertEqual(len(room_list(client)), 1)

    def test_capacity_wrong_type_or_missing_rejected(self):
        '''A capacity that is not a whole number, or a missing capacity, gives 422 and nothing is saved.'''
        client = new_client()
        self.assertEqual(client.post('/rooms', json={'name': 'A', 'capacity': 'abc'}).status_code, 422)
        self.assertEqual(client.post('/rooms', json={'name': 'A'}).status_code, 422)
        self.assertEqual(room_list(client), [])

    def test_duplicate_name_409(self):
        '''A room name that already exists gives 409 with detail 'room exists' and no new room is saved.'''
        client = new_client()
        add_room(client, 'Alpha', 5)
        response = add_room(client, 'Alpha', 7)
        self.assertEqual(response.status_code, 409)
        self.assertEqual(detail_of(response), 'room exists')
        self.assertEqual(len(room_list(client)), 1)

    def test_duplicate_name_case_insensitive_and_trimmed(self):
        '''Name comparison ignores letter case and surrounding spaces: 'Alpha' then '  alpha ' gives 409 'room exists'.'''
        client = new_client()
        add_room(client, 'Alpha', 5)
        response = add_room(client, '  alpha ', 5)
        self.assertEqual(response.status_code, 409)
        self.assertEqual(detail_of(response), 'room exists')

    def test_rejected_room_does_not_consume_id(self):
        '''After a rejected duplicate, the next created room gets id 2.'''
        client = new_client()
        add_room(client, 'Alpha', 5)
        add_room(client, 'alpha', 5)
        self.assertEqual(add_room(client, 'Beta', 5).json()['id'], 2)


class RoomListTests(unittest.TestCase):
    def test_sorted_by_capacity_then_id(self):
        '''GET /rooms sorts by capacity ascending, and by id ascending when capacities are equal.'''
        client = new_client()
        add_room(client, 'A', 10)
        add_room(client, 'B', 5)
        add_room(client, 'C', 10)
        add_room(client, 'D', 5)
        ids = [r['id'] for r in room_list(client)]
        self.assertEqual(ids, [2, 4, 1, 3])

    def test_min_capacity_includes_equal_and_above(self):
        '''GET /rooms?min_capacity=5 lists rooms with capacity 5 or more and excludes capacity 4.'''
        client = new_client()
        add_room(client, 'A', 4)
        add_room(client, 'B', 5)
        add_room(client, 'C', 6)
        caps = [r['capacity'] for r in room_list(client, '?min_capacity=5')]
        self.assertEqual(caps, [5, 6])

    def test_min_capacity_zero_or_negative_returns_all(self):
        'GET /rooms?min_capacity=0 and GET /rooms?min_capacity=-3 both return 200 with a JSON list of all rooms (negative values are accepted, not rejected with 422).'
        client = new_client()
        add_room(client, 'A', 4)
        add_room(client, 'B', 5)
        self.assertEqual(len(room_list(client, '?min_capacity=0')), 2)
        response = client.get('/rooms?min_capacity=-3')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 2)

    def test_min_capacity_above_all_returns_empty(self):
        'GET /rooms?min_capacity=1000 returns 200 with an empty JSON list when no room has capacity of at least 1000.'
        client = new_client()
        add_room(client, 'A', 500)
        response = client.get('/rooms?min_capacity=1000')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_min_capacity_non_integer_422(self):
        'GET /rooms?min_capacity=abc (non-integer query value) returns 422.'
        client = new_client()
        self.assertEqual(client.get('/rooms?min_capacity=abc').status_code, 422)


class BookingCreateTests(unittest.TestCase):
    def test_booking_201_body(self):
        '''POST /rooms/{id}/bookings with a valid body gives 201 and {id, room_id, title, start, end, attendees}.'''
        client, rid = setup(10)
        response = book(client, rid, title='Standup', attendees=2)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {'id': 1, 'room_id': rid, 'title': 'Standup',
                                           'start': '2024-05-01T10:00',
                                           'end': '2024-05-01T11:00', 'attendees': 2})

    def test_booking_ids_global_sequence(self):
        '''Booking ids are shared by all rooms and start at 1: bookings in two rooms get ids 1, 2 and then 3.'''
        client = new_client()
        r1 = add_room(client, 'A', 10).json()['id']
        r2 = add_room(client, 'B', 10).json()['id']
        self.assertEqual(book(client, r1).json()['id'], 1)
        self.assertEqual(book(client, r2).json()['id'], 2)
        self.assertEqual(book(client, r1, '2024-05-01T13:00', '2024-05-01T14:00').json()['id'], 3)

    def test_rejected_booking_does_not_consume_id(self):
        '''Rejected bookings (409 too small, 422 end before start, 422 blank title) save nothing and do not use up an id.'''
        client, rid = setup(3)
        self.assertEqual(book(client, rid, attendees=5).status_code, 409)
        self.assertEqual(book(client, rid, '2024-05-01T15:00', '2024-05-01T14:00').status_code, 422)
        self.assertEqual(book(client, rid, title='  ').status_code, 422)
        self.assertEqual(booking_ids(client, rid), [])
        self.assertEqual(book(client, rid).json()['id'], 1)

    def test_end_equal_start_422(self):
        '''An end equal to the start gives 422 with detail 'end must be after start'.'''
        client, rid = setup(10)
        response = book(client, rid, '2024-05-01T10:00', '2024-05-01T10:00')
        self.assertEqual(response.status_code, 422)
        self.assertEqual(detail_of(response), 'end must be after start')
        self.assertEqual(booking_ids(client, rid), [])

    def test_end_before_start_422(self):
        '''An end before the start gives 422 with detail 'end must be after start'.'''
        client, rid = setup(10)
        response = book(client, rid, '2024-05-01T11:00', '2024-05-01T10:00')
        self.assertEqual(response.status_code, 422)
        self.assertEqual(detail_of(response), 'end must be after start')

    def test_room_too_small_409(self):
        '''Attendees greater than the room capacity give 409 with detail 'room too small'.'''
        client, rid = setup(4)
        response = book(client, rid, attendees=5)
        self.assertEqual(response.status_code, 409)
        self.assertEqual(detail_of(response), 'room too small')
        self.assertEqual(booking_ids(client, rid), [])

    def test_attendees_equal_capacity_accepted(self):
        '''Attendees equal to the room capacity are accepted with 201.'''
        client, rid = setup(4)
        self.assertEqual(book(client, rid, attendees=4).status_code, 201)

    def test_attendees_zero_or_negative_422(self):
        '''Attendees 0 and attendees -1 give 422 and nothing is saved.'''
        client, rid = setup(10)
        self.assertEqual(book(client, rid, attendees=0).status_code, 422)
        self.assertEqual(book(client, rid, attendees=-1).status_code, 422)
        self.assertEqual(booking_ids(client, rid), [])

    def test_title_blank_422(self):
        '''A title that is empty or only spaces gives 422 and nothing is saved.'''
        client, rid = setup(10)
        self.assertEqual(book(client, rid, title='').status_code, 422)
        self.assertEqual(book(client, rid, title='   ').status_code, 422)
        self.assertEqual(booking_ids(client, rid), [])

    def test_missing_field_422(self):
        '''A booking body without the title gives 422 and nothing is saved.'''
        client, rid = setup(10)
        body = {'start': '2024-05-01T10:00', 'end': '2024-05-01T11:00', 'attendees': 2}
        self.assertEqual(client.post('/rooms/' + str(rid) + '/bookings', json=body).status_code, 422)
        self.assertEqual(booking_ids(client, rid), [])

    def test_invalid_time_format_422(self):
        '''Times not in the form YYYY-MM-DDTHH:MM (space separator, seconds, or plain text) give 422 and nothing is saved.'''
        client, rid = setup(10)
        for bad in ['2024-05-01 10:00', '2024-05-01T10:00:00', 'soon', '05/01/2024T10:00']:
            self.assertEqual(book(client, rid, start=bad).status_code, 422)
            self.assertEqual(book(client, rid, end=bad).status_code, 422)
        self.assertEqual(booking_ids(client, rid), [])

    def test_invalid_calendar_time_422(self):
        '''A well-formed but impossible time such as 2024-02-30T10:00 or month 13 gives 422.'''
        client, rid = setup(10)
        self.assertEqual(book(client, rid, start='2024-02-30T10:00', end='2024-03-01T10:00').status_code, 422)
        self.assertEqual(book(client, rid, start='2024-13-01T10:00', end='2024-13-01T11:00').status_code, 422)
        self.assertEqual(booking_ids(client, rid), [])

    def test_time_conflict_409(self):
        '''An overlapping booking in the same room gives 409 with detail 'time conflict'.'''
        client, rid = setup(10)
        self.assertEqual(book(client, rid, '2024-05-01T10:00', '2024-05-01T11:00').status_code, 201)
        response = book(client, rid, '2024-05-01T10:30', '2024-05-01T11:30')
        self.assertEqual(response.status_code, 409)
        self.assertEqual(detail_of(response), 'time conflict')
        self.assertEqual(len(booking_ids(client, rid)), 1)

    def test_back_to_back_allowed(self):
        '''A booking starting exactly when another ends (11:00) and one ending exactly when another starts (10:00) are both accepted.'''
        client, rid = setup(10)
        self.assertEqual(book(client, rid, '2024-05-01T10:00', '2024-05-01T11:00').status_code, 201)
        self.assertEqual(book(client, rid, '2024-05-01T11:00', '2024-05-01T12:00').status_code, 201)
        self.assertEqual(book(client, rid, '2024-05-01T09:00', '2024-05-01T10:00').status_code, 201)

    def test_containing_or_overlapping_conflict_409(self):
        '''A booking inside an existing one, or one containing it, gives 409 'time conflict'.'''
        client, rid = setup(10)
        book(client, rid, '2024-05-01T10:00', '2024-05-01T11:00')
        inside = book(client, rid, '2024-05-01T10:15', '2024-05-01T10:45')
        outside = book(client, rid, '2024-05-01T09:00', '2024-05-01T12:00')
        self.assertEqual(inside.status_code, 409)
        self.assertEqual(detail_of(inside), 'time conflict')
        self.assertEqual(outside.status_code, 409)
        self.assertEqual(detail_of(outside), 'time conflict')

    def test_same_time_other_room_allowed(self):
        '''The same time in a different room is not a conflict and gives 201.'''
        client = new_client()
        r1 = add_room(client, 'A', 10).json()['id']
        r2 = add_room(client, 'B', 10).json()['id']
        self.assertEqual(book(client, r1).status_code, 201)
        self.assertEqual(book(client, r2).status_code, 201)

    def test_end_before_start_checked_before_capacity(self):
        '''When both end not after start and attendees above capacity hold, the 422 'end must be after start' is reported first.'''
        client, rid = setup(2)
        response = book(client, rid, '2024-05-01T11:00', '2024-05-01T10:00', attendees=5)
        self.assertEqual(response.status_code, 422)
        self.assertEqual(detail_of(response), 'end must be after start')

    def test_capacity_checked_before_conflict(self):
        '''When both attendees above capacity and a time conflict hold, 409 'room too small' is reported first.'''
        client, rid = setup(2)
        self.assertEqual(book(client, rid, '2024-05-01T10:00', '2024-05-01T11:00', attendees=1).status_code, 201)
        response = book(client, rid, '2024-05-01T10:30', '2024-05-01T11:30', attendees=5)
        self.assertEqual(response.status_code, 409)
        self.assertEqual(detail_of(response), 'room too small')

    def test_room_not_found_404(self):
        '''A booking for a room id that does not exist gives 404 with detail 'room not found'.'''
        client = new_client()
        response = book(client, 99)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(detail_of(response), 'room not found')

    def test_nonexistent_room_invalid_body_422(self):
        "POST /rooms/99/bookings with a body missing 'attendees' (room 99 does not exist) returns 422, since body validation runs before the room lookup."
        client = new_client()
        body = {'title': 'Standup', 'start': '2024-05-01T10:00', 'end': '2024-05-01T11:00'}
        self.assertEqual(client.post('/rooms/99/bookings', json=body).status_code, 422)


class BookingListTests(unittest.TestCase):
    def test_bookings_sorted_by_start(self):
        '''GET /rooms/{id}/bookings lists bookings ordered by start time ascending.'''
        client, rid = setup(10)
        late = book(client, rid, '2024-05-01T14:00', '2024-05-01T15:00').json()['id']
        early = book(client, rid, '2024-05-01T09:00', '2024-05-01T10:00').json()['id']
        middle = book(client, rid, '2024-05-01T11:00', '2024-05-01T12:00').json()['id']
        self.assertEqual(booking_ids(client, rid), [early, middle, late])

    def test_bookings_only_of_that_room(self):
        '''The bookings list of a room contains only that room's bookings.'''
        client = new_client()
        r1 = add_room(client, 'A', 10).json()['id']
        r2 = add_room(client, 'B', 10).json()['id']
        mine = book(client, r1).json()['id']
        book(client, r2)
        self.assertEqual(booking_ids(client, r1), [mine])
        self.assertEqual(booking_ids(client, r2), [2])

    def test_bookings_room_not_found_404(self):
        'GET /rooms/99/bookings for a nonexistent room returns 404 with JSON {"detail": "room not found"}.'
        client = new_client()
        response = client.get('/rooms/99/bookings')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(detail_of(response), 'room not found')


class DateFilterTests(unittest.TestCase):
    def test_booking_from_previous_day_spanning_included(self):
        '''With date=2024-05-02, a booking from 2024-05-01T22:00 to 2024-05-02T02:00 is listed.'''
        client, rid = setup(10)
        bid = book(client, rid, '2024-05-01T22:00', '2024-05-02T02:00').json()['id']
        self.assertEqual(booking_ids(client, rid, '?date=2024-05-02'), [bid])

    def test_booking_ending_at_midnight_excluded(self):
        '''A booking from 2024-05-01T22:00 that ends at 2024-05-02T00:00 is not listed for 2024-05-02 but is listed for 2024-05-01.'''
        client, rid = setup(10)
        bid = book(client, rid, '2024-05-01T22:00', '2024-05-02T00:00').json()['id']
        self.assertEqual(booking_ids(client, rid, '?date=2024-05-02'), [])
        self.assertEqual(booking_ids(client, rid, '?date=2024-05-01'), [bid])

    def test_booking_starting_at_midnight_next_day_excluded(self):
        '''A booking from 2024-05-02T00:00 to 01:00 is listed for 2024-05-02 and not for 2024-05-01.'''
        client, rid = setup(10)
        bid = book(client, rid, '2024-05-02T00:00', '2024-05-02T01:00').json()['id']
        self.assertEqual(booking_ids(client, rid, '?date=2024-05-01'), [])
        self.assertEqual(booking_ids(client, rid, '?date=2024-05-02'), [bid])

    def test_date_filter_only_that_day(self):
        '''With date=2024-05-02 only the bookings touching that day are listed, not those of the day before or after.'''
        client, rid = setup(10)
        book(client, rid, '2024-05-01T09:00', '2024-05-01T10:00')
        mid = book(client, rid, '2024-05-02T09:00', '2024-05-02T10:00').json()['id']
        book(client, rid, '2024-05-03T09:00', '2024-05-03T10:00')
        self.assertEqual(booking_ids(client, rid, '?date=2024-05-02'), [mid])

    def test_date_with_no_bookings_empty(self):
        '''A date with no touching bookings gives 200 and an empty list.'''
        client, rid = setup(10)
        book(client, rid, '2024-05-01T09:00', '2024-05-01T10:00')
        response = client.get('/rooms/' + str(rid) + '/bookings?date=2024-05-03')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_invalid_date_422(self):
        '''Invalid date parameters (2024-02-30, 01-05-2024, bad) give 422.'''
        client, rid = setup(10)
        for bad in ['2024-02-30', '01-05-2024', 'bad']:
            response = client.get('/rooms/' + str(rid) + '/bookings?date=' + bad)
            self.assertEqual(response.status_code, 422)


class DeleteTests(unittest.TestCase):
    def test_delete_204_no_body(self):
        '''DELETE /bookings/{id} gives 204 with an empty body.'''
        client, rid = setup(10)
        bid = book(client, rid).json()['id']
        response = client.delete('/bookings/' + str(bid))
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b'')

    def test_deleted_booking_not_listed(self):
        '''After deletion the booking is no longer in the room's bookings list.'''
        client, rid = setup(10)
        bid = book(client, rid).json()['id']
        client.delete('/bookings/' + str(bid))
        self.assertEqual(booking_ids(client, rid), [])

    def test_delete_missing_booking_404(self):
        'DELETE /bookings/999 for a nonexistent booking returns 404 with JSON {"detail": "booking not found"}.'
        client = new_client()
        response = client.delete('/bookings/999')
        self.assertEqual(response.status_code, 404)
        self.assertEqual(detail_of(response), 'booking not found')
