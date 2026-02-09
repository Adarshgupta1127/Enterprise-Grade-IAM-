import time
import threading

from app.config import settings


class CircuitBreaker:
    """
    Fail-open: when Redis is down, allow traffic so the security layer
    is not a single point of failure (99.99% availability).
    """

    def __init__(self):
        self._failed = False
        self._lock = threading.Lock()
        self._last_failure_at: float | None = None

    def open(self) -> None:
        with self._lock:
            self._failed = True
            self._last_failure_at = time.monotonic()

    def close(self) -> None:
        with self._lock:
            self._failed = False
            self._last_failure_at = None

    def allow(self) -> bool:
        """True = perform rate limit (Redis assumed up); False = skip (fail-open)."""
        with self._lock:
            return not self._failed

    def try_recover(self) -> None:
        """Allow recovery attempt after interval (call after successful Redis op)."""
        with self._lock:
            if not self._failed or self._last_failure_at is None:
                return
            if time.monotonic() - self._last_failure_at >= settings.CIRCUIT_RECOVERY_INTERVAL:
                self._failed = False
                self._last_failure_at = None


circuit_breaker = CircuitBreaker()
