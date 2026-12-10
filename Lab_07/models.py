from __future__ import annotations

from dataclasses import dataclass
from functools import total_ordering
from typing import Any, Dict


@total_ordering
@dataclass(frozen=True, slots=True)
class TrackRank:
    """Comparable music track model ordered by plays (descending), then title (ascending)."""

    title: str
    artist: str
    genre: str
    duration: int
    plays: int

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, TrackRank):
            return NotImplemented
        return (self.plays, self.title) == (other.plays, other.title)

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, TrackRank):
            return NotImplemented
        # Higher plays rank first; ties break alphabetically by title.
        if self.plays != other.plays:
            return self.plays > other.plays
        return self.title < other.title


def normalize_track(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize raw track fields without mutating the input dictionary."""
    return {
        "title": str(raw["title"]).strip().title(),
        "artist": str(raw["artist"]).strip().title(),
        "genre": str(raw["genre"]).strip().lower(),
        "duration": int(raw["duration"]),
        "plays": int(raw["plays"]),
    }


def to_track_rank(item: Dict[str, Any]) -> TrackRank:
    """Convert a normalized track dictionary into a TrackRank instance."""
    return TrackRank(
        title=str(item["title"]),
        artist=str(item["artist"]),
        genre=str(item["genre"]),
        duration=int(item["duration"]),
        plays=int(item["plays"]),
    )
