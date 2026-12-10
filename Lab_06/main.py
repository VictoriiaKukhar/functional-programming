from __future__ import annotations

from typing import List

from closures import make_call_counter, make_log_collector, make_normalizer
from decorators import cached, timed


def main() -> None:
    log, get_logs = make_log_collector(prefix="SEARCH")
    counter = make_call_counter(start=0)
    normalize = make_normalizer(lower=True)

    @timed("search-query", unit="ms", logger=log)
    @cached(ttl=60.0)
    def search_catalog(query: str) -> List[str]:
        call_num = counter()
        norm_q = normalize(query)
        catalog = ["Python Functional", "Data Structures", "Algorithms and Trees"]
        return [title for title in catalog if norm_q in title.lower()] + [f"(call #{call_num})"]


    print("=== Lab 6 Variant 8: Search Cache & Timing ===")
    first = search_catalog("  PYTHON ")
    second = search_catalog("  PYTHON ")
    print("First call:", first)
    print("Second call (cached):", second)

    invalidated = search_catalog.cache_invalidate(lambda a, kw: "python" in str(a[0]).lower())  # type: ignore[attr-defined]
    third = search_catalog("  PYTHON ")
    print("Invalidated keys:", invalidated)
    print("Third call (after invalidate):", third)

    print("\n=== Captured Logs ===")
    for entry in get_logs():
        print(" ", entry)


if __name__ == "__main__":
    main()
