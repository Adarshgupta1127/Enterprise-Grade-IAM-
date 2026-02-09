import time
from pathlib import Path

from app.redis_client import redis_client
from app.config import settings

_LUA_PATH = Path(__file__).parent / "tokenbucket.lua"
_lua_script = redis_client.register_script(_LUA_PATH.read_text())


def token_bucket_allow(key: str, capacity: float | None = None, refill_rate: float | None = None) -> bool:
    """Atomic token bucket via single Redis Lua call; reduces server overhead during surges."""
    now = time.time()
    cap = capacity if capacity is not None else settings.TOKEN_BUCKET_CAPACITY
    rate = refill_rate if refill_rate is not None else settings.TOKEN_BUCKET_REFILL_RATE
    return _lua_script(
        keys=[key],
        args=[now, cap, rate, settings.TOKEN_BUCKET_KEY_TTL],
    ) == 1
