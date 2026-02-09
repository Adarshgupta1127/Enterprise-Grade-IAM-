import time
from pathlib import Path

from app.redis_client import redis_client
from app.config import settings

_LUA_PATH = Path(__file__).parent / "slidingwindow.lua"
_lua_script = redis_client.register_script(_LUA_PATH.read_text())

def sliding_window_allow(key: str, limit: int | None = None, window_sec: int | None = None) -> bool:
    """Sliding window rate limit via single Redis Lua call for <2ms latency."""
    now = int(time.time())
    lim = limit if limit is not None else settings.SLIDING_WINDOW_LIMIT
    win = window_sec if window_sec is not None else settings.SLIDING_WINDOW_TTL
    return _lua_script(keys=[key], args=[now, win, lim]) == 1
