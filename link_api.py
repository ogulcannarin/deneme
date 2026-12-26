from typing import Any, Optional

from link_service import LinkDisabled, LinkExhausted, LinkService


def _error(status: int, message: str) -> tuple[int, dict[str, Any]]:
    return status, {"error": message}


def _create(service: LinkService, body: Optional[dict[str, Any]]) -> tuple[int, dict[str, Any]]:
    if not isinstance(body, dict):
        return _error(400, "request body must be a JSON object")
    if "url" not in body:
        return _error(400, "url is required")
    max_hits = body.get("max_hits")
    try:
        code = service.shorten(body["url"], body.get("code"), max_hits=max_hits)
    except ValueError as exc:
        return _error(400, str(exc) or "invalid data")
    return 201, {"code": code}


def _update(service: LinkService, code: str, body: Optional[dict[str, Any]]) -> tuple[int, dict[str, Any]]:
    try:
        service.get_url(code)
    except KeyError:
        return _error(404, "link not found")
    if not isinstance(body, dict):
        return _error(400, "request body must be a JSON object")
    if "url" not in body:
        return _error(400, "url is required")
    url = body["url"]
    try:
        service.update_url(code, url)
    except KeyError:
        return _error(404, "link not found")
    except ValueError as exc:
        return _error(400, str(exc) or "invalid data")
    return 200, {"code": code, "url": url}


def _reset(service: LinkService, code: str) -> tuple[int, dict[str, Any]]:
    try:
        previous = service.reset_hits(code)
    except KeyError:
        return _error(404, "link not found")
    return 200, {"code": code, "hits": 0, "previous": previous}


def _stats(service: LinkService, code: str) -> tuple[int, dict[str, Any]]:
    try:
        url = service.get_url(code)
        hit_count = service.hits(code)
        remaining = service.remaining(code)
    except KeyError:
        return _error(404, "link not found")
    payload: dict[str, Any] = {"code": code, "url": url, "hits": hit_count}
    if remaining is not None:
        payload["remaining"] = remaining
    return 200, payload


def _toggle(service: LinkService, code: str, disable: bool) -> tuple[int, dict[str, Any]]:
    try:
        if disable:
            service.disable(code)
        else:
            service.enable(code)
    except KeyError:
        return _error(404, "link not found")
    return 200, {"code": code, "disabled": disable}


def handle(
    service: LinkService,
    method: str,
    path: str,
    body: Optional[dict[str, Any]] = None,
) -> tuple[int, dict[str, Any]]:
    if not isinstance(path, str):
        return _error(404, "route not found")
    segments = path.split("/")
    if len(segments) < 2 or segments[0] != "" or segments[1] != "links":
        return _error(404, "route not found")

    if len(segments) == 2:
        if method == "POST":
            return _create(service, body)
        return _error(404, "route not found")

    if len(segments) == 3 and segments[2] != "":
        code = segments[2]
        if method == "GET":
            try:
                location = service.resolve(code)
            except KeyError:
                return _error(404, "link not found")
            except LinkDisabled:
                return _error(410, "link is disabled")
            except LinkExhausted:
                return _error(410, "link has no remaining hits")
            return 302, {"location": location}
        if method == "DELETE":
            try:
                service.delete(code)
            except KeyError:
                return _error(404, "link not found")
            return 200, {"deleted": code}
        if method == "PATCH":
            return _update(service, code, body)
        return _error(404, "route not found")

    if len(segments) == 4 and segments[2] != "" and segments[3] == "stats":
        code = segments[2]
        if method == "GET":
            return _stats(service, code)
        return _error(404, "route not found")

    if len(segments) == 4 and segments[2] != "" and segments[3] == "reset":
        if method == "POST":
            return _reset(service, segments[2])
        return _error(404, "route not found")

    if len(segments) == 4 and segments[2] != "" and segments[3] == "disable":
        if method == "POST":
            return _toggle(service, segments[2], True)
        return _error(404, "route not found")

    if len(segments) == 4 and segments[2] != "" and segments[3] == "enable":
        if method == "POST":
            return _toggle(service, segments[2], False)
        return _error(404, "route not found")

    return _error(404, "route not found")
