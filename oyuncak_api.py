"""In-memory toy library: loans, a per-toy FIFO reservation queue and a FastAPI REST layer."""

from collections import deque
from typing import Any, Callable, Deque, Dict, Optional, Set

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

MAX_LOANS_PER_MEMBER = 3


class ToyLibrary:
    """Holds toys, current loans, reservations and per-toy FIFO queues in memory."""

    def __init__(self) -> None:
        self._names: Dict[str, str] = {}
        self._borrower: Dict[str, str] = {}
        self._loans: Dict[str, Set[str]] = {}
        self._reserved: Dict[str, str] = {}
        self._queues: Dict[str, Deque[str]] = {}

    def _require_toy(self, toy_id: str) -> None:
        if toy_id not in self._names:
            raise KeyError(f"unknown toy: {toy_id}")

    def add_toy(self, toy_id: str, name: str) -> None:
        if toy_id in self._names:
            raise ValueError(f"toy already exists: {toy_id}")
        self._names[toy_id] = name
        self._queues[toy_id] = deque()

    def checkout(self, member_id: str, toy_id: str) -> None:
        self._require_toy(toy_id)
        if toy_id in self._borrower:
            raise ValueError(f"toy already lent: {toy_id}")
        holder: Optional[str] = self._reserved.get(toy_id)
        if holder is not None and holder != member_id:
            raise ValueError(f"toy reserved for another member: {toy_id}")
        held: Set[str] = self._loans.get(member_id, set())
        if len(held) >= MAX_LOANS_PER_MEMBER:
            raise ValueError(
                f"member already holds {MAX_LOANS_PER_MEMBER} toys: {member_id}"
            )
        if holder is not None:
            del self._reserved[toy_id]
        self._borrower[toy_id] = member_id
        self._loans.setdefault(member_id, set()).add(toy_id)

    def return_toy(self, toy_id: str) -> Optional[str]:
        self._require_toy(toy_id)
        member_id: Optional[str] = self._borrower.pop(toy_id, None)
        if member_id is None:
            raise ValueError(f"toy is not lent: {toy_id}")
        held = self._loans.get(member_id)
        if held is not None:
            held.discard(toy_id)
            if not held:
                del self._loans[member_id]
        queue = self._queues[toy_id]
        if not queue:
            return None
        next_member = queue.popleft()
        self._reserved[toy_id] = next_member
        return next_member

    def join_queue(self, member_id: str, toy_id: str) -> None:
        self._require_toy(toy_id)
        if toy_id not in self._borrower and toy_id not in self._reserved:
            raise ValueError(f"toy is available, check it out instead: {toy_id}")
        if self._borrower.get(toy_id) == member_id:
            raise ValueError(f"member already holds this toy: {toy_id}")
        queue = self._queues[toy_id]
        if member_id in queue or self._reserved.get(toy_id) == member_id:
            raise ValueError(f"member already queued for toy: {toy_id}")
        queue.append(member_id)


class ToyIn(BaseModel):
    toy_id: str
    name: str


class LoanIn(BaseModel):
    member_id: str
    toy_id: str


class QueueIn(BaseModel):
    member_id: str
    toy_id: str


class ReturnIn(BaseModel):
    toy_id: str


app = FastAPI(title="Neighborhood Toy Library")
library = ToyLibrary()


def _call(func: Callable[..., Any], *args: Any) -> Any:
    """Run a library operation, mapping refusals to HTTP status codes."""
    try:
        return func(*args)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc.args[0])) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.post("/toys", status_code=201)
async def create_toy(body: ToyIn) -> dict:
    _call(library.add_toy, body.toy_id, body.name)
    return {"toy_id": body.toy_id, "name": body.name}


@app.post("/loans")
async def create_loan(body: LoanIn) -> dict:
    _call(library.checkout, body.member_id, body.toy_id)
    return {"member_id": body.member_id, "toy_id": body.toy_id, "status": "loaned"}


@app.post("/queue")
async def join_queue(body: QueueIn) -> dict:
    _call(library.join_queue, body.member_id, body.toy_id)
    return {"member_id": body.member_id, "toy_id": body.toy_id, "status": "queued"}


@app.post("/returns")
async def return_toy(body: ReturnIn) -> dict:
    next_member = _call(library.return_toy, body.toy_id)
    return {"toy_id": body.toy_id, "reserved_for": next_member}
