"""Класс-конвейер обработки задач (задание 4 ЛР №8)."""

from typing import Callable, Iterable, Iterator, List

from ..factories.transformers import Task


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
        for step in self._steps:
            result = step(result)
        return result

    def __len__(self) -> int:
        return len(self._steps)

    def __iter__(self) -> Iterator:
        return iter(self._steps)

    def __str__(self) -> str:
        names = [getattr(step, "__name__", "?") for step in self._steps]
        return f"TaskPipeline(шагов={len(self._steps)}: {', '.join(names)})"
