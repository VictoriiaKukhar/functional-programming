from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from types import MappingProxyType
from typing import Any, Tuple


def freeze(obj: Any) -> Any:
    """Recursively freeze nested mappings, sets, lists, and tuples."""
    if isinstance(obj, MappingProxyType):
        return obj
    if isinstance(obj, Mapping):
        frozen_items = {str(k): freeze(v) for k, v in obj.items()}
        return MappingProxyType(frozen_items)
    if isinstance(obj, (set, frozenset)):
        return frozenset(freeze(item) for item in obj)
    if isinstance(obj, (list, tuple)):
        return tuple(freeze(item) for item in obj)
    return obj


def make_metadata(raw_meta: Mapping[str, Any] | None = None) -> MappingProxyType[str, Any]:
    """Create a shallow read-only view over a defensive copy of metadata."""
    copied = {str(k): freeze(v) for k, v in (raw_meta or {}).items()}
    return MappingProxyType(copied)


@dataclass(frozen=True, slots=True)
class Rating:
    reviewer: str
    score: float

    def __post_init__(self) -> None:
        if not (0.0 <= self.score <= 10.0):
            raise ValueError("Score must be between 0.0 and 10.0")


@dataclass(frozen=True, slots=True)
class MediaItem:
    item_id: int
    title: str
    version: int
    ratings: Tuple[Rating, ...]
    genres: frozenset[str]
    metadata: MappingProxyType[str, Any]

    def average_rating(self) -> float:
        if not self.ratings:
            return 0.0
        return sum(r.score for r in self.ratings) / len(self.ratings)

    def with_rating(self, reviewer: str, score: float) -> MediaItem:
        new_rating = Rating(reviewer=reviewer, score=score)
        return replace(
            self,
            version=self.version + 1,
            ratings=self.ratings + (new_rating,),
        )

    def with_genre(self, genre: str) -> MediaItem:
        cleaned = genre.strip().lower()
        if not cleaned:
            return self
        return replace(
            self,
            version=self.version + 1,
            genres=self.genres | frozenset({cleaned}),
        )

    def with_new_version(
        self,
        *,
        title: str | None = None,
        metadata_updates: Mapping[str, Any] | None = None,
    ) -> MediaItem:
        merged_meta = dict(self.metadata)
        if metadata_updates:
            for k, v in metadata_updates.items():
                merged_meta[str(k)] = freeze(v)
        return replace(
            self,
            title=title if title is not None else self.title,
            version=self.version + 1,
            metadata=MappingProxyType(merged_meta),
        )
