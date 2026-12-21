import pytest

from annetbox.base.auth import auth_header

V1_TOKEN = "0123456789abcdef0123456789abcdef01234567"  # noqa: S105 - fake test value

TOKENS = [
    # v2 token
    ("nbt_abc123.secretpart", "Bearer nbt_abc123.secretpart"),
    # v1 token
    (V1_TOKEN, f"Token {V1_TOKEN}"),
    # nbt_ prefix without "." is not a v2 token
    ("nbt_nodot", "Token nbt_nodot"),
    # "." without nbt_ prefix is not a v2 token
    ("abc.def", "Token abc.def"),
]


@pytest.mark.parametrize(("token", "expected"), TOKENS)
def test_auth_header(token, expected):
    assert auth_header(token) == expected
