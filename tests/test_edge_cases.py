"""Граничные случаи и обработка ошибок."""

import pytest

import main
from tasktrackercli.analyzers import compute_stats
from tasktrackercli.factories import create_priority_filter, create_tag_filter


@pytest.fixture(autouse=True)
def temp_log(tmp_path, monkeypatch):
    """Чтобы тесты не писали в настоящий data/app.log."""
    monkeypatch.setattr(main, "LOG_FILE", tmp_path / "app.log")


def test_empty_data_returns_empty_result():
    assert create_priority_filter(5)([]) == []


def test_stats_of_empty_data_has_no_priorities():
    assert compute_stats([])["min_priority"] is None


def test_missing_key_uses_default():
    assert create_tag_filter("study")([{"id": 1}]) == []


def test_priority_equal_to_minimum_passes():
    task = {"id": 1, "priority": 5}
    assert create_priority_filter(5)([task]) == [task]


def test_text_priority_raises_type_error():
    with pytest.raises(TypeError):
        create_priority_filter(5)([{"priority": "высокий"}])


def test_missing_file_gives_code_1(tmp_path):
    data, code = main.load_data(tmp_path / "nothing.json")
    assert code == 1


@pytest.mark.parametrize("content, expected_code", [
    ("", 0),            # пустой файл
    ("{сломано", 3),    # битый JSON
    ('{"id": 1}', 3),   # не массив
])
def test_load_data_handles_bad_content(tmp_path, content, expected_code):
    path = tmp_path / "input.json"
    path.write_text(content, encoding="utf-8")
    data, code = main.load_data(path)
    assert data == []
    assert code == expected_code
