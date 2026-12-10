from __future__ import annotations

from functools import partial, reduce
from operator import itemgetter, methodcaller
from typing import Any, Callable, Dict, Iterable, List, Tuple, TypeVar

from loaders import load_tracks
from models import TrackRank, normalize_track, to_track_rank

T = TypeVar("T")
StepFn = Callable[[Any], Any]


def pipeline(value: T, *funcs: StepFn) -> Any:
    """Thread a value sequentially through a sequence of unary functions via reduce."""
    return reduce(lambda acc, fn: fn(acc), funcs, value)


def map_step(fn: Callable[[Any], Any], items: Iterable[Any]) -> List[Any]:
    """Apply fn to each item and return a list."""
    return [fn(item) for item in items]


def filter_step(pred: Callable[[Any], bool], items: Iterable[Any]) -> List[Any]:
    """Keep items matching pred and return a list."""
    return [item for item in items if pred(item)]


def take_top_step(n: int, items: Iterable[T]) -> List[T]:
    """Return the first n items from an ordered iterable."""
    if n <= 0:
        return []
    return list(items)[:n]


def matches_genre(target_genre: str, track: Dict[str, Any]) -> bool:
    """Check whether normalized track genre matches target_genre."""
    get_genre = itemgetter("genre")
    normalize_str = methodcaller("lower")
    return str(normalize_str(str(get_genre(track)).strip())) == target_genre.strip().lower()


def sort_by_plays_and_title(tracks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Sort track dicts by plays descending and title ascending."""
    get_plays = itemgetter("plays")
    get_title = itemgetter("title")
    # Sort by title ascending first, then by plays descending using Python's stable sort.
    by_title = sorted(tracks, key=get_title)
    return sorted(by_title, key=get_plays, reverse=True)


def rank_tracks(
    source: object,
    *,
    genre: str = "rock",
    top_n: int = 3,
) -> Tuple[List[Dict[str, Any]], List[TrackRank]]:
    """Load tracks polymorphically, clean, filter by genre, rank, and take Top-N."""
    raw_tracks = load_tracks(source)

    normalize_all = partial(map_step, normalize_track)
    filter_by_genre = partial(filter_step, partial(matches_genre, genre))
    top_k = partial(take_top_step, top_n)

    top_dicts: List[Dict[str, Any]] = pipeline(
        raw_tracks,
        normalize_all,
        filter_by_genre,
        sort_by_plays_and_title,
        top_k,
    )
    ranked_models: List[TrackRank] = [to_track_rank(row) for row in top_dicts]
    return top_dicts, ranked_models
