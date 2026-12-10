from __future__ import annotations

from typing import Callable, List


def make_call_counter(start: int = 0) -> Callable[[], int]:
    """Closure maintaining mutable call count via nonlocal."""
    count = start

    def counter() -> int:
        nonlocal count
        count += 1
        return count

    return counter


def make_log_collector(prefix: str = "LAB06") -> tuple[Callable[[str], None], Callable[[], List[str]]]:
    """Closure capturing a prefix and an isolated list of formatted log messages."""
    entries: List[str] = []

    def log(message: str) -> None:
        entries.append(f"[{prefix}] {message}")

    def get_entries() -> List[str]:
        return list(entries)

    return log, get_entries


def make_normalizer(lower: bool = True, strip_chars: str = " ") -> Callable[[str], str]:
    """Closure capturing normalization settings for search queries."""
    def normalize(query: str) -> str:
        cleaned = query.strip(strip_chars)
        return cleaned.lower() if lower else cleaned

    return normalize
