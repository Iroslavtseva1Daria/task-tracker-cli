"""Пакет тестов. Добавляет src в sys.path, чтобы импорты работали из корня проекта."""

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
