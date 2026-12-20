"""Дымовые тесты класса-анализатора (задание 3 ЛР №8)."""

"""Тесты. Добавляет src в sys.path, чтобы импорты работали из корня проекта."""

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import unittest

from tasktrackercli.analyzers import TaskAnalyzer
from tasktrackercli.factories import create_priority_filter


class TestTaskAnalyzer(unittest.TestCase):
    def setUp(self):
        self.data = [
            {"id": 1, "title": "A", "priority": 5, "tags": []},
            {"id": 2, "title": "B", "priority": 2, "tags": []},
        ]

    def test_len(self):
        self.assertEqual(len(TaskAnalyzer(self.data)), 2)

    def test_call_applies_and_records(self):
        analyzer = TaskAnalyzer(self.data)
        analyzer(create_priority_filter(3))
        self.assertEqual(len(analyzer), 1)
        self.assertEqual(len(analyzer.history()), 1)

    def test_history_is_copy(self):
        analyzer = TaskAnalyzer(self.data)
        history = analyzer.history()
        history.append("мусор")
        self.assertEqual(len(analyzer.history()), 0)

    def test_str(self):
        self.assertIn("TaskAnalyzer", str(TaskAnalyzer(self.data)))


if __name__ == "__main__":
    unittest.main()
