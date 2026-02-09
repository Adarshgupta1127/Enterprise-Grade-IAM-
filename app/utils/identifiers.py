"""Extract IP / User / Route identifiers for multi-tier rate limiting."""

from fastapi import Request


def get_client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def get_user_id(request: Request) -> str:
    """User from header (e.g. X-User-Id) or auth; fallback to IP for anonymous."""
    return request.headers.get("X-User-Id") or get_client_ip(request)


def get_route(request: Request) -> str:
    return request.url.path or "/"
