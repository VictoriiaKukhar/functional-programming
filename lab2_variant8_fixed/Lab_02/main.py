from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List

from lab2 import Record, build_pipeline, reduce_stats


def load_records(path: Path) -> List[Record]:
    with path.open("r", encoding="utf-8") as fh:
        raw = json.load(fh)
    return list(raw)


def format_output(top_records: List[Record], stats: Dict[str, float]) -> str:
    lines: List[str] = ["=== Top Accounts ==="]
    for idx, rec in enumerate(top_records, start=1):
        lines.append(
            f"{idx}. #{rec.get('id')} {rec.get('name')} ({rec.get('city')}) -> "
            f"turnover: {float(rec.get('turnover', 0.0)):.2f}"
        )
    lines.append("=== Stats (reduce) ===")
    lines.append(
        f"count: {int(stats['count'])} | "
        f"turnover: {stats['turnover']:.2f} | "
        f"avg_turnover: {stats['avg_turnover']:.2f}"
    )
    return "\n".join(lines)


def main(argv: List[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Lab 2 Variant 8: Bank Accounts")
    parser.add_argument("data_file", type=Path, help="Path to JSON records file")
    parser.add_argument("--top", type=int, default=2, help="Top-N records count")
    parser.add_argument("--boost-city", type=str, default="Kyiv", help="City to boost")
    parser.add_argument("--factor", type=float, default=1.1, help="Boost factor")
    parser.add_argument("--min-turnover", type=float, default=0.0, help="Minimum turnover")
    args = parser.parse_args(argv)

    records = load_records(args.data_file)
    pipeline = build_pipeline(
        top_n=args.top,
        city=args.boost_city,
        factor=args.factor,
        min_turnover=args.min_turnover,
    )
    top_records = pipeline(records)
    stats = reduce_stats(top_records)
    print(format_output(top_records, stats))


if __name__ == "__main__":
    main()
