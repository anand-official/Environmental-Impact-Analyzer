import time
from collections.abc import Callable
from threading import Lock
from typing import Any


class TTLCacheStore:
    def __init__(self, ttl_seconds: int) -> None:
        self.ttl_seconds = ttl_seconds
        self._lock = Lock()
        self._store: dict[str, tuple[float, Any]] = {}

    def get_or_set(self, key: str, factory: Callable[[], Any]) -> Any:
        with self._lock:
            item = self._store.get(key)
            if item and item[0] > time.time():
                return item[1]

        value = factory()

        should_cache = value is not None
        if isinstance(value, (list, dict, set, tuple)) and len(value) == 0:
            should_cache = False

        if should_cache:
            with self._lock:
                self._store[key] = (time.time() + self.ttl_seconds, value)
        return value
