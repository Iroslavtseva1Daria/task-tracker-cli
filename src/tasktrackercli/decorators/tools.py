"""Декораторы log_calls, count_calls, retry (задание 2 ЛР №8)."""

import functools
from typing import Any, Callable


def log_calls(func: Callable) -> Callable:
    """Печатает каждый вызов функции и её результат."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f"[log_calls] вызов {func.__name__}(args={args!r}, kwargs={kwargs!r})")
        result = func(*args, **kwargs)
        print(f"[log_calls] {func.__name__} -> {result!r}")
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
            raise last_error

        return wrapper

    return decorator
