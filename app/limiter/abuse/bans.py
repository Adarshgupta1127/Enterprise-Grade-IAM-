from app.config import settings


def soft_ban(key: str) -> dict:
    return {"action": "soft_ban", "retry_after": settings.ABUSE_SOFT_BAN_TTL}


def hard_ban(key: str) -> dict:
    return {"action": "hard_ban", "blocked": True, "retry_after": settings.ABUSE_HARD_BAN_TTL}
