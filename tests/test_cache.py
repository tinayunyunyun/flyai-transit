"""
Tests for app.fetchers.cache — TTL disk cache decorator.

All tests are offline; no real HTTP calls are made.
"""

import asyncio
import time

import pytest

from app.fetchers.cache import _get_cache, _stats, cached, clear_cache, get_cache_stats


# ── Fixture: isolate each test ────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def isolate_cache():
    """Clear the cache and reset stats before and after each test."""
    clear_cache()
    _stats.update(hits=0, misses=0, errors=0)
    yield
    clear_cache()
    _stats.update(hits=0, misses=0, errors=0)


# ── Basic hit / miss behaviour ─────────────────────────────────────────────────

async def test_cache_miss_calls_function():
    call_count = 0

    @cached(ttl=60)
    async def fn(x: int) -> int:
        nonlocal call_count
        call_count += 1
        return x * 2

    result = await fn(5)
    assert result == 10
    assert call_count == 1


async def test_cache_hit_skips_function():
    call_count = 0

    @cached(ttl=60)
    async def fn(x: int) -> int:
        nonlocal call_count
        call_count += 1
        return x * 2

    await fn(5)
    await fn(5)
    assert call_count == 1  # second call hits cache


async def test_different_args_both_execute():
    call_count = 0

    @cached(ttl=60)
    async def fn(x: int) -> int:
        nonlocal call_count
        call_count += 1
        return x

    await fn(1)
    await fn(2)
    assert call_count == 2


async def test_cache_key_excludes_client_kwarg():
    """Passing different 'client' values should not bust the cache key."""
    call_count = 0

    @cached(ttl=60)
    async def fn(x: int, *, client=None) -> int:
        nonlocal call_count
        call_count += 1
        return x

    await fn(7, client="fake_client_A")
    await fn(7, client="fake_client_B")  # same logical call, different client
    assert call_count == 1


async def test_cache_key_excludes_underscore_kwargs():
    """Kwargs starting with '_' are excluded from cache key."""
    call_count = 0

    @cached(ttl=60)
    async def fn(x: int, *, _internal=None) -> int:
        nonlocal call_count
        call_count += 1
        return x

    await fn(3, _internal="a")
    await fn(3, _internal="b")
    assert call_count == 1


# ── Grace-cache (stale-on-error) ──────────────────────────────────────────────

async def test_grace_cache_serves_stale_on_error():
    """After fresh TTL expires, upstream failure is served from grace cache."""
    call_count = 0

    @cached(ttl=1, grace_ttl=3600)
    async def fn(x: int) -> int:
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return 42
        raise RuntimeError("Upstream down")

    # First call: success → populates fresh + grace cache
    assert await fn(1) == 42

    # Manually expire the fresh cache entry
    from app.fetchers.cache import _build_key
    cache = _get_cache()
    key = _build_key(fn.__wrapped__, (1,), {})
    cache.delete(key)

    # Second call: fresh miss → function raises → grace cache serves stale
    result = await fn(1)
    assert result == 42
    assert call_count == 2


async def test_grace_cache_miss_reraises():
    """When function fails and no grace cache exists, exception propagates."""

    @cached(ttl=60, grace_ttl=60)
    async def always_fails(x: int) -> int:
        raise ValueError("always fails")

    with pytest.raises(ValueError, match="always fails"):
        await always_fails(99)


async def test_error_stat_incremented_on_exception():
    @cached(ttl=60)
    async def explode() -> int:
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        await explode()

    assert _stats["errors"] >= 1


# ── TTL expiry ────────────────────────────────────────────────────────────────

async def test_expired_fresh_cache_re_executes_function():
    """After TTL expires the function is called again (no grace rescue here)."""
    call_count = 0

    @cached(ttl=1, grace_ttl=3600)
    async def fn() -> int:
        nonlocal call_count
        call_count += 1
        return call_count

    r1 = await fn()
    await asyncio.sleep(1.2)
    r2 = await fn()
    assert r1 == 1
    assert r2 == 2
    assert call_count == 2


# ── Stats ─────────────────────────────────────────────────────────────────────

async def test_stats_hits_and_misses():
    @cached(ttl=60)
    async def fn(x: int) -> int:
        return x

    await fn(1)  # miss
    await fn(1)  # hit
    await fn(2)  # miss

    assert _stats["misses"] >= 2
    assert _stats["hits"] >= 1


def test_get_cache_stats_has_expected_keys():
    stats = get_cache_stats()
    for key in ("hits", "misses", "errors", "total_keys", "cache_dir"):
        assert key in stats, f"Missing key: {key}"


# ── clear_cache ───────────────────────────────────────────────────────────────

def test_clear_all_cache():
    cache = _get_cache()
    cache.set("test:a", "1", expire=3600)
    cache.set("test:b", "2", expire=3600)
    cleared = clear_cache()
    assert cleared >= 2
    assert cache.get("test:a") is None


def test_clear_cache_with_prefix():
    cache = _get_cache()
    cache.set("alpha:1", "v1", expire=3600)
    cache.set("alpha:2", "v2", expire=3600)
    cache.set("beta:3", "v3", expire=3600)

    cleared = clear_cache("alpha:")
    assert cleared == 2
    assert cache.get("beta:3") == "v3"
    assert cache.get("alpha:1") is None


def test_clear_empty_cache_returns_zero():
    cleared = clear_cache()
    cleared2 = clear_cache()
    assert cleared2 == 0


# ── Decorator validation ──────────────────────────────────────────────────────

def test_cached_rejects_sync_functions():
    with pytest.raises(TypeError, match="async"):
        @cached(ttl=60)
        def sync_fn():
            return 1
