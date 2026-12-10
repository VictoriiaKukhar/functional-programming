from __future__ import annotations

import pytest

from algorithms import (
    Add,
    Mul,
    Num,
    Sub,
    count_nodes,
    eval_expr,
    eval_expr_iter,
    eval_expr_memo,
    tree_height,
)


def test_single_num_and_tree_metrics() -> None:
    leaf = Num(42.0)
    assert eval_expr(leaf) == 42.0
    assert eval_expr_iter(leaf) == 42.0
    assert count_nodes(leaf) == 1
    assert tree_height(leaf) == 1


def test_arithmetic_operations_and_parity() -> None:
    # ((6 + 4) * (10 - 3)) + 5 = 10 * 7 + 5 = 75
    expr = Add(Mul(Add(Num(6.0), Num(4.0)), Sub(Num(10.0), Num(3.0))), Num(5.0))
    assert eval_expr(expr) == 75.0
    assert eval_expr_iter(expr) == 75.0
    assert count_nodes(expr) == 9
    assert tree_height(expr) == 4


def test_negative_and_zero_values() -> None:
    expr = Mul(Sub(Num(0.0), Num(8.0)), Add(Num(-2.0), Num(2.0)))
    assert eval_expr(expr) == 0.0
    assert eval_expr_iter(expr) == 0.0


def test_memoization_cache_info_and_clear() -> None:
    eval_expr_memo.cache_clear()
    shared = Add(Num(3.0), Num(7.0))
    root = Mul(shared, shared)

    result = eval_expr_memo(root)
    assert result == 100.0
    info = eval_expr_memo.cache_info()
    assert info.hits >= 1
    assert info.misses >= 1

    eval_expr_memo.cache_clear()
    assert eval_expr_memo.cache_info().currsize == 0


def test_immutability_of_expression_nodes() -> None:
    node = Add(Num(1.0), Num(2.0))
    with pytest.raises(AttributeError):
        node.left = Num(5.0)  # type: ignore[misc]
