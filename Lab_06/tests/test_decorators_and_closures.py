from __future__ import annotations

from typing import List
import pytest

from closures import make_call_counter, make_log_collector, make_normalizer
from decorators import cached, timed


def test_closures_state_and_normalization() -> None:
    inc = make_call_counter(start=5)
    assert inc() == 6
    assert inc() == 7

    log, get_logs = make_log_collector("TEST")
    log("first")
    log("second")
    assert get_logs() == ["[TEST] first", "[TEST] second"]

    norm = make_normalizer(lower=True)
    assert norm("  HeLLo  ") == "hello"


def test_timed_preserves_metadata_and_logs_on_exception() -> None:
    ticks = [10.0, 10.025, 20.0, 20.050]
    logs: List[str] = []

    def fake_clock() -> float:
        return ticks.pop(0)

    @timed("compute", unit="ms", logger=logs.append, clock=fake_clock)
    def compute(x: int) -> int:
        """Square a number."""
        return x * x

    assert compute.__name__ == "compute"
    assert compute.__doc__ == "Square a number."
    assert hasattr(compute, "__wrapped__")
    assert compute(4) == 16
    assert any("compute took 25.000 ms" in line for line in logs)

    @timed("boom", unit="ms", logger=logs.append, clock=fake_clock)
    def boom() -> None:
        raise ValueError("fail")

    with pytest.raises(ValueError, match="fail"):
        boom()
    assert any("boom took 50.000 ms" in line for line in logs)


def test_cached_ttl_clear_and_invalidate() -> None:
    now = 100.0
    calls = 0

    def fake_time() -> float:
        return now

    @cached(ttl=10.0, time_fn=fake_time)
    def lookup(key: str, *, mode: str = "exact") -> str:
        nonlocal calls
        calls += 1
        return f"{key}:{mode}:{calls}"

    assert lookup("alpha", mode="fuzzy") == "alpha:fuzzy:1"
    assert lookup("alpha", mode="fuzzy") == "alpha:fuzzy:1"
    assert calls == 1

    now = 111.0
    assert lookup("alpha", mode="fuzzy") == "alpha:fuzzy:2"
    assert calls == 2

    removed = lookup.cache_invalidate(lambda a, kw: a[0] == "alpha")  # type: ignore[attr-defined]
    assert removed == 1
    assert lookup("alpha", mode="fuzzy") == "alpha:fuzzy:3"
    assert calls == 3

    lookup.cache_clear()  # type: ignore[attr-defined]
    assert lookup("alpha", mode="fuzzy") == "alpha:fuzzy:4"
    assert calls == 4


def test_invalid_decorator_parameters() -> None:
    with pytest.raises(ValueError):
        _ = timed(unit="invalid")  # type: ignore[arg-type]

    with pytest.raises(ValueError):
        _ = cached(ttl=-1.0)
