import logging

from fastapi import Request, HTTPException

from app.config import settings
from app.utils.identifiers import get_client_ip, get_user_id, get_route
from app.limiter.tokenbucket import token_bucket_allow
from app.limiter.slidingwindow import sliding_window_allow
from app.limiter.abuse.engine import get_ban, record_strike
from app.limiter.fallback.circuit_breaker import circuit_breaker

logger = logging.getLogger(__name__)


async def rate_limit_middleware(request: Request) -> None:
    """
    Multi-tier defense (IP / User / Route): Token Bucket + Sliding Window.
    Fail-open on Redis failure for 99.99% availability.
    Abuse engine: soft vs hard bans for automated threat mitigation.
    """
    ip = get_client_ip(request)
    user = get_user_id(request)
    route = get_route(request)

    # 1) Check active ban (persisted soft/hard)
    try:
        ban = get_ban(ip)
        if ban:
            raise HTTPException(429, detail=ban)
    except HTTPException:
        raise
    except Exception as e:
        logger.warning("Redis error in ban check, fail-open: %s", e)
        circuit_breaker.open()
        return

    # 2) Fail-open: skip rate limit when Redis was down
    if not circuit_breaker.allow():
        return

    try:
        # 3) Tier 1: IP (Token Bucket) – single Lua round-trip
        if not token_bucket_allow(f"tb:ip:{ip}", capacity=settings.TIER_IP_LIMIT):
            abuse = record_strike(ip)
            raise HTTPException(429, detail=abuse or "IP rate limit exceeded")

        # 4) Tier 2: User (Token Bucket)
        if not token_bucket_allow(f"tb:user:{user}", capacity=settings.TIER_USER_LIMIT):
            abuse = record_strike(ip)
            raise HTTPException(429, detail=abuse or "User rate limit exceeded")

        # 5) Tier 3: Route (Sliding Window) – single Lua round-trip, <2ms
        route_key = f"sw:route:{user}:{route}"
        if not sliding_window_allow(route_key, limit=settings.TIER_ROUTE_LIMIT):
            abuse = record_strike(ip)
            raise HTTPException(429, detail=abuse or "Route rate limit exceeded")

        circuit_breaker.try_recover()
    except HTTPException:
        raise
    except Exception as e:
        logger.warning("Redis error in rate limit, fail-open: %s", e)
        circuit_breaker.open()
