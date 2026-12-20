"""Класс-конвейер обработки задач (задание 4 ЛР №8)."""

import logging
from typing import Callable, Iterable, Iterator, List

from ..factories.transformers import Task

logger = logging.getLogger(__name__)


class TaskPipeline:
    """Конвейер: применяет шаги-преобразования по порядку.

    - ``process(data)`` — прогоняет данные через все шаги;
    - ``__len__`` — количество шагов;
    - ``__iter__`` — итерация по шагам (используется для промежуточного вывода).
    """

    def __init__(self, steps: Iterable[Callable[[List[Task]], List[Task]]]) -> None:
        self._steps = list(steps)

    def process(self, data: List[Task]) -> List[Task]:
        """Прогоняет данные через все шаги конвейера по порядку."""
        result = list(data)
        logger.debug("Конвейер запущен: %d шаг(ов), на входе %d задач",
                     len(self._steps), len(result))
        for number, step in enumerate(self._steps, start=1):
            name = getattr(step, "__name__", str(step))
            result = step(result)
            logger.debug("[шаг %d] %s -> осталось задач: %d",
                         number, name, len(result))
        logger.info("Конвейер завершён: итого %d задач", len(result))
        return result

    def __len__(self) -> int:
        return len(self._steps)

    def __iter__(self) -> Iterator:
        return iter(self._steps)

    def __str__(self) -> str:
        names = [getattr(step, "__name__", "?") for step in self._steps]
        return f"TaskPipeline(шагов={len(self._steps)}: {', '.join(names)})"