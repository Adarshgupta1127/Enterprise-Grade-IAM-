try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings  # type: ignore


class Settings(BaseSettings):
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    TOKEN_BUCKET_CAPACITY: float = 100.0
    TOKEN_BUCKET_REFILL_RATE: float = 10.0  # tokens/sec
    TOKEN_BUCKET_KEY_TTL: int = 300  # seconds

    SLIDING_WINDOW_LIMIT: int = 50
    SLIDING_WINDOW_TTL: int = 60  # seconds

    # Multi-tier: limits per tier (IP / User / Route)
    TIER_IP_LIMIT: int = 200
    TIER_USER_LIMIT: int = 100
    TIER_ROUTE_LIMIT: int = 50

    # Abuse: soft ban (retry_after sec), hard ban (block sec)
    ABUSE_SOFT_STRIKES: int = 10
    ABUSE_HARD_STRIKES: int = 20
    ABUSE_SOFT_BAN_TTL: int = 30
    ABUSE_HARD_BAN_TTL: int = 86400  # 24h
    ABUSE_STRIKES_WINDOW: int = 300  # 5 min

    # Circuit breaker: fail-open when Redis down
    CIRCUIT_RECOVERY_INTERVAL: int = 10  # try close every N sec

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
