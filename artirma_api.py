from typing import Any, Literal, Optional

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field


class AuctionCreate(BaseModel):
    title: str = Field(min_length=1)
    start_price: int = Field(ge=1)
    min_step: int = Field(default=1, ge=1)


class BidCreate(BaseModel):
    bidder: str = Field(min_length=1)
    amount: int = Field(ge=1)


class AuctionStore:
    def __init__(self) -> None:
        self.auctions: dict[int, dict[str, Any]] = {}
        self.bids: dict[int, list[dict[str, Any]]] = {}
        self.next_id: int = 1

    def create(self, title: str, start_price: int, min_step: int) -> dict[str, Any]:
        auction_id = self.next_id
        self.next_id += 1
        record: dict[str, Any] = {
            'id': auction_id,
            'title': title,
            'start_price': start_price,
            'min_step': min_step,
            'status': 'open',
            'highest_bid': None,
            'bid_count': 0,
        }
        self.auctions[auction_id] = record
        self.bids[auction_id] = []
        return record


def _view(record: dict[str, Any]) -> dict[str, Any]:
    highest = record['highest_bid']
    return {
        'id': record['id'],
        'title': record['title'],
        'start_price': record['start_price'],
        'min_step': record['min_step'],
        'status': record['status'],
        'highest_bid': dict(highest) if highest is not None else None,
        'bid_count': record['bid_count'],
    }


def create_app() -> FastAPI:
    app = FastAPI(title='Auction API')
    store = AuctionStore()

    def _require(auction_id: int) -> dict[str, Any]:
        record = store.auctions.get(auction_id)
        if record is None:
            raise HTTPException(status_code=404, detail='Auction not found')
        return record

    @app.post('/auctions', status_code=201)
    async def create_auction(body: AuctionCreate) -> dict[str, Any]:
        if not body.title.strip():
            raise HTTPException(status_code=422, detail='Title must not be blank')
        record = store.create(body.title, body.start_price, body.min_step)
        return _view(record)

    @app.get('/auctions')
    async def list_auctions(
        status: Optional[Literal['open', 'closed']] = None,
    ) -> list[dict[str, Any]]:
        result: list[dict[str, Any]] = []
        for auction_id in sorted(store.auctions):
            record = store.auctions[auction_id]
            if status is None or record['status'] == status:
                result.append(_view(record))
        return result

    @app.get('/auctions/{auction_id}')
    async def get_auction(auction_id: int) -> dict[str, Any]:
        return _view(_require(auction_id))

    @app.post('/auctions/{auction_id}/bids', status_code=201)
    async def place_bid(auction_id: int, body: BidCreate) -> dict[str, Any]:
        record = _require(auction_id)
        if record['status'] == 'closed':
            raise HTTPException(status_code=409, detail='Auction is closed')
        highest = record['highest_bid']
        if highest is None:
            minimum = record['start_price']
        else:
            if body.bidder == highest['bidder']:
                raise HTTPException(
                    status_code=409,
                    detail='Current highest bidder cannot outbid themselves',
                )
            minimum = highest['amount'] + record['min_step']
        if body.amount < minimum:
            raise HTTPException(
                status_code=409,
                detail='Bid must be at least ' + str(minimum),
            )
        bid: dict[str, Any] = {'bidder': body.bidder, 'amount': body.amount}
        store.bids[auction_id].append(bid)
        record['highest_bid'] = dict(bid)
        record['bid_count'] += 1
        return _view(record)

    @app.get('/auctions/{auction_id}/bids')
    async def list_bids(auction_id: int) -> list[dict[str, Any]]:
        _require(auction_id)
        return [dict(bid) for bid in store.bids[auction_id]]

    @app.post('/auctions/{auction_id}/close')
    async def close_auction(auction_id: int) -> dict[str, Any]:
        record = _require(auction_id)
        if record['status'] == 'closed':
            raise HTTPException(status_code=409, detail='Auction is already closed')
        record['status'] = 'closed'
        highest = record['highest_bid']
        winner = highest['bidder'] if highest is not None else None
        price = highest['amount'] if highest is not None else None
        return {'id': auction_id, 'winner': winner, 'price': price}

    @app.delete('/auctions/{auction_id}', status_code=204)
    async def delete_auction(auction_id: int) -> Response:
        record = _require(auction_id)
        if record['bid_count'] > 0:
            raise HTTPException(
                status_code=409,
                detail='Auction with bids cannot be deleted',
            )
        del store.auctions[auction_id]
        del store.bids[auction_id]
        return Response(status_code=204)

    return app


app = create_app()
