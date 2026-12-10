from __future__ import annotations

from copy import deepcopy
from typing import List

from lab2 import Record, build_pipeline, compose, pipe, reduce_stats


def sample_records() -> List[Record]:
    return [
        {"id": 1, "name": "Olena", "city": "Kyiv", "transactions": [1000.0, 500.0]},
        {"id": 2, "name": "Andrii", "city": "Lviv", "transactions": [1500.0, 150.0]},
        {"id": 3, "name": "Iryna", "city": "Kyiv", "transactions": [200.0, 100.0]},
        {"id": 4, "name": "Oleh", "city": "Lviv", "transactions": [800.0, 850.0]},
    ]


def test_top_n_and_tie_breaker() -> None:
    pipeline = build_pipeline(top_n=2, city="Kyiv", factor=1.1, min_turnover=500.0)
    top = pipeline(sample_records())
    assert len(top) == 2
    assert [r["id"] for r in top] == [1, 2]
    assert all(abs(float(r.get("turnover", 0.0)) - 1650.0) < 1e-6 for r in top)


def test_no_mutation() -> None:
    records = sample_records()
    snapshot = deepcopy(records)
    pipeline = build_pipeline(top_n=3, city="Kyiv", factor=1.2, min_turnover=100.0)
    _ = pipeline(records)
    assert records == snapshot


def test_reduce_stats() -> None:
    pipeline = build_pipeline(top_n=2, city="Kyiv", factor=1.1)
    top = pipeline(sample_records())
    stats = reduce_stats(top)
    assert stats["count"] == 2.0
    assert abs(stats["turnover"] - 3300.0) < 1e-9
    assert abs(stats["avg_turnover"] - 1650.0) < 1e-9


def test_compose_and_pipe() -> None:
    add_ten = lambda x: int(x) + 10
    double = lambda x: int(x) * 2
    assert compose(double, add_ten)(3) == 26
    assert pipe(3, add_ten, double) == 26
