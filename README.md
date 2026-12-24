# Task Tracker CLI

Консольная утилита для фильтрации, сортировки и анализа списка задач.
Разработана на основе лабораторной работы № 8 (вариант Closure_2): фабрики-замыкания,
декораторы, класс-анализатор и класс-конвейер оформлены в модульный пакет и обёрнуты
в CLI-интерфейс на `argparse`.

## Вариант и предметная область

- **Вариант ЛР № 8: Closure_2** (вариант 2 лабораторной работы № 10)
- **Предметная область:** задачи (Task Tracker). Каждая задача — словарь с полями
  `id`, `title`, `priority`, `done`, `tags`.

## Обоснование формата входных данных

Входные данные — это записи с несколькими полями (заголовок, приоритет, статус, теги),
поэтому выбран формат **.json**: он сохраняет структуру словарей без ручного парсинга.

## Структура проекта

```
task-tracker-cli/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py                  # точка входа (CLI на argparse)
├── data/
│   ├── input.json           # входные данные (коммитятся)
│   ├── output.json          # результат (в .gitignore)
│   └── app.log              # журнал работы (в .gitignore)
├── examples/
│   └── demo_usage.sh        # несколько примеров запуска
├── src/
│   └── tasktrackercli/
│       ├── __init__.py      # версия + публичный API пакета
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py   # задание 1 ЛР №8: фабрики-замыкания
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py          # задание 2 ЛР №8: декораторы
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── analyzer.py       # задание 3 ЛР №8: класс-анализатор
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py      # задание 4 ЛР №8: класс-конвейер
└── tests/
    ├── __init__.py
    ├── test_factories.py
    ├── test_decorators.py
    ├── test_analyzers.py
    └── test_pipeline.py
```

## Установка

Требуется **Python 3.9+**. Внешних зависимостей нет — только стандартная библиотека.

```bash
git clone https://github.com/Iroslavtseva1Daria/task-tracker-cli.git
cd task-tracker-cli
```

(при необходимости добавить src в PYTHONPATH: `export PYTHONPATH=src`)

## Примеры запуска

```bash
# 1. Прогнать задачи через конвейер фильтров и сохранить результат
python main.py -i data/input.json -o data/output.json --mode process --min-priority 5 --status pending --sort priority

# 2. Подробный вывод каждого шага конвейера
python main.py -i data/input.json -o data/output.json --mode process -v --tag python

# 3. Режим analyze: история операций и размер данных
python main.py -i data/input.json --mode analyze --min-priority 3 --sort priority

# 4. Режим stats: сводная статистика по задачам
python main.py -i data/input.json --mode stats

# 5. Справка по всем аргументам
python main.py --help
```

## Формат входного файла

Файл `data/input.json` — JSON-массив задач:

```json
[
    {
        "id": 1,
        "title": "Сделать лабораторную по программированию",
        "priority": 9,
        "done": false,
        "tags": ["учёба", "python"]
    },
    {
        "id": 2,
        "title": "Купить продукты",
        "priority": 3,
        "done": false,
        "tags": ["дом"]
    }
]
```

## Аргументы CLI

| Аргумент | Короткий | Тип | По умолчанию | Назначение |
|---|---|---|---|---|
| `--input` | `-i` | str | — (обязательный) | путь к входному JSON-файлу |
| `--output` | `-o` | str | `data/output.json` | путь к выходному файлу |
| `--mode` | `-m` | choices | `process` | режим: `process` / `analyze` / `stats` |
| `--verbose` | `-v` | флаг | `false` | подробный вывод шагов конвейера |
| `--min-priority` | — | int | `None` | оставить задачи с приоритетом не ниже N |
| `--status` | — | choices | `None` | `done` — только выполненные, `pending` — только активные |
| `--tag` | — | str | `None` | оставить задачи с указанным тегом |
| `--sort` | — | str | `None` | поле сортировки (`priority`, `title`) |
| `--reverse` | — | флаг | `false` | сортировка по убыванию |
| `--help` | `-h` | — | — | справка |

Если фильтры не заданы — выводится предупреждение и данные возвращаются без изменений (это не ошибка).

## Коды выхода

| Код | Ситуация |
|---|---|
| 0 | успех (в том числе пустой файл — только предупреждение) |
| 1 | файл не существует / путь — папка / нет прав на чтение |
| 2 | нет прав на запись результата |
| 3 | битый JSON или неверная структура данных |

## Тестирование

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Покрытие кода

```bash
coverage run -m pytest tests/ -v
coverage report
coverage html
```

Результат: 50 тестов проходят, общее покрытие 95%. Подробнее в `REPORT_COVERAGE.md`.

## Автор

- **Автор:** Ярославцева Дарья
- **Группа:** ИТ-4
- **Ссылка на репозиторий:** https://github.com/Iroslavtseva1Daria/task-tracker-cli


## Логирование

Используется стандартный модуль `logging` (настройка в `src/tasktrackercli/logger.py`, функция `setup_logging`).
Формат строки: `[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение`.

| Уровень | Что логируется | Где видно |
|---------|----------------|-----------|
| DEBUG | шаги конвейера, вызовы декоратора `log_calls`, работа анализатора | в файле всегда, в консоли только с флагом `-v` |
| INFO | запуск, аргументы, загрузка и сохранение файла, завершение | консоль и файл |
| WARNING | пустой файл, не заданы фильтры, неудачные попытки `retry` | консоль и файл |
| ERROR | нет файла, папка вместо файла, битый JSON, нет прав | консоль и файл |

Файл лога: `data/app.log` (режим дозаписи, в `.gitignore`). Без флага `-v` в консоли видны INFO, WARNING и ERROR, с `-v` добавляется DEBUG.

```bash
python main.py -i data/input.json --mode process --min-priority 5      # без DEBUG
python main.py -i data/input.json --mode process --min-priority 5 -v   # с DEBUG
```

## Отладка

Багнутый скрипт варианта Closure_2 лежит в `debugging/buggy_closure_2.py`, исправленная версия в `debugging/fixed_closure_2.py`.
Отчёт с таблицей из 7 багов: `REPORT_DEBUGGING.md`.

Как запустить отладчик в VS Code:

1. Открыть файл и кликнуть слева от номера строки (появится красная точка, breakpoint).
2. Нажать **F5** и выбрать **Python Debugger → Python File**.
3. Выполнение остановится на точке. Пошаговое выполнение: **F10** (Step Over), **F11** (Step Into), **F5** (Continue).
4. Значения смотреть в панелях **Variables** и **Watch**.

## Профилирование

```bash
python profiling/make_big_data.py
python -m cProfile -s cumulative main.py -i data/big_input.json --mode process --min-priority 5 --tag python
python profiling/bench.py
```

`make_big_data.py` создаёт `data/big_input.json` на 200 000 задач (файл не коммитится), `bench.py` замеряет через `timeit` шаги и режимы `process`, `analyze`, `stats`.
Результаты и рекомендации: `REPORT_PROFILING.md`.