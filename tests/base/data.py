import json
from inspect import isawaitable
from unittest.mock import AsyncMock, MagicMock

URL = "https://example.org/netbox/"


def response(status, body):
    """Provide the requests response and aiohttp context manager interfaces."""
    raw = body if isinstance(body, bytes) else json.dumps(body).encode()
    result = MagicMock(
        status_code=status, status=status, reason="", headers={}, content=raw,
    )
    result.read = AsyncMock(return_value=raw)
    result.__aenter__.return_value = result
    return result


async def call(method, *args, **kwargs):
    result = method(*args, **kwargs)
    return await result if isawaitable(result) else result
