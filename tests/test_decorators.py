"""Дымовые тесты декораторов (задание 2 ЛР №8)."""

"""Тесты. Добавляет src в sys.path, чтобы импорты работали из корня проекта."""

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import unittest

from tasktrackercli.decorators import count_calls, log_calls, retry


class TestCountCalls(unittest.TestCase):
    def test_counts_calls(self):
        @count_calls
        def add(a, b):
            return a + b

        for _ in range(3):
            add(1, 2)
        self.assertEqual(add.calls, 3)


class TestLogCalls(unittest.TestCase):
    def test_returns_value(self):
        @log_calls
        def mul(a, b):
            return a * b

        self.assertEqual(mul(2, 3), 6)


class TestRetry(unittest.TestCase):
    def test_succeeds_after_failures(self):
        state = {"n": 0}

        @retry(times=3)
        def flaky():
            state["n"] += 1
            if state["n"] < 3:
                raise ValueError("временная ошибка")
            return "ok"

        self.assertEqual(flaky(), "ok")
        self.assertEqual(state["n"], 3)

    def test_raises_after_limit(self):
        @retry(times=2)
        def always_fails():
            raise RuntimeError("нет")

        with self.assertRaises(RuntimeError):
            always_fails()


if __name__ == "__main__":
    unittest.main()
