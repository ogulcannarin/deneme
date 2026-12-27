from itertools import count
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


class PollCreate(BaseModel):
    options: list[str]


class VoteIn(BaseModel):
    student: str
    option: str


def _clean_text(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise HTTPException(status_code=422, detail=f'{field_name} must not be blank')
    return cleaned


def create_app() -> FastAPI:
    polls: dict[int, dict[str, Any]] = {}
    next_id = count(1)
    app = FastAPI(title='Class poll API')

    def _get_poll(poll_id: int) -> dict[str, Any]:
        poll = polls.get(poll_id)
        if poll is None:
            raise HTTPException(status_code=404, detail='poll not found')
        return poll

    @app.post('/polls', status_code=201)
    async def create_poll(body: PollCreate) -> dict[str, Any]:
        options = [_clean_text(option, 'option') for option in body.options]
        if len(options) < 2:
            raise HTTPException(status_code=422, detail='a poll needs at least two options')
        if len(set(options)) != len(options):
            raise HTTPException(status_code=422, detail='option names must be unique')
        poll_id = next(next_id)
        polls[poll_id] = {'options': options, 'open': True, 'votes': {}}
        return {'id': poll_id, 'options': options, 'open': True}

    @app.post('/polls/{poll_id}/close')
    async def close_poll(poll_id: int) -> dict[str, Any]:
        poll = _get_poll(poll_id)
        poll['open'] = False
        return {'id': poll_id, 'open': False}

    @app.post('/polls/{poll_id}/votes')
    async def cast_vote(poll_id: int, body: VoteIn) -> dict[str, Any]:
        poll = _get_poll(poll_id)
        if not poll['open']:
            raise HTTPException(status_code=409, detail='poll is closed')
        student = _clean_text(body.student, 'student')
        option = _clean_text(body.option, 'option')
        if option not in poll['options']:
            raise HTTPException(status_code=422, detail='option is not part of this poll')
        poll['votes'][student] = option
        return {'poll_id': poll_id, 'student': student, 'option': option}

    @app.get('/polls/{poll_id}/results')
    async def get_results(poll_id: int) -> dict[str, Any]:
        poll = _get_poll(poll_id)
        if poll['open']:
            raise HTTPException(status_code=409, detail='poll is still open; results are not available')
        counts: dict[str, int] = {option: 0 for option in poll['options']}
        for chosen in poll['votes'].values():
            counts[chosen] += 1
        return {'id': poll_id, 'counts': counts}

    return app


app = create_app()
