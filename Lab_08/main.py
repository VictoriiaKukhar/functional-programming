from __future__ import annotations

from evaluator import total_size
from model import Directory, File, FsEntry, Link
from pretty import render_tree


def build_sample_fs() -> Directory:
    readme = File(name="README.md", size=1200)
    main_src = File(name="main.py", size=2450)
    shortcut = Link(name="latest.py", target="main.py", resolved_size=2450)
    empty_logs = Directory(name="logs", entries=())
    src_dir = Directory(name="src", entries=(main_src, shortcut))
    return Directory(name="project", entries=(readme, src_dir, empty_logs))


def main() -> None:
    root: FsEntry = build_sample_fs()
    print("=== Lab 8 Variant 8: Filesystem ADT ===")
    print(render_tree(root))
    print("\nTotal size (bytes):", total_size(root))


if __name__ == "__main__":
    main()
