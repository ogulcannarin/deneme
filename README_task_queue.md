# Distributed-style Task Queue (in-memory, asyncio)

A Python task queue that distributes tasks across concurrent asyncio worker tasks in one process.

## Module

`task_queue.py` provides:

- `TaskQueue(sleep=asyncio.sleep)`: the queue. The optional `sleep` callable is used for retry backoff and may be sync or async.
- `submit(id, payload, max_attempts, base_delay, timeout)`: registers a task in state `queued` and returns the live `Task` object.
- `async run(handler, workers=1)`: starts the given number of worker tasks and returns once all tasks are `succeeded` or `dead`. It returns immediately when there is nothing to process.
- `get(id)`: returns the `Task` for an id.
- `dead_letters()`: returns the ids of dead tasks in the order they were added.

## Semantics

- Each task is handed to at most one worker at a time.
- An attempt that raises or exceeds `timeout` is counted as a failed attempt. It is recorded before any requeue.
- Retries wait `base_delay * 2 ** (attempts - 1)` seconds. No wait follows the final failure.
- When `attempts` reaches `max_attempts`, the task moves to `dead` and its id is appended to the dead-letter queue.
- A succeeded task is never run again, including on later calls to `run`.
- Queue state is kept in memory only and is lost when the process ends.
