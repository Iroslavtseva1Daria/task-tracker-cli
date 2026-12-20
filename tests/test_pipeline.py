"""Дымовые тесты класса-конвейера (задание 4 ЛР №8)."""

"""Тесты. Добавляет src в sys.path, чтобы импорты работали из корня проекта."""

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import unittest

from tasktrackercli.factories import create_done_filter, create_priority_filter
from tasktrackercli.pipeline import TaskPipeline

TASKS = [
    {"id": 1, "title": "A", "priority": 9, "done": False},
    {"id": 2, "title": "B", "priority": 3, "done": True},
    {"id": 3, "title": "C", "priority": 7, "done": False},
]


class TestTaskPipeline(unittest.TestCase):
    def test_process_applies_steps_in_order(self):
        pipeline = TaskPipeline([create_done_filter(False), create_priority_filter(5)])
        self.assertEqual([t["id"] for t in pipeline.process(TASKS)], [1, 3])

    def test_len_counts_steps(self):
        self.assertEqual(len(TaskPipeline([create_priority_filter(5)])), 1)

    def test_iter_gives_steps(self):
        steps = list(TaskPipeline([create_priority_filter(5), create_done_filter(False)]))
        self.assertEqual(len(steps), 2)

    def test_empty_pipeline_keeps_data(self):
        self.assertEqual(TaskPipeline([]).process(TASKS), TASKS)


if __name__ == "__main__":
    unittest.main()
