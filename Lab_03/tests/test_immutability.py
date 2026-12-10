from __future__ import annotations

from dataclasses import FrozenInstanceError
import pytest

from core import (
    add_genre_pure,
    add_rating_pure,
    apply_updates_pipeline,
    create_media_item,
    create_new_version_pure,
    summarize_catalog,
)
from model import Rating, freeze


def test_pure_updates_do_not_mutate_original() -> None:
    raw_meta = {"year": 2023, "tags": ["indie", "classic"]}
    item = create_media_item(
        item_id=101,
        title="Past Lives",
        ratings=[("Olena", 8.8)],
        genres={"romance", "drama"},
        metadata=raw_meta,
    )
    raw_meta["tags"].append("mutated_outside")

    updated = apply_updates_pipeline(
        item,
        lambda x: add_rating_pure(x, "Taras", 9.2),
        lambda x: add_genre_pure(x, "Indie"),
        lambda x: create_new_version_pure(x, title="Past Lives (Director Cut)"),
    )

    assert item.version == 1
    assert len(item.ratings) == 1
    assert item.genres == frozenset({"romance", "drama"})
    assert item.title == "Past Lives"
    assert item.metadata["tags"] == ("indie", "classic")

    assert updated is not item
    assert updated.version == 4
    assert len(updated.ratings) == 2
    assert "indie" in updated.genres
    assert updated.title == "Past Lives (Director Cut)"


def test_frozen_and_mappingproxy_read_only() -> None:
    item = create_media_item(
        item_id=5,
        title="Solaris",
        ratings=[("Sofiia", 9.0)],
        genres={"sci-fi"},
        metadata={"year": 1972},
    )

    with pytest.raises(FrozenInstanceError):
        item.title = "Changed"  # type: ignore[misc]

    with pytest.raises(TypeError):
        item.metadata["year"] = 2000  # type: ignore[index]


def test_hashability_and_catalog_summary() -> None:
    r1 = Rating("Anna", 8.0)
    r2 = Rating("Oleh", 10.0)
    rating_index = {r1: "first", r2: "second"}
    assert len(rating_index) == 2
    assert rating_index[r1] == "first"

    first = create_media_item(item_id=1, title="Film A", ratings=[("A", 8.0)], genres={"drama"})
    second = add_rating_pure(first, "B", 10.0)

    # MediaItem contains metadata: MappingProxyType, which is unhashable in Python
    with pytest.raises(TypeError):
        _ = hash(first)

    # ratings across [first, second]:
    # first has [8.0], second has [8.0, 10.0] -> sum = 26.0, count = 3 -> avg = 26.0 / 3
    stats = summarize_catalog([first, second])
    assert stats["count"] == 2.0
    assert stats["total_ratings"] == 3.0
    expected_avg = 26.0 / 3.0
    assert abs(stats["avg_score"] - expected_avg) < 1e-9


def test_deep_freeze_utility() -> None:
    nested = {"a": [1, {"b": [2, 3]}], "c": {"x", "y"}}
    frozen = freeze(nested)
    assert isinstance(frozen["a"], tuple)
    assert isinstance(frozen["a"][1]["b"], tuple)
    assert isinstance(frozen["c"], frozenset)
    with pytest.raises(TypeError):
        frozen["a"][1]["b"] = ()  # type: ignore[index]
