# Лабораторна робота №6 — Варіант 8 (Кешування результатів пошуку)

Реалізація замикань (`make_call_counter`, `make_log_collector`, `make_normalizer`) та параметризованих декораторів (`@timed`, `@cached`) з ін'єкцією залежностей (`clock`, `logger`, `time_fn`), підтримкою TTL, `cache_clear()` і `cache_invalidate()`.

## Запуск
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q
python main.py
```
