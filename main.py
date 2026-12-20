#!/usr/bin/env python3
"""Task Tracker CLI — консольная утилита для обработки списка задач.

ЛР №10/11, вариант 2 (Closure_2: Задачи / Task Tracker).
main.py не содержит логики обработки: он разбирает аргументы, читает файл,
собирает конвейер из фабрик ЛР №8 и вызывает классы пакета tasktrackercli.
"""

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from tasktrackercli import __version__  # noqa: E402
from tasktrackercli.analyzers import TaskAnalyzer, compute_stats  # noqa: E402
from tasktrackercli.decorators.tools import log_calls  # noqa: E402
from tasktrackercli.factories import (  # noqa: E402
    create_done_filter,
    create_priority_filter,
    create_sort_transformer,
    create_tag_filter,
)
from tasktrackercli.logger import setup_logging  # noqa: E402
from tasktrackercli.pipeline import TaskPipeline  # noqa: E402

DEFAULT_OUTPUT = ROOT / "data" / "output.json"
LOG_FILE = ROOT / "data" / "app.log"

logger = logging.getLogger("tasktrackercli.cli")


# ------------------------------- чтение/запись -------------------------------

def load_data(path: Path) -> Tuple[List[Dict[str, Any]], int]:
    """Читает JSON-файл с задачами. Возвращает (данные, код выхода).

    Коды: 0 — успех или пустой файл (с предупреждением),
    1 — нет файла / это папка / нет прав, 3 — битый JSON или не массив.
    """
    if path.is_dir():
        logger.error("'%s' — это папка, а не файл. Укажите путь к файлу.", path)
        return [], 1

    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        logger.error("Файл '%s' не существует. Проверьте путь (см. --help).", path)
        return [], 1
    except PermissionError:
        logger.error("Нет прав на чтение файла '%s'.", path)
        return [], 1
    except UnicodeDecodeError:
        logger.error("Файл '%s' не в кодировке UTF-8.", path)
        return [], 3
    except OSError as exc:
        logger.error("Ошибка чтения файла '%s': %s", path, exc)
        return [], 1

    if not text.strip():
        logger.warning("Файл '%s' пустой — работаю с пустым списком задач.", path)
        return [], 0

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        logger.error("Файл '%s' содержит некорректный JSON (строка %d).",
                     path, exc.lineno)
        return [], 3

    if not isinstance(data, list):
        logger.error("В '%s' ожидался JSON-массив задач, получено %s.",
                     path, type(data).__name__)
        return [], 3

    return data, 0


def save_data(path: Path, data: List[Dict[str, Any]]) -> int:
    """Сохраняет задачи в JSON. При необходимости создаёт папку. Возвращает код выхода."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return 0
    except PermissionError:
        logger.error("Нет прав на запись в '%s'. Выберите другую папку (-o).", path)
        return 2
    except OSError as exc:
        logger.error("Ошибка записи в '%s': %s", path, exc)
        return 2


# ------------------------------- сборка конвейера -------------------------------

def build_steps(args: argparse.Namespace) -> List[Callable]:
    """Собирает список шагов из фабрик ЛР №8 по аргументам CLI.

    Фильтр добавляется только если пользователь его задал.
    """
    steps: List[Callable] = []
    if args.min_priority is not None:
        steps.append(create_priority_filter(args.min_priority))
    if args.status is not None:
        steps.append(create_done_filter(args.status == "done"))
    if args.tag is not None:
        steps.append(create_tag_filter(args.tag))
    if args.sort is not None:
        steps.append(create_sort_transformer(args.sort, reverse=args.reverse))
    return steps


# ------------------------------- режимы -------------------------------

def mode_process(data: List[Dict[str, Any]], args: argparse.Namespace) -> List[Dict[str, Any]]:
    """Режим process: прогоняет данные через конвейер фильтров/преобразователей."""
    steps = build_steps(args)
    if not steps:
        logger.warning("Фильтры не заданы — возвращаю данные без изменений.")
        return data

    if args.verbose:
        # Подробное логирование шагов: декоратор log_calls из ЛР №8
        steps = [log_calls(step) for step in steps]

    pipeline = TaskPipeline(steps)
    logger.info("Конвейер собран: %d шаг(ов)", len(pipeline))
    return pipeline.process(data)


def mode_analyze(data: List[Dict[str, Any]], args: argparse.Namespace) -> List[Dict[str, Any]]:
    """Режим analyze: преобразования через класс-анализатор, история и размер."""
    steps = build_steps(args)
    analyzer = TaskAnalyzer(data)
    if not steps:
        logger.warning("Преобразования не заданы — анализирую исходные данные.")
    else:
        for step in steps:
            analyzer(step)
            logger.info("Анализатор: %s -> %d задач", step.__name__, len(analyzer))

    print("История операций:")
    for record in analyzer.history():
        print(f"  - {record}")
    print(f"Размер данных: {len(analyzer)} задач(и)")
    print(analyzer)
    return analyzer.data


def mode_stats(data: List[Dict[str, Any]], args: argparse.Namespace) -> None:
    """Режим stats: выводит сводную статистику по задачам."""
    stats = compute_stats(data)
    logger.info("Режим stats: %d задач", stats["total"])

    print("Сводная статистика по задачам:")
    print(f"  Всего задач: {stats['total']}")
    print(f"  Выполнено: {stats['done']}")
    print(f"  Осталось выполнить: {stats['pending']}")
    if stats["min_priority"] is not None:
        print(f"  Диапазон приоритетов: от {stats['min_priority']} до {stats['max_priority']}")
    print(f"  Уникальных тегов: {stats['unique_tags']}")
    if stats["top_tags"]:
        top = ", ".join(f"{tag} ({count})" for tag, count in stats["top_tags"])
        print(f"  Самые частые теги: {top}")


# ------------------------------- CLI -------------------------------

def parse_args(argv: List[str] = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="task-tracker-cli",
        description="Консольная утилита для обработки списка задач (Task Tracker).",
        epilog=(
            "Примеры:\n"
            "  python main.py -i data/input.json -o data/output.json --mode process --min-priority 5\n"
            "  python main.py -i data/input.json --mode analyze --sort priority\n"
            "  python main.py -i data/input.json --mode stats"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-i", "--input", required=True,
                        help="путь к входному JSON-файлу с задачами")
    parser.add_argument("-o", "--output", default=str(DEFAULT_OUTPUT),
                        help="путь к выходному файлу (по умолчанию data/output.json)")
    parser.add_argument("-m", "--mode", choices=["process", "analyze", "stats"],
                        default="process",
                        help="режим работы: process — конвейер фильтров, "
                             "analyze — история операций анализатора, stats — статистика")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="подробный вывод (уровень DEBUG в консоли)")

    parser.add_argument("--min-priority", type=int, default=None,
                        help="оставить задачи с приоритетом не ниже N")
    parser.add_argument("--status", choices=["done", "pending"], default=None,
                        help="оставить только выполненные (done) или только активные (pending)")
    parser.add_argument("--tag", type=str, default=None,
                        help="оставить задачи с указанным тегом")
    parser.add_argument("--sort", type=str, default=None,
                        help="сортировать по полю (например, priority или title)")
    parser.add_argument("--reverse", action="store_true",
                        help="сортировать по убыванию (вместе с --sort)")
    return parser.parse_args(argv)


def main() -> int:
    """Точка входа. Возвращает код выхода (0 — успех, 1/2/3 — ошибки)."""
    args = parse_args()
    setup_logging(LOG_FILE, args.verbose)
    logger.info("Запуск task-tracker-cli версии %s", __version__)
    logger.info("Аргументы: %s", vars(args))

    input_path = Path(args.input)
    data, code = load_data(input_path)
    if code != 0:
        logger.error("Завершение с ошибкой: не удалось загрузить %s", input_path)
        return code
    logger.info("Загружен файл: %s (%d задач, %d символов)",
                args.input, len(data), input_path.stat().st_size)

    if args.mode == "process":
        result = mode_process(data, args)
        output_path = Path(args.output)
        logger.info("Сохранение результата в %s", output_path)
        save_code = save_data(output_path, result)
        if save_code != 0:
            logger.error("Завершение: ошибка записи")
            return save_code
        logger.info("Сохранено: %s (%d задач)", output_path, len(result))
        logger.info("Завершение: код 0")
        return 0

    if args.mode == "analyze":
        mode_analyze(data, args)
        logger.info("Завершение: код 0")
        return 0

    # stats
    mode_stats(data, args)
    logger.info("Завершение: код 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())