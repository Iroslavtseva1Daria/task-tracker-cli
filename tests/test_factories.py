"""Дымовые тесты фабрик-замыканий (задание 1 ЛР №8)."""

"""Тесты. Добавляет src в sys.path, чтобы импорты работали из корня проекта."""

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import unittest

from tasktrackercli.factories import (
    create_done_filter,
    create_pipeline,
    create_priority_filter,
    create_sort_transformer,
    create_tag_filter,
)

TASKS = [
    {"id": 1, "title": "A", "priority": 9, "done": False, "tags": ["home"]},
    {"id": 2, "title": "B", "priority": 3, "done": True, "tags": ["study"]},
    {"id": 3, "title": "C", "priority": 7, "done": False, "tags": ["study", "work"]},
]


class TestPriorityFilter(unittest.TestCase):
    def test_filters_correctly(self):
        f = create_priority_filter(5)
        self.assertEqual([t["id"] for t in f(TASKS)], [1, 3])

    def test_empty_input(self):
        self.assertEqual(create_priority_filter(10)([]), [])


class TestDoneFilter(unittest.TestCase):
    def test_keeps_only_done(self):
        self.assertEqual([t["id"] for t in create_done_filter(True)(TASKS)], [2])

    def test_keeps_only_pending(self):
        self.assertEqual([t["id"] for t in create_done_filter(False)(TASKS)], [1, 3])


class TestTagFilter(unittest.TestCase):
    def test_by_tag(self):
        self.assertEqual([t["id"] for t in create_tag_filter("study")(TASKS)], [2, 3])


class TestSortTransformer(unittest.TestCase):
    def test_sorts_by_priority(self):
        result = create_sort_transformer("priority")(TASKS)
        self.assertEqual([t["priority"] for t in result], [3, 7, 9])

    def test_reverse(self):
        result = create_sort_transformer("priority", reverse=True)(TASKS)
        self.assertEqual([t["priority"] for t in result], [9, 7, 3])


class TestCreatePipeline(unittest.TestCase):
    def test_composes_filters(self):
        p = create_pipeline(create_priority_filter(5), create_tag_filter("study"))
        self.assertEqual([t["id"] for t in p(TASKS)], [3])

    def test_empty_pipeline_returns_data(self):
        self.assertEqual(create_pipeline()(TASKS), TASKS)


if __name__ == "__main__":
    unittest.main()
