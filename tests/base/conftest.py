from unittest.mock import patch

import pytest

from annetbox.v42.client_async import NetboxV42 as AsyncClient
from annetbox.v42.client_sync import NetboxV42 as SyncClient
from .data import URL


@pytest.fixture(params=["sync", "async"])
async def client(request):
    cls = SyncClient if request.param == "sync" else AsyncClient
    instance = cls(URL)
    try:
        with patch.object(instance.session, "request") as send:
            yield instance, send
    finally:
        if isinstance(instance, AsyncClient):
            await instance.close()
        else:
            instance.session.close()
