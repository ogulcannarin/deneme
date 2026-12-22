"""In-memory wiki REST API with revision history."""
import re
from typing import Any, Optional

from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field, StrictStr

SLUG_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
NUMBER_PATTERN = re.compile(r"[0-9]+")
SLUG_MAX_LENGTH = 50
NUMBER_MAX_LENGTH = 9
PAGE_NOT_FOUND: dict[str, str] = {"detail": "page not found"}
REVISION_NOT_FOUND: dict[str, str] = {"detail": "revision not found"}
INVALID_SLUG: dict[str, str] = {"detail": "invalid slug"}


class PageInput(BaseModel):
    title: StrictStr = Field(min_length=1, max_length=200)
    body: StrictStr


def is_valid_slug(slug: str) -> bool:
    return len(slug) <= SLUG_MAX_LENGTH and SLUG_PATTERN.fullmatch(slug) is not None


def _page_payload(slug: str, revisions: list[dict[str, str]]) -> dict[str, Any]:
    current = revisions[-1]
    return {
        "slug": slug,
        "title": current["title"],
        "body": current["body"],
        "revision": len(revisions),
    }


def _revision_index(number: str, revisions: list[dict[str, str]]) -> Optional[int]:
    if len(number) > NUMBER_MAX_LENGTH or NUMBER_PATTERN.fullmatch(number) is None:
        return None
    value = int(number)
    if value < 1 or value > len(revisions):
        return None
    return value - 1


def create_app() -> FastAPI:
    """Create a new, empty wiki application with its own page store."""
    app = FastAPI(title="Wiki API")
    pages: dict[str, list[dict[str, str]]] = {}

    def _lookup(slug: str) -> Optional[list[dict[str, str]]]:
        if not is_valid_slug(slug):
            return None
        return pages.get(slug)

    @app.put("/pages/{slug}")
    async def put_page(slug: str, payload: PageInput) -> JSONResponse:
        if not is_valid_slug(slug):
            return JSONResponse(status_code=422, content=INVALID_SLUG)
        revisions = pages.get(slug)
        if revisions is None:
            pages[slug] = [{"title": payload.title, "body": payload.body}]
            return JSONResponse(status_code=201, content=_page_payload(slug, pages[slug]))
        current = revisions[-1]
        if current["title"] != payload.title or current["body"] != payload.body:
            revisions.append({"title": payload.title, "body": payload.body})
        return JSONResponse(status_code=200, content=_page_payload(slug, revisions))

    @app.get("/pages")
    async def list_pages() -> list[dict[str, Any]]:
        result: list[dict[str, Any]] = []
        for slug in sorted(pages):
            revisions = pages[slug]
            result.append(
                {"slug": slug, "title": revisions[-1]["title"], "revision": len(revisions)}
            )
        return result

    @app.get("/search")
    async def search(q: str = Query(..., min_length=2)) -> list[dict[str, Any]]:
        needle = q.lower()
        result: list[dict[str, Any]] = []
        for slug in sorted(pages):
            current = pages[slug][-1]
            if needle in current["title"].lower() or needle in current["body"].lower():
                result.append({"slug": slug, "title": current["title"]})
        return result

    @app.get("/pages/{slug}")
    async def get_page(slug: str) -> JSONResponse:
        revisions = _lookup(slug)
        if revisions is None:
            return JSONResponse(status_code=404, content=PAGE_NOT_FOUND)
        return JSONResponse(status_code=200, content=_page_payload(slug, revisions))

    @app.get("/pages/{slug}/revisions")
    async def list_revisions(slug: str) -> JSONResponse:
        revisions = _lookup(slug)
        if revisions is None:
            return JSONResponse(status_code=404, content=PAGE_NOT_FOUND)
        items = [
            {"revision": index + 1, "title": revision["title"]}
            for index, revision in enumerate(revisions)
        ]
        return JSONResponse(status_code=200, content=items)

    @app.get("/pages/{slug}/revisions/{number}")
    async def get_revision(slug: str, number: str) -> JSONResponse:
        revisions = _lookup(slug)
        if revisions is None:
            return JSONResponse(status_code=404, content=PAGE_NOT_FOUND)
        index = _revision_index(number, revisions)
        if index is None:
            return JSONResponse(status_code=404, content=REVISION_NOT_FOUND)
        revision = revisions[index]
        content = {
            "slug": slug,
            "title": revision["title"],
            "body": revision["body"],
            "revision": index + 1,
        }
        return JSONResponse(status_code=200, content=content)

    @app.post("/pages/{slug}/revert/{number}")
    async def revert_page(slug: str, number: str) -> JSONResponse:
        revisions = _lookup(slug)
        if revisions is None:
            return JSONResponse(status_code=404, content=PAGE_NOT_FOUND)
        index = _revision_index(number, revisions)
        if index is None:
            return JSONResponse(status_code=404, content=REVISION_NOT_FOUND)
        target = revisions[index]
        current = revisions[-1]
        if target["title"] != current["title"] or target["body"] != current["body"]:
            revisions.append({"title": target["title"], "body": target["body"]})
        return JSONResponse(status_code=200, content=_page_payload(slug, revisions))

    @app.delete("/pages/{slug}")
    async def delete_page(slug: str) -> Response:
        if not is_valid_slug(slug) or slug not in pages:
            return JSONResponse(status_code=404, content=PAGE_NOT_FOUND)
        del pages[slug]
        return Response(status_code=204)

    return app


app = create_app()
