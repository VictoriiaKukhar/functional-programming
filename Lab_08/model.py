from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Protocol, Tuple, TypeAlias, Union

EntryKind: TypeAlias = Literal["file", "dir", "link"]
FsEntry: TypeAlias = Union["File", "Directory", "Link"]


class SizedNode(Protocol):
    @property
    def name(self) -> str: ...

    def size_bytes(self) -> int: ...


@dataclass(frozen=True, slots=True)
class File:
    name: str
    size: int
    kind: EntryKind = field(default="file", init=False)

    def size_bytes(self) -> int:
        return self.size


@dataclass(frozen=True, slots=True)
class Link:
    name: str
    target: str
    resolved_size: int = 0
    kind: EntryKind = field(default="link", init=False)

    def size_bytes(self) -> int:
        return self.resolved_size


@dataclass(frozen=True, slots=True)
class Directory:
    name: str
    entries: Tuple[FsEntry, ...] = ()
    kind: EntryKind = field(default="dir", init=False)

    def size_bytes(self) -> int:
        return sum(entry.size_bytes() for entry in self.entries)
