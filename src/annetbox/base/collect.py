from __future__ import annotations

from dataclasses import dataclass
from functools import partial
from inspect import signature
from typing import TYPE_CHECKING, Any, Generic, ParamSpec, TypeVar, overload
from urllib.parse import parse_qs, urlsplit

from .models import PagingResponse

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Iterator

    from descanso.api.method_descriptor import MethodBinder

    from .client_async import BaseNetboxClient as AsyncClient
    from .client_sync import BaseNetboxClient as SyncClient

P = ParamSpec("P")
T = TypeVar("T")


class Pagination(Generic[T]):
    """Track one batch. Only take pagination parameters from NetBox URLs."""

    def __init__(self, params: dict[str, Any]):
        self.params = params
        self.page_size = params.pop("page_size", 100)
        self.limit = params.pop("limit", None)
        self.results: list[T] = []
        self.has_next = True
        self.params.setdefault("offset", 0)
        if self.page_size <= 0:
            raise ValueError("page_size must be positive")
        self._set_limit(self.page_size)

    def _set_limit(self, size: int) -> None:
        if self.limit is not None:
            size = min(size, self.limit - len(self.results))
        self.params["limit"] = size

    def add(self, page: PagingResponse[T]) -> None:
        self.results.extend(page.results)
        if not page.next or (
            self.limit is not None and len(self.results) >= self.limit
        ):
            self.has_next = False
            return

        query = parse_qs(urlsplit(page.next).query)
        offset = self.params["offset"]
        next_offset = (
            int(query["offset"][0])
            if "offset" in query
            else offset + self.params["limit"]
        )
        if next_offset <= offset:
            raise ValueError("NetBox returned a non-increasing offset")
        self.params["offset"] = next_offset
        size = self.page_size
        if "limit" in query:
            size = min(size, int(query["limit"][0]))
        self._set_limit(size)


def collected_response(results: list[T]) -> PagingResponse[T]:
    return PagingResponse(
        previous=None, next=None, count=len(results), results=results,
    )


@dataclass(frozen=True)
class Collect(Generic[P, T]):
    method: MethodBinder[P, PagingResponse[T]]
    field: str
    batch_size: int

    def params(self, args, kwargs) -> dict[str, Any]:
        if not args:
            return kwargs
        # Positional filters must be batched just like keyword filters.
        sig = signature(self.method.spec.func)
        sig = sig.replace(parameters=list(sig.parameters.values())[1:])
        page_size = kwargs.pop("page_size", 100)
        params = sig.bind(*args, **kwargs).arguments
        params["page_size"] = page_size
        return params

    def batches(self, kwargs) -> Iterator[dict[str, Any]]:
        values = kwargs.get(self.field)
        if values is None:
            yield kwargs
            return
        for start in range(0, len(values), self.batch_size):
            batch = values[start:start + self.batch_size]
            yield {**kwargs, self.field: batch}

    @overload
    def __get__(
        self, instance: SyncClient, owner: type | None = None,
    ) -> Callable[P, PagingResponse[T]]: ...

    @overload
    def __get__(
        self, instance: AsyncClient, owner: type | None = None,
    ) -> Callable[P, Awaitable[PagingResponse[T]]]: ...

    @overload
    def __get__(
        self, instance: None, owner: type | None = None,
    ) -> Collect[P, T]: ...

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        method = self.method.__get__(instance, owner)
        return partial(instance._collect, method, self)  # noqa: SLF001


def collect(
    method: MethodBinder[P, PagingResponse[T]],
    field: str = "",
    batch_size: int = 100,
) -> Collect[P, T]:
    """Collect pages. The default batch fits 100 UUIDs in a 4 KB URL."""
    return Collect(method, field, batch_size)
