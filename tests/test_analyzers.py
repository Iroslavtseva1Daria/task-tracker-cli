"""Тесты класса TaskAnalyzer и функции compute_stats."""

import pytest

from tasktrackercli.analyzers import TaskAnalyzer, compute_stats
from tasktrackercli.factories import create_priority_filter


@pytest.fixture
def tasks():
    return [
        {"id": 1, "title": "A", "priority": 5, "done": True, "tags": ["home"]},
        {"id": 2, "title": "B", "priority": 2, "done": False, "tags": ["home"]},
    ]


@pytest.fixture
def analyzer(tasks):
    """Фикстура может использовать другую фикстуру."""
    return TaskAnalyzer(tasks)


def test_len_returns_number_of_tasks(analyzer):
    assert len(analyzer) == 2


def test_call_applies_transform(analyzer):
    analyzer(create_priority_filter(3))
    assert len(analyzer) == 1


def test_call_adds_record_to_history(analyzer):
    analyzer(create_priority_filter(3))
    assert analyzer.history() == ["priority_filter -> осталось 1 задач(и)"]


def test_history_returns_copy(analyzer):
    analyzer.history().append("мусор")
    assert analyzer.history() == []


def test_str_is_readable(analyzer):
    assert str(analyzer) == "TaskAnalyzer(задач=2, операций=0)"


def test_compute_stats_counts_tasks_and_tags(tasks):
    stats = compute_stats(tasks)
    assert stats["total"] == 2
    assert stats["done"] == 1
    assert stats["top_tags"] == [("home", 2)]
