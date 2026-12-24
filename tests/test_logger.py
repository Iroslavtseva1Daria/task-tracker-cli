"""Тесты настройки логирования (бонус Б2)."""

import logging

import pytest

from tasktrackercli.logger import setup_logging


@pytest.mark.parametrize("verbose, level", [(False, logging.INFO), (True, logging.DEBUG)])
def test_verbose_changes_console_level(tmp_path, verbose, level):
    logger = setup_logging(tmp_path / "app.log", verbose)
    console_handler = logger.handlers[0]
    assert console_handler.level == level


def test_debug_messages_are_written_to_file(tmp_path):
    log_file = tmp_path / "app.log"
    logger = setup_logging(log_file)
    logger.debug("проверка")
    assert "[DEBUG] проверка" in log_file.read_text(encoding="utf-8")
