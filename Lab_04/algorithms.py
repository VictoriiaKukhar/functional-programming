from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, Union

Expr = Union["Num", "Add", "Sub", "Mul"]


@dataclass(frozen=True, slots=True)
class Num:
    value: float


@dataclass(frozen=True, slots=True)
class Add:
    left: Expr
    right: Expr


@dataclass(frozen=True, slots=True)
class Sub:
    left: Expr
    right: Expr


@dataclass(frozen=True, slots=True)
class Mul:
    left: Expr
    right: Expr


def eval_expr(expr: Expr) -> float:
    """Recursively evaluate an expression tree into a numeric value."""
    if isinstance(expr, Num):
        return float(expr.value)
    if isinstance(expr, Add):
        return eval_expr(expr.left) + eval_expr(expr.right)
    if isinstance(expr, Sub):
        return eval_expr(expr.left) - eval_expr(expr.right)
    if isinstance(expr, Mul):
        return eval_expr(expr.left) * eval_expr(expr.right)
    raise TypeError(f"Unsupported expression node: {type(expr).__name__}")


def count_nodes(expr: Expr) -> int:
    """Recursively count total nodes in the expression tree."""
    if isinstance(expr, Num):
        return 1
    assert isinstance(expr, (Add, Sub, Mul))
    return 1 + count_nodes(expr.left) + count_nodes(expr.right)


def tree_height(expr: Expr) -> int:
    """Recursively compute height of the expression tree (leaf/Num has height 1)."""
    if isinstance(expr, Num):
        return 1
    assert isinstance(expr, (Add, Sub, Mul))
    return 1 + max(tree_height(expr.left), tree_height(expr.right))


def eval_expr_iter(expr: Expr) -> float:
    """Iterative post-order evaluator using an explicit stack to avoid call-stack growth."""
    values: Dict[int, float] = {}
    stack: list[tuple[Expr, bool]] = [(expr, False)]

    while stack:
        node, visited = stack.pop()
        if isinstance(node, Num):
            values[id(node)] = float(node.value)
            continue
        if not visited:
            stack.append((node, True))
            stack.append((node.right, False))
            stack.append((node.left, False))
        else:
            left_val = values[id(node.left)]
            right_val = values[id(node.right)]
            if isinstance(node, Add):
                values[id(node)] = left_val + right_val
            elif isinstance(node, Sub):
                values[id(node)] = left_val - right_val
            elif isinstance(node, Mul):
                values[id(node)] = left_val * right_val

    return values[id(expr)]


@lru_cache(maxsize=None)
def eval_expr_memo(expr: Expr) -> float:
    """Memoized recursive evaluation over frozen expression DAGs/trees."""
    if isinstance(expr, Num):
        return float(expr.value)
    if isinstance(expr, Add):
        return eval_expr_memo(expr.left) + eval_expr_memo(expr.right)
    if isinstance(expr, Sub):
        return eval_expr_memo(expr.left) - eval_expr_memo(expr.right)
    if isinstance(expr, Mul):
        return eval_expr_memo(expr.left) * eval_expr_memo(expr.right)
    raise TypeError(f"Unsupported expression node: {type(expr).__name__}")
