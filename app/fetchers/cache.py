"""
TTL-based disk cache for all fetchers.

Uses diskcache for persistent caching across process restarts.
All fetchers should use the @cached decorator to automatically:
  - Check cache before making network calls
  - Store successful responses with TTL
  - Serve stale cache on upstream failure (grace period)

Default TTLs:
  - Aviationstack flight status: 600s (10 min)
  - Queue data: 300s (5 min)
  - Airport maps: 86400s (24 hours — maps rarely change)
"""

import functools
import inspect
import logging
from pathlib import Path
from typing import Any, Callable, Optional

import diskcache

logger = logging.getLogger(__name__)

_CACHE_DIR = Path(__file__).parent.parent.parent / ".cache" / "flyai-transit"
_cache: Optional[diskcache.Cache] = None
_stats: dict[str, int] = {"hits": 0, "misses": 0, "errors": 0}


def _get_cache() -> diskcache.Cache:
    global _cache
    if _cache is None:
        _CACHE_DIR.mkdir(parents=True, exist_ok=True)
        _cache = diskcache.Cache(str(_CACHE_DIR))
    return _cache


def _build_key(func: Callable, args: tuple, kwargs: dict) -> str:
    """Build a deterministic cache key.

    Excludes test-injection kwargs (named 'client' or starting with '_')
    so that passing a mock client doesn't bust the cache.
    """
    filtered = sorted(
        (k, v) for k, v in kwargs.items()
        if k != "client" and not k.startswith("_")
    )
    return f"{func.__module__}.{func.__qualname__}:{args!r}:{filtered!r}"


def cached(ttl: int = 600, grace_ttl: int = 3600) -> Callable:
    """Decorator for TTL-based disk caching with stale-on-error fallback.

    Args:
        ttl: Time-to-live in seconds for fresh cache entries.
        grace_ttl: Extended TTL for serving stale cache on upstream failure.

    Returns:
        Decorated async function that checks cache before executing.
    """
    def decorator(func: Callable) -> Callable:
        if not inspect.iscoroutinefunction(func):
            raise TypeError(f"@cached requires an async function, got {func!r}")

        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            cache = _get_cache()
            key = _build_key(func, args, kwargs)
            grace_key = f"grace:{key}"

            # Fresh cache hit
            value = cache.get(key)
            if value is not None:
                _stats["hits"] += 1
                logger.debug("Cache hit: %.80s", key)
                return value

            _stats["misses"] += 1

            try:
                result = await func(*args, **kwargs)
                cache.set(key, result, expire=ttl)
                cache.set(grace_key, result, expire=grace_ttl)
                return result
            except Exception as exc:
                _stats["errors"] += 1
                stale = cache.get(grace_key)
                if stale is not None:
                    logger.warning("Upstream failed (%s), serving stale cache", exc)
                    return stale
                raise

        return wrapper
    return decorator


def get_cache_stats() -> dict[str, Any]:
    """Return cache hit/miss statistics for monitoring."""
    cache = _get_cache()
    return {
        "hits": _stats["hits"],
        "misses": _stats["misses"],
        "errors": _stats["errors"],
        "total_keys": len(cache),
        "cache_dir": str(_CACHE_DIR),
    }


def clear_cache(prefix: Optional[str] = None) -> int:
    """Clear cache entries, optionally filtered by key prefix.

    Args:
        prefix: If provided, only clear keys starting with this prefix.

    Returns:
        Number of entries cleared.
    """
    cache = _get_cache()
    if prefix is None:
        count = len(cache)
        cache.clear()
        return count

    to_delete = [k for k in cache if isinstance(k, str) and k.startswith(prefix)]
    for k in to_delete:
        del cache[k]
    return len(to_delete)
