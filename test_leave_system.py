import datetime
import unittest
from leave_system import LeaveSystem, entitlement_days


def d(day, month=5):
    return datetime.date(2030, month, day)


def make_system(limit=1):
    system = LeaveSystem(limit)
    system.set_team_manager('A', 'mgrA')
    system.set_team_manager('B', 'mgrB')
    return system


class EntitlementTests(unittest.TestCase):
    def test_zero_years_gives_zero_days(self):
        '''entitlement_days(0) returns 0 annual leave days (Labour Law 4857 Art. 53: under 1 year gives 0).'''
        self.assertEqual(entitlement_days(0), 0)

    def test_one_year_gives_fourteen_days(self):
        '''entitlement_days(1) returns 14, the start of the 1 to 5 year band.'''
        self.assertEqual(entitlement_days(1), 14)

    def test_five_years_still_fourteen_days(self):
        '''entitlement_days(5) returns 14; 5 years is included in the 1 to 5 band.'''
        self.assertEqual(entitlement_days(5), 14)

    def test_six_years_gives_twenty_days(self):
        '''entitlement_days(6) returns 20, the first year above 5.'''
        self.assertEqual(entitlement_days(6), 20)

    def test_fourteen_years_still_twenty_days(self):
        '''entitlement_days(14) returns 20, the last year below 15.'''
        self.assertEqual(entitlement_days(14), 20)

    def test_fifteen_years_gives_twenty_six_days(self):
        '''entitlement_days(15) returns 26, the start of the 15 years or more band.'''
        self.assertEqual(entitlement_days(15), 26)

    def test_long_service_gives_twenty_six_days(self):
        '''entitlement_days(40) returns 26.'''
        self.assertEqual(entitlement_days(40), 26)

    def test_negative_years_raise_value_error(self):
        '''entitlement_days(-1) raises ValueError.'''
        with self.assertRaises(ValueError):
            entitlement_days(-1)

    def test_longer_service_never_gives_fewer_days(self):
        '''entitlement_days never decreases as years of service grow from 0 to 40.'''
        values = [entitlement_days(y) for y in range(0, 41)]
        for before, after in zip(values, values[1:]):
            self.assertLessEqual(before, after)


class EmployeeTests(unittest.TestCase):
    def test_new_employee_remaining_equals_entitlement(self):
        '''With LeaveSystem(team_limit) and add_employee(employee_id, team, years_of_service), an employee with 3 years has remaining_days 14.'''
        s = make_system()
        s.add_employee('e1', 'A', 3)
        self.assertEqual(s.remaining_days('e1'), 14)

    def test_remaining_unknown_employee_raises_key_error(self):
        '''remaining_days(employee_id) for an unknown employee_id raises KeyError.'''
        s = make_system()
        with self.assertRaises(KeyError):
            s.remaining_days('nobody')


class RequestTests(unittest.TestCase):
    def test_new_request_is_pending(self):
        '''request_leave(employee_id, start, end) returns an int id; request_status(id) is 'pending' for it.'''
        s = make_system()
        s.add_employee('e1', 'A', 3)
        rid = s.request_leave('e1', d(10), d(14))
        self.assertEqual(s.request_status(rid), 'pending')

    def test_end_before_start_raises_value_error(self):
        '''request_leave(employee_id, start, end) with end before start raises ValueError.'''
        s = make_system()
        s.add_employee('e1', 'A', 3)
        with self.assertRaises(ValueError):
            s.request_leave('e1', d(14), d(10))

    def test_single_day_request_is_accepted(self):
        '''request_leave with start equal to end (one day, both inclusive) returns an id whose status is 'pending'.'''
        s = make_system()
        s.add_employee('e1', 'A', 3)
        rid = s.request_leave('e1', d(10), d(10))
        self.assertEqual(s.request_status(rid), 'pending')

    def test_unknown_employee_request_raises_key_error(self):
        '''request_leave for an unknown employee_id raises KeyError.'''
        s = make_system()
        with self.assertRaises(KeyError):
            s.request_leave('nobody', d(10), d(14))

    def test_pending_request_does_not_reduce_remaining(self):
        '''A pending 5-day request leaves remaining_days at 14 for an employee with 3 years of service.'''
        s = make_system()
        s.add_employee('e1', 'A', 3)
        s.request_leave('e1', d(10), d(14))
        self.assertEqual(s.remaining_days('e1'), 14)


class DecisionTests(unittest.TestCase):
    def test_team_manager_approval_reduces_remaining(self):
        '''With set_team_manager('A', 'mgrA'), decide(id, 'mgrA', True) makes request_status 'approved' and remaining_days 9 (10-14 May is 5 inclusive days from 14).'''
        s = make_system()
        s.add_employee('e1', 'A', 3)
        rid = s.request_leave('e1', d(10), d(14))
        s.decide(rid, 'mgrA', True)
        self.assertEqual(s.request_status(rid), 'approved')
        self.assertEqual(s.remaining_days('e1'), 9)

    def test_team_manager_rejection_keeps_remaining(self):
        '''With set_team_manager('A', 'mgrA'), decide(id, 'mgrA', False) makes request_status 'rejected' and remaining_days stays 14.'''
        s = make_system()
        s.add_employee('e1', 'A', 3)
        rid = s.request_leave('e1', d(10), d(14))
        s.decide(rid, 'mgrA', False)
        self.assertEqual(s.request_status(rid), 'rejected')
        self.assertEqual(s.remaining_days('e1'), 14)

    def test_other_manager_cannot_decide(self):
        '''decide(id, 'mgrB', True) for a team A request raises ValueError and request_status stays 'pending'.'''
        s = make_system()
        s.add_employee('e1', 'A', 3)
        rid = s.request_leave('e1', d(10), d(14))
        with self.assertRaises(ValueError):
            s.decide(rid, 'mgrB', True)
        self.assertEqual(s.request_status(rid), 'pending')

    def test_unknown_request_decision_raises_key_error(self):
        '''decide(request_id, manager_id, approve) with an unknown request_id raises KeyError.'''
        s = make_system()
        with self.assertRaises(KeyError):
            s.decide(999, 'mgrA', True)


class TeamLimitTests(unittest.TestCase):
    def test_approved_overlap_refuses_new_request_at_limit_one(self):
        '''With team limit 1, a request overlapping an approved request of the same team raises ValueError at request_leave.'''
        s = make_system(1)
        s.add_employee('e1', 'A', 3)
        s.add_employee('e2', 'A', 3)
        r1 = s.request_leave('e1', d(10), d(14))
        s.decide(r1, 'mgrA', True)
        with self.assertRaises(ValueError):
            s.request_leave('e2', d(12), d(16))

    def test_shared_single_day_counts_as_conflict(self):
        '''Periods 10-14 and 14-16 May share 14 May, so with team limit 1 the second request_leave raises ValueError.'''
        s = make_system(1)
        s.add_employee('e1', 'A', 3)
        s.add_employee('e2', 'A', 3)
        r1 = s.request_leave('e1', d(10), d(14))
        s.decide(r1, 'mgrA', True)
        with self.assertRaises(ValueError):
            s.request_leave('e2', d(14), d(16))

    def test_adjacent_period_is_allowed(self):
        '''Periods 10-14 and 15-16 May share no day, so with team limit 1 the second request is pending.'''
        s = make_system(1)
        s.add_employee('e1', 'A', 3)
        s.add_employee('e2', 'A', 3)
        r1 = s.request_leave('e1', d(10), d(14))
        s.decide(r1, 'mgrA', True)
        r2 = s.request_leave('e2', d(15), d(16))
        self.assertEqual(s.request_status(r2), 'pending')

    def test_limit_two_allows_two_and_refuses_third(self):
        '''With team limit 2, two overlapping approved requests are allowed and a third overlapping request raises ValueError.'''
        s = make_system(2)
        for name in ('e1', 'e2', 'e3'):
            s.add_employee(name, 'A', 3)
        r1 = s.request_leave('e1', d(10), d(14))
        s.decide(r1, 'mgrA', True)
        r2 = s.request_leave('e2', d(12), d(16))
        s.decide(r2, 'mgrA', True)
        self.assertEqual(s.request_status(r2), 'approved')
        with self.assertRaises(ValueError):
            s.request_leave('e3', d(13), d(13))

    def test_other_team_leave_does_not_count(self):
        '''Approved leave of team B does not block a team A request with team limit 1; the request is pending.'''
        s = make_system(1)
        s.add_employee('e1', 'B', 3)
        s.add_employee('e2', 'A', 3)
        r1 = s.request_leave('e1', d(10), d(14))
        s.decide(r1, 'mgrB', True)
        r2 = s.request_leave('e2', d(12), d(16))
        self.assertEqual(s.request_status(r2), 'pending')

    def test_rejected_leave_does_not_count(self):
        '''A rejected request does not occupy a team slot: with team limit 1 an overlapping request can be approved.'''
        s = make_system(1)
        s.add_employee('e1', 'A', 3)
        s.add_employee('e2', 'A', 3)
        r1 = s.request_leave('e1', d(10), d(14))
        s.decide(r1, 'mgrA', False)
        r2 = s.request_leave('e2', d(12), d(16))
        s.decide(r2, 'mgrA', True)
        self.assertEqual(s.request_status(r2), 'approved')

    def test_pending_requests_do_not_block_each_other(self):
        '''Two overlapping pending requests of the same team both have status 'pending' with team limit 1.'''
        s = make_system(1)
        s.add_employee('e1', 'A', 3)
        s.add_employee('e2', 'A', 3)
        r1 = s.request_leave('e1', d(10), d(14))
        r2 = s.request_leave('e2', d(12), d(16))
        self.assertEqual(s.request_status(r1), 'pending')
        self.assertEqual(s.request_status(r2), 'pending')

    def test_approval_rechecks_limit(self):
        '''With team limit 1 and two overlapping pending requests, approving the second after the first raises ValueError and it stays 'pending'.'''
        s = make_system(1)
        s.add_employee('e1', 'A', 3)
        s.add_employee('e2', 'A', 3)
        r1 = s.request_leave('e1', d(10), d(14))
        r2 = s.request_leave('e2', d(12), d(16))
        s.decide(r1, 'mgrA', True)
        with self.assertRaises(ValueError):
            s.decide(r2, 'mgrA', True)
        self.assertEqual(s.request_status(r2), 'pending')


class ReportTests(unittest.TestCase):
    def test_report_lists_employees_sorted_by_id(self):
        '''report() returns one dict per employee with keys employee_id, team, entitlement, remaining, sorted by employee_id (e2 registered first).'''
        s = make_system()
        s.add_employee('e2', 'B', 6)
        s.add_employee('e1', 'A', 0)
        self.assertEqual(s.report(), [
            {'employee_id': 'e1', 'team': 'A', 'entitlement': 0, 'remaining': 0},
            {'employee_id': 'e2', 'team': 'B', 'entitlement': 20, 'remaining': 20},
        ])

    def test_report_remaining_after_approval(self):
        '''report() dicts have keys 'entitlement' and 'remaining'; after approving a 5-day request of an employee with 3 years, remaining is 9.'''
        s = make_system()
        s.add_employee('e1', 'A', 3)
        rid = s.request_leave('e1', d(10), d(14))
        s.decide(rid, 'mgrA', True)
        report = s.report()
        self.assertEqual(report[0]['remaining'], 9)
        self.assertEqual(report[0]['entitlement'], 14)


if __name__ == '__main__':
    unittest.main()
