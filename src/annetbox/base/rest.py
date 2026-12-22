import json
from collections.abc import Iterable
from http import HTTPStatus

from descanso.response import BaseResponseTransformer, HttpResponse

from .exceptions import ClientWithBodyError, ServerWithBodyError


class CableIdsDumper:
    def dump(
        self, data: Iterable[int], class_: object,
    ) -> list[dict[str, int]]:
        return [{"id": item_id} for item_id in data]


class NetboxErrorRaiser(BaseResponseTransformer):
    def need_response_body(self, response: HttpResponse) -> bool:
        # Reading the body of a 204 would give Adaptix b'' instead of None.
        return response.status_code >= HTTPStatus.BAD_REQUEST

    def transform_response(
        self, spec, fields_in, fields_out, data, request, response,
    ) -> HttpResponse:
        if response.status_code < HTTPStatus.BAD_REQUEST:
            return response

        try:
            body = json.loads(response.body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            body = response.body

        error = (
            ServerWithBodyError
            if response.status_code >= HTTPStatus.INTERNAL_SERVER_ERROR
            else ClientWithBodyError
        )
        raise error(response.status_code, response.status_text, body=body)
