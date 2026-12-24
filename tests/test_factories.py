"""Тесты фабрик-замыканий."""

import pytest

from tasktrackercli.factories import (
    create_done_filter,
    create_pipeline,
    create_priority_filter,
    create_sort_transformer,
    create_tag_filter,
)


@pytest.fixture
def tasks():
    """Свежий список задач для каждого теста."""
    return [
        {"id": 1, "title": "A", "priority": 9, "done": False, "tags": ["home"]},
        {"id": 2, "title": "B", "priority": 3, "done": True, "tags": ["study"]},
        {"id": 3, "title": "C", "priority": 7, "done": False, "tags": ["study", "work"]},
    ]


def get_ids(result):
    """Оставляет только id задач, чтобы удобнее сравнивать."""
    return [task["id"] for task in result]


@pytest.mark.parametrize("min_priority, expected", [
    (1, [1, 2, 3]),
    (5, [1, 3]),
    (9, [1]),
    (10, []),
])
def test_priority_filter_keeps_high_priority(tasks, min_priority, expected):
    assert get_ids(create_priority_filter(min_priority)(tasks)) == expected


@pytest.mark.parametrize("done, expected", [(True, [2]), (False, [1, 3])])
def test_done_filter_keeps_tasks_with_status(tasks, done, expected):
    assert get_ids(create_done_filter(done)(tasks)) == expected


def test_tag_filter_keeps_tasks_with_tag(tasks):
    assert get_ids(create_tag_filter("study")(tasks)) == [2, 3]


def test_sort_transformer_sorts_ascending(tasks):
    assert get_ids(create_sort_transformer("priority")(tasks)) == [2, 3, 1]


def test_sort_transformer_sorts_descending(tasks):
    result = create_sort_transformer("priority", reverse=True)(tasks)
    assert get_ids(result) == [1, 3, 2]


def test_two_filters_work_independently(tasks):
    low = create_priority_filter(3)
    high = create_priority_filter(8)
    assert len(low(tasks)) == 3
    assert len(high(tasks)) == 1


def test_create_pipeline_applies_in_order():
    add_first = lambda items: items + ["first"]
    add_second = lambda items: items + ["second"]
    assert create_pipeline(add_first, add_second)([]) == ["first", "second"]
