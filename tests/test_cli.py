"""Тесты запуска программы целиком (бонус Б3)."""

import sys

import pytest

import main


@pytest.fixture(autouse=True)
def temp_log(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "LOG_FILE", tmp_path / "app.log")


@pytest.fixture
def input_file(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(
        '[{"id": 1, "title": "A", "priority": 9, "done": false, "tags": ["x"]}]',
        encoding="utf-8",
    )
    return path


def run_cli(monkeypatch, *args):
    """Подменяет аргументы командной строки и запускает main()."""
    monkeypatch.setattr(sys, "argv", ["main.py", *map(str, args)])
    return main.main()


@pytest.mark.parametrize("options", [
    ["--mode", "stats"],
    ["--mode", "analyze"],
    ["--mode", "analyze", "--sort", "priority"],
])
def test_cli_modes_return_0(monkeypatch, input_file, options):
    assert run_cli(monkeypatch, "-i", input_file, *options) == 0


def test_cli_process_saves_result(monkeypatch, input_file, tmp_path):
    output = tmp_path / "out.json"
    code = run_cli(monkeypatch, "-i", input_file, "-o", output, "-v",
                   "--min-priority", 5, "--status", "pending", "--tag", "x")
    assert code == 0
    assert output.exists()


def test_cli_without_filters_returns_0(monkeypatch, input_file, tmp_path):
    assert run_cli(monkeypatch, "-i", input_file, "-o", tmp_path / "out.json") == 0


def test_cli_missing_file_returns_1(monkeypatch, tmp_path):
    assert run_cli(monkeypatch, "-i", tmp_path / "nothing.json") == 1


def test_cli_output_is_folder_returns_2(monkeypatch, input_file, tmp_path):
    assert run_cli(monkeypatch, "-i", input_file, "-o", tmp_path) == 2


def test_cli_broken_json_returns_3(monkeypatch, tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{", encoding="utf-8")
    assert run_cli(monkeypatch, "-i", path) == 3
