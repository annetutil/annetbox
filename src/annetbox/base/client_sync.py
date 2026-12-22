import atexit
from abc import abstractmethod
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from multiprocessing.pool import ThreadPool
from ssl import SSLContext
from typing import Protocol, TypeVar

from descanso.client import SyncResponseWrapper
from descanso.http.requests import RequestsClient
from descanso.request import HttpRequest
from requests import RequestException, Session
from requests.adapters import HTTPAdapter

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

SessionFactoryT = Callable[[Session], Session]

T = TypeVar("T")
R = TypeVar("R")


class _BasePool(Protocol):
    @abstractmethod
    def map(
            self, func: Callable[[T], R], iterable: Iterable[T],
    ) -> Iterable[R]:
        raise NotImplementedError


class FakePool(_BasePool):
    def map(
            self, func: Callable[[T], R], iterable: Iterable[T],
    ) -> Iterable[R]:
        for item in iterable:
            yield func(item)


class CustomHTTPAdapter(HTTPAdapter):
    def __init__(
        self,
        ssl_context: SSLContext | None = None,
        timeout: int = 30,
        pool_connections: int = 10,
        pool_maxsize: int = 10,
    ) -> None:
        self.ssl_context = ssl_context
        self.timeout = timeout
        super().__init__(
            pool_connections=pool_connections,
            pool_maxsize=pool_maxsize,
        )

    def send(self, request, **kwargs):
        if kwargs.get("timeout") is None:
            kwargs["timeout"] = self.timeout
        return super().send(request, **kwargs)

    def init_poolmanager(self, *args, **kwargs):
        if self.ssl_context is not None:
            kwargs.setdefault("ssl_context", self.ssl_context)
        super().init_poolmanager(*args, **kwargs)


class BaseNetboxClient(RequestsClient):
    def __init__(
        self,
        url: str,
        token: str = "",
        ssl_context: SSLContext | None = None,
        threads: int = 1,
        session_factory: SessionFactoryT | None = None,
    ):
        url = url.rstrip("/") + "/api/"
        session = self._init_session(ssl_context, threads)
        self.pool = self._init_pool(threads)

        if token:
            session.headers["Authorization"] = auth_header(token)
        if session_factory:
            session = session_factory(session)
        self.base_url = url
        self.session = session
        super().__init__(url, session)

    def _collect(
        self,
        method: Callable[..., PagingResponse[Model]],
        config: Collect[..., Model],
        /,
        *args,
        **kwargs,
    ) -> PagingResponse[Model]:
        def fetch(batch) -> list[Model]:
            pages = Pagination[Model](batch)
            while pages.has_next:
                pages.add(method(**pages.params))
            return pages.results

        params = config.params(args, kwargs)
        if params.get(config.field) is None:
            return collected_response(fetch(params))

        results = []
        for items in self.pool.map(fetch, config.batches(params)):
            results.extend(items)
        return collected_response(results)

    @contextmanager
    def send_request(
        self, request: HttpRequest,
    ) -> Iterator[SyncResponseWrapper]:
        try:
            with super().send_request(request) as response:
                yield response
        except RequestException as exc:
            raise ClientLibraryError from exc

    def _init_session(
        self,
        ssl_context: SSLContext | None = None,
        pool_connections: int = 1,
    ) -> Session:
        adapter = CustomHTTPAdapter(
            ssl_context=ssl_context,
            timeout=300,
            pool_connections=pool_connections,
            pool_maxsize=pool_connections,
        )
        session = Session()
        if ssl_context and not ssl_context.check_hostname:
            session.verify = False
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session

    def _init_pool(self, threads: int) -> _BasePool:
        if threads > 1:
            pool = ThreadPool(processes=threads)
            atexit.register(pool.terminate)
            return pool

        return FakePool()


class NetboxStatusClient(NetboxStatusMethods, BaseNetboxClient):
    pass
