from __future__ import annotations

import argparse
import time
from typing import List

from core import (
    add_genre_pure,
    add_rating_pure,
    apply_updates_pipeline,
    create_media_item,
    create_new_version_pure,
    summarize_catalog,
)
from model import MediaItem


def build_demo_catalog() -> List[MediaItem]:
    m1 = create_media_item(
        item_id=1,
        title="Dune: Part Two",
        ratings=[("Anna", 9.0), ("Oleh", 8.5)],
        genres=["sci-fi", "drama"],
        metadata={"year": 2024, "studio": "Warner"},
    )
    m2 = create_media_item(
        item_id=2,
        title="Arrival",
        ratings=[("Maksym", 9.5)],
        genres=["sci-fi"],
        metadata={"year": 2016, "studio": "Paramount"},
    )

    m1_v2 = apply_updates_pipeline(
        m1,
        lambda x: add_rating_pure(x, "Iryna", 9.5),
        lambda x: add_genre_pure(x, "adventure"),
        lambda x: create_new_version_pure(x, metadata_updates={"director": "Denis Villeneuve"}),
    )
    return [m1, m1_v2, m2]


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 3 Variant 8: Immutable Media Catalog")
    parser.add_argument("--benchmark", action="store_true", help="Measure pure pipeline timing")
    args = parser.parse_args()

    start = time.perf_counter()
    catalog = build_demo_catalog()
    stats = summarize_catalog(catalog)
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    print("=== Immutable Media Catalog (Variant 8) ===")
    for item in catalog:
        print(
            f"#{item.item_id} '{item.title}' v{item.version} | "
            f"genres={sorted(item.genres)} | avg={item.average_rating():.2f} | "
            f"meta={dict(item.metadata)}"
        )
    print("=== Summary ===")
    print(
        f"items={int(stats['count'])} | "
        f"ratings={int(stats['total_ratings'])} | "
        f"avg_score={stats['avg_score']:.2f}"
    )
    if args.benchmark:
        print(f"Elapsed: {elapsed_ms:.3f} ms")


if __name__ == "__main__":
    main()
