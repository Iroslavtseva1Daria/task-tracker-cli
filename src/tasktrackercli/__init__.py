"""tasktrackercli — пакет для обработки списка задач (Task Tracker).

Собран из лабораторной работы № 8 (вариант Closure_2):
- factories  — фабрики-замыкания (задание 1);
- decorators — декораторы log_calls / count_calls / retry (задание 2);
- analyzers  — класс-анализатор TaskAnalyzer (задание 3);
- pipeline   — класс-конвейер TaskPipeline (задание 4).
"""
__version__ = "1.0.0"

from .analyzers import TaskAnalyzer, compute_stats
from .pipeline import TaskPipeline

__all__ = ["TaskAnalyzer", "TaskPipeline", "compute_stats", "__version__"]
