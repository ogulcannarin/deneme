"""In-memory fault ticket REST API for building maintenance records."""

import itertools
from typing import Any, Literal, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

Priority = Literal["low", "normal", "high"]
Status = Literal["open", "in_progress", "done"]

PRIORITY_RANK: dict[str, int] = {"high": 0, "normal": 1, "low": 2}


class TicketCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    priority: Priority = "normal"

    @field_validator("title", mode="before")
    @classmethod
    def _strip_title(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip()
        return value


class AssignBody(BaseModel):
    assignee: str = Field(min_length=1, max_length=50)


class NoteBody(BaseModel):
    text: str = Field(min_length=1, max_length=500)


class Ticket(BaseModel):
    id: int
    title: str
    priority: Priority
    status: Status
    assignee: Optional[str] = None
    notes: list[str] = Field(default_factory=list)


def create_app() -> FastAPI:
    """Create a new application with its own empty in-memory ticket store."""
    app = FastAPI(title="Ariza API")
    tickets: dict[int, Ticket] = {}
    ids = itertools.count(1)

    def _find(tid: int) -> Ticket:
        ticket = tickets.get(tid)
        if ticket is None:
            raise HTTPException(status_code=404, detail="ticket not found")
        return ticket

    @app.post("/tickets", status_code=201, response_model=Ticket)
    async def create_ticket(body: TicketCreate) -> Ticket:
        ticket = Ticket(
            id=next(ids),
            title=body.title,
            priority=body.priority,
            status="open",
        )
        tickets[ticket.id] = ticket
        return ticket

    @app.get("/tickets", response_model=list[Ticket])
    async def list_tickets(
        status: Optional[Status] = None,
        priority: Optional[Priority] = None,
    ) -> list[Ticket]:
        items = [
            t
            for t in tickets.values()
            if (status is None or t.status == status)
            and (priority is None or t.priority == priority)
        ]
        items.sort(key=lambda t: (PRIORITY_RANK[t.priority], t.id))
        return items

    @app.get("/tickets/{tid}", response_model=Ticket)
    async def get_ticket(tid: int) -> Ticket:
        return _find(tid)

    @app.post("/tickets/{tid}/assign", response_model=Ticket)
    async def assign_ticket(tid: int, body: AssignBody) -> Ticket:
        ticket = _find(tid)
        if ticket.status == "done":
            raise HTTPException(status_code=409, detail="ticket is done")
        ticket.assignee = body.assignee
        ticket.status = "in_progress"
        return ticket

    @app.post("/tickets/{tid}/notes", status_code=201, response_model=Ticket)
    async def add_note(tid: int, body: NoteBody) -> Ticket:
        ticket = _find(tid)
        ticket.notes.append(body.text)
        return ticket

    @app.post("/tickets/{tid}/done", response_model=Ticket)
    async def complete_ticket(tid: int) -> Ticket:
        ticket = _find(tid)
        if ticket.status == "done":
            raise HTTPException(status_code=409, detail="ticket is done")
        if ticket.status == "open":
            raise HTTPException(status_code=409, detail="ticket is not assigned")
        ticket.status = "done"
        return ticket

    @app.post("/tickets/{tid}/reopen", response_model=Ticket)
    async def reopen_ticket(tid: int) -> Ticket:
        ticket = _find(tid)
        if ticket.status != "done":
            raise HTTPException(status_code=409, detail="ticket is not done")
        ticket.status = "open"
        ticket.assignee = None
        return ticket

    return app


app = create_app()
