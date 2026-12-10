# Лабораторна робота №7 — Варіант 8 (Музичний каталог)

Функціональний конвеєр обробки музичних треків з використанням `functools.partial`, `functools.reduce`, `operator.itemgetter` / `operator.methodcaller`, поліморфного завантажувача `@singledispatch` (`load_tracks`) та класу `TrackRank` з `@total_ordering`.

## Запуск
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q
python main.py
```
