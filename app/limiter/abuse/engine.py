from app.redis_client import redis_client
from app.config import settings
from app.abuse.bans import soft_ban, hard_ban


BAN_SOFT_PREFIX = "ban:soft:"
BAN_HARD_PREFIX = "ban:hard:"
STRIKES_KEY_PREFIX = "abuse:strikes:"


def get_ban(identity: str) -> dict | None:
    """Return active ban if any (soft or hard); None if not banned."""
    soft_key = f"{BAN_SOFT_PREFIX}{identity}"
    hard_key = f"{BAN_HARD_PREFIX}{identity}"
    if redis_client.exists(hard_key):
        return hard_ban(identity)
    if redis_client.exists(soft_key):
        ttl = redis_client.ttl(soft_key)
        return {"action": "soft_ban", "retry_after": max(1, ttl) if ttl > 0 else settings.ABUSE_SOFT_BAN_TTL}
    return None


def record_strike(identity: str) -> dict | None:
    """
    Increment strike count; apply soft or hard ban when thresholds hit.
    Automated threat mitigation: soft vs hard bans reduce manual intervention.
    """
    key = f"{STRIKES_KEY_PREFIX}{identity}"
    pipe = redis_client.pipeline()
    pipe.incr(key)
    pipe.expire(key, settings.ABUSE_STRIKES_WINDOW)
    results = pipe.execute()
    strikes = results[0]

    if strikes >= settings.ABUSE_HARD_STRIKES:
        redis_client.setex(
            f"{BAN_HARD_PREFIX}{identity}",
            settings.ABUSE_HARD_BAN_TTL,
            "1",
        )
        return hard_ban(identity)
    if strikes >= settings.ABUSE_SOFT_STRIKES:
        redis_client.setex(
            f"{BAN_SOFT_PREFIX}{identity}",
            settings.ABUSE_SOFT_BAN_TTL,
            "1",
        )
        return soft_ban(identity)
    return None
