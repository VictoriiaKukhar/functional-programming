from __future__ import annotations

from functools import reduce
from itertools import islice
from typing import Callable, Dict, Iterable, List, TypedDict


class Record(TypedDict, total=False):
    id: int
    name: str
    city: str
    transactions: List[float]
    turnover: float


RecordTransform = Callable[[Iterable[Record]], Iterable[Record]]
EndTransform = Callable[[Iterable[Record]], List[Record]]


def compose(*funcs: Callable[[object], object]) -> Callable[[object], object]:
    def composed(value: object) -> object:
        acc = value
        for fn in reversed(funcs):
            acc = fn(acc)
        return acc

    return composed


def pipe(value: object, *funcs: Callable[[object], object]) -> object:
    acc = value
    for fn in funcs:
        acc = fn(acc)
    return acc


def with_turnover() -> RecordTransform:
    return lambda recs: map(
        lambda r: {**r, "turnover": float(sum(r.get("transactions", []) or []))},
        recs,
    )


def boost_city(city: str, factor: float) -> RecordTransform:
    target = city.strip().lower()
    return lambda recs: map(
        lambda r: {
            **r,
            "turnover": float(r.get("turnover", 0.0))
            * (factor if str(r.get("city", "")).strip().lower() == target else 1.0),
        },
        recs,
    )


def filter_min_turnover(min_turnover: float) -> RecordTransform:
    return lambda recs: filter(
        lambda r: float(r.get("turnover", 0.0)) >= min_turnover,
        recs,
    )


def sort_by_turnover_desc() -> EndTransform:
    return lambda recs: sorted(
        recs,
        key=lambda r: (-float(r.get("turnover", 0.0)), int(r.get("id", 0))),
    )


def take(top_n: int) -> EndTransform:
    limit = max(0, top_n)
    return lambda recs: list(islice(recs, limit))


def reduce_stats(recs: Iterable[Record]) -> Dict[str, float]:
    init: Dict[str, float] = {"count": 0.0, "turnover": 0.0}
    acc = reduce(
        lambda state, rec: {
            "count": state["count"] + 1.0,
            "turnover": state["turnover"] + float(rec.get("turnover", 0.0)),
        },
        recs,
        init,
    )
    count = acc["count"]
    total_turnover = acc["turnover"]
    avg_turnover = (total_turnover / count) if count else 0.0
    return {
        "count": count,
        "turnover": total_turnover,
        "avg_turnover": avg_turnover,
    }


def build_pipeline(
    top_n: int = 2,
    city: str = "Kyiv",
    factor: float = 1.1,
    min_turnover: float = 0.0,
) -> Callable[[Iterable[Record]], List[Record]]:
    pipeline = compose(
        take(top_n),
        sort_by_turnover_desc(),
        filter_min_turnover(min_turnover),
        boost_city(city, factor),
        with_turnover(),
    )

    def run_pipeline(recs: Iterable[Record]) -> List[Record]:
        result = pipeline(list(recs))
        return list(result) if isinstance(result, Iterable) else []

    return run_pipeline
