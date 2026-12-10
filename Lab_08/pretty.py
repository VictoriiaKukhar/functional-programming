from __future__ import annotations

from model import Directory, File, FsEntry, Link


def render_tree(entry: FsEntry, indent: int = 0) -> str:
    """Render filesystem ADT into a human-readable tree string."""
    pad = "  " * indent
    match entry:
        case File(name=name, size=size):
            return f"{pad}[file] {name} ({size} B)"
        case Link(name=name, target=target, resolved_size=resolved_size):
            return f"{pad}[link] {name} -> {target} ({resolved_size} B)"
        case Directory(name=name, entries=entries):
            header = f"{pad}[dir] {name}/"
            if not entries:
                return header
            children_lines = [render_tree(child, indent + 1) for child in entries]
            return "\n".join([header, *children_lines])
        case _:
            return f"{pad}[unknown] {entry!r}"
