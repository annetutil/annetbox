from descanso import ClientError, HttpStatusError, ServerError

__all__ = [
    "ClientError",
    "ClientLibraryError",
    "ClientWithBodyError",
    "ServerError",
    "ServerWithBodyError",
]


class ClientLibraryError(RuntimeError):
    """The underlying HTTP client failed to complete a request."""


class _NetboxHTTPError(HttpStatusError):
    def __init__(self, status_code: int, status_text: str = "", *, body=None):
        super().__init__(status_code, status_text, body)

    def __str__(self):
        if self.body:
            return (
                f"HttpResponse error: status_code={self.status_code}; "
                f"body={self.body};"
            )
        return super().__str__()


class ClientWithBodyError(_NetboxHTTPError, ClientError):
    pass


class ServerWithBodyError(_NetboxHTTPError, ServerError):
    pass
