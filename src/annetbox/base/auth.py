def auth_header(token: str) -> str:
    """
    Value of the Authorization header.

    v2 tokens (``nbt_<key>.<secret>``) use Bearer, v1 tokens use Token.
    """
    if token.startswith("nbt_") and "." in token:
        return f"Bearer {token}"
    return f"Token {token}"
