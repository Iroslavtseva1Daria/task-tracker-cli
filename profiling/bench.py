"""Замеры timeit: фабрики и режимы CLI на data/big_input.json.

Запуск из корня проекта: python profiling/bench.py
"""

import json
import sys
import timeit
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from tasktrackercli.analyzers import TaskAnalyzer, compute_stats  # noqa: E402
from tasktrackercli.factories import (  # noqa: E402
    create_done_filter,
    create_priority_filter,
    create_sort_transformer,
    create_tag_filter,
)
from tasktrackercli.pipeline import TaskPipeline  # noqa: E402

tasks = json.loads((ROOT / "data" / "big_input.json").read_text(encoding="utf-8"))
print(f"Задач: {len(tasks)}\n")

N = 10
print(f"--- timeit: отдельные шаги ({N} вызовов) ---")
steps = [
    ("priority >= 5", create_priority_filter(5)),
    ("только done", create_done_filter(True)),
    ("тег python", create_tag_filter("python")),
    ("сортировка по priority", create_sort_transformer("priority")),
]
for name, step in steps:
    t = timeit.timeit(lambda: step(tasks), number=N)
    print(f"{name:24s} {t:.4f} сек")

all_steps = [s for _, s in steps]

print(f"\n--- timeit: режимы ({N} запусков, без чтения/записи файла) ---")
t = timeit.timeit(lambda: TaskPipeline(all_steps).process(tasks), number=N)
print(f"process (4 шага)  {t:.4f} сек")


def analyze():
    analyzer = TaskAnalyzer(tasks)
    for step in all_steps:
        analyzer(step)


t = timeit.timeit(analyze, number=N)
print(f"analyze (4 шага)  {t:.4f} сек")
t = timeit.timeit(lambda: compute_stats(tasks), number=N)
print(f"stats             {t:.4f} сек")
