# Лабораторна робота №8 — Варіант 8 (Файлова система)

Модель файлової системи як алгебраїчного типу даних (`File`, `Directory`, `Link`, об'єднаного через `FsEntry`), із використанням `Literal`, `Protocol` (`SizedNode`) та структурного зіставлення зі зразком (`match/case`) у `total_size` і `render_tree`.

## Запуск та перевірки
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
mypy --strict .
pytest -q
python main.py
```
