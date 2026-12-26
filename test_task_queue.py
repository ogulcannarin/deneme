import asyncio
import unittest

from task_queue import TaskQueue


class FakeSleep:
    def __init__(self):
        self.delays = []

    async def __call__(self, delay):
        self.delays.append(delay)


def make_queue():
    sleep = FakeSleep()
    return TaskQueue(sleep=sleep), sleep


def run_queue(queue, handler, workers=1):
    asyncio.run(queue.run(handler, workers=workers))


class DistributionTests(unittest.TestCase):
    def test_run_without_tasks_returns_and_calls_nothing(self):
        '''Görev yokken await run(handler, workers=2) hemen döner; handler çağrılmaz, dead_letters() [] döner.'''
        q, _ = make_queue()
        calls = []

        async def handler(payload):
            calls.append(payload)
            return payload

        run_queue(q, handler, workers=2)
        self.assertEqual(calls, [])
        self.assertEqual(q.dead_letters(), [])

    def test_each_task_is_processed_once_by_one_worker(self):
        '''submit(id, payload, max_attempts, base_delay, timeout) ile 6 görev, run(handler, workers=3) ile işlenir; her payload tam bir kez verilir, her görev succeeded olur.'''
        q, _ = make_queue()
        calls = []

        async def handler(payload):
            await asyncio.sleep(0)
            calls.append(payload)
            return payload

        for i in range(6):
            q.submit('t%d' % i, i, 3, 0.5, 1.0)
        run_queue(q, handler, workers=3)
        self.assertEqual(sorted(calls), list(range(6)))
        for i in range(6):
            self.assertEqual(q.state('t%d' % i), 'succeeded')

    def test_several_workers_run_attempts_at_the_same_time(self):
        '''run(handler, workers=3) ile 6 görevde handler aynı anda tam 3 kez çalışır, hiçbir zaman 3'ten fazla değil.'''
        q, _ = make_queue()
        inflight = [0, 0]

        async def handler(payload):
            inflight[0] += 1
            inflight[1] = max(inflight[1], inflight[0])
            await asyncio.sleep(0)
            await asyncio.sleep(0)
            inflight[0] -= 1
            return payload

        for i in range(6):
            q.submit('t%d' % i, i, 3, 0.5, 1.0)
        run_queue(q, handler, workers=3)
        for i in range(6):
            self.assertEqual(q.state('t%d' % i), 'succeeded')
        self.assertEqual(inflight[1], 3)


class SuccessTests(unittest.TestCase):
    def test_successful_task_has_result_and_no_delay(self):
        '''submit('a', 21, 3, 0.5, 1.0) sonrası state 'queued'; run ile state 'succeeded', result 42, attempts 1, sleep çağrısı yok.'''
        q, sleep = make_queue()

        async def handler(payload):
            return payload * 2

        q.submit('a', 21, 3, 0.5, 1.0)
        self.assertEqual(q.state('a'), 'queued')
        run_queue(q, handler)
        self.assertEqual(q.state('a'), 'succeeded')
        self.assertEqual(q.result('a'), 42)
        self.assertEqual(q.attempts('a'), 1)
        self.assertEqual(sleep.delays, [])

    def test_succeeded_task_is_never_run_again(self):
        '''submit('a', 1, 3, 0.5, 1.0) sonrası run(handler) iki kez çağrılınca handler yalnızca bir kez (payload 1) çalışır; state 'succeeded', result 'ok'.'''
        q, _ = make_queue()
        calls = []

        async def handler(payload):
            calls.append(payload)
            return 'ok'

        q.submit('a', 1, 3, 0.5, 1.0)
        run_queue(q, handler)
        run_queue(q, handler)
        self.assertEqual(calls, [1])
        self.assertEqual(q.state('a'), 'succeeded')
        self.assertEqual(q.result('a'), 'ok')


class RetryTests(unittest.TestCase):
    def test_failed_attempt_is_retried_and_succeeds(self):
        '''İlk deneme ValueError fırlatır, ikinci deneme 'ok' dönerse state 'succeeded', result 'ok', attempts 2.'''
        q, _ = make_queue()
        calls = []

        async def handler(payload):
            calls.append(payload)
            if len(calls) == 1:
                raise ValueError('boom')
            return 'ok'

        q.submit('a', 1, 3, 0.5, 1.0)
        run_queue(q, handler)
        self.assertEqual(len(calls), 2)
        self.assertEqual(q.state('a'), 'succeeded')
        self.assertEqual(q.result('a'), 'ok')
        self.assertEqual(q.attempts('a'), 2)

    def test_max_attempts_counts_every_attempt_including_first(self):
        '''submit ile max_attempts=3, her zaman hata: handler tam 3 kez çağrılır, attempts 3, state 'dead', dead_letters() ['a'].'''
        q, _ = make_queue()
        calls = []

        async def handler(payload):
            calls.append(payload)
            raise ValueError('always')

        q.submit('a', 1, 3, 0.5, 1.0)
        run_queue(q, handler)
        self.assertEqual(len(calls), 3)
        self.assertEqual(q.attempts('a'), 3)
        self.assertEqual(q.state('a'), 'dead')
        self.assertEqual(q.dead_letters(), ['a'])

    def test_single_allowed_attempt_goes_to_dlq_without_delay(self):
        '''max_attempts=1 ile hata: handler 1 kez çağrılır, state 'dead', dead_letters() ['a'], sleep çağrısı yok (sleep(delay) ile izlenir).'''
        q, sleep = make_queue()
        calls = []

        async def handler(payload):
            calls.append(payload)
            raise ValueError('once')

        q.submit('a', 1, 1, 0.5, 1.0)
        run_queue(q, handler)
        self.assertEqual(len(calls), 1)
        self.assertEqual(q.state('a'), 'dead')
        self.assertEqual(q.dead_letters(), ['a'])
        self.assertEqual(sleep.delays, [])

    def test_backoff_delay_doubles_after_each_failure(self):
        '''TaskQueue(sleep=...) ile base_delay=0.5, max_attempts=4, hep hata: sleep(delay) çağrıları tam [0.5, 1.0, 2.0]; son hatadan sonra bekleme yok.'''
        q, sleep = make_queue()
        calls = []

        async def handler(payload):
            calls.append(payload)
            raise ValueError('fail')

        q.submit('a', 1, 4, 0.5, 1.0)
        run_queue(q, handler)
        self.assertEqual(len(calls), 4)
        self.assertEqual(sleep.delays, [0.5, 1.0, 2.0])

    def test_first_retry_waits_exactly_base_delay(self):
        '''base_delay=0.25, max_attempts=2, hep hata: sleep(delay) çağrıları tam [0.25]; state 'dead'.'''
        q, sleep = make_queue()

        async def handler(payload):
            raise ValueError('fail')

        q.submit('a', 1, 2, 0.25, 1.0)
        run_queue(q, handler)
        self.assertEqual(sleep.delays, [0.25])
        self.assertEqual(q.state('a'), 'dead')

    def test_delays_only_for_failed_attempts_before_success(self):
        '''max_attempts=5, base_delay=0.5, iki hatadan sonra başarılı: sleep(delay) çağrıları tam [0.5, 1.0], state 'succeeded', attempts 3.'''
        q, sleep = make_queue()
        calls = []

        async def handler(payload):
            calls.append(payload)
            if len(calls) <= 2:
                raise ValueError('fail')
            return 'ok'

        q.submit('a', 1, 5, 0.5, 1.0)
        run_queue(q, handler)
        self.assertEqual(sleep.delays, [0.5, 1.0])
        self.assertEqual(q.state('a'), 'succeeded')
        self.assertEqual(q.attempts('a'), 3)


class TimeoutTests(unittest.TestCase):
    def test_timed_out_attempt_counts_as_failed_and_is_retried(self):
        '''timeout=0.01 aşılan deneme başarısız sayılır ve yeniden denenir; ikinci deneme 'ok' ile state 'succeeded', attempts 2.'''
        q, _ = make_queue()
        calls = []

        async def handler(payload):
            calls.append(payload)
            if len(calls) == 1:
                await asyncio.Event().wait()
            return 'ok'

        q.submit('a', 1, 3, 0.5, 0.01)
        run_queue(q, handler)
        self.assertEqual(len(calls), 2)
        self.assertEqual(q.state('a'), 'succeeded')
        self.assertEqual(q.attempts('a'), 2)

    def test_timed_out_attempt_finishes_before_retry_starts(self):
        '''timeout=0.01 aşılan deneme bitmeden aynı görevin yeni denemesi başlamaz; handler 2 kez çağrılır, en fazla 1 eşzamanlı.'''
        q, _ = make_queue()
        state = {'inflight': 0, 'max': 0, 'calls': 0}

        async def handler(payload):
            state['calls'] += 1
            n = state['calls']
            state['inflight'] += 1
            state['max'] = max(state['max'], state['inflight'])
            try:
                if n == 1:
                    await asyncio.Event().wait()
                return 'ok'
            finally:
                state['inflight'] -= 1

        q.submit('a', 1, 3, 0.5, 0.01)
        run_queue(q, handler)
        self.assertEqual(state['calls'], 2)
        self.assertEqual(state['max'], 1)
        self.assertEqual(q.state('a'), 'succeeded')

    def test_timeout_on_every_attempt_moves_task_to_dlq(self):
        '''timeout=0.01, max_attempts=2, her deneme zaman aşımı: attempts 2, state 'dead', dead_letters() ['a'].'''
        q, _ = make_queue()
        calls = []

        async def handler(payload):
            calls.append(payload)
            await asyncio.Event().wait()

        q.submit('a', 1, 2, 0.5, 0.01)
        run_queue(q, handler)
        self.assertEqual(len(calls), 2)
        self.assertEqual(q.attempts('a'), 2)
        self.assertEqual(q.state('a'), 'dead')
        self.assertEqual(q.dead_letters(), ['a'])


class DeadLetterTests(unittest.TestCase):
    def test_dead_letters_lists_failed_tasks_in_failure_order(self):
        '''Tek worker ile a (max 1, hata), b (başarılı), c (max 1, hata): dead_letters() ['a', 'c']; b state 'succeeded'.'''
        q, _ = make_queue()

        async def handler(payload):
            if payload in ('a', 'c'):
                raise ValueError('fail')
            return payload

        q.submit('a', 'a', 1, 0.5, 1.0)
        q.submit('b', 'b', 1, 0.5, 1.0)
        q.submit('c', 'c', 1, 0.5, 1.0)
        run_queue(q, handler, workers=1)
        self.assertEqual(q.dead_letters(), ['a', 'c'])
        self.assertEqual(q.state('b'), 'succeeded')

    def test_dead_letters_empty_when_all_tasks_succeed(self):
        '''Tüm görevler başarılıysa run sonrası dead_letters() boş liste [] döner.'''
        q, _ = make_queue()

        async def handler(payload):
            return payload

        q.submit('a', 1, 2, 0.5, 1.0)
        q.submit('b', 2, 2, 0.5, 1.0)
        run_queue(q, handler)
        self.assertEqual(q.dead_letters(), [])

    def test_dead_task_is_not_run_again(self):
        '''max_attempts=1 ile DLQ'ya düşen görev, run(handler) iki kez çağrılınca yalnızca bir kez çalışır; state 'dead', dead_letters() ['a'].'''
        q, _ = make_queue()
        calls = []

        async def handler(payload):
            calls.append(payload)
            raise ValueError('fail')

        q.submit('a', 1, 1, 0.5, 1.0)
        run_queue(q, handler)
        run_queue(q, handler)
        self.assertEqual(len(calls), 1)
        self.assertEqual(q.state('a'), 'dead')
        self.assertEqual(q.dead_letters(), ['a'])

    def test_failed_then_retried_task_is_not_a_duplicate(self):
        '''x ilk denemede hata, sonra başarılı; 3 worker ile x ve y succeeded, handler x için 2 kez, y için 1 kez; dead_letters() [].'''
        q, _ = make_queue()
        calls = []

        async def handler(payload):
            calls.append(payload)
            if payload == 'x' and calls.count('x') == 1:
                raise ValueError('first')
            await asyncio.sleep(0)
            return payload

        q.submit('x', 'x', 3, 0.5, 1.0)
        q.submit('y', 'y', 3, 0.5, 1.0)
        run_queue(q, handler, workers=3)
        self.assertEqual(q.state('x'), 'succeeded')
        self.assertEqual(q.state('y'), 'succeeded')
        self.assertEqual(calls.count('x'), 2)
        self.assertEqual(calls.count('y'), 1)
        self.assertEqual(q.dead_letters(), [])


if __name__ == '__main__':
    unittest.main()
