# Лабораторна робота №4 — Варіант 8 (Дерево математичного виразу)

Реалізація дерева математичного виразу (`Num`, `Add`, `Sub`, `Mul`), чистого рекурсивного обчислення (`eval_expr`), метрик дерева (`count_nodes`, `tree_height`), мемоізації (`eval_expr_memo` через `@lru_cache`) та ітеративного обходу (`eval_expr_iter`).

## Запуск
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q
python main.py
```

## Ліміт стеку та відсутність ТСО у CPython
- У CPython стек викликів обмежений лімітом `sys.getrecursionlimit()` (типово 1000 кадрів); перевищення викликає `RecursionError`.
- CPython не виконує оптимізацію хвостових викликів (Tail-Call Optimization / TCO), щоб зберігати інформативний traceback під час зневадження.
- Для глибоких дерев доцільніше використовувати ітеративні алгоритми з явним стеком (`eval_expr_iter`), які не залежать від ліміту рекурсії стеку викликів.
