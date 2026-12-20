"""Фабрики-замыкания для фильтрации и преобразования списка задач (задание 1 ЛР №8).

Каждая фабрика возвращает замыкание — функцию, которая принимает список задач
и возвращает новый список. Замыкание «запоминает» параметры, переданные фабрике.
"""

from typing import Callable, List

Task = dict  # {"id", "title", "priority", "done", "tags"}
Transform = Callable[[List[Task]], List[Task]]


def create_priority_filter(min_priority: int) -> Transform:
    """Возвращает фильтр, оставляющий задачи с приоритетом >= min_priority."""

    def priority_filter(tasks: List[Task]) -> List[Task]:
        return [task for task in tasks if task.get("priority", 0) >= min_priority]

    return priority_filter


def create_done_filter(done: bool) -> Transform:
    """Возвращает фильтр, оставляющий задачи в статусе выполнено/не выполнено."""

    def done_filter(tasks: List[Task]) -> List[Task]:
        return [task for task in tasks if bool(task.get("done", False)) == done]

    return done_filter


def create_tag_filter(tag: str) -> Transform:
    """Возвращает фильтр, оставляющий задачи, у которых есть тег tag."""

    def tag_filter(tasks: List[Task]) -> List[Task]:
        return [task for task in tasks if tag in task.get("tags", [])]

    return tag_filter


def create_sort_transformer(key: str, reverse: bool = False) -> Transform:
    """Возвращает преобразователь, сортирующий задачи по полю key."""

    def sort_transformer(tasks: List[Task]) -> List[Task]:
        return sorted(tasks, key=lambda task: task.get(key, 0), reverse=reverse)

    return sort_transformer


def create_pipeline(*transforms: Transform) -> Transform:
    """Возвращает замыкание, применяющее переданные преобразователи по порядку."""

    def pipeline(tasks: List[Task]) -> List[Task]:
        result = list(tasks)
        for transform in transforms:
            result = transform(result)
        return result

    return pipeline
