# Framework-free request handler mapping HTTP-like requests onto PollService.

from typing import Any, Optional

from poll_service import PollService

NOT_FOUND = 'not found'


def _error(status: int, message: str) -> tuple[int, dict[str, Any]]:
    return status, {'error': message}


def _parse_id(text: str) -> Optional[int]:
    if text == '' or any(ch not in '0123456789' for ch in text):
        return None
    return int(text)


def _create(service: PollService, body: Any) -> tuple[int, dict[str, Any]]:
    if not isinstance(body, dict):
        return _error(400, 'body must be an object')
    if 'question' not in body or 'options' not in body:
        return _error(400, 'question and options are required')
    question = body['question']
    options = body['options']
    if not isinstance(question, str):
        return _error(400, 'question must be a string')
    if not isinstance(options, list):
        return _error(400, 'options must be a list')
    try:
        poll_id = service.create(question, options)
    except ValueError as exc:
        return _error(400, str(exc))
    return 201, {'id': poll_id}


def _vote(service: PollService, poll_id: int, body: Any) -> tuple[int, dict[str, Any]]:
    try:
        service.results(poll_id)
    except KeyError:
        return _error(404, 'poll not found')
    if not isinstance(body, dict):
        return _error(409, 'body must be an object')
    if 'voter' not in body or 'option' not in body:
        return _error(409, 'voter and option are required')
    voter = body['voter']
    option = body['option']
    if not isinstance(voter, str) or not isinstance(option, str):
        return _error(409, 'voter and option must be strings')
    try:
        already_voted = service.has_voted(poll_id, voter)
        service.vote(poll_id, voter, option)
    except KeyError:
        return _error(404, 'poll not found')
    except ValueError as exc:
        return _error(409, str(exc))
    try:
        results = service.results(poll_id)
    except KeyError:
        return _error(404, 'poll not found')
    status = 200 if already_voted else 201
    return status, {'results': results}


def _close(service: PollService, poll_id: int) -> tuple[int, dict[str, Any]]:
    try:
        service.close(poll_id)
        winner = service.winner(poll_id)
    except KeyError:
        return _error(404, 'poll not found')
    return 200, {'winner': winner}


def _get(service: PollService, poll_id: int) -> tuple[int, dict[str, Any]]:
    try:
        question = service.question(poll_id)
        is_open_flag = service.is_open(poll_id)
        results = service.results(poll_id)
    except KeyError:
        return _error(404, 'poll not found')
    return 200, {'question': question, 'open': is_open_flag, 'results': results}


def _add_option(service: PollService, poll_id: int, body: Any) -> tuple[int, dict[str, Any]]:
    try:
        current = service.options(poll_id)
    except KeyError:
        return _error(404, 'poll not found')
    if not isinstance(body, dict):
        return _error(400, 'body must be an object')
    if 'option' not in body:
        return _error(400, 'option is required')
    option = body['option']
    if not isinstance(option, str) or option == '':
        return _error(400, 'option must be a non-empty string')
    if option in current:
        return _error(400, 'option already exists')
    if not service.is_open(poll_id):
        return _error(409, 'poll is closed')
    try:
        options = service.add_option(poll_id, option)
    except KeyError:
        return _error(404, 'poll not found')
    except ValueError as exc:
        return _error(400, str(exc))
    return 201, {'options': options}


def _percentages(service: PollService, poll_id: int) -> tuple[int, dict[str, Any]]:
    try:
        percentages = service.percentages(poll_id)
    except KeyError:
        return _error(404, 'poll not found')
    return 200, {'percentages': percentages}


def _route(service: PollService, method: str, path: str, body: Any) -> tuple[int, dict[str, Any]]:
    if not isinstance(method, str) or not isinstance(path, str):
        return _error(404, NOT_FOUND)
    parts = path.split('/')
    if method == 'POST' and parts == ['', 'polls']:
        return _create(service, body)
    if len(parts) == 4 and parts[0] == '' and parts[1] == 'polls':
        poll_id = _parse_id(parts[2])
        if poll_id is None:
            return _error(404, NOT_FOUND)
        if method == 'POST' and parts[3] == 'votes':
            return _vote(service, poll_id, body)
        if method == 'POST' and parts[3] == 'close':
            return _close(service, poll_id)
        if method == 'POST' and parts[3] == 'options':
            return _add_option(service, poll_id, body)
        if method == 'GET' and parts[3] == 'percentages':
            return _percentages(service, poll_id)
        return _error(404, NOT_FOUND)
    if len(parts) == 3 and parts[0] == '' and parts[1] == 'polls' and method == 'GET':
        poll_id = _parse_id(parts[2])
        if poll_id is None:
            return _error(404, NOT_FOUND)
        return _get(service, poll_id)
    return _error(404, NOT_FOUND)


def handle(service: PollService, method: str, path: str, body: Optional[dict] = None) -> tuple[int, dict[str, Any]]:
    try:
        return _route(service, method, path, body)
    except Exception:
        return _error(500, 'internal error')
