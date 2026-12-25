'''FastAPI REST layer for the smart vehicle inventory service.'''

import json
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, Query, Request, Response
from fastapi.responses import JSONResponse

from fleet_registry import (
    BODY_TYPES,
    DEFAULT_LIST_LIMIT,
    DEFAULT_SIMILAR_LIMIT,
    FIELD_ORDER,
    FUEL_TYPES,
    TRANSMISSIONS,
    VehicleService,
)

CENT = Decimal('0.01')


def _public(value: Any) -> Any:
    '''Convert Decimal prices to JSON numbers rounded to 2 decimals, recursively.'''
    if isinstance(value, Decimal):
        return float(value.quantize(CENT, rounding=ROUND_HALF_UP))
    if isinstance(value, dict):
        return {key: _public(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_public(item) for item in value]
    return value


async def _read_json_body(request: Request) -> Any:
    '''Parse the raw body with Decimal for non-integer numbers so prices stay exact.'''
    raw = await request.body()
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError as exc:
        raise ValueError('request body must be UTF-8 encoded') from exc
    try:
        return json.loads(text, parse_float=Decimal)
    except json.JSONDecodeError as exc:
        raise ValueError('invalid JSON body: ' + exc.msg) from exc


def _vehicle_schema(required: bool) -> Dict[str, Any]:
    '''Build the OpenAPI schema for a vehicle request body.'''
    properties: Dict[str, Any] = {
        'brand': {'type': 'string', 'minLength': 1},
        'model': {'type': 'string', 'minLength': 1},
        'year': {'type': 'integer', 'minimum': 1886, 'description': 'Between 1886 and the next calendar year'},
        'mileage_km': {'type': 'integer', 'minimum': 0},
        'fuel_type': {'type': 'string', 'enum': sorted(FUEL_TYPES)},
        'transmission': {'type': 'string', 'enum': sorted(TRANSMISSIONS)},
        'body_type': {'type': 'string', 'enum': sorted(BODY_TYPES)},
        'price': {'type': 'number', 'exclusiveMinimum': 0, 'description': 'Decimal with at most 2 decimals'},
    }
    schema: Dict[str, Any] = {
        'type': 'object',
        'additionalProperties': False,
        'properties': properties,
    }
    if required:
        schema['required'] = list(FIELD_ORDER)
    return schema


def _body_extra(required: bool) -> Dict[str, Any]:
    '''OpenAPI requestBody description for endpoints that read the raw body.'''
    return {
        'requestBody': {
            'required': True,
            'content': {'application/json': {'schema': _vehicle_schema(required)}},
        },
    }


def create_app(db_path: str = 'fleet.db') -> FastAPI:
    '''Create the FastAPI application bound to a SQLite database path.

    Pass ':memory:' for an in-memory database, or a file path for persistence.
    '''
    service = VehicleService(db_path)
    app = FastAPI(
        title='Smart Vehicle Inventory and Valuation API',
        version='1.0.0',
        description='Vehicle inventory, price history, valuation, comparison and similarity search.',
    )

    @app.exception_handler(LookupError)
    async def _handle_lookup(request: Request, exc: LookupError) -> JSONResponse:
        return JSONResponse(status_code=404, content={'detail': str(exc)})

    @app.exception_handler(ValueError)
    async def _handle_value(request: Request, exc: ValueError) -> JSONResponse:
        return JSONResponse(status_code=422, content={'detail': str(exc)})

    @app.post('/vehicles', status_code=201, openapi_extra=_body_extra(True), summary='Create a vehicle')
    async def create_vehicle(request: Request):
        payload = await _read_json_body(request)
        created = service.create(payload)
        return JSONResponse(status_code=201, content=_public(created))

    @app.get('/vehicles', summary='List vehicles')
    async def list_vehicles(
        brand: Optional[str] = Query(default=None),
        fuel_type: Optional[str] = Query(default=None),
        body_type: Optional[str] = Query(default=None),
        transmission: Optional[str] = Query(default=None),
        limit: int = Query(default=DEFAULT_LIST_LIMIT),
        offset: int = Query(default=0),
    ):
        rows = service.list_vehicles(
            brand=brand, fuel_type=fuel_type, body_type=body_type,
            transmission=transmission, limit=limit, offset=offset,
        )
        return _public(rows)

    @app.get('/brands/summary', summary='Per-brand count and price summary')
    async def brands_summary():
        return _public(service.brand_summary())

    # Declared before the /vehicles/{vehicle_id} routes so the literal path is not captured by the integer parameter.
    @app.get('/vehicles/price-drops', summary='Vehicles whose price dropped by at least min_percent')
    async def vehicle_price_drops(min_percent: int = Query(default=10, ge=1, le=100)):
        return _public(service.price_drops(min_percent=min_percent))

    @app.get('/vehicles/compare', summary='Compare 2 to 5 vehicles')
    async def compare_vehicles(ids: List[int] = Query(...)):
        return _public(service.compare(ids))

    @app.get('/vehicles/{vehicle_id}', summary='Get a vehicle')
    async def get_vehicle(vehicle_id: int):
        return _public(service.get(vehicle_id))

    @app.put('/vehicles/{vehicle_id}', openapi_extra=_body_extra(False), summary='Partially update a vehicle')
    async def update_vehicle(vehicle_id: int, request: Request):
        payload = await _read_json_body(request)
        return _public(service.update(vehicle_id, payload))

    @app.delete('/vehicles/{vehicle_id}', status_code=204, summary='Soft delete a vehicle')
    async def delete_vehicle(vehicle_id: int):
        service.delete(vehicle_id)
        return Response(status_code=204)

    @app.get('/vehicles/{vehicle_id}/value', summary='Estimate vehicle value')
    async def estimate_vehicle_value(vehicle_id: int, current_year: Optional[int] = Query(default=None)):
        value = service.estimate_value(vehicle_id, current_year=current_year)
        return {'vehicle_id': vehicle_id, 'value': _public(value)}

    @app.get('/vehicles/{vehicle_id}/price-history', summary='Price history of a vehicle')
    async def price_history(vehicle_id: int):
        return _public(service.price_history(vehicle_id))

    @app.get('/vehicles/{vehicle_id}/similar', summary='Find similar vehicles')
    async def similar_vehicles(vehicle_id: int, limit: int = Query(default=DEFAULT_SIMILAR_LIMIT)):
        return _public(service.find_similar(vehicle_id, limit=limit))

    return app
