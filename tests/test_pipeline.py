"""Тесты класса TaskPipeline."""

import pytest

from tasktrackercli.factories import create_done_filter, create_priority_filter
from tasktrackercli.pipeline import TaskPipeline


@pytest.fixture
def tasks():
    return [
        {"id": 1, "priority": 9, "done": False},
        {"id": 2, "priority": 3, "done": True},
        {"id": 3, "priority": 7, "done": False},
    ]


@pytest.fixture
def steps():
    return [create_done_filter(False), create_priority_filter(8)]


def test_process_applies_all_steps(tasks, steps):
    assert TaskPipeline(steps).process(tasks) == [tasks[0]]


def test_len_returns_number_of_steps(steps):
    assert len(TaskPipeline(steps)) == 2


def test_iter_returns_steps_in_order(steps):
    assert list(TaskPipeline(steps)) == steps


def test_str_shows_step_names(steps):
    text = str(TaskPipeline(steps))
    assert text == "TaskPipeline(шагов=2: done_filter, priority_filter)"
