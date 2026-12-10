from __future__ import annotations

from typing import Iterator
import pytest

from streams import analyze_logs, drop, filter_error_warning, sliding_window, take


def test_filter_take_drop_and_windows() -> None:
    raw = [
        "INFO boot",
        "WARNING high cpu",
        "ERROR db down",
        "WARNING retry ok",
        "ERROR disk full",
    ]
    matches = list(filter_error_warning(raw))
    assert matches == [
        "WARNING high cpu",
        "ERROR db down",
        "WARNING retry ok",
        "ERROR disk full",
    ]

    assert take(2, filter_error_warning(raw)) == ["WARNING high cpu", "ERROR db down"]
    assert list(drop(2, filter_error_warning(raw))) == ["WARNING retry ok", "ERROR disk full"]
    assert list(sliding_window(take(3, filter_error_warning(raw)), 2)) == [
        ("WARNING high cpu", "ERROR db down"),
        ("ERROR db down", "WARNING retry ok"),
    ]


def test_laziness_consumes_only_requested_items() -> None:
    consumed = 0

    def infinite_logs() -> Iterator[str]:
        nonlocal consumed
        idx = 0
        while True:
            idx += 1
            consumed += 1
            if idx % 2 == 0:
                yield f"ERROR event #{idx}"
            else:
                yield f"INFO event #{idx}"

    result = take(3, filter_error_warning(infinite_logs()))
    assert len(result) == 3
    assert consumed == 6


def test_edge_cases() -> None:
    assert take(0, ["ERROR a", "ERROR b"]) == []
    assert take(5, []) == []
    assert list(drop(5, ["ERROR a"])) == []
    assert list(sliding_window(["ERROR only_one"], 3)) == []

    with pytest.raises(ValueError):
        list(sliding_window(["ERROR a", "ERROR b"], 0))

    with pytest.raises(ValueError):
        analyze_logs(["ERROR a"], limit=2, window_size=-1)
