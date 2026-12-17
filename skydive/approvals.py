import secrets
from time import time

_pending: dict[str, tuple[float, dict]] = {}

def request(action: dict) -> str:
    token = secrets.token_urlsafe(24)
    _pending[token] = (time() + 120, action)
    return token

def consume(token: str) -> dict:
    item = _pending.pop(token, None)
    if item is None or item[0] < time():
        raise ValueError("Approval token is missing or expired")
    return item[1]
