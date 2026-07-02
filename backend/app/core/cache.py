"""Thread-safe in-memory LRU cache with TTL support."""
from __future__ import annotations

import functools
import hashlib
import json
import threading
import time
from collections import OrderedDict
from typing import Any, Callable, Optional

from backend.app.core.config import settings


class TTLCache:
    """Thread-safe LRU cache with time-to-live expiration."""

    def __init__(self, maxsize: int = 256, ttl: int | None = None):
        self.maxsize = maxsize
        self.ttl = ttl or settings.CACHE_TTL
        self._cache: OrderedDict[str, tuple[Any, float]] = OrderedDict()
        self._lock = threading.Lock()

    def get(self, key: str) -> Any | None:
        with self._lock:
            if key not in self._cache:
                return None
            value, timestamp = self._cache[key]
            if time.time() - timestamp > self.ttl:
                del self._cache[key]
                return None
            self._cache.move_to_end(key)
            return value

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
            self._cache[key] = (value, time.time())
            if len(self._cache) > self.maxsize:
                self._cache.popitem(last=False)

    def invalidate(self, key: str) -> None:
        with self._lock:
            self._cache.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._cache.clear()

    @property
    def size(self) -> int:
        return len(self._cache)


# Global cache instance
_cache = TTLCache()


def cached(
    ttl: Optional[int] = None,
    prefix: str = "",
) -> Callable:
    """Decorator to cache function results with optional custom TTL."""

    def decorator(func: Callable) -> Callable:
        cache = TTLCache(ttl=ttl) if ttl else _cache

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Build a deterministic cache key
            key_data = f"{prefix or func.__qualname__}:{args}:{sorted(kwargs.items())}"
            key = hashlib.md5(key_data.encode()).hexdigest()

            result = cache.get(key)
            if result is not None:
                return result

            result = func(*args, **kwargs)
            cache.set(key, result)
            return result

        wrapper.cache = cache  # type: ignore[attr-defined]
        return wrapper

    return decorator
