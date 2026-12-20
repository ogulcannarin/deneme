import unittest
from lift_control import Lift


def steps(lift, count):
    return [lift.step() for _ in range(count)]


class ConstructionTests(unittest.TestCase):
    def test_new_lift_starts_at_start_floor_without_direction(self):
        '''Lift(5, 3) has floor 3 and direction None.'''
        lift = Lift(5, 3)
        self.assertEqual(lift.floor, 3)
        self.assertIsNone(lift.direction)

    def test_default_start_is_floor_zero(self):
        '''Lift(5) has floor 0 by default (start=0).'''
        self.assertEqual(Lift(5).floor, 0)

    def test_fewer_than_two_floors_rejected(self):
        '''Lift(1) and Lift(0) raise ValueError; Lift(2) is accepted.'''
        with self.assertRaises(ValueError):
            Lift(1)
        with self.assertRaises(ValueError):
            Lift(0)
        self.assertEqual(Lift(2).floor, 0)

    def test_start_outside_range_rejected(self):
        '''Lift(3, -1) and Lift(3, 3) raise ValueError; Lift(3, 0) and Lift(3, 2) are accepted.'''
        with self.assertRaises(ValueError):
            Lift(3, -1)
        with self.assertRaises(ValueError):
            Lift(3, 3)
        self.assertEqual(Lift(3, 0).floor, 0)
        self.assertEqual(Lift(3, 2).floor, 2)


class RequestTests(unittest.TestCase):
    def test_press_outside_range_rejected(self):
        '''press(-1) and press(5) on Lift(5) raise ValueError.'''
        lift = Lift(5)
        with self.assertRaises(ValueError):
            lift.press(-1)
        with self.assertRaises(ValueError):
            lift.press(5)

    def test_press_edge_floors_accepted(self):
        '''press(0) and press(4) on Lift(5) are accepted; pending() then returns [0, 4].'''
        lift = Lift(5)
        lift.press(0)
        lift.press(4)
        self.assertEqual(lift.pending(), [0, 4])

    def test_call_invalid_floor_or_direction_rejected(self):
        '''call(-1, 'up'), call(5, 'down') on Lift(5), and call(2, 'left') raise ValueError.'''
        lift = Lift(5)
        with self.assertRaises(ValueError):
            lift.call(-1, 'up')
        with self.assertRaises(ValueError):
            lift.call(5, 'down')
        with self.assertRaises(ValueError):
            lift.call(2, 'left')

    def test_call_up_on_top_floor_rejected(self):
        '''call(4, 'up') on Lift(5) raises ValueError, while call(3, 'up') is accepted.'''
        lift = Lift(5)
        with self.assertRaises(ValueError):
            lift.call(4, 'up')
        lift.call(3, 'up')
        self.assertEqual(lift.pending(), [3])

    def test_call_down_on_bottom_floor_rejected(self):
        '''call(0, 'down') on Lift(5) raises ValueError, while call(1, 'down') is accepted.'''
        lift = Lift(5)
        with self.assertRaises(ValueError):
            lift.call(0, 'down')
        lift.call(1, 'down')
        self.assertEqual(lift.pending(), [1])

    def test_call_edge_floors_accepted(self):
        '''call(4, 'down') and call(0, 'up') on Lift(5) are accepted; pending() then returns [0, 4].'''
        lift = Lift(5)
        lift.call(4, 'down')
        lift.call(0, 'up')
        self.assertEqual(lift.pending(), [0, 4])

    def test_repeated_requests_change_nothing(self):
        '''Pressing 2 twice and calling (3, 'up') twice leaves pending() == [2, 3] and run() == [2, 3].'''
        lift = Lift(5)
        lift.press(2)
        lift.press(2)
        lift.call(3, 'up')
        lift.call(3, 'up')
        self.assertEqual(lift.pending(), [2, 3])
        self.assertEqual(lift.run(), [2, 3])

    def test_pending_sorted_unique_all_request_types(self):
        '''pending() lists floors with cabin, up or down requests, ascending and without duplicates.'''
        lift = Lift(5)
        lift.press(3)
        lift.call(3, 'up')
        lift.call(1, 'down')
        lift.press(1)
        lift.call(4, 'down')
        self.assertEqual(lift.pending(), [1, 3, 4])

    def test_pending_does_not_change_state(self):
        '''Calling pending() repeatedly does not change the requests: the next step still moves up to floor 1.'''
        lift = Lift(5)
        lift.press(2)
        lift.pending()
        lift.pending()
        self.assertEqual(lift.pending(), [2])
        self.assertEqual(lift.step(), 'up')
        self.assertEqual(lift.floor, 1)


class StepTests(unittest.TestCase):
    def test_step_idle_without_requests(self):
        '''step() with no requests returns 'idle' and leaves floor 0 and direction None.'''
        lift = Lift(3)
        self.assertEqual(lift.step(), 'idle')
        self.assertEqual(lift.floor, 0)
        self.assertIsNone(lift.direction)

    def test_step_open_at_current_floor_without_direction(self):
        '''With direction None and a cabin request on floor 0, step() returns 'open', pending() is empty and direction stays None.'''
        lift = Lift(5)
        lift.press(0)
        self.assertEqual(lift.step(), 'open')
        self.assertEqual(lift.pending(), [])
        self.assertIsNone(lift.direction)
        self.assertEqual(lift.floor, 0)

    def test_call_on_current_floor_opens_without_direction(self):
        '''With direction None, a hall call on the current floor 3 makes step() return 'open' and removes it.'''
        lift = Lift(5, 3)
        lift.call(3, 'down')
        self.assertEqual(lift.step(), 'open')
        self.assertEqual(lift.pending(), [])

    def test_direction_none_open_deletes_all_three_requests(self):
        '''With direction None on floor 2 holding cabin, up and down requests, step() returns 'open' and deletes all three.'''
        lift = Lift(5, 2)
        lift.call(2, 'up')
        lift.call(2, 'down')
        lift.press(2)
        self.assertEqual(lift.step(), 'open')
        self.assertEqual(lift.pending(), [])
        self.assertIsNone(lift.direction)
        self.assertEqual(lift.floor, 2)

    def test_nearest_request_tie_goes_above(self):
        '''From floor 2 with requests on 4 and 0 (equal distance), step() returns 'up' and floor becomes 3.'''
        lift = Lift(6, 2)
        lift.press(4)
        lift.press(0)
        self.assertEqual(lift.step(), 'up')
        self.assertEqual(lift.floor, 3)
        self.assertEqual(lift.direction, 'up')

    def test_nearest_request_closer_below(self):
        '''From floor 2 with requests on 5 and 0, the nearer floor 0 is chosen: step() returns 'down' and floor becomes 1.'''
        lift = Lift(6, 2)
        lift.press(5)
        lift.press(0)
        self.assertEqual(lift.step(), 'down')
        self.assertEqual(lift.floor, 1)
        self.assertEqual(lift.direction, 'down')

    def test_direction_none_moves_one_floor_toward_request(self):
        '''From floor 0 with a cabin request on 3, step() moves to floor 1, returns 'up' and sets direction 'up'.'''
        lift = Lift(5)
        lift.press(3)
        self.assertEqual(lift.step(), 'up')
        self.assertEqual(lift.floor, 1)
        self.assertEqual(lift.direction, 'up')

    def test_moves_down_one_floor_toward_lower_request(self):
        '''From floor 4 with a cabin request on 1, step() moves to floor 3, returns 'down' and sets direction 'down'.'''
        lift = Lift(5, 4)
        lift.press(1)
        self.assertEqual(lift.step(), 'down')
        self.assertEqual(lift.floor, 3)
        self.assertEqual(lift.direction, 'down')

    def test_stops_for_call_in_own_direction(self):
        '''Going up past a request on 2 for 4: steps are 'up', 'up', 'open'; the door opens on 2 and direction stays 'up' with 4 pending.'''
        lift = Lift(5)
        lift.call(2, 'up')
        lift.press(4)
        self.assertEqual(steps(lift, 3), ['up', 'up', 'open'])
        self.assertEqual(lift.floor, 2)
        self.assertEqual(lift.direction, 'up')
        self.assertEqual(lift.pending(), [4])

    def test_down_call_not_served_going_up(self):
        '''Going up toward 4 with a down call on 2: the lift passes floor 2 and the third step is 'up' to floor 3.'''
        lift = Lift(5)
        lift.press(4)
        lift.call(2, 'down')
        self.assertEqual(steps(lift, 3), ['up', 'up', 'up'])
        self.assertEqual(lift.floor, 3)

    def test_only_own_direction_call_deleted(self):
        '''At floor 2 going up with up and down calls there, step() opens and deletes only the up call; pending() is [2, 4].'''
        lift = Lift(5)
        lift.call(2, 'up')
        lift.call(2, 'down')
        lift.press(4)
        self.assertEqual(steps(lift, 3), ['up', 'up', 'open'])
        self.assertEqual(lift.pending(), [2, 4])
        self.assertEqual(lift.direction, 'up')

    def test_down_direction_stops_for_down_call(self):
        '''From floor 4 with a down call on 2: steps are 'down', 'down', 'open' and direction becomes None.'''
        lift = Lift(5, 4)
        lift.call(2, 'down')
        self.assertEqual(steps(lift, 3), ['down', 'down', 'open'])
        self.assertEqual(lift.floor, 2)
        self.assertIsNone(lift.direction)

    def test_reversal_opens_for_call_in_new_direction(self):
        '''Going up to 4 with a cabin press on 4 and a down call on 4: after the cabin stop, the reversal step opens for the down call; direction becomes None.'''
        lift = Lift(5)
        lift.press(4)
        lift.call(4, 'down')
        self.assertEqual(steps(lift, 6), ['up', 'up', 'up', 'up', 'open', 'open'])
        self.assertEqual(lift.floor, 4)
        self.assertIsNone(lift.direction)
        self.assertEqual(lift.pending(), [])

    def test_reversal_moves_in_new_direction(self):
        '''Going up to 4 with a cabin press on 4 and a down call on 1: after the stop on 4 the reversal step moves down to floor 3 and returns 'down'.'''
        lift = Lift(5)
        lift.press(4)
        lift.call(1, 'down')
        self.assertEqual(steps(lift, 6), ['up', 'up', 'up', 'up', 'open', 'down'])
        self.assertEqual(lift.floor, 3)
        self.assertEqual(lift.direction, 'down')

    def test_direction_none_after_last_request_deleted(self):
        '''With only a cabin request on 2, the step that opens on 2 deletes it and direction becomes None.'''
        lift = Lift(5)
        lift.press(2)
        self.assertEqual(steps(lift, 3), ['up', 'up', 'open'])
        self.assertIsNone(lift.direction)
        self.assertEqual(lift.floor, 2)

    def test_direction_kept_while_requests_remain(self):
        '''With cabin requests on 2 and 4, the step opening on 2 keeps direction 'up' because 4 is still pending.'''
        lift = Lift(5)
        lift.press(2)
        lift.press(4)
        self.assertEqual(steps(lift, 3), ['up', 'up', 'open'])
        self.assertEqual(lift.direction, 'up')
        self.assertEqual(lift.pending(), [4])


class RunTests(unittest.TestCase):
    def test_spec_example_returns_5_then_2(self):
        '''Starting at 0 with call(2, 'down') then press(5), run() returns [5, 2].'''
        lift = Lift(6)
        lift.call(2, 'down')
        lift.press(5)
        self.assertEqual(lift.run(), [5, 2])

    def test_run_without_requests_returns_empty(self):
        '''run() on a lift with no requests returns an empty list.'''
        self.assertEqual(Lift(4).run(), [])

    def test_run_returns_open_floors_in_order(self):
        '''Cabin requests on 1 and 3 from floor 0: run() returns [1, 3] in that order.'''
        lift = Lift(5)
        lift.press(1)
        lift.press(3)
        self.assertEqual(lift.run(), [1, 3])

    def test_run_opens_at_start_floor(self):
        '''Lift(5, 2) with a cabin request on 2: run() returns [2].'''
        lift = Lift(5, 2)
        lift.press(2)
        self.assertEqual(lift.run(), [2])

    def test_run_ends_idle_with_no_pending(self):
        '''After run(), pending() is empty, direction is None and the next step() returns 'idle'.'''
        lift = Lift(5)
        lift.press(3)
        lift.call(1, 'down')
        lift.run()
        self.assertEqual(lift.pending(), [])
        self.assertIsNone(lift.direction)
        self.assertEqual(lift.step(), 'idle')


if __name__ == '__main__':
    unittest.main()
