from __future__ import annotations

import io
from pathlib import Path
from typing import Any, Dict, List

import pytest

from lab07 import pipeline, rank_tracks
from loaders import load_tracks
from models import TrackRank


def test_pipeline_and_partial() -> None:
    add_ten = lambda x: x + 10  # noqa: E731
    mul_two = lambda x: x * 2  # noqa: E731
    assert pipeline(5, add_ten, mul_two) == 30


def test_singledispatch_all_sources(tmp_path: Path) -> None:
    sample_list: List[Dict[str, Any]] = [
        {"title": " song a ", "artist": " band ", "genre": "rock", "duration": 200, "plays": 500}
    ]
    json_text = '[{"title": " song a ", "artist": " band ", "genre": "rock", "duration": 200, "plays": 500}]'
    csv_text = "title,artist,genre,duration,plays\n song a , band ,rock,200,500\n"

    json_file = tmp_path / "tracks.json"
    json_file.write_text(json_text, encoding="utf-8")

    csv_file = tmp_path / "tracks.csv"
    csv_file.write_text(csv_text, encoding="utf-8")

    from_list = load_tracks(sample_list)
    from_json_str = load_tracks(json_text)
    from_json_path = load_tracks(json_file)
    from_csv_path = load_tracks(csv_file)

    with json_file.open("r", encoding="utf-8") as handle:
        from_stream = load_tracks(handle)

    assert len(from_list) == 1
    assert from_json_str[0]["title"] == from_json_path[0]["title"]
    assert from_csv_path[0]["plays"] == "500"
    assert from_stream[0]["genre"] == "rock"

    with pytest.raises(TypeError):
        load_tracks(12345)


def test_rank_tracks_pipeline_and_tie_breaker() -> None:
    raw = [
        {"title": " zebra tune ", "artist": " a ", "genre": "rock", "duration": 180, "plays": 1000},
        {"title": " alpha tune ", "artist": " b ", "genre": "rock", "duration": 190, "plays": 1000},
        {"title": " top hit ", "artist": " c ", "genre": "rock", "duration": 210, "plays": 2500},
        {"title": " pop song ", "artist": " d ", "genre": "pop", "duration": 170, "plays": 9000},
    ]
    top_dicts, _ = rank_tracks(raw, genre="rock", top_n=2)
    assert [row["title"] for row in top_dicts] == ["Top Hit", "Alpha Tune"]


def test_total_ordering_all_operators() -> None:
    first = TrackRank("Alpha", "Artist", "rock", 180, 5000)
    second = TrackRank("Beta", "Artist", "rock", 200, 3000)
    third = TrackRank("Gamma", "Artist", "rock", 210, 3000)

    assert first < second
    assert first <= second
    assert second > first
    assert second >= first
    assert second < third
    assert second <= third
    assert third > second
    assert third >= second
    assert first == TrackRank("Alpha", "Other", "pop", 100, 5000)
    assert first != second

    with pytest.raises(TypeError):
        _ = first < ("Alpha", 5000)
    assert (first == ("Alpha", 5000)) is False


def test_edge_cases_empty_and_top_zero() -> None:
    empty_dicts, empty_models = rank_tracks([], genre="rock", top_n=3)
    assert empty_dicts == []
    assert empty_models == []

    zero_dicts, zero_models = rank_tracks(
        [{"title": "x", "artist": "y", "genre": "rock", "duration": 100, "plays": 10}],
        genre="rock",
        top_n=0,
    )
    assert zero_dicts == []
    assert zero_models == []
