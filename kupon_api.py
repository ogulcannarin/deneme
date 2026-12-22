import datetime as dt
import re
import string
from dataclasses import dataclass, field
from typing import Any, Literal, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from pydantic import (
    BaseModel,
    StrictInt,
    StrictStr,
    ValidationError,
    field_validator,
    model_validator,
)

_ALLOWED_CODE_CHARS = frozenset(string.ascii_letters + string.digits)
_DATE_PATTERN = re.compile('[0-9]{4}-[0-9]{2}-[0-9]{2}')


def _is_valid_code(code: str) -> bool:
    return 3 <= len(code) <= 20 and all(ch in _ALLOWED_CODE_CHARS for ch in code)


def _parse_date(value: Any) -> dt.date:
    if not isinstance(value, str) or _DATE_PATTERN.fullmatch(value) is None:
        raise ValueError('date must be in YYYY-MM-DD format')
    return dt.date.fromisoformat(value)


def _customer_key(name: str) -> str:
    return name.strip().casefold()


class CouponCreate(BaseModel):
    code: StrictStr
    kind: Literal['percent', 'fixed']
    value: StrictInt
    expires: dt.date
    min_total: StrictInt = 0
    max_uses: Optional[StrictInt] = None

    @field_validator('code')
    @classmethod
    def _check_code(cls, v: str) -> str:
        if not _is_valid_code(v):
            raise ValueError('code must be 3-20 ASCII letters or digits')
        return v

    @field_validator('expires', mode='before')
    @classmethod
    def _check_expires(cls, v: Any) -> dt.date:
        return _parse_date(v)

    @field_validator('min_total')
    @classmethod
    def _check_min_total(cls, v: int) -> int:
        if v < 0:
            raise ValueError('min_total must be >= 0')
        return v

    @field_validator('max_uses')
    @classmethod
    def _check_max_uses(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 1:
            raise ValueError('max_uses must be >= 1 or null')
        return v

    @model_validator(mode='after')
    def _check_value(self) -> 'CouponCreate':
        if self.kind == 'percent' and not 1 <= self.value <= 100:
            raise ValueError('percent value must be between 1 and 100')
        if self.kind == 'fixed' and self.value < 1:
            raise ValueError('fixed value must be at least 1')
        return self


class RedeemBody(BaseModel):
    total: StrictInt
    customer: StrictStr
    date: dt.date

    @field_validator('total')
    @classmethod
    def _check_total(cls, v: int) -> int:
        if v < 1:
            raise ValueError('total must be at least 1')
        return v

    @field_validator('customer')
    @classmethod
    def _check_customer(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError('customer must not be empty')
        return stripped

    @field_validator('date', mode='before')
    @classmethod
    def _check_date(cls, v: Any) -> dt.date:
        return _parse_date(v)


@dataclass
class _Coupon:
    code: str
    kind: str
    value: int
    expires: dt.date
    min_total: int
    max_uses: Optional[int]
    uses: int = 0
    redeemers: set[str] = field(default_factory=set)

    def to_dict(self) -> dict[str, Any]:
        return {
            'code': self.code,
            'kind': self.kind,
            'value': self.value,
            'expires': self.expires.isoformat(),
            'min_total': self.min_total,
            'max_uses': self.max_uses,
            'uses': self.uses,
        }


def _discount_for(coupon: _Coupon, total: int) -> int:
    if coupon.kind == 'percent':
        return total * coupon.value // 100
    return min(coupon.value, total)


def _check_redeemable(coupon: _Coupon, body: RedeemBody) -> None:
    if body.date > coupon.expires:
        raise HTTPException(status_code=409, detail='expired')
    if coupon.max_uses is not None and coupon.uses >= coupon.max_uses:
        raise HTTPException(status_code=409, detail='used up')
    if _customer_key(body.customer) in coupon.redeemers:
        raise HTTPException(status_code=409, detail='already used')
    if body.total < coupon.min_total:
        raise HTTPException(status_code=409, detail='total too low')


def _path_code(code: str) -> str:
    if not _is_valid_code(code):
        raise HTTPException(status_code=422, detail='invalid coupon code')
    return code.upper()


def create_app() -> FastAPI:
    app = FastAPI(title='Kupon API')
    store: dict[str, _Coupon] = {}

    async def _apply(code: str, request: Request, redeem: bool) -> dict[str, Any]:
        key = _path_code(code)
        coupon = store.get(key)
        if coupon is None:
            raise HTTPException(status_code=404, detail='coupon not found')
        try:
            raw = await request.json()
        except ValueError as exc:
            raise HTTPException(status_code=422, detail='invalid JSON body') from exc
        try:
            body = RedeemBody.model_validate(raw)
        except ValidationError as exc:
            errors = exc.errors(include_url=False, include_context=False, include_input=False)
            raise HTTPException(status_code=422, detail=jsonable_encoder(errors)) from exc
        _check_redeemable(coupon, body)
        discount = _discount_for(coupon, body.total)
        if redeem:
            coupon.uses += 1
            coupon.redeemers.add(_customer_key(body.customer))
        return {
            'code': coupon.code,
            'total': body.total,
            'discount': discount,
            'payable': body.total - discount,
        }

    @app.post('/coupons', status_code=201)
    async def create_coupon(body: CouponCreate) -> dict[str, Any]:
        key = body.code.upper()
        if key in store:
            raise HTTPException(status_code=409, detail='code exists')
        coupon = _Coupon(
            code=key,
            kind=body.kind,
            value=body.value,
            expires=body.expires,
            min_total=body.min_total,
            max_uses=body.max_uses,
        )
        store[key] = coupon
        return coupon.to_dict()

    @app.get('/coupons/{code}')
    async def get_coupon(code: str) -> dict[str, Any]:
        key = _path_code(code)
        coupon = store.get(key)
        if coupon is None:
            raise HTTPException(status_code=404, detail='coupon not found')
        return coupon.to_dict()

    @app.post('/coupons/{code}/quote')
    async def quote_coupon(code: str, request: Request) -> dict[str, Any]:
        return await _apply(code, request, redeem=False)

    @app.post('/coupons/{code}/redeem')
    async def redeem_coupon(code: str, request: Request) -> dict[str, Any]:
        return await _apply(code, request, redeem=True)

    return app


app = create_app()
