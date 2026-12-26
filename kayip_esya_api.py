import argparse
from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from lost_items import ItemStore


app = FastAPI(title='Lost items office')
store = ItemStore()


class ItemCreate(BaseModel):
    description: str = Field(..., min_length=1)


@app.post('/items', status_code=201)
def create_item(body: ItemCreate) -> dict[str, Any]:
    if not body.description.strip():
        raise HTTPException(status_code=422, detail='description must not be blank')
    return store.add(body.description)


@app.get('/items')
def get_items(q: Optional[str] = None) -> list[dict[str, Any]]:
    if q is None:
        return store.list_items()
    return store.search(q)


@app.post('/items/{item_id}/deliver')
def deliver_item(item_id: int) -> dict[str, Any]:
    try:
        return store.deliver(item_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f'no item with id {item_id}') from None
    except ValueError:
        raise HTTPException(
            status_code=409, detail=f'item {item_id} is already delivered'
        ) from None


def format_item(item: dict[str, Any]) -> str:
    delivered_text = 'yes' if item['delivered'] else 'no'
    return f'{item["id"]}. {item["description"]} - delivered: {delivered_text}'


def format_items(items: list[dict[str, Any]], empty_text: str) -> list[str]:
    if not items:
        return [empty_text]
    return [format_item(item) for item in items]


def handle_command(cli_store: ItemStore, line: str) -> list[str]:
    parts = line.split(None, 1)
    if not parts:
        return []
    command = parts[0].lower()
    argument = parts[1].strip() if len(parts) > 1 else ''

    if command == 'add':
        if not argument:
            return ['usage: add <description>']
        item = cli_store.add(argument)
        return [f'added {item["id"]}: {item["description"]}']

    if command == 'list':
        return format_items(cli_store.list_items(), 'no items')

    if command == 'search':
        if not argument:
            return ['usage: search <query>']
        return format_items(cli_store.search(argument), 'no matching items')

    if command == 'deliver':
        try:
            item_id = int(argument)
        except ValueError:
            return ['usage: deliver <id>']
        try:
            cli_store.deliver(item_id)
        except KeyError:
            return [f'no item with id {item_id}']
        except ValueError:
            return [f'item {item_id} is already delivered']
        return [f'item {item_id} delivered']

    return [f'unknown command: {command}']


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Lost items office. Type commands on standard input.'
    )
    parser.parse_args()
    cli_store = ItemStore()
    while True:
        try:
            line = input()
        except EOFError:
            break
        for output_line in handle_command(cli_store, line):
            print(output_line)


if __name__ == '__main__':
    main()
