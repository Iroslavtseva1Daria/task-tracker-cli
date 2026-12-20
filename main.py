#!/usr/bin/env python3
"""Task Tracker CLI — консольная утилита для обработки списка задач.

ЛР №10, вариант 2 (Closure_2: Задачи / Task Tracker).
main.py не содержит логики обработки: он разбирает аргументы, читает файл,
собирает конвейер из фабрик ЛР №8 и вызывает классы пакета tasktrackercli.
"""

import argparse
import json
import sys
from datetime import datetime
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
from tasktrackercli.pipeline import TaskPipeline  # noqa: E402

DEFAULT_OUTPUT = ROOT / "data" / "output.json"
LOG_FILE = ROOT / "data" / "app.log"


# ------------------------------- журнал -------------------------------

def write_log(level: str, message: str) -> None:
    """Дописывает строку журнала в data/app.log (режим "a", формат с меткой времени)."""
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as log:
            log.write(f"[{stamp}] [{level}] {message}\n")
    except OSError:
        # Журнал не должен ронять утилиту, если диск недоступен.
        pass


# ------------------------------- чтение/запись -------------------------------

def load_data(path: Path) -> Tuple[List[Dict[str, Any]], int]:
    """Читает JSON-файл с задачами. Возвращает (данные, код выхода).

    Коды: 0 — успех или пустой файл (с предупреждением),
    1 — нет файла / это папка / нет прав, 3 — битый JSON или не массив.
    """
    if path.is_dir():
        print(f"Ошибка: '{path}' — это папка, а не файл. Укажите путь к файлу.")
        write_log("ERROR", f"Путь указывает на папку: {path}")
        return [], 1

    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"Ошибка: файл '{path}' не существует. Проверьте путь (см. --help).")
        write_log("ERROR", f"Файл не найден: {path}")
        return [], 1
    except PermissionError:
        print(f"Ошибка: нет прав на чтение файла '{path}'.")
        write_log("ERROR", f"Нет прав на чтение: {path}")
        return [], 1
    except UnicodeDecodeError:
        print(f"Ошибка: файл '{path}' не в кодировке UTF-8.")
        write_log("ERROR", f"Неверная кодировка файла: {path}")
        return [], 3
    except OSError as exc:
        print(f"Ошибка чтения файла '{path}': {exc}")
        write_log("ERROR", f"Ошибка чтения {path}: {exc}")
        return [], 1

    if not text.strip():
        print(f"Предупреждение: файл '{path}' пустой — работаю с пустым списком задач.")
        write_log("WARNING", f"Файл пустой: {path}")
        return [], 0

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        print(f"Ошибка: файл '{path}' содержит некорректный JSON (строка {exc.lineno}).")
        write_log("ERROR", f"Битый JSON в {path}: {exc}")
        return [], 3

    if not isinstance(data, list):
        print(f"Ошибка: в '{path}' ожидался JSON-массив задач, получено {type(data).__name__}.")
        write_log("ERROR", f"Неверная структура данных в {path}")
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
        print(f"Ошибка: нет прав на запись в '{path}'. Выберите другую папку (-o).")
        write_log("ERROR", f"Нет прав на запись: {path}")
        return 2
    except OSError as exc:
        print(f"Ошибка записи в '{path}': {exc}")
        write_log("ERROR", f"Ошибка записи: {path}: {exc}")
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
        print("Предупреждение: фильтры не заданы — возвращаю данные без изменений.")
        write_log("WARNING", "Фильтры не заданы, данные не изменяются")
        return data

    pipeline = TaskPipeline(steps)
    write_log("INFO", f"Конвейер собран: {len(pipeline)} шаг(а/ов)")

    current = list(data)
    for number, step in enumerate(pipeline, start=1):
        if args.verbose:
            # Подробное логирование шагов: декоратор log_calls из ЛР №8
            step = log_calls(step)
            current = step(current)
            print(f"[шаг {number}] после преобразования осталось {len(current)} задач(и)")
        else:
            current = step(current)
        write_log("INFO", f"Шаг {number} ({step.__name__}) -> {len(current)} задач")
    return current


def mode_analyze(data: List[Dict[str, Any]], args: argparse.Namespace) -> List[Dict[str, Any]]:
    """Режим analyze: преобразования через класс-анализатор, история и размер."""
    steps = build_steps(args)
    analyzer = TaskAnalyzer(data)
    if not steps:
        print("Предупреждение: преобразования не заданы — анализирую исходные данные.")
        write_log("WARNING", "В режиме analyze не задано ни одного преобразования")
    else:
        for step in steps:
            analyzer(step)
            write_log("INFO", f"Анализатор: {step.__name__} -> {len(analyzer)} задач")

    print("История операций:")
    for record in analyzer.history():
        print(f"  - {record}")
    print(f"Размер данных: {len(analyzer)} задач(и)")
    print(analyzer)
    return analyzer.data


def mode_stats(data: List[Dict[str, Any]], args: argparse.Namespace) -> None:
    """Режим stats: выводит сводную статистику по задачам."""
    stats = compute_stats(data)
    write_log("INFO", f"Режим stats: {stats['total']} задач")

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
                        help="подробный вывод каждого шага конвейера")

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
    write_log("INFO", f"Запуск task-tracker-cli версии {__version__}")
    write_log("INFO", f"Аргументы: {vars(args)}")

    input_path = Path(args.input)
    data, code = load_data(input_path)
    if code != 0:
        write_log("ERROR", f"Завершение с ошибкой: не удалось загрузить {input_path}")
        return code
    write_log("INFO", f"Загружен файл: {args.input} ({len(data)} задач, {input_path.stat().st_size} символов)")
    if args.verbose:
        print(f"Загружено задач: {len(data)} из {args.input}")

    if args.mode == "process":
        result = mode_process(data, args)
        output_path = Path(args.output)
        write_log("INFO", f"Сохранение результата в {output_path}")
        save_code = save_data(output_path, result)
        if save_code != 0:
            write_log("ERROR", "Завершение: ошибка записи")
            return save_code
        if args.verbose:
            print(f"Результат ({len(result)} задач) сохранён в {output_path}")
        write_log("INFO", f"Сохранено: {output_path} ({len(result)} задач)")
        write_log("INFO", "Завершение: код 0")
        return 0

    if args.mode == "analyze":
        mode_analyze(data, args)
        write_log("INFO", "Завершение: код 0")
        return 0

    # stats
    mode_stats(data, args)
    write_log("INFO", "Завершение: код 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
