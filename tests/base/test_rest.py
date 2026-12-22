import json
from unittest.mock import Mock, patch

import aiohttp
import pytest
import requests

from annetbox.base.client_async import NetboxStatusClient as AsyncStatus
from annetbox.base.client_sync import NetboxStatusClient as SyncStatus
from annetbox.base.exceptions import (
    ClientLibraryError,
    ClientWithBodyError,
    ServerWithBodyError,
)
from annetbox.base.models import Status
from annetbox.v42.client_sync import NetboxV42 as SyncClient
from annetbox.v42.models import NewCable
from .data import URL, call, response


async def test_cable_delete(client):
    api, send = client
    send.return_value = response(204, b"")
    assert await call(api.dcim_cable_bulk_delete, iter([4, 7])) is None
    request = send.call_args.kwargs
    assert request["method"] == "DELETE"
    assert request["url"] == URL + "api/dcim/cables/"
    assert json.loads(request["data"]) == [{"id": 4}, {"id": 7}]

    assert await call(api.dcim_cable_delete, 4) is None
    assert send.call_args.kwargs["url"] == URL + "api/dcim/cables/4/"


async def test_cable_create_and_error_body(client):
    api, send = client
    body = {"label": ["Invalid label"]}
    send.return_value = response(400, body)
    with pytest.raises(ClientWithBodyError) as error:
        await call(api.dcim_cable_create, NewCable(label="test"))
    assert error.value.status_code == 400
    assert error.value.body == body
    assert json.loads(send.call_args.kwargs["data"]) == {"label": "test"}


@pytest.mark.parametrize("body", [{"detail": "error"}, b"Bad Gateway"])
async def test_server_error(client, body):
    api, send = client
    send.return_value = response(502, body)
    with pytest.raises(ServerWithBodyError) as error:
        await call(api.dcim_device, 1)
    assert error.value.status_code == 502
    assert error.value.body == body


async def test_library_error(client):
    api, send = client
    send.side_effect = (
        requests.ConnectionError()
        if isinstance(api, SyncClient)
        else aiohttp.ClientConnectionError()
    )
    with pytest.raises(ClientLibraryError) as error:
        await call(api.dcim_device, 1)
    assert error.value.__cause__ is send.side_effect


@pytest.mark.parametrize("cls", [SyncStatus, AsyncStatus])
async def test_status_and_session_factory(cls):
    factory = Mock(side_effect=lambda session: session)
    api = cls(URL, "test", session_factory=factory)
    try:
        factory.assert_called_once_with(api.session)
        assert api.session.headers["Authorization"] == "Token test"
        with patch.object(api.session, "request") as send:
            send.return_value = response(
                200, {"netbox-version": "4.2.1", "plugins": {}},
            )
            assert await call(api.status) == Status("4.2.1", {})
            assert send.call_args.kwargs["url"] == URL + "api/status"
    finally:
        if cls is AsyncStatus:
            await api.close()
            assert api.session.closed
        else:
            api.session.close()


def test_timeout():
    api = SyncClient(URL)
    with (
        api.session,
        patch.object(requests.adapters.HTTPAdapter, "send") as send,
    ):
        send.return_value = requests.Response()
        api.session.get(URL)
        assert send.call_args.kwargs["timeout"] == 300
        api.session.get(URL, timeout=7)
        assert send.call_args.kwargs["timeout"] == 7
