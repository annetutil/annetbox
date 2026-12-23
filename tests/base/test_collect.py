from multiprocessing.pool import ThreadPool
from threading import Barrier
from unittest.mock import patch

from annetbox.v42.client_sync import NetboxV42
from .data import URL, call, response


def devices(ids, next_page=None):
    return response(200, {
        "results": [
            {"id": i, "display": str(i), "name": str(i), "url": ""}
            for i in ids
        ],
        "count": 20,
        "previous": None,
        "next": next_page,
    })


async def test_query_and_pagination(client):
    api, send = client
    send.side_effect = [
        devices([5, 6], "?offset=7&limit=2"),
        devices([7, 8], "?offset=9&limit=2"),
        devices([9], "?offset=10&limit=1"),
    ]
    page = await call(
        api.dcim_all_devices_brief,
        offset=5, limit=5, id=[5, 6], name__empty=False,
    )
    assert [d.id for d in page.results] == [5, 6, 7, 8, 9]
    assert page.count == 5
    assert page.next is page.previous is None
    assert send.call_count == 3
    for request, (offset, limit) in zip(
        send.call_args_list, [(5, 5), (7, 2), (9, 1)], strict=True,
    ):
        assert request.kwargs["url"] == URL + "api/dcim/devices/?brief=1"
        assert sorted(request.kwargs["params"]) == sorted([
            ("id", "5"), ("id", "6"), ("name__empty", "False"),
            ("limit", str(limit)), ("offset", str(offset)),
        ])


async def test_stop_on_last_page_before_limit(client):
    api, send = client
    send.return_value = devices([1])
    page = await call(api.dcim_all_devices_brief, page_size=2, limit=10)
    assert page.count == 1
    send.assert_called_once()


async def test_collect_all(client):
    api, send = client
    send.return_value = devices(range(10))
    page = await call(api.dcim_all_devices_brief, limit=10)
    assert page.count == 10
    assert page.next is None
    assert [item.id for item in page.results] == list(range(10))
    assert ("limit", "10") in send.call_args.kwargs["params"]


def filtered_devices(**request):
    ids = [int(value) for key, value in request["params"] if key == "id"]
    return devices(ids)


async def test_collect_by_field(client):
    api, send = client
    send.side_effect = filtered_devices
    ids = list(range(205))
    page = await call(api.dcim_all_devices_brief_by_id, id=ids)
    assert page.next is None
    assert [item.id for item in page.results] == ids
    assert send.call_count == 3


async def test_collect_by_missing_filter(client):
    api, send = client
    send.return_value = devices(range(100))
    page = await call(api.dcim_all_devices_brief_by_id)
    assert page.next is None
    assert [item.id for item in page.results] == list(range(100))
    send.assert_called_once()


async def test_collect_by_empty_field(client):
    api, send = client
    page = await call(api.dcim_all_devices_brief_by_id, id=[])
    assert page.next is None
    assert page.results == []
    send.assert_not_called()


async def test_collect_positional_filter(client):
    api, send = client
    send.return_value = devices([])
    await call(api.dcim_all_interfaces_by_id, list(range(101)))
    assert send.call_count == 2
    assert ("id", "100") in send.call_args.kwargs["params"]


def test_collect_parallel_batches():
    api = NetboxV42(URL)
    barrier = Barrier(2, timeout=5)

    def send(**request):
        # Both batches must start before either can finish.
        barrier.wait()
        return filtered_devices(**request)

    ids = list(range(200))
    with (
        api.session,
        ThreadPool(2) as pool,
        patch.object(api.session, "request", side_effect=send),
    ):
        api.pool = pool
        page = api.dcim_all_devices_brief_by_id(id=ids, limit=100)
    assert [item.id for item in page.results] == ids
