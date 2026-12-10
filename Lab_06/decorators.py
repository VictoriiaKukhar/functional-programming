from __future__ import annotations

import functools
import threading
import time
from typing import Any, Callable, Dict, Hashable, Literal, ParamSpec, Tuple, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

ClockFn = Callable[[], float]
LoggerFn = Callable[[str], None]
PredicateFn = Callable[[Tuple[Any, ...], Dict[str, Any]], bool]


def _make_cache_key(args: Tuple[Any, ...], kwargs: Dict[str, Any]) -> Hashable:
    return (args, tuple(sorted(kwargs.items())))


def timed(
    label: str | None = None,
    *,
    unit: Literal["s", "ms", "us"] = "ms",
    logger: LoggerFn = print,
    clock: ClockFn = time.perf_counter,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Parameterized timing decorator with injectable clock and logger."""
    factors: Dict[str, float] = {"s": 1.0, "ms": 1e3, "us": 1e6}
    if unit not in factors:
        raise ValueError(f"Unsupported unit: {unit}")
    scale = factors[unit]

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        target_name = label if label is not None else func.__name__

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            start = clock()
            try:
                return func(*args, **kwargs)
            finally:
                elapsed = (clock() - start) * scale
                logger(f"[timed] {target_name} took {elapsed:.3f} {unit}")

        return wrapper

    return decorator


def cached(
    *,
    ttl: float | None = None,
    time_fn: ClockFn = time.monotonic,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Parameterized caching decorator supporting optional TTL, cache_clear, and cache_invalidate."""
    if ttl is not None and ttl < 0:
        raise ValueError("ttl must be non-negative or None")

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        store: Dict[Hashable, Tuple[float | None, R]] = {}
        lock = threading.Lock()

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            key = _make_cache_key(args, kwargs)
            now = time_fn()
            with lock:
                if key in store:
                    expires_at, cached_value = store[key]
                    if expires_at is None or now < expires_at:
                        return cached_value
                    del store[key]

            computed = func(*args, **kwargs)
            with lock:
                deadline = None if ttl is None else now + ttl
                store[key] = (deadline, computed)
            return computed

        def cache_clear() -> None:
            with lock:
                store.clear()

        def cache_invalidate(predicate: PredicateFn) -> int:
            removed = 0
            with lock:
                for key in list(store.keys()):
                    k_args, k_kwargs_tuple = key  # type: ignore[misc]
                    k_kwargs = dict(k_kwargs_tuple)  # type: ignore[arg-type]
                    if predicate(k_args, k_kwargs):  # type: ignore[arg-type]
                        del store[key]
                        removed += 1
            return removed

        wrapper.cache_clear = cache_clear  # type: ignore[attr-defined]
        wrapper.cache_invalidate = cache_invalidate  # type: ignore[attr-defined]
        return wrapper

    return decorator
