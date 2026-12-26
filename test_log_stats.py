import unittest
from log_stats import analyze_log
from program_runner import run_program

PATH_PREFIX = '/tmp/la_test_'
SPIKE_START = 971186100
BS = chr(92)


def _line(ip, hh, mm, ss, status):
    return '%s - - [10/Oct/2000:%02d:%02d:%02d +0000] "GET /x HTTP/1.1" %d 100 "-" "agent/1.0"\n' % (ip, hh, mm, ss, status)


def _write(name, lines):
    path = PATH_PREFIX + name + '.log'
    with open(path, 'w') as f:
        f.writelines(lines)
    return path


def _window_lines(counts):
    lines = []
    for i, c in enumerate(counts):
        for k in range(c):
            lines.append(_line('10.0.0.1', 13, 55 + i, k, 200))
    return lines


class AnalyzeTests(unittest.TestCase):
    def test_error_rate_counts_only_5xx(self):
        '''Error rate is the share of 5xx responses over all requests: 2 of 5 requests (500, 503) gives 0.4; 404 and 301 are not errors.'''
        lines = [_line('10.0.0.1', 13, 0, 0, 200), _line('10.0.0.1', 13, 0, 1, 404),
                 _line('10.0.0.1', 13, 0, 2, 500), _line('10.0.0.1', 13, 0, 3, 503),
                 _line('10.0.0.1', 13, 0, 4, 301)]
        r = analyze_log(_write('rate', lines))
        self.assertAlmostEqual(r.error_rate, 0.4)

    def test_error_rate_zero_without_5xx(self):
        '''When no request has a 5xx status (only 200 and 404), the error rate is 0.0.'''
        lines = [_line('10.0.0.1', 13, 0, 0, 200), _line('10.0.0.1', 13, 0, 1, 404)]
        r = analyze_log(_write('zero', lines))
        self.assertEqual(r.error_rate, 0.0)

    def test_total_requests_counts_all(self):
        '''total_requests is the number of request lines in the file: 11 for the spike data set.'''
        r = analyze_log(_write('total', _window_lines([7, 1, 1, 1, 1])))
        self.assertEqual(r.total_requests, 11)

    def test_ip_counts_per_address(self):
        '''ip_counts maps each IP address to its request count: two requests from 10.0.0.1 and one from 10.0.0.2.'''
        lines = [_line('10.0.0.1', 13, 0, 0, 200), _line('10.0.0.2', 13, 0, 1, 200),
                 _line('10.0.0.1', 13, 0, 2, 200)]
        r = analyze_log(_write('ips', lines))
        self.assertEqual(dict(r.ip_counts), {'10.0.0.1': 2, '10.0.0.2': 1})

    def test_spike_reported_above_three_times_average(self):
        '''A window with 7 requests when the windows have counts 7,1,1,1,1 (average 2.2, factor 3) is reported as spikes == [(971186100, 7)].'''
        r = analyze_log(_write('spike', _window_lines([7, 1, 1, 1, 1])))
        self.assertEqual(r.spikes, [(SPIKE_START, 7)])

    def test_spike_not_reported_at_exactly_three_times(self):
        '''With window counts 6,1,1,1,1 (average 2) a window of 6 is exactly 3 times the average, not more, so spikes is empty.'''
        r = analyze_log(_write('nospike', _window_lines([6, 1, 1, 1, 1])))
        self.assertEqual(r.spikes, [])

    def test_spike_window_starts_aligned_to_minute_by_default(self):
        '''With the default window of 60 seconds, a spike window starts at the minute boundary: epoch 971186100 for 13:55:00 UTC.'''
        r = analyze_log(_write('default', _window_lines([7, 1, 1, 1, 1])))
        self.assertEqual(r.spikes[0][0], SPIKE_START)

    def test_larger_window_merges_requests(self):
        '''With window_seconds 3600 the requests from 13:55 to 13:59 fall into one window, so there is no spike and spikes is empty.'''
        r = analyze_log(_write('hour', _window_lines([7, 1, 1, 1, 1])), 3600)
        self.assertEqual(r.spikes, [])

    def test_window_seconds_one_accepted(self):
        '''window_seconds 1 is a valid positive integer: analyze_log returns the total of 11 requests.'''
        r = analyze_log(_write('one', _window_lines([7, 1, 1, 1, 1])), 1)
        self.assertEqual(r.total_requests, 11)

    def test_window_seconds_zero_is_value_error(self):
        '''window_seconds 0 raises ValueError.'''
        path = _write('zero_w', _window_lines([1]))
        with self.assertRaises(ValueError):
            analyze_log(path, 0)

    def test_window_seconds_negative_is_value_error(self):
        '''window_seconds -5 raises ValueError.'''
        path = _write('neg_w', _window_lines([1]))
        with self.assertRaises(ValueError):
            analyze_log(path, -5)

    def test_missing_file_raises_file_not_found(self):
        '''A path that does not exist raises FileNotFoundError.'''
        with self.assertRaises(FileNotFoundError):
            analyze_log('/tmp/la_test_no_such_file_xyz.log')

    def test_large_file_read_as_stream(self):
        '''A 30000-line file is analysed completely: total 30000, error rate 0.1 (every 10th line is 500), one IP with 30000 requests.'''
        lines = []
        for i in range(30000):
            status = 500 if i % 10 == 0 else 200
            lines.append(_line('10.0.0.1', 13, (i // 60) % 60, i % 60, status))
        r = analyze_log(_write('large', lines))
        self.assertEqual(r.total_requests, 30000)
        self.assertAlmostEqual(r.error_rate, 0.1)
        self.assertEqual(dict(r.ip_counts), {'10.0.0.1': 30000})

    def test_escaped_quote_in_request_counted(self):
        '''A valid line whose request field contains a backslash-escaped double quote is counted: total_requests 2 and ip_counts {10.0.0.1: 1, 10.0.0.2: 1}.'''
        lines = ['10.0.0.1 - - [10/Oct/2000:13:55:00 +0000] "GET /a' + BS + '"b HTTP/1.1" 200 100 "-" "agent/1.0"\n', _line('10.0.0.2', 13, 55, 1, 200)]
        r = analyze_log(_write('esc_req', lines))
        self.assertEqual(r.total_requests, 2)
        self.assertEqual(dict(r.ip_counts), {'10.0.0.1': 1, '10.0.0.2': 1})

    def test_escaped_quote_in_referrer_and_agent_counted(self):
        '''A valid line whose referrer and user-agent fields contain backslash-escaped quotes is counted: total_requests 2 and error_rate 0.5 for one 500 of two.'''
        lines = ['10.0.0.1 - - [10/Oct/2000:13:55:00 +0000] "GET /a HTTP/1.1" 500 100 "http://e.com/' + BS + '"q' + BS + '"" "Agent ' + BS + '"x' + BS + '""\n', _line('10.0.0.2', 13, 55, 1, 200)]
        r = analyze_log(_write('esc_ref', lines))
        self.assertEqual(r.total_requests, 2)
        self.assertAlmostEqual(r.error_rate, 0.5)

    def test_unreadable_lines_counted_blank_not(self):
        '''Unreadable non-blank lines are skipped and counted in unreadable_lines (2 here); blank lines are not counted; total_requests 2, error_count 1.'''
        lines = [_line('10.0.0.1', 13, 55, 0, 200), 'this is not a log line\n', '\n',
                 '10.0.0.1 - - [99/Foo/2000:13:55:00 +0000] "GET /x HTTP/1.1" 200 100\n', _line('10.0.0.1', 13, 55, 1, 500)]
        r = analyze_log(_write('unread', lines))
        self.assertEqual(r.total_requests, 2)
        self.assertEqual(r.error_count, 1)
        self.assertEqual(r.unreadable_lines, 2)

    def test_empty_window_counts_in_average(self):
        '''Windows 13:55 (7 requests) and 13:59 (1 request) with 13:56-13:58 empty: the 5 windows give average 1.6, so spikes == [(971186100, 7)].'''
        lines = _window_lines([7]) + [_line('10.0.0.1', 13, 59, 0, 200)]
        r = analyze_log(_write('gap_spike', lines))
        self.assertEqual(r.spikes, [(SPIKE_START, 7)])

    def test_empty_window_exactly_three_times_no_spike(self):
        '''Windows 13:55 (3 requests) and 13:59 (2 requests) with 3 empty windows between: average 1, a window of 3 is exactly 3 times it, so spikes is empty.'''
        lines = _window_lines([3]) + [_line('10.0.0.1', 13, 59, 0, 200), _line('10.0.0.1', 13, 59, 1, 200)]
        r = analyze_log(_write('gap_exact', lines))
        self.assertEqual(r.spikes, [])

    def test_gap_average_uses_timestamps_not_line_order(self):
        '''The 13:59 request written before the 13:55 requests gives the same result as in time order: spikes == [(971186100, 7)].'''
        lines = [_line('10.0.0.1', 13, 59, 0, 200)] + _window_lines([7])
        r = analyze_log(_write('gap_order', lines))
        self.assertEqual(r.spikes, [(SPIKE_START, 7)])

    def test_long_gap_between_requests_handled(self):
        '''Two requests 100 years apart (10/Oct/2000 and 10/Oct/2100) with 7 requests in the first minute: total_requests 8 and the first spike is (971186100, 7).'''
        lines = _window_lines([7]) + ['10.0.0.1 - - [10/Oct/2100:13:55:00 +0000] "GET /x HTTP/1.1" 200 100 "-" "agent/1.0"\n']
        r = analyze_log(_write('long_gap', lines))
        self.assertEqual(r.total_requests, 8)
        self.assertEqual(r.spikes[0], (SPIKE_START, 7))

    def test_min_requests_keeps_spike_at_minimum(self):
        '''With min_requests=7 on windows 7,1,1,1,1 the spike of 7 is kept (7 is the minimum, inclusive) and spikes == [(971186100, 7)].'''
        r = analyze_log(_write('min_keep', _window_lines([7, 1, 1, 1, 1])), min_requests=7)
        self.assertEqual(r.spikes, [(SPIKE_START, 7)])

    def test_min_requests_above_count_drops_spike(self):
        '''With min_requests=8 on windows 7,1,1,1,1 the window of 7 is below the minimum, so spikes is empty.'''
        r = analyze_log(_write('min_drop', _window_lines([7, 1, 1, 1, 1])), min_requests=8)
        self.assertEqual(r.spikes, [])

    def test_min_requests_none_is_default(self):
        '''analyze_log with min_requests=None gives the same spikes as without the argument: spikes == [(971186100, 7)] for windows 7,1,1,1,1.'''
        r = analyze_log(_write('min_none', _window_lines([7, 1, 1, 1, 1])), min_requests=None)
        self.assertEqual(r.spikes, [(SPIKE_START, 7)])

    def test_min_requests_does_not_change_counts(self):
        '''With min_requests=100 on the 11-request data set, total_requests is 11, error_rate 0.0, ip_counts {10.0.0.1: 11} and unreadable_lines 0.'''
        r = analyze_log(_write('min_counts', _window_lines([7, 1, 1, 1, 1])), min_requests=100)
        self.assertEqual(r.total_requests, 11)
        self.assertEqual(r.error_rate, 0.0)
        self.assertEqual(dict(r.ip_counts), {'10.0.0.1': 11})
        self.assertEqual(r.unreadable_lines, 0)


class ProgramTests(unittest.TestCase):
    def test_program_shows_all_three_results(self):
        '''One run on an 11-line log shows 'requests: 11', 'error rate: 27.3%', '10.0.0.1: 7 requests', '10.0.0.2: 3 requests' and 'spike window_start=2000-10-10 13:55:00 UTC count=7'.'''
        run_program(self, 'log_report.py', args=['access.log'], files={'access.log': ('10.0.0.1 - - [10/Oct/2000:13:55:00 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:01 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:02 +0000] "GET /a HTTP/1.1" 503 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:03 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:04 +0000] "GET /a HTTP/1.1" 503 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:05 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:06 +0000] "GET /a HTTP/1.1" 503 100\n'
            '10.0.0.2 - - [10/Oct/2000:13:56:00 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.2 - - [10/Oct/2000:13:57:00 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.2 - - [10/Oct/2000:13:58:00 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.3 - - [10/Oct/2000:13:59:00 +0000] "GET /a HTTP/1.1" 200 100\n')}, shows=['requests: 11', 'error rate: 27.3%', '10.0.0.1: 7 requests', '10.0.0.2: 3 requests', 'spike window_start=2000-10-10 13:55:00 UTC count=7'])

    def test_program_window_option_merges_requests(self):
        '''With --window 3600 the same 11-line log has no spike: the output shows 'requests: 11' and does not show 'spike window_start'.'''
        run_program(self, 'log_report.py', args=['access.log', '--window', '3600'], files={'access.log': ('10.0.0.1 - - [10/Oct/2000:13:55:00 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:01 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:02 +0000] "GET /a HTTP/1.1" 503 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:03 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:04 +0000] "GET /a HTTP/1.1" 503 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:05 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.1 - - [10/Oct/2000:13:55:06 +0000] "GET /a HTTP/1.1" 503 100\n'
            '10.0.0.2 - - [10/Oct/2000:13:56:00 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.2 - - [10/Oct/2000:13:57:00 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.2 - - [10/Oct/2000:13:58:00 +0000] "GET /a HTTP/1.1" 200 100\n'
            '10.0.0.3 - - [10/Oct/2000:13:59:00 +0000] "GET /a HTTP/1.1" 200 100\n')}, shows=['requests: 11'], hides=['spike window_start'])

    def test_program_missing_file_exit_2(self):
        '''A log path that does not exist shows 'no such file' and ends with exit code 2.'''
        run_program(self, 'log_report.py', args=['missing.log'], exit_code=2, shows=['no such file'])

    def test_program_bad_window_exit_2(self):
        '''--window 0 is not a positive integer: the program ends with exit code 2.'''
        run_program(self, 'log_report.py', args=['access.log', '--window', '0'], files={'access.log': '10.0.0.1 - - [10/Oct/2000:13:55:00 +0000] "GET /a HTTP/1.1" 200 100\n'}, exit_code=2)

    def test_program_shows_unreadable_line_count(self):
        '''A log with 2 readable lines, 1 unreadable non-blank line and 1 blank line shows 'requests: 2' and 'unreadable lines: 1'.'''
        run_program(self, 'log_report.py', args=['access.log'], files={'access.log': '10.0.0.1 - - [10/Oct/2000:13:55:00 +0000] "GET /a HTTP/1.1" 200 100\ngarbage line here\n\n10.0.0.2 - - [10/Oct/2000:13:55:01 +0000] "GET /a HTTP/1.1" 200 100\n'}, shows=['requests: 2', 'unreadable lines: 1'])

    def test_program_escaped_quote_line_counted(self):
        '''A log whose second line has a backslash-escaped quote in the request shows 'requests: 2' and 'error rate: 50.0%' for one 500 among two.'''
        run_program(self, 'log_report.py', args=['access.log'], files={'access.log': '10.0.0.1 - - [10/Oct/2000:13:55:00 +0000] "GET /a HTTP/1.1" 500 100\n10.0.0.2 - - [10/Oct/2000:13:55:01 +0000] "GET /a\\"b HTTP/1.1" 200 100 "-" "agent"\n'}, shows=['requests: 2', 'error rate: 50.0%'])

    def test_program_spike_time_shown_as_utc(self):
        '''A spike window of 13:55:00 with 4 requests (one more request at 13:59) is shown as 'spike window_start=2000-10-10 13:55:00 UTC count=4' and not as the epoch number.'''
        run_program(self, 'log_report.py', args=['access.log'], files={'access.log': '10.0.0.1 - - [10/Oct/2000:13:55:00 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:55:01 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:55:02 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:55:03 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:59:00 +0000] "GET /a HTTP/1.1" 200 100\n'}, shows=['spike window_start=2000-10-10 13:55:00 UTC count=4'], hides=['spike window_start=971186100'])

    def test_program_no_future_warning(self):
        '''Running the program on a one-line log shows 'requests: 1' and no FutureWarning text.'''
        run_program(self, 'log_report.py', args=['access.log'], files={'access.log': '10.0.0.1 - - [10/Oct/2000:13:55:00 +0000] "GET /a HTTP/1.1" 200 100\n'}, shows=['requests: 1'], hides=['FutureWarning'])

    def test_program_min_requests_keeps_spike_at_minimum(self):
        '''With --min-requests 4 a spike window of 13:55:00 with 4 requests is still shown as 'spike window_start=2000-10-10 13:55:00 UTC count=4'.'''
        run_program(self, 'log_report.py', args=['access.log', '--min-requests', '4'], files={'access.log': '10.0.0.1 - - [10/Oct/2000:13:55:00 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:55:01 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:55:02 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:55:03 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:59:00 +0000] "GET /a HTTP/1.1" 200 100\n'}, shows=['spike window_start=2000-10-10 13:55:00 UTC count=4'])

    def test_program_min_requests_hides_small_spike(self):
        '''With --min-requests 5 the same log shows 'requests: 5' and does not show 'spike window_start' because the window of 4 requests is below the minimum.'''
        run_program(self, 'log_report.py', args=['access.log', '--min-requests', '5'], files={'access.log': '10.0.0.1 - - [10/Oct/2000:13:55:00 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:55:01 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:55:02 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:55:03 +0000] "GET /a HTTP/1.1" 200 100\n10.0.0.1 - - [10/Oct/2000:13:59:00 +0000] "GET /a HTTP/1.1" 200 100\n'}, shows=['requests: 5'], hides=['spike window_start'])


if __name__ == '__main__':
    unittest.main()
