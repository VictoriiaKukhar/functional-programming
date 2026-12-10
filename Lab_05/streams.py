from __future__ import annotations

from collections import deque
from itertools import accumulate, dropwhile, islice, takewhile
from typing import Callable, Iterable, Iterator, List, Tuple, TypeVar

T = TypeVar("T")


def take(n: int, it: Iterable[T]) -> List[T]:
    """Lazily take up to n items from an iterable and materialize a list."""
    if n <= 0:
        return []
    return list(islice(it, n))


def drop(n: int, it: Iterable[T]) -> Iterator[T]:
    """Lazily skip the first n items from an iterable and return the remaining iterator."""
    iterator = iter(it)
    if n > 0:
        next(islice(iterator, n, n), None)
    return iterator


def sliding_window(it: Iterable[T], k: int) -> Iterator[Tuple[T, ...]]:
    """Lazily yield overlapping windows of size k without materializing the full stream."""
    if k <= 0:
        raise ValueError("Window size k must be greater than 0")
    iterator = iter(it)
    window: deque[T] = deque(maxlen=k)
    for _ in range(k):
        try:
            window.append(next(iterator))
        except StopIteration:
            return
    yield tuple(window)
    for item in iterator:
        window.append(item)
        yield tuple(window)


def log_lines(lines: Iterable[str]) -> Iterator[str]:
    """Yield stripped non-empty log lines lazily."""
    for line in lines:
        cleaned = line.strip()
        if cleaned:
            yield cleaned


def filter_error_warning(lines: Iterable[str]) -> Iterator[str]:
    """Lazily filter log entries containing ERROR or WARNING."""
    return (
        line
        for line in log_lines(lines)
        if "ERROR" in line or "WARNING" in line
    )


def analyze_logs(
    lines: Iterable[str],
    limit: int,
    window_size: int,
    skip_first: int = 0,
    predicate: Callable[[str], bool] | None = None,
    stop_condition: Callable[[str], bool] | None = None,
    count_events: Iterable[str] | None = None,
) -> List[Tuple[str, ...]]:
    """Pipeline: filter ERROR/WARNING, optionally drop/predicate/take/window."""
    stream: Iterator[str] = filter_error_warning(lines)
    if skip_first > 0:
        stream = drop(skip_first, stream)
    if predicate is not None:
        stream = dropwhile(predicate, stream)
    if stop_condition is not None:
        stream = takewhile(stop_condition, stream)
    selected = take(limit, stream)
    if count_events is not None:
        _ = list(accumulate(1 for _ in count_events))
    if window_size <= 0:
        raise ValueError("Window size must be greater than 0")
    return list(sliding_window(selected, window_size))
