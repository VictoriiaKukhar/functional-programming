from __future__ import annotations

import pytest

from evaluator import InvalidFsNodeError, total_size
from model import Directory, File, Link, SizedNode
from pretty import render_tree


def test_leaf_nodes_and_protocol() -> None:
    f = File("notes.txt", 300)
    link = Link("notes_link.txt", "notes.txt", resolved_size=300)
    empty_dir = Directory("empty", ())

    assert isinstance(f, SizedNode)
    assert isinstance(link, SizedNode)
    assert total_size(f) == 300
    assert total_size(link) == 300
    assert total_size(empty_dir) == 0
    assert render_tree(empty_dir) == "[dir] empty/"


def test_nested_filesystem_tree() -> None:
    tree = Directory(
        "root",
        (
            File("a.txt", 100),
            Directory(
                "sub",
                (
                    File("b.txt", 250),
                    Link("b_ref", "b.txt", resolved_size=250),
                ),
            ),
        ),
    )

    assert total_size(tree) == 600
    rendered = render_tree(tree)
    assert "[dir] root/" in rendered
    assert "  [file] a.txt (100 B)" in rendered
    assert "  [dir] sub/" in rendered
    assert "    [file] b.txt (250 B)" in rendered
    assert "    [link] b_ref -> b.txt (250 B)" in rendered


def test_immutability_and_invalid_sizes() -> None:
    file_node = File("data.bin", 10)
    with pytest.raises(AttributeError):
        file_node.size = 20  # type: ignore[misc]

    bad_file = File("corrupt.bin", -5)
    with pytest.raises(InvalidFsNodeError):
        total_size(bad_file)

    bad_link = Link("bad_link", "target", resolved_size=-1)
    with pytest.raises(InvalidFsNodeError):
        total_size(bad_link)
