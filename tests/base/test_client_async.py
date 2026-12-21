from unittest.mock import Mock

import pytest

from annetbox.base.client_async import BaseNetboxClient, collect
from annetbox.base.models import PagingResponse
from .data import Data
from .test_auth import TOKENS


class FakeClient:
    def __init__(self):
        self.data = Data(100)
        self.items_mock = Mock()

    async def page(
        self,
        offset: int = 0,
        limit: int = 10,
    ) -> PagingResponse[int]:
        return self.data.items(None, offset=offset, limit=limit)

    all = collect(page)

    async def items(
        self,
        ids: list[int] | None = None,
        offset: int = 0,
        limit: int = 10,
    ) -> PagingResponse[int]:
        self.items_mock()
        return self.data.items(ids, offset=offset, limit=limit)

    all_items = collect(items, field="ids", batch_size=2)


@pytest.mark.asyncio
async def test_collect_all():
    client = FakeClient()
    res = await client.all(limit=10)
    assert res.count == 10
    assert res.next is None
    assert res.results == list(range(10))


@pytest.mark.asyncio
async def test_collect_by_field():
    client = FakeClient()
    ids = [1, 2, 3, 4, 5]
    res = await client.all_items(ids=ids)
    assert res.next is None
    assert res.results == ids
    assert client.items_mock.call_count == 3


@pytest.mark.asyncio
async def test_collect_by_missing_filter():
    client = FakeClient()
    res = await client.all_items()
    assert res.next is None
    assert res.results == list(range(100))
    assert client.items_mock.call_count == 1

@pytest.mark.asyncio
async def test_collect_by_empty_field():
    client = FakeClient()
    res = await client.all_items(ids=[])
    assert res.next is None
    assert res.results == []
    assert client.items_mock.call_count == 0


@pytest.mark.parametrize(("token", "expected"), TOKENS)
async def test_async_client_auth_header(token, expected):
    client = BaseNetboxClient("https://netbox.example", token=token)
    try:
        assert client.session.headers["Authorization"] == expected
    finally:
        await client.close()


async def test_async_client_no_token():
    client = BaseNetboxClient("https://netbox.example")
    try:
        assert "Authorization" not in client.session.headers
    finally:
        await client.close()
