'''In-memory asyncio task queue with retries, exponential backoff, timeouts and a dead-letter queue.'''
import asyncio
from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable, Dict, List, Optional

Handler = Callable[[Any], Any]
SleepFn = Callable[[float], Any]


class TaskState(str, Enum):
    """Lifecycle states of a task."""

    QUEUED = 'queued'
    RUNNING = 'running'
    SUCCEEDED = 'succeeded'
    DEAD = 'dead'


@dataclass
class Task:
    """Stored record of a single task and its progress."""

    id: str
    payload: Any
    max_attempts: int
    base_delay: float
    timeout: Optional[float]
    state: TaskState = TaskState.QUEUED
    attempts: int = 0
    result: Any = None
    last_error: Optional[str] = None


class TaskQueue:
    """Shared in-memory task queue processed by concurrent asyncio workers."""

    def __init__(self, sleep: SleepFn = asyncio.sleep) -> None:
        """Create an empty queue.

        Args:
            sleep: Callable used to wait between retries (defaults to asyncio.sleep).
        """
        self._sleep = sleep
        self._tasks: Dict[str, Task] = {}
        self._queue: 'asyncio.Queue[Optional[str]]' = asyncio.Queue()
        self._dead: List[str] = []
        self._pending = 0
        self._active_workers = 0
        self._running = False

    def submit(
        self,
        id: str,
        payload: Any,
        max_attempts: int,
        base_delay: float,
        timeout: Optional[float],
    ) -> Task:
        """Store a new task in state 'queued' and place its id on the shared queue.

        Args:
            id: Unique task identifier.
            payload: Value passed to the handler.
            max_attempts: Total attempts allowed (>= 1).
            base_delay: Base backoff delay in seconds (>= 0).
            timeout: Per-attempt timeout in seconds (> 0), or None.

        Returns:
            The stored Task record.

        Raises:
            ValueError: If the id already exists or a parameter is invalid.
        """
        if id in self._tasks:
            raise ValueError(f'task {id} already exists')
        if not isinstance(max_attempts, int) or max_attempts < 1:
            raise ValueError('max_attempts must be an integer >= 1')
        if base_delay < 0:
            raise ValueError('base_delay must be >= 0')
        if timeout is not None and timeout <= 0:
            raise ValueError('timeout must be > 0 or None')
        task = Task(
            id=id,
            payload=payload,
            max_attempts=max_attempts,
            base_delay=float(base_delay),
            timeout=None if timeout is None else float(timeout),
        )
        self._tasks[id] = task
        self._pending += 1
        self._queue.put_nowait(id)
        return task

    def get(self, id: str) -> Task:
        """Return the stored Task record for an id.

        Args:
            id: Task identifier.

        Returns:
            The internal Task record.

        Raises:
            KeyError: If no task has this id.
        """
        return self._tasks[id]

    def state(self, id: str) -> str:
        """Return the current state of a task as a plain string.

        Args:
            id: Task identifier.

        Returns:
            One of 'queued', 'running', 'succeeded' or 'dead'.
        """
        return self._tasks[id].state.value

    def attempts(self, id: str) -> int:
        """Return the number of finished attempts for a task.

        Args:
            id: Task identifier.

        Returns:
            Count of attempts that have completed (successfully or not).
        """
        return self._tasks[id].attempts

    def result(self, id: str) -> Any:
        """Return the stored result of a task (None until it succeeds).

        Args:
            id: Task identifier.

        Returns:
            The handler's return value for the successful attempt.
        """
        return self._tasks[id].result

    def last_error(self, id: str) -> Optional[str]:
        """Return the error text of the most recent failed attempt.

        Args:
            id: Task identifier.

        Returns:
            The error message, or None if no attempt has failed.
        """
        return self._tasks[id].last_error

    def dead_letters(self) -> List[str]:
        """Return ids of dead tasks in the order they were moved to the DLQ.

        Returns:
            A new list of task ids.
        """
        return list(self._dead)

    async def run(self, handler: Handler, workers: int = 1) -> None:
        """Process queued tasks with concurrent asyncio workers until none remain.

        Args:
            handler: Callable (sync or async) invoked with each task's payload.
            workers: Number of concurrent worker tasks (>= 1).

        Raises:
            ValueError: If workers is not an integer >= 1.
            RuntimeError: If run is already in progress.
        """
        if not isinstance(workers, int) or workers < 1:
            raise ValueError('workers must be an integer >= 1')
        if self._running:
            raise RuntimeError('run is already in progress')
        if self._pending == 0:
            return
        self._running = True
        self._active_workers = workers
        try:
            worker_tasks = [
                asyncio.ensure_future(self._worker(handler)) for _ in range(workers)
            ]
            await asyncio.gather(*worker_tasks)
        finally:
            self._active_workers = 0
            self._running = False

    async def _worker(self, handler: Handler) -> None:
        """Claim task ids from the shared queue and attempt them until shutdown.

        Args:
            handler: Callable invoked with each task's payload.
        """
        while True:
            task_id = await self._queue.get()
            if task_id is None:
                return
            task = self._tasks[task_id]
            await self._attempt(handler, task)

    async def _attempt(self, handler: Handler, task: Task) -> None:
        """Run one attempt of a task, then mark success, requeue with backoff, or move to DLQ.

        Args:
            handler: Callable invoked with the task payload.
            task: The task being attempted.
        """
        if task.state is not TaskState.QUEUED:
            return
        task.state = TaskState.RUNNING
        try:
            if task.timeout is None:
                outcome = await self._invoke(handler, task.payload)
            else:
                outcome = await asyncio.wait_for(
                    self._invoke(handler, task.payload), timeout=task.timeout
                )
        except Exception as exc:
            task.attempts += 1
            task.last_error = str(exc) or type(exc).__name__
            if task.attempts >= task.max_attempts:
                task.state = TaskState.DEAD
                self._dead.append(task.id)
                self._finish_one()
                return
            task.state = TaskState.QUEUED
            delay = task.base_delay * (2 ** (task.attempts - 1))
            await self._pause(delay)
            self._queue.put_nowait(task.id)
            return
        task.attempts += 1
        task.result = outcome
        task.state = TaskState.SUCCEEDED
        self._finish_one()

    @staticmethod
    async def _invoke(handler: Handler, payload: Any) -> Any:
        """Call the handler and await its result if it is awaitable.

        Args:
            handler: Callable invoked with the payload.
            payload: Task payload.

        Returns:
            The handler's (resolved) return value.
        """
        outcome = handler(payload)
        if asyncio.iscoroutine(outcome) or asyncio.isfuture(outcome):
            outcome = await outcome
        return outcome

    async def _pause(self, delay: float) -> None:
        """Wait for the backoff delay using the injected sleep callable.

        Args:
            delay: Seconds to wait.
        """
        outcome = self._sleep(delay)
        if asyncio.iscoroutine(outcome) or asyncio.isfuture(outcome):
            await outcome

    def _finish_one(self) -> None:
        """Record that one task reached a terminal state and release idle workers when none remain."""
        self._pending -= 1
        if self._pending == 0:
            for _ in range(self._active_workers):
                self._queue.put_nowait(None)
