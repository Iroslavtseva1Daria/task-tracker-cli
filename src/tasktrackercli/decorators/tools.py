"""Декораторы log_calls, count_calls, retry (задание 2 ЛР №8)."""

import functools
import logging
from typing import Any, Callable

logger = logging.getLogger(__name__)


def log_calls(func: Callable) -> Callable:
    """Логирует (уровень DEBUG) каждый вызов функции и её результат."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug("[log_calls] вызов %s(args=%r, kwargs=%r)",
                     func.__name__, args, kwargs)
        result = func(*args, **kwargs)
        logger.debug("[log_calls] %s -> %r", func.__name__, result)
        return result

    return wrapper


def count_calls(func: Callable) -> Callable:
    """Считает количество вызовов функции; счётчик — wrapper.calls."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1
        return func(*args, **kwargs)

    wrapper.calls = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Повторяет вызов функции до times раз при исключении.

    Используется как @retry(3). Если все попытки не удались —
    поднимается последнее исключение.
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_error: BaseException = RuntimeError("не было ни одной попытки")
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:  # осознанный перехват: декоратор повторяет попытки
                    last_error = exc
                    logger.warning("[retry] попытка %d/%d не удалась: %s",
                                   attempt, times, exc)
            raise last_error

        return wrapper

    return decorator