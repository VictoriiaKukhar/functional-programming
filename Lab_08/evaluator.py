from __future__ import annotations

from model import Directory, File, FsEntry, Link


class InvalidFsNodeError(ValueError):
    """Raised when a filesystem entry violates structural invariants."""


def total_size(entry: FsEntry) -> int:
    """Pure recursive size calculation using structural pattern matching."""
    match entry:
        case File(name=name, size=size):
            if size < 0:
                raise InvalidFsNodeError(f"Negative size for file '{name}': {size}")
            return size
        case Link(name=name, resolved_size=resolved_size):
            if resolved_size < 0:
                raise InvalidFsNodeError(f"Negative resolved size for link '{name}': {resolved_size}")
            return resolved_size
        case Directory(entries=entries):
            return sum(total_size(child) for child in entries)
        case _:
            raise InvalidFsNodeError(f"Unsupported filesystem node: {entry!r}")
