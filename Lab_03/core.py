from __future__ import annotations

from functools import reduce
from typing import Any, Callable, Dict, Iterable, List, Mapping, Sequence, Tuple

from model import MediaItem, Rating, make_metadata


def create_media_item(
    item_id: int,
    title: str,
    ratings: Sequence[Tuple[str, float]] = (),
    genres: Iterable[str] = (),
    metadata: Mapping[str, Any] | None = None,
    version: int = 1,
) -> MediaItem:
    frozen_ratings = tuple(Rating(reviewer=rev, score=sc) for rev, sc in ratings)
    frozen_genres = frozenset(g.strip().lower() for g in genres if g.strip())
    return MediaItem(
        item_id=item_id,
        title=title,
        version=version,
        ratings=frozen_ratings,
        genres=frozen_genres,
        metadata=make_metadata(metadata),
    )


def add_rating_pure(item: MediaItem, reviewer: str, score: float) -> MediaItem:
    return item.with_rating(reviewer, score)


def add_genre_pure(item: MediaItem, genre: str) -> MediaItem:
    return item.with_genre(genre)


def create_new_version_pure(
    item: MediaItem,
    *,
    title: str | None = None,
    metadata_updates: Mapping[str, Any] | None = None,
) -> MediaItem:
    return item.with_new_version(title=title, metadata_updates=metadata_updates)


def filter_by_genre(items: Iterable[MediaItem], genre: str) -> List[MediaItem]:
    target = genre.strip().lower()
    return [item for item in items if target in item.genres]


def summarize_catalog(items: Sequence[MediaItem]) -> Dict[str, float]:
    total_count = float(len(items))
    if not items:
        return {
            "count": 0.0,
            "total_ratings": 0.0,
            "avg_score": 0.0,
        }

    total_ratings, weighted_sum = reduce(
        lambda acc, item: (
            acc[0] + len(item.ratings),
            acc[1] + sum(r.score for r in item.ratings),
        ),
        items,
        (0, 0.0),
    )
    avg_score = (weighted_sum / total_ratings) if total_ratings else 0.0
    return {
        "count": total_count,
        "total_ratings": float(total_ratings),
        "avg_score": avg_score,
    }


def apply_updates_pipeline(
    item: MediaItem,
    *transforms: Callable[[MediaItem], MediaItem],
) -> MediaItem:
    current = item
    for transform in transforms:
        current = transform(current)
    return current
