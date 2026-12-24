"""Тесты декораторов."""

import logging

import pytest

from tasktrackercli.decorators import count_calls, log_calls, retry


def test_log_calls_returns_result():
    @log_calls
    def multiply(a, b):
        return a * b

    assert multiply(2, 3) == 6


def test_log_calls_writes_to_log(caplog):
    @log_calls
    def multiply(a, b):
        return a * b

    with caplog.at_level(logging.DEBUG):  # перехватываем и DEBUG-сообщения
        multiply(2, 3)
    assert "вызов multiply" in caplog.text
    assert "multiply -> 6" in caplog.text


def test_count_calls_increases_counter():
    @count_calls
    def hello():
        return "hi"

    hello()
    hello()
    assert hello.calls == 2


def test_count_calls_counters_are_independent():
    @count_calls
    def first():
        pass

    @count_calls
    def second():
        pass

    first()
    assert first.calls == 1
    assert second.calls == 0


def test_retry_succeeds_after_failures():
    attempts = []

    @retry(times=3)
    def flaky():
        attempts.append(1)
        if len(attempts) < 3:
            raise ValueError("временная ошибка")
        return "ok"

    assert flaky() == "ok"
    assert len(attempts) == 3


def test_retry_raises_after_all_attempts_fail():
    attempts = []

    @retry(times=2)
    def always_fails():
        attempts.append(1)
        raise RuntimeError("нет")

    with pytest.raises(RuntimeError):
        always_fails()
    assert len(attempts) == 2


@pytest.mark.parametrize("decorator", [log_calls, count_calls, retry(2)])
def test_decorator_keeps_name_and_docstring(decorator):
    @decorator
    def sample():
        """Описание функции."""

    assert sample.__name__ == "sample"
    assert sample.__doc__ == "Описание функции."
