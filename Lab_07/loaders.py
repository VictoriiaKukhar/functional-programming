from __future__ import annotations

import csv
import io
import json
from functools import singledispatch
from pathlib import Path
from typing import Any, Dict, List


def _parse_text_payload(content: str, *, is_csv: bool) -> List[Dict[str, Any]]:
    if is_csv:
        reader = csv.DictReader(io.StringIO(content))
        return [dict(row) for row in reader]
    parsed = json.loads(content)
    if not isinstance(parsed, list) or not all(isinstance(row, dict) for row in parsed):
        raise ValueError("Expected JSON list of track objects")
    return parsed


@singledispatch
def load_tracks(src: object) -> List[Dict[str, Any]]:
    """Polymorphically load tracks from JSON/CSV string, Path, text stream, or list of dicts."""
    raise TypeError(f"Unsupported track source type: {type(src)!r}")


@load_tracks.register
def _load_from_str(src: str) -> List[Dict[str, Any]]:
    stripped = src.strip()
    if stripped.startswith("["):
        return _parse_text_payload(stripped, is_csv=False)
    path = Path(stripped)
    if not path.exists():
        raise FileNotFoundError(f"Track source not found: {src}")
    return _parse_text_payload(
        path.read_text(encoding="utf-8"),
        is_csv=path.suffix.lower() == ".csv",
    )


@load_tracks.register
def _load_from_path(src: Path) -> List[Dict[str, Any]]:
    if not src.exists():
        raise FileNotFoundError(f"Track source not found: {src}")
    return _parse_text_payload(
        src.read_text(encoding="utf-8"),
        is_csv=src.suffix.lower() == ".csv",
    )


@load_tracks.register
def _load_from_text_io(src: io.TextIOBase) -> List[Dict[str, Any]]:
    content = src.read()
    name_attr = getattr(src, "name", "")
    is_csv = isinstance(name_attr, str) and name_attr.lower().endswith(".csv")
    if not is_csv and not content.lstrip().startswith("[") and "," in content.splitlines()[0]:
        is_csv = True
    return _parse_text_payload(content, is_csv=is_csv)


@load_tracks.register
def _load_from_list(src: list) -> List[Dict[str, Any]]:  # type: ignore[type-arg]
    if not all(isinstance(row, dict) for row in src):
        raise ValueError("Expected list of dicts")
    return [dict(row) for row in src]
