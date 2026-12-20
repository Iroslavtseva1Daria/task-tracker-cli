"""Класс-анализатор задач (задание 3 ЛР №8) и сводная статистика."""

import logging
from typing import Any, Callable, Dict, List

from ..factories.transformers import Task

logger = logging.getLogger(__name__)


class TaskAnalyzer:
    """Анализатор: применяет преобразования к списку задач и ведёт историю операций.

    - ``__call__(func)`` — применяет func к данным, записывает операцию в историю;
    - ``history()`` — возвращает список описаний операций;
    - ``__len__`` — текущее количество задач;
    - ``__str__`` — краткая сводка «задач/операций».
    """

    def __init__(self, data: List[Task]) -> None:
        self._data = data
        self._history: List[str] = []

    def __call__(self, func: Callable[[List[Task]], List[Task]], name: str = None) -> List[Task]:
        """Применяет преобразование func к данным и запоминает его в истории."""
        label = name or getattr(func, "__name__", "неизвестная операция")
        self._data = func(self._data)
        self._history.append(f"{label} -> осталось {len(self._data)} задач(и)")
        logger.debug("Анализатор: %s -> %d задач", label, len(self._data))
        return self._data

    def history(self) -> List[str]:
        """Возвращает копию истории операций."""
        return list(self._history)

    @property
    def data(self) -> List[Task]:
        """Текущий (после всех операций) список задач."""
        return self._data

    def __len__(self) -> int:
        return len(self._data)

    def __str__(self) -> str:
        return f"TaskAnalyzer(задач={len(self._data)}, операций={len(self._history)})"


def compute_stats(data: List[Task]) -> Dict[str, Any]:
    """Возвращает сводную статистику по списку задач (для режима stats).

    Показатели: всего задач, выполнено/осталось, минимальный и максимальный
    приоритет, количество уникальных тегов и три самых частых тега.
    """
    priorities = [int(task.get("priority", 0)) for task in data]
    tags: Dict[str, int] = {}
    for task in data:
        for tag in task.get("tags", []):
            tags[tag] = tags.get(tag, 0) + 1
    logger.debug("Статистика посчитана: %d задач, %d уникальных тегов",
                 len(data), len(tags))
    return {
        "total": len(data),
        "done": sum(1 for task in data if task.get("done")),
        "pending": sum(1 for task in data if not task.get("done")),
        "min_priority": min(priorities) if priorities else None,
        "max_priority": max(priorities) if priorities else None,
        "unique_tags": len(tags),
        "top_tags": sorted(tags.items(), key=lambda item: item[1], reverse=True)[:3],
    }