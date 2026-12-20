"""Генерирует большой входной файл data/big_input.json для профилирования."""

import json
import random
from pathlib import Path

random.seed(42)
N = 200_000
TAGS = ["учёба", "python", "дом", "работа", "спорт", "финансы"]

tasks = []
for i in range(N):
    tasks.append({
        "title": f"Задача {i}",
        "priority": random.randint(1, 10),
        "done": random.random() < 0.4,
        "tags": random.sample(TAGS, k=random.randint(0, 3)),
    })

out = Path("data") / "big_input.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(tasks, ensure_ascii=False), encoding="utf-8")
print(f"Создан {out}: {N} задач")
