from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from ssl import SSLContext

from aiohttp import ClientError, ClientSession, TCPConnector
from descanso.client import AsyncResponseWrapper
from descanso.http.aiohttp import AiohttpClient
from descanso.request import HttpRequest

from .auth import auth_header
from .collect import Collect, Pagination, collect, collected_response
from .exceptions import ClientLibraryError
from .models import Model, PagingResponse
from .status import NetboxStatusMethods

__all__ = [
    "BaseNetboxClient",
    "NetboxStatusClient",
    "SessionFactoryT",
    "collect",
]

SessionFactoryT = Callable[[ClientSession], ClientSession]


class BaseNetboxClient(AiohttpClient):
    def __init__(
        self,
        url: str,
        token: str = "",
        ssl_context: SSLContext | None = None,
        session_factory: SessionFactoryT | None = None,
    ):
        url = url.rstrip("/") + "/api/"

        connector = TCPConnector(ssl=ssl_context or True)
        session = ClientSession(connector=connector)
        if token:
            session.headers["Authorization"] = auth_header(token)
        if session_factory:
            session = session_factory(session)
        self.base_url = url
        self.session = session
        super().__init__(url, session)

    async def _collect(
        self,
        method: Callable[..., Awaitable[PagingResponse[Model]]],
        config: Collect[..., Model],
        /,
        *args,
        **kwargs,
    ) -> PagingResponse[Model]:
        results = []
        params = config.params(args, kwargs)
        for batch in config.batches(params):
            pages = Pagination[Model](batch)
            while pages.has_next:
                pages.add(await method(**pages.params))
            results.extend(pages.results)
        return collected_response(results)

    @asynccontextmanager
    async def asend_request(
        self, request: HttpRequest,
    ) -> AsyncIterator[AsyncResponseWrapper]:
        try:
            async with super().asend_request(request) as response:
                yield response
        except ClientError as exc:
            raise ClientLibraryError from exc

    async def close(self):
        await self.session.close()


class NetboxStatusClient(NetboxStatusMethods, BaseNetboxClient):
    pass
