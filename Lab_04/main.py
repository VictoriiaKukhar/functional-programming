from __future__ import annotations

import argparse
import time

from algorithms import (
    Add,
    Expr,
    Mul,
    Num,
    Sub,
    count_nodes,
    eval_expr,
    eval_expr_iter,
    eval_expr_memo,
    tree_height,
)


def build_shared_expression(depth: int = 16) -> Expr:
    """Build a deep expression with repeated subexpressions."""
    current: Expr = Add(Num(2.0), Num(3.0))
    for i in range(depth):
        shared_branch = Mul(current, Sub(Num(5.0 + i), Num(2.0)))
        current = Add(shared_branch, shared_branch)
    return current


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 4 Variant 8: Expression Tree")
    parser.add_argument("--depth", type=int, default=16, help="Repeated subexpression depth")
    args = parser.parse_args()

    sample: Expr = Mul(Add(Num(3.0), Num(4.0)), Sub(Num(10.0), Num(2.0)))
    print("=== Sample Expression ===")
    print(f"eval_expr:      {eval_expr(sample):.2f}")
    print(f"eval_expr_iter: {eval_expr_iter(sample):.2f}")
    print(f"nodes:          {count_nodes(sample)}")
    print(f"height:         {tree_height(sample)}")

    eval_expr_memo.cache_clear()
    deep_expr = build_shared_expression(depth=max(1, args.depth))

    t0 = time.perf_counter()
    res_plain = eval_expr(deep_expr)
    plain_ms = (time.perf_counter() - t0) * 1000.0

    t1 = time.perf_counter()
    res_memo = eval_expr_memo(deep_expr)
    memo_ms = (time.perf_counter() - t1) * 1000.0

    t2 = time.perf_counter()
    res_iter = eval_expr_iter(deep_expr)
    iter_ms = (time.perf_counter() - t2) * 1000.0

    print("\n=== Comparison on Shared Subexpressions ===")
    print(f"plain recursive: {res_plain:.2f} | {plain_ms:.4f} ms")
    print(f"memoized lru:    {res_memo:.2f} | {memo_ms:.4f} ms | cache={eval_expr_memo.cache_info()}")
    print(f"iterative stack: {res_iter:.2f} | {iter_ms:.4f} ms")


if __name__ == "__main__":
    main()
